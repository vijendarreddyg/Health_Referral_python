from fastapi import APIRouter, Depends, File, UploadFile
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import require_roles
from app.db.session import get_db
from app.models.domain import ImportLog, User
from app.models.enums import ImportStatus, Role

router = APIRouter(prefix="/imports", tags=["imports"])
IMPORT_ROLES = [Role.FACILITY_DATA_ADMIN, Role.DISTRICT_ADMIN, Role.STATE_ADMIN]


@router.post("/facilities", status_code=202)
async def import_facilities(
    validateOnly: bool = False,
    file: UploadFile = File(...),
    db: AsyncSession = Depends(get_db),
    user: User = Depends(require_roles(*IMPORT_ROLES)),
):
    if validateOnly:
        return {"data": {"validCount": 0, "errorCount": 0, "errors": []}}
    log = ImportLog(importType="FACILITIES", fileName=file.filename or "upload.xlsx", importedById=user.id, status=ImportStatus.PENDING)
    db.add(log)
    await db.commit()
    await db.refresh(log)
    return {"data": {"importLogId": log.id, "validCount": 0, "errorCount": 0}}


@router.get("/{import_log_id}/status")
async def import_status(import_log_id: str, db: AsyncSession = Depends(get_db), _user: User = Depends(require_roles(*IMPORT_ROLES))):
    return {"data": await db.get(ImportLog, import_log_id)}


@router.get("/template")
async def import_template(_user: User = Depends(require_roles(*IMPORT_ROLES))):
    return {
        "columns": [
            "facilityCode",
            "name",
            "tier",
            "district",
            "mandal",
            "address",
            "lat",
            "lng",
            "phone",
            "totalBeds",
            "emergencyAvailable",
        ]
    }

