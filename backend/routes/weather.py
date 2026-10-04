from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from database.db import get_db
from models.models import FarmerProfile, User
from services import crop_stage, weather

router = APIRouter(prefix="/api/weather", tags=["weather"])


@router.get("/{user_id}")
def get_farm_weather(user_id: str, db: Session = Depends(get_db)):
    """7-day forecast, spray windows and alerts for the farmer's district."""

    if not db.query(User).filter(User.id == user_id).first():
        raise HTTPException(status_code=404, detail="Farmer not found. Verify OTP first.")

    profile = db.query(FarmerProfile).filter(FarmerProfile.user_id == user_id).first()
    if not profile or not (profile.district or profile.state):
        raise HTTPException(status_code=400, detail="Add your district to your profile to see weather.")

    sowing = crop_stage.parse_sowing_date(profile.sowing_date)
    stage = crop_stage.crop_stage(sowing)["stage"] if sowing else None

    try:
        return weather.farm_weather(profile.district, profile.state, stage)
    except weather.WeatherError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc
