"""Weekly voice bulletin for the farmer's field (USP 8)."""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from database.db import get_db
from models.models import User
from services import bulletin

router = APIRouter(prefix="/api/bulletin", tags=["bulletin"])


@router.get("/{user_id}")
def get_bulletin(user_id: str, db: Session = Depends(get_db)):
    if not db.query(User).filter(User.id == user_id).first():
        raise HTTPException(status_code=404, detail="Farmer not found. Verify OTP first.")
    return bulletin.for_farmer(db, user_id)
