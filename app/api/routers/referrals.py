from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user, require_roles
from app.core.rbac import RECEIVING_ROLES, REFERRAL_CREATOR_ROLES
from app.db.session import get_db
from app.models.domain import User
from app.models.enums import Role
from app.schemas.referrals import (
    CreateReferralIn,
    ListReferralQuery,
    RecordOutcomeIn,
    UpdateStatusIn,
)
from app.services import referral_service

router = APIRouter(prefix="/referrals", tags=["referrals"])

ALL_REFERRAL_LIST_ROLES = [
    *REFERRAL_CREATOR_ROLES,
    *RECEIVING_ROLES,
    Role.COUNTER_STAFF,
    Role.DISTRICT_HEALTH_OFFICER,
    Role.DISTRICT_ADMIN,
    Role.STATE_ADMIN,
]


@router.post("/", status_code=201)
async def create_referral(
    payload: CreateReferralIn,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(require_roles(*REFERRAL_CREATOR_ROLES)),
):
    return {"data": await referral_service.create_referral(payload, user, db)}


@router.get("/")
async def list_referrals(
    query: ListReferralQuery = Depends(),
    db: AsyncSession = Depends(get_db),
    user: User = Depends(require_roles(*ALL_REFERRAL_LIST_ROLES)),
):
    return await referral_service.list_referrals(query, user, db)


@router.get("/code/{code}")
async def get_by_code(
    code: str,
    db: AsyncSession = Depends(get_db),
    _user: User = Depends(require_roles(*REFERRAL_CREATOR_ROLES, *RECEIVING_ROLES, Role.COUNTER_STAFF)),
):
    return {"data": await referral_service.get_referral_by_code(code, db)}


@router.get("/{referral_id}")
async def get_referral(
    referral_id: str,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(require_roles(*REFERRAL_CREATOR_ROLES, *RECEIVING_ROLES, Role.COUNTER_STAFF)),
):
    return {"data": await referral_service.get_referral(referral_id, user, db)}


@router.patch("/{referral_id}/status")
async def update_status(
    referral_id: str,
    payload: UpdateStatusIn,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(require_roles(*RECEIVING_ROLES, Role.COUNTER_STAFF)),
):
    return {"data": await referral_service.update_status(referral_id, payload, user, db)}


@router.post("/{referral_id}/outcome")
async def record_outcome(
    referral_id: str,
    payload: RecordOutcomeIn,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(require_roles(*RECEIVING_ROLES)),
):
    return {"data": await referral_service.record_outcome(referral_id, payload, user, db)}


@router.get("/{referral_id}/pdf")
async def download_pdf(referral_id: str, _user: User = Depends(get_current_user)):
    return {"data": {"referralId": referral_id, "message": "PDF generation endpoint placeholder"}}

