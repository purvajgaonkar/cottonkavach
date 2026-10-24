"""Pest outbreak map: district totals of farmers' pest counts (USP 2, Maharashtra)."""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from database.db import get_db
from models.models import FarmerProfile, User
from services import outbreaks, regions

router = APIRouter(prefix="/api/outbreaks", tags=["outbreaks"])


@router.get("/{user_id}")
def outbreak_map(user_id: str, days: int = Query(outbreaks.DAYS, ge=1, le=60), db: Session = Depends(get_db)):
    if not db.query(User).filter(User.id == user_id).first():
        raise HTTPException(status_code=404, detail="Farmer not found. Verify OTP first.")
    profile = db.query(FarmerProfile).filter(FarmerProfile.user_id == user_id).first()
    my_district = profile.district.strip().title() if profile and profile.district else None
    return {
        "days": days,
        "available_here": regions.features_for_state(profile.state if profile else None)["pest_warning"],
        "my_district": my_district,
        "districts": outbreaks.with_locations(outbreaks.district_summary(db, days)),
    }
