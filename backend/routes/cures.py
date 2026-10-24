"""Cure advice: IPM practices, and registered options once the problem is confirmed."""
from typing import Literal

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from database.db import get_db
from models.models import User
from services import cures

router = APIRouter(prefix="/api/cures", tags=["cures"])


@router.get("/{user_id}/{condition}")
def get_advice(
    user_id: str,
    condition: str,
    lang: Literal["en", "mr", "hi"] = "en",
    check_id: str | None = None,
    db: Session = Depends(get_db),
):
    if not db.query(User).filter(User.id == user_id).first():
        raise HTTPException(status_code=404, detail="Farmer not found. Verify OTP first.")
    if condition not in cures.table()["conditions"]:
        raise HTTPException(status_code=404, detail="No advice for this problem.")
    return cures.advice(db, user_id, condition, lang, check_id)
