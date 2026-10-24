from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from database.db import get_db
from models.models import User, FarmerProfile, Scan
from models.schemas import (
    CropStatusResponse,
    ProfileIn,
    ProfileOut,
    ProfileSaveResponse,
    ScanListResponse,
    ScanOut,
)
from services import crop_stage, regions

router = APIRouter(prefix="/api/farmer", tags=["farmer"])


def _get_user_or_404(db: Session, user_id: str) -> User:
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="Farmer not found. Verify OTP first.")
    return user


@router.post("/{user_id}/profile", response_model=ProfileSaveResponse)
def save_profile(user_id: str, payload: ProfileIn, db: Session = Depends(get_db)):
    _get_user_or_404(db, user_id)

    profile = db.query(FarmerProfile).filter(FarmerProfile.user_id == user_id).first()
    if not profile:
        profile = FarmerProfile(user_id=user_id)
        db.add(profile)

    data = payload.model_dump()
    data["state"] = regions.normalize_state(data.get("state"))

    for field, value in data.items():
        setattr(profile, field, value)

    db.commit()
    db.refresh(profile)
    return ProfileSaveResponse(status="saved", profile=ProfileOut.model_validate(profile))


@router.get("/{user_id}/profile", response_model=ProfileOut)
def get_profile(user_id: str, db: Session = Depends(get_db)):
    _get_user_or_404(db, user_id)
    profile = db.query(FarmerProfile).filter(FarmerProfile.user_id == user_id).first()
    if not profile:
        raise HTTPException(status_code=404, detail="Profile not set up yet.")
    return ProfileOut.model_validate(profile)


@router.get("/{user_id}/scans", response_model=ScanListResponse)
def get_scans(user_id: str, db: Session = Depends(get_db)):
    _get_user_or_404(db, user_id)
    scans = (
        db.query(Scan)
        .filter(Scan.user_id == user_id)
        .order_by(Scan.created_at.desc())
        .all()
    )
    out = [
        ScanOut(
            id=s.id,
            date=s.created_at.strftime("%d %b"),
            created_at=s.created_at.isoformat() + "Z",  # stored as UTC
            prediction=s.prediction,
            reject_reason=s.reject_reason,
            confidence=s.confidence,
            model_version=s.model_version,
            is_demo=s.is_demo,
        )
        for s in scans
    ]
    return ScanListResponse(scans=out)


@router.get("/{user_id}/crop-status", response_model=CropStatusResponse)
def get_crop_status(user_id: str, db: Session = Depends(get_db)):
    """Growth stage of the farmer's cotton, and which features their state unlocks."""
    _get_user_or_404(db, user_id)
    profile = db.query(FarmerProfile).filter(FarmerProfile.user_id == user_id).first()

    state = profile.state if profile else None
    sowing = crop_stage.parse_sowing_date(profile.sowing_date if profile else None)

    response = {
        "state": state,
        "supported_region": regions.is_supported_region(state),
        "features": regions.features_for_state(state),
        "stage_count": len(crop_stage.STAGES),
    }

    if sowing:
        response.update(crop_stage.crop_stage(sowing))
        response["sowing_date"] = sowing.isoformat()

    return CropStatusResponse(**response)
