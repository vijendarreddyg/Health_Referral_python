from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user, require_roles
from app.core.rbac import RECEIVING_ROLES, REFERRAL_CREATOR_ROLES
from app.db.session import get_db
from app.models.domain import ReferralAttachment, User
from app.models.enums import Role
from app.schemas.attachments import ConfirmUploadIn, PresignUploadIn

router = APIRouter(prefix="/referrals/{referral_id}/attachments", tags=["attachments"])
ALL_CLINICAL = [*REFERRAL_CREATOR_ROLES, *RECEIVING_ROLES, Role.COUNTER_STAFF]


@router.post("/presign")
async def presign_upload(referral_id: str, payload: PresignUploadIn, _user: User = Depends(require_roles(*ALL_CLINICAL))):
    key = f"referrals/{referral_id}/{payload.fileName}"
    return {"data": {"uploadUrl": None, "s3Key": key, "headers": {"Content-Type": payload.mimeType}}}


@router.post("/confirm", status_code=201)
async def confirm_upload(
    referral_id: str,
    payload: ConfirmUploadIn,
    db: AsyncSession = Depends(get_db),
    _user: User = Depends(require_roles(*ALL_CLINICAL)),
):
    attachment = ReferralAttachment(referralId=referral_id, **payload.model_dump())
    db.add(attachment)
    await db.commit()
    await db.refresh(attachment)
    return {"data": attachment}


@router.get("/")
async def list_attachments(referral_id: str, db: AsyncSession = Depends(get_db), _user: User = Depends(get_current_user)):
    items = list((await db.execute(select(ReferralAttachment).where(ReferralAttachment.referralId == referral_id))).scalars())
    return {"data": items}


@router.delete("/{attachment_id}", status_code=204)
async def delete_attachment(
    referral_id: str,
    attachment_id: str,
    db: AsyncSession = Depends(get_db),
    _user: User = Depends(require_roles(*REFERRAL_CREATOR_ROLES)),
):
    item = await db.get(ReferralAttachment, attachment_id)
    if item and item.referralId == referral_id:
        await db.delete(item)
        await db.commit()

