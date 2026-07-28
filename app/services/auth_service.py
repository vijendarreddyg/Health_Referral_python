from datetime import datetime, timezone

from redis.asyncio import Redis
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_user_by_mobile_hash
from app.core.config import get_settings
from app.core.errors import forbidden, not_found, too_many_requests, unauthorized
from app.core.redis import RedisKeys
from app.core.security import create_access_token, generate_otp, hash_mobile


async def request_otp(mobile: str, db: AsyncSession, redis: Redis) -> dict:
    settings = get_settings()
    mobile_hash = hash_mobile(mobile)
    user = await get_user_by_mobile_hash(db, mobile_hash)
    if not user or not user.isActive:
        raise not_found("Mobile number not registered", "MOBILE_NOT_REGISTERED")

    limit_key = RedisKeys.otp_limit(mobile_hash)
    current = await redis.incr(limit_key)
    if current == 1:
        await redis.expire(limit_key, 3600)
    if current > settings.otp_rate_limit_per_hour:
        ttl = await redis.ttl(limit_key)
        raise too_many_requests(
            "OTP rate limit exceeded",
            "OTP_RATE_LIMIT_EXCEEDED",
            {"retryAfterSeconds": ttl},
        )

    otp = generate_otp()
    await redis.setex(RedisKeys.otp(mobile_hash), settings.otp_validity_seconds, otp)
    return {"message": "OTP sent", "expiresInSeconds": settings.otp_validity_seconds}


async def verify_otp(mobile: str, otp: str, db: AsyncSession, redis: Redis) -> dict:
    mobile_hash = hash_mobile(mobile)
    otp_key = RedisKeys.otp(mobile_hash)
    stored_otp = await redis.get(otp_key)
    if not stored_otp:
        raise unauthorized("OTP has expired", "OTP_EXPIRED")
    if stored_otp != otp:
        raise unauthorized("Invalid OTP", "INVALID_OTP")
    await redis.delete(otp_key)

    user = await get_user_by_mobile_hash(db, mobile_hash)
    if not user or not user.isActive:
        raise forbidden("Account is inactive", "ACCOUNT_INACTIVE")

    token, _jti = create_access_token(
        {
            "id": user.id,
            "name": user.name,
            "role": user.role.value,
            "facilityId": user.facilityId,
            "district": user.district,
        }
    )
    return {
        "token": token,
        "user": {
            "id": user.id,
            "name": user.name,
            "role": user.role,
            "facilityId": user.facilityId,
            "district": user.district,
            "facilityName": user.facility.name if user.facility else None,
        },
    }


async def logout(token: str, redis: Redis) -> None:
    import jwt

    payload = jwt.decode(token, options={"verify_signature": False})
    jti = payload.get("jti")
    exp = payload.get("exp")
    if not jti or not exp:
        return
    ttl = int(exp - datetime.now(timezone.utc).timestamp())
    if ttl > 0:
        await redis.setex(RedisKeys.jwt_blocklist(jti), ttl, "1")

