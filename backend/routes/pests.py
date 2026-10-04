"""Pest early warning (module 6). Maharashtra only — see services/regions.py."""
from datetime import date, timedelta

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from database.db import get_db
from models.models import FarmerProfile, PestObservation, User
from services import crop_stage, pest_risk, regions, weather

router = APIRouter(prefix="/api/pests", tags=["pests"])


class ObservationIn(BaseModel):
    kind: str = Field(..., pattern="^(" + "|".join(pest_risk.OBSERVATIONS) + ")$")
    count: float = Field(..., ge=0, le=1000)
    observed_on: date


def _profile_for_pests(db: Session, user_id: str) -> FarmerProfile | None:
    if not db.query(User).filter(User.id == user_id).first():
        raise HTTPException(status_code=404, detail="Farmer not found. Verify OTP first.")

    profile = db.query(FarmerProfile).filter(FarmerProfile.user_id == user_id).first()
    if not regions.features_for_state(profile.state if profile else None)["pest_warning"]:
        raise HTTPException(
            status_code=403,
            detail="Pest warnings are available only for farms in Maharashtra for now.",
        )
    return profile


def _serialize(obs: PestObservation) -> dict:
    return {"id": obs.id, "kind": obs.pest, "count": obs.count, "observed_on": obs.observed_on}


@router.get("/{user_id}")
def get_pest_risk(user_id: str, db: Session = Depends(get_db)):
    profile = _profile_for_pests(db, user_id)

    sowing = crop_stage.parse_sowing_date(profile.sowing_date if profile else None)
    stage_info = crop_stage.crop_stage(sowing) if sowing else None
    stage = stage_info["stage"] if stage_info else None

    daily = []
    try:
        daily = weather.farm_weather(profile.district, profile.state, stage)["daily"]
    except weather.WeatherError:
        pass  # Risk still works from stage and field counts.

    rows = (
        db.query(PestObservation)
        .filter(
            PestObservation.user_id == user_id,
            PestObservation.observed_on >= date.today() - timedelta(days=60),
        )
        .order_by(PestObservation.observed_on.desc(), PestObservation.created_at.desc())
        .all()
    )
    observations = [_serialize(o) for o in rows]

    return {
        "stage": stage,
        "das": stage_info["das"] if stage_info else None,
        "weather_used": bool(daily),
        "pests": pest_risk.assess(stage, daily, observations),
        "observations": observations[:10],
        "etl": {kind: spec["etl"] for kind, spec in pest_risk.OBSERVATIONS.items()},
    }


@router.post("/{user_id}/observations", status_code=201)
def add_observation(user_id: str, payload: ObservationIn, db: Session = Depends(get_db)):
    _profile_for_pests(db, user_id)
    obs = PestObservation(
        user_id=user_id, pest=payload.kind, count=payload.count, observed_on=payload.observed_on
    )
    db.add(obs)
    db.commit()
    db.refresh(obs)
    return _serialize(obs)
