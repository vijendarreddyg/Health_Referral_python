from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import require_roles
from app.core.rbac import REFERRAL_CREATOR_ROLES
from app.db.session import get_db
from app.models.domain import TeleconsultSession, User

router = APIRouter(prefix="/esanjeevani", tags=["esanjeevani"])


@router.post("/launch")
async def launch(payload: dict, db: AsyncSession = Depends(get_db), user: User = Depends(require_roles(*REFERRAL_CREATOR_ROLES))):
    session = TeleconsultSession(initiatedById=user.id, sessionUrl=None)
    db.add(session)
    await db.commit()
    await db.refresh(session)
    return {"data": session}


@router.patch("/sessions/{session_id}/outcome")
async def record_outcome(session_id: str, payload: dict, db: AsyncSession = Depends(get_db), _user: User = Depends(require_roles(*REFERRAL_CREATOR_ROLES))):
    session = await db.get(TeleconsultSession, session_id)
    if session:
        session.outcome = payload.get("outcome")
        session.outcomeNotes = payload.get("outcomeNotes", "")
        await db.commit()
    return {"success": True}

