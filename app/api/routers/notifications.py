from fastapi import APIRouter, Depends
from sqlalchemy import func, select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user
from app.db.session import get_db
from app.models.domain import Notification, User

router = APIRouter(prefix="/notifications", tags=["notifications"])


@router.get("/stream")
async def sse_stream(_user: User = Depends(get_current_user)):
    return {"data": {"message": "SSE stream placeholder"}}


@router.get("/")
async def list_notifications(db: AsyncSession = Depends(get_db), user: User = Depends(get_current_user)):
    items = list(
        (await db.execute(select(Notification).where(Notification.userId == user.id).order_by(Notification.createdAt.desc()).limit(50))).scalars()
    )
    unread = (
        await db.execute(
            select(func.count(Notification.id)).where(Notification.userId == user.id).where(Notification.isRead.is_(False))
        )
    ).scalar_one()
    return {"data": items, "unread": unread}


@router.patch("/{notification_id}/read")
async def mark_one_read(notification_id: str, db: AsyncSession = Depends(get_db), user: User = Depends(get_current_user)):
    await db.execute(
        update(Notification)
        .where(Notification.id == notification_id)
        .where(Notification.userId == user.id)
        .values(isRead=True)
    )
    await db.commit()
    return {"success": True}


@router.post("/read-all")
async def mark_all_read(db: AsyncSession = Depends(get_db), user: User = Depends(get_current_user)):
    await db.execute(update(Notification).where(Notification.userId == user.id).values(isRead=True))
    await db.commit()
    return {"success": True}

