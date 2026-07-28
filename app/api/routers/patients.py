from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import require_roles
from app.core.rbac import REFERRAL_CREATOR_ROLES
from app.db.session import get_db
from app.models.domain import User
from app.models.enums import Role
from app.schemas.patients import PatientCreateIn, PatientSearchQuery
from app.services import patient_service

router = APIRouter(prefix="/patients", tags=["patients"])


@router.post("/", status_code=201)
async def register_patient(
    payload: PatientCreateIn,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(require_roles(*REFERRAL_CREATOR_ROLES)),
):
    return {"data": await patient_service.register_patient(payload, user, db)}


@router.get("/search")
async def search_patients(
    query: PatientSearchQuery = Depends(),
    db: AsyncSession = Depends(get_db),
    _user: User = Depends(require_roles(*REFERRAL_CREATOR_ROLES, Role.COUNTER_STAFF)),
):
    return {"data": await patient_service.search_patients(query, db)}


@router.get("/{patient_id}")
async def get_patient(
    patient_id: str,
    db: AsyncSession = Depends(get_db),
    _user: User = Depends(require_roles(*REFERRAL_CREATOR_ROLES, Role.SPECIALIST, Role.COUNTER_STAFF, Role.MEDICAL_SUPERINTENDENT)),
):
    return {"data": await patient_service.get_patient(patient_id, db)}

