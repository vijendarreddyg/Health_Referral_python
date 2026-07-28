from fastapi import APIRouter, Depends

from app.api.deps import require_roles
from app.models.domain import User
from app.models.enums import Role

router = APIRouter(prefix="/analytics", tags=["analytics"])


@router.get("/district")
async def district_analytics(district: str | None = None, user: User = Depends(require_roles(Role.DISTRICT_HEALTH_OFFICER, Role.DISTRICT_ADMIN, Role.STATE_ADMIN))):
    return {"district": district or user.district, "period": "30d", "summary": {"totalReferrals": 0}}


@router.get("/state")
async def state_analytics(_user: User = Depends(require_roles(Role.STATE_ADMIN))):
    return {"state": "Telangana", "period": "30d", "summary": {"totalReferrals": 0}}

