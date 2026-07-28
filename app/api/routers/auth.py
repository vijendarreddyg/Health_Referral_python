from fastapi import APIRouter, Depends
from fastapi.security import HTTPAuthorizationCredentials
from redis.asyncio import Redis
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import bearer, get_current_user
from app.core.redis import get_redis
from app.db.session import get_db
from app.models.domain import User
from app.schemas.auth import RequestOtpIn, VerifyOtpIn
from app.services import auth_service

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/request-otp")
async def request_otp(payload: RequestOtpIn, db: AsyncSession = Depends(get_db), redis: Redis = Depends(get_redis)):
    return await auth_service.request_otp(payload.mobile, db, redis)


@router.post("/verify-otp")
async def verify_otp(payload: VerifyOtpIn, db: AsyncSession = Depends(get_db), redis: Redis = Depends(get_redis)):
    return await auth_service.verify_otp(payload.mobile, payload.otp, db, redis)


@router.post("/logout")
async def logout(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer),
    redis: Redis = Depends(get_redis),
    _user: User = Depends(get_current_user),
):
    if credentials:
        await auth_service.logout(credentials.credentials, redis)
    return {"success": True}


@router.get("/me")
async def me(user: User = Depends(get_current_user)):
    return {
        "user": {
            "id": user.id,
            "name": user.name,
            "role": user.role,
            "facilityId": user.facilityId,
            "district": user.district,
        }
    }

