"""Yield estimate (module 7) and selling help: store or sell, CCI, warehouses (modules 10, 16)."""
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from database.db import get_db
from market.services import msp
from models.models import FarmerProfile, User, YieldEstimate
from services import crop_stage, selling, yield_estimate

router = APIRouter(prefix="/api/harvest", tags=["harvest"])

MAX_ESTIMATES_SHOWN = 10


class YieldIn(BaseModel):
    row_spacing_cm: float = Field(..., ge=30, le=300)
    plant_spacing_cm: float = Field(..., ge=10, le=200)
    gap_percent: float = Field(0, ge=0, le=80)
    bolls_per_plant: float = Field(..., gt=0, le=300)
    boll_weight_g: float | None = Field(None, ge=1, le=10)
    acres: float | None = Field(None, gt=0, le=1000)


class StorageIn(BaseModel):
    price_now: float = Field(..., gt=0, le=100000)
    months: int = Field(..., ge=1, le=12)
    rent_per_quintal_month: float = Field(0, ge=0, le=1000)
    handling_per_quintal: float = Field(0, ge=0, le=5000)
    interest_percent_year: float = Field(0, ge=0, le=40)
    quintals: float | None = Field(None, gt=0, le=100000)


def _profile(db: Session, user_id: str) -> FarmerProfile | None:
    if not db.query(User).filter(User.id == user_id).first():
        raise HTTPException(status_code=404, detail="Farmer not found. Verify OTP first.")
    return db.query(FarmerProfile).filter(FarmerProfile.user_id == user_id).first()


def _stage(profile: FarmerProfile | None) -> str | None:
    sowing = crop_stage.parse_sowing_date(profile.sowing_date if profile else None)
    return crop_stage.crop_stage(sowing)["stage"] if sowing else None


def _serialize(e: YieldEstimate) -> dict:
    result = yield_estimate.estimate(
        e.row_spacing_cm, e.plant_spacing_cm, e.bolls_per_plant, e.gap_percent, e.boll_weight_g, e.acres
    )
    return {
        "id": e.id,
        "created_at": e.created_at,
        "crop_stage": e.crop_stage,
        "inputs": {
            "row_spacing_cm": e.row_spacing_cm,
            "plant_spacing_cm": e.plant_spacing_cm,
            "gap_percent": e.gap_percent,
            "bolls_per_plant": e.bolls_per_plant,
            "boll_weight_g": e.boll_weight_g,
            "acres": e.acres,
        },
        **result,
    }


def latest_estimate(db: Session, user_id: str) -> dict | None:
    row = (
        db.query(YieldEstimate)
        .filter(YieldEstimate.user_id == user_id)
        .order_by(YieldEstimate.created_at.desc())
        .first()
    )
    return _serialize(row) if row else None


@router.get("/{user_id}/yield")
def list_estimates(user_id: str, db: Session = Depends(get_db)):
    profile = _profile(db, user_id)
    rows = (
        db.query(YieldEstimate)
        .filter(YieldEstimate.user_id == user_id)
        .order_by(YieldEstimate.created_at.desc())
        .limit(MAX_ESTIMATES_SHOWN)
        .all()
    )
    stage = _stage(profile)
    return {
        "acres": profile.farm_size_acres if profile else None,
        "crop_stage": stage,
        "good_time_to_count": stage in yield_estimate.BEST_STAGES,
        "estimates": [_serialize(r) for r in rows],
    }


@router.post("/{user_id}/yield", status_code=201)
def add_estimate(user_id: str, payload: YieldIn, db: Session = Depends(get_db)):
    profile = _profile(db, user_id)
    acres = payload.acres or (profile.farm_size_acres if profile else None)
    result = yield_estimate.estimate(
        payload.row_spacing_cm, payload.plant_spacing_cm, payload.bolls_per_plant,
        payload.gap_percent, payload.boll_weight_g, acres,
    )
    row = YieldEstimate(
        user_id=user_id,
        row_spacing_cm=payload.row_spacing_cm,
        plant_spacing_cm=payload.plant_spacing_cm,
        gap_percent=payload.gap_percent,
        bolls_per_plant=payload.bolls_per_plant,
        boll_weight_g=payload.boll_weight_g,
        acres=acres,
        crop_stage=_stage(profile),
        quintals_per_acre_low=result["quintals_per_acre"][0],
        quintals_per_acre_high=result["quintals_per_acre"][1],
    )
    db.add(row)
    db.commit()
    db.refresh(row)
    return _serialize(row)


@router.delete("/{user_id}/yield/{estimate_id}")
def delete_estimate(user_id: str, estimate_id: str, db: Session = Depends(get_db)):
    _profile(db, user_id)
    row = db.query(YieldEstimate).filter(YieldEstimate.id == estimate_id, YieldEstimate.user_id == user_id).first()
    if not row:
        raise HTTPException(status_code=404, detail="Estimate not found.")
    db.delete(row)
    db.commit()
    return {"deleted": estimate_id}


@router.get("/{user_id}/selling")
def selling_overview(user_id: str, db: Session = Depends(get_db)):
    """Nearby mandi prices, MSP, the farmer's expected harvest and recent price range."""

    profile = _profile(db, user_id)
    state = (profile.state if profile else None) or "Maharashtra"
    markets = selling.latest_prices(db, state, profile.district if profile else None)

    msp_info = None
    try:
        info = msp.get_msp(state)
        msp_info = {"price": info.get("msp"), "season": info.get("season")}
    except msp.MspUnavailable:
        pass

    best = max(markets, key=lambda m: m["modal_price"]) if markets else None
    estimate = latest_estimate(db, user_id)
    return {
        "state": state,
        "markets": markets,
        "best": best,
        "msp": msp_info,
        "price_range": selling.price_range(db, best["market"]) if best else None,
        "estimate": estimate,
        "crop_stage": _stage(profile),
        "cci": {
            "full_msp_max_moisture": selling.CCI_FULL_MSP_MOISTURE,
            "max_moisture": selling.CCI_MAX_MOISTURE,
        },
    }


@router.post("/storage-check")
def storage_check(payload: StorageIn):
    """What storing cotton for some months costs, and the price it must reach to pay off."""
    return selling.storage_check(**payload.model_dump())
