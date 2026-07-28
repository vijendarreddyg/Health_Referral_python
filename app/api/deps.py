from collections.abc import Callable

from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from redis.asyncio import Redis
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.errors import forbidden, unauthorized
from app.core.redis import RedisKeys, get_redis
from app.core.security import decode_access_token
from app.db.session import get_db
from app.models.domain import User
from app.models.enums import Role

bearer = HTTPBearer(auto_error=False)


async def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer),
    db: AsyncSession = Depends(get_db),
    redis: Redis = Depends(get_redis),
) -> User:
    if credentials is None:
        raise unauthorized()
    payload = decode_access_token(credentials.credentials)
    jti = payload.get("jti")
    if jti and await redis.get(RedisKeys.jwt_blocklist(jti)):
        raise unauthorized("Token has been revoked", "TOKEN_REVOKED")
    user_id = payload.get("id")
    if not user_id:
        raise unauthorized("Invalid token", "INVALID_TOKEN")
    user = await db.get(User, user_id)
    if not user:
        raise unauthorized("User not found", "USER_NOT_FOUND")
    if not user.isActive:
        raise forbidden("Account is inactive", "ACCOUNT_INACTIVE")
    return user


def require_roles(*roles: Role | str) -> Callable:
    allowed = {Role(r) if isinstance(r, str) else r for r in roles}

    async def dependency(user: User = Depends(get_current_user)) -> User:
        if user.role not in allowed:
            raise forbidden("Your role cannot perform this action")
        return user

    return dependency


async def audit_log(
    db: AsyncSession,
    user: User | None,
    action: str,
    entity_type: str | None = None,
    entity_id: str | None = None,
    metadata: dict | None = None,
) -> None:
    from app.models.domain import AuditLog

    db.add(
        AuditLog(
            userId=user.id if user else None,
            action=action,
            entityType=entity_type,
            entityId=entity_id,
            metadata_=metadata,
            ipAddress="127.0.0.1",
        )
    )


async def get_user_by_mobile_hash(db: AsyncSession, mobile_hash: str) -> User | None:
    return (await db.execute(select(User).where(User.mobileHash == mobile_hash))).scalar_one_or_none()
