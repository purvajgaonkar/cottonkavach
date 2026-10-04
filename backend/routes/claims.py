"""
Crop-damage claim evidence pack (USP 5): a damage report with the 72-hour
PMFBY reporting deadline, plus geo-tagged, time-stamped photos.

Open to all of India — PMFBY is a national scheme.
"""
import datetime
from pathlib import Path

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from database.db import get_db
from models.models import ClaimPhoto, CropClaim, FarmerProfile, User

router = APIRouter(prefix="/api/claims", tags=["claims"])

UPLOAD_DIR = Path(__file__).resolve().parent.parent / "uploads" / "claims"
REPORT_WINDOW = datetime.timedelta(hours=72)
MAX_PHOTO_BYTES = 8 * 1024 * 1024
MAX_PHOTOS_PER_CLAIM = 20
PHOTO_TYPES = {"image/jpeg": ".jpg", "image/png": ".png", "image/webp": ".webp"}

CAUSES = ("heavy_rain", "flood", "hail", "drought", "pest_disease", "strong_wind", "fire", "other")


class ClaimIn(BaseModel):
    cause: str = Field(..., pattern="^(" + "|".join(CAUSES) + ")$")
    noticed_at: datetime.datetime
    affected_acres: float | None = Field(None, ge=0, le=10000)
    notes: str | None = Field(None, max_length=1000)


class ClaimUpdate(BaseModel):
    reported: bool | None = None
    report_reference: str | None = Field(None, max_length=100)


def _require_user(db: Session, user_id: str) -> User:
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="Farmer not found. Verify OTP first.")
    return user


def _get_claim(db: Session, user_id: str, claim_id: str) -> CropClaim:
    claim = db.query(CropClaim).filter(CropClaim.id == claim_id, CropClaim.user_id == user_id).first()
    if not claim:
        raise HTTPException(status_code=404, detail="Claim not found.")
    return claim


def _serialize(claim: CropClaim, with_photos: bool = False) -> dict:
    data = {
        "id": claim.id,
        "cause": claim.cause,
        "noticed_at": claim.noticed_at,
        "report_deadline": claim.noticed_at + REPORT_WINDOW,
        "affected_acres": claim.affected_acres,
        "notes": claim.notes,
        "reported": bool(claim.reported),
        "report_reference": claim.report_reference,
        "created_at": claim.created_at,
        "photo_count": len(claim.photos),
    }
    if with_photos:
        data["photos"] = [
            {
                "id": p.id,
                "latitude": p.latitude,
                "longitude": p.longitude,
                "accuracy_m": p.accuracy_m,
                "taken_at": p.taken_at,
            }
            for p in sorted(claim.photos, key=lambda p: p.taken_at)
        ]
    return data


@router.get("/{user_id}")
def list_claims(user_id: str, db: Session = Depends(get_db)):
    _require_user(db, user_id)
    claims = (
        db.query(CropClaim)
        .filter(CropClaim.user_id == user_id)
        .order_by(CropClaim.noticed_at.desc())
        .all()
    )
    return [_serialize(c) for c in claims]


@router.post("/{user_id}", status_code=201)
def create_claim(user_id: str, payload: ClaimIn, db: Session = Depends(get_db)):
    _require_user(db, user_id)
    data = payload.model_dump()
    # Times are stored as the phone's local clock time, which is what the
    # farmer and the insurer read on the printed pack.
    data["noticed_at"] = payload.noticed_at.replace(tzinfo=None)
    claim = CropClaim(user_id=user_id, **data)
    db.add(claim)
    db.commit()
    db.refresh(claim)
    return _serialize(claim, with_photos=True)


@router.get("/{user_id}/{claim_id}")
def get_claim(user_id: str, claim_id: str, db: Session = Depends(get_db)):
    """The claim with its photos and the farmer details for the printed pack."""
    user = _require_user(db, user_id)
    claim = _get_claim(db, user_id, claim_id)
    profile = db.query(FarmerProfile).filter(FarmerProfile.user_id == user_id).first()

    farmer = {"mobile": user.mobile}
    if profile:
        for field in ("name", "state", "district", "taluka", "village", "farm_size_acres", "cotton_variety", "sowing_date"):
            farmer[field] = getattr(profile, field)

    return {**_serialize(claim, with_photos=True), "farmer": farmer}


@router.patch("/{user_id}/{claim_id}")
def update_claim(user_id: str, claim_id: str, payload: ClaimUpdate, db: Session = Depends(get_db)):
    claim = _get_claim(db, user_id, claim_id)
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(claim, field, value)
    db.commit()
    db.refresh(claim)
    return _serialize(claim, with_photos=True)


@router.post("/{user_id}/{claim_id}/photos", status_code=201)
async def add_photo(
    user_id: str,
    claim_id: str,
    image: UploadFile = File(...),
    taken_at: datetime.datetime = Form(...),
    latitude: float | None = Form(None),
    longitude: float | None = Form(None),
    accuracy_m: float | None = Form(None),
    db: Session = Depends(get_db),
):
    claim = _get_claim(db, user_id, claim_id)

    if image.content_type not in PHOTO_TYPES:
        raise HTTPException(status_code=400, detail="Please upload a JPEG, PNG or WebP photo.")
    if len(claim.photos) >= MAX_PHOTOS_PER_CLAIM:
        raise HTTPException(status_code=400, detail=f"A claim can have at most {MAX_PHOTOS_PER_CLAIM} photos.")

    data = await image.read()
    if not data:
        raise HTTPException(status_code=400, detail="The photo is empty.")
    if len(data) > MAX_PHOTO_BYTES:
        raise HTTPException(status_code=400, detail="The photo is too large (8 MB maximum).")

    photo = ClaimPhoto(
        claim_id=claim.id,
        filename="",
        latitude=latitude,
        longitude=longitude,
        accuracy_m=accuracy_m,
        taken_at=taken_at.replace(tzinfo=None),
    )
    db.add(photo)
    db.flush()  # assigns photo.id for the file name

    folder = UPLOAD_DIR / claim.id
    folder.mkdir(parents=True, exist_ok=True)
    photo.filename = f"{photo.id}{PHOTO_TYPES[image.content_type]}"
    (folder / photo.filename).write_bytes(data)

    db.commit()
    return {
        "id": photo.id,
        "latitude": latitude,
        "longitude": longitude,
        "accuracy_m": accuracy_m,
        "taken_at": photo.taken_at,
    }


@router.get("/{user_id}/{claim_id}/photos/{photo_id}")
def get_photo(user_id: str, claim_id: str, photo_id: str, db: Session = Depends(get_db)):
    claim = _get_claim(db, user_id, claim_id)
    photo = next((p for p in claim.photos if p.id == photo_id), None)
    if not photo:
        raise HTTPException(status_code=404, detail="Photo not found.")
    return FileResponse(UPLOAD_DIR / claim.id / photo.filename)


@router.delete("/{user_id}/{claim_id}/photos/{photo_id}", status_code=204)
def delete_photo(user_id: str, claim_id: str, photo_id: str, db: Session = Depends(get_db)):
    claim = _get_claim(db, user_id, claim_id)
    photo = next((p for p in claim.photos if p.id == photo_id), None)
    if not photo:
        raise HTTPException(status_code=404, detail="Photo not found.")
    (UPLOAD_DIR / claim.id / photo.filename).unlink(missing_ok=True)
    db.delete(photo)
    db.commit()
