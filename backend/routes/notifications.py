"""Notifications: price alerts, tasks, weather, pests, claim deadlines, expert answers, replies, bulletin."""
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from database.db import get_db
from models.models import NotificationSeen, User
from services import notifications

router = APIRouter(prefix="/api/notifications", tags=["notifications"])


class SeenIn(BaseModel):
    keys: list[str] = Field(..., min_length=1, max_length=100)


def _require_user(db: Session, user_id: str):
    if not db.query(User).filter(User.id == user_id).first():
        raise HTTPException(status_code=404, detail="Farmer not found. Verify OTP first.")


@router.get("/{user_id}")
def list_notifications(user_id: str, db: Session = Depends(get_db)):
    _require_user(db, user_id)
    items = notifications.for_farmer(db, user_id)
    seen = {
        key
        for (key,) in db.query(NotificationSeen.key).filter(
            NotificationSeen.user_id == user_id,
            NotificationSeen.key.in_([i["key"] for i in items]),
        )
    }
    for item in items:
        item["seen"] = item["key"] in seen
    return {"unseen": sum(not i["seen"] for i in items), "items": items}


@router.post("/{user_id}/seen")
def mark_seen(user_id: str, payload: SeenIn, db: Session = Depends(get_db)):
    _require_user(db, user_id)
    already = {
        key for (key,) in db.query(NotificationSeen.key).filter(
            NotificationSeen.user_id == user_id, NotificationSeen.key.in_(payload.keys)
        )
    }
    new = [k for k in dict.fromkeys(payload.keys) if k not in already]
    db.add_all(NotificationSeen(user_id=user_id, key=k) for k in new)
    db.commit()
    return {"marked": len(new)}
