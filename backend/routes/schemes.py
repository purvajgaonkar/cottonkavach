"""Government scheme advisor (module 11)."""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from database.db import get_db
from models.models import FarmerProfile, User
from services import crop_stage, schemes

router = APIRouter(prefix="/api/schemes", tags=["schemes"])


@router.get("/{user_id}")
def get_schemes(user_id: str, db: Session = Depends(get_db)):
    """Schemes for this farmer, most relevant right now first."""

    if not db.query(User).filter(User.id == user_id).first():
        raise HTTPException(status_code=404, detail="Farmer not found. Verify OTP first.")

    profile = db.query(FarmerProfile).filter(FarmerProfile.user_id == user_id).first()
    sowing = crop_stage.parse_sowing_date(profile.sowing_date if profile else None)

    return schemes.schemes_for(
        state=profile.state if profile else None,
        stage=crop_stage.crop_stage(sowing)["stage"] if sowing else None,
        irrigation=profile.irrigation_method if profile else None,
    )
