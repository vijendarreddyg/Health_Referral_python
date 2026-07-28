from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import require_roles
from app.core.security import hash_mobile, mobile_last_four
from app.db.session import get_db
from app.models.domain import Facility, User
from app.models.enums import Role
from app.schemas.admin import CreateUserIn, UpdateUserIn

router = APIRouter(prefix="/admin", tags=["admin"])


@router.get("/users")
async def list_users(db: AsyncSession = Depends(get_db), _user: User = Depends(require_roles(Role.DISTRICT_ADMIN, Role.STATE_ADMIN))):
    return {"data": list((await db.execute(select(User).limit(100))).scalars())}


@router.post("/users", status_code=201)
async def create_user(payload: CreateUserIn, db: AsyncSession = Depends(get_db), user: User = Depends(require_roles(Role.DISTRICT_ADMIN, Role.STATE_ADMIN))):
    new_user = User(
        mobileHash=hash_mobile(payload.mobile),
        mobileLastFour=mobile_last_four(payload.mobile),
        name=payload.name,
        nameTe=payload.nameTe,
        role=payload.role,
        facilityId=payload.facilityId,
        district=payload.district,
        designation=payload.designation,
        createdById=user.id,
    )
    db.add(new_user)
    await db.commit()
    await db.refresh(new_user)
    return {"data": new_user}


@router.patch("/users/{user_id}")
async def update_user(user_id: str, payload: UpdateUserIn, db: AsyncSession = Depends(get_db), _user: User = Depends(require_roles(Role.DISTRICT_ADMIN, Role.STATE_ADMIN))):
    target = await db.get(User, user_id)
    if target:
        for key, value in payload.model_dump(exclude_unset=True).items():
            setattr(target, key, value)
        await db.commit()
        await db.refresh(target)
    return {"data": target}


@router.delete("/users/{user_id}", status_code=204)
async def deactivate_user(user_id: str, db: AsyncSession = Depends(get_db), _user: User = Depends(require_roles(Role.DISTRICT_ADMIN, Role.STATE_ADMIN))):
    target = await db.get(User, user_id)
    if target:
        target.isActive = False
        await db.commit()


@router.get("/facilities")
async def list_facilities(db: AsyncSession = Depends(get_db), _user: User = Depends(require_roles(Role.DISTRICT_ADMIN, Role.STATE_ADMIN, Role.DISTRICT_HEALTH_OFFICER))):
    return {"data": list((await db.execute(select(Facility).limit(200))).scalars())}

