from datetime import datetime, timezone

from fastapi import APIRouter, Depends, Header
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import require_roles
from app.core.config import get_settings
from app.core.errors import AppError, unauthorized
from app.core.rbac import REFERRAL_CREATOR_ROLES
from app.db.session import get_db
from app.models.domain import AmbulanceRequest, User
from app.models.enums import AmbulanceStatus

router = APIRouter(tags=["ambulance"])


@router.post("/referrals/{referral_id}/ambulance/request", status_code=201)
async def request_ambulance(referral_id: str, db: AsyncSession = Depends(get_db), user: User = Depends(require_roles(*REFERRAL_CREATOR_ROLES))):
    item = AmbulanceRequest(referralId=referral_id, requestedById=user.id, apiResponse={"mode": "placeholder"})
    db.add(item)
    await db.commit()
    await db.refresh(item)
    return {"data": item}


@router.get("/referrals/{referral_id}/ambulance/status")
async def ambulance_status(referral_id: str, db: AsyncSession = Depends(get_db), _user: User = Depends(require_roles(*REFERRAL_CREATOR_ROLES))):
    item = (await db.execute(select(AmbulanceRequest).where(AmbulanceRequest.referralId == referral_id))).scalar_one_or_none()
    return {"data": item}


@router.post("/ambulance/webhook")
async def ambulance_webhook(payload: dict, x_emri_secret: str | None = Header(default=None), db: AsyncSession = Depends(get_db)):
    secret = get_settings().emri_webhook_secret
    if not secret:
        raise AppError("Ambulance webhook not configured on this server", "WEBHOOK_NOT_CONFIGURED", 503)
    if x_emri_secret != secret:
        raise unauthorized("Invalid webhook secret")
    reference_id = payload.get("referenceId")
    status = payload.get("status")
    if status not in {item.value for item in AmbulanceStatus if item != AmbulanceStatus.REQUESTED}:
        raise AppError("Invalid ambulance status", "VALIDATION_ERROR", 400)
    item = await db.get(AmbulanceRequest, reference_id)
    if item:
        item.status = AmbulanceStatus(status)
        if item.status == AmbulanceStatus.DISPATCHED:
            item.dispatchedAt = datetime.now(timezone.utc)
        if item.status == AmbulanceStatus.ARRIVED:
            item.arrivedAt = datetime.now(timezone.utc)
        item.apiResponse = payload
        await db.commit()
    return {"received": True}

