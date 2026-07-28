from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user, require_roles
from app.db.session import get_db
from app.models.domain import User
from app.models.enums import Role
from app.schemas.facilities import AvailabilityUpdateIn, FacilitySearchQuery
from app.services import facility_service

router = APIRouter(prefix="/facilities", tags=["facilities"])


@router.get("/conditions")
async def conditions(db: AsyncSession = Depends(get_db), _user: User = Depends(get_current_user)):
    return {"data": await facility_service.list_conditions(db)}


@router.get("/mandals")
async def mandals(district: str | None = None, db: AsyncSession = Depends(get_db), _user: User = Depends(get_current_user)):
    return {"data": await facility_service.list_mandals(db, district)}


@router.get("/search")
async def search_facilities(
    query: FacilitySearchQuery = Depends(),
    db: AsyncSession = Depends(get_db),
    _user: User = Depends(get_current_user),
):
    return {"data": await facility_service.find_facilities(query.conditionId, query.mandalCode, query.urgency, db)}


@router.get("/{facility_id}")
async def get_facility(facility_id: str, db: AsyncSession = Depends(get_db), _user: User = Depends(get_current_user)):
    return {"data": await facility_service.get_facility(facility_id, db)}


@router.put("/{facility_id}/availability")
async def update_availability(
    facility_id: str,
    payload: AvailabilityUpdateIn,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(require_roles(Role.FACILITY_DATA_ADMIN, Role.MEDICAL_SUPERINTENDENT)),
):
    return {"data": await facility_service.update_availability(facility_id, user.id, payload, db)}

