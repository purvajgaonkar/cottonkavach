"""
Farmer complaints: the farmer speaks the problem, adds photo proof, and the
app writes it up as a complaint to send to the right office.

Open to all of India. The app suggests where to send each kind of complaint
(frontend data/helplines.js); sending itself happens outside the app —
WhatsApp, the official portal, or a printed copy — because the government
grievance systems have no public API to file into.
"""
import datetime
from pathlib import Path

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from database.db import get_db
from models.models import Complaint, ComplaintPhoto, FarmerProfile, User

router = APIRouter(prefix="/api/complaints", tags=["complaints"])

UPLOAD_DIR = Path(__file__).resolve().parent.parent / "uploads" / "complaints"
MAX_PHOTO_BYTES = 8 * 1024 * 1024
MAX_PHOTOS = 10
PHOTO_TYPES = {"image/jpeg": ".jpg", "image/png": ".png", "image/webp": ".webp"}

CATEGORIES = (
    "fake_seed", "fake_pesticide", "fertilizer_price", "crop_insurance", "pm_kisan",
    "mandi", "cci", "electricity", "bank_loan", "fraud", "other",
)
STATUSES = ("draft", "sent", "resolved")


class ComplaintIn(BaseModel):
    category: str = Field(..., pattern="^(" + "|".join(CATEGORIES) + ")$")
    description: str = Field(..., min_length=1, max_length=3000)
    against_name: str | None = Field(None, max_length=200)
    against_place: str | None = Field(None, max_length=200)
    incident_date: datetime.date | None = None
    amount: float | None = Field(None, ge=0, le=100_000_000)


class ComplaintUpdate(BaseModel):
    description: str | None = Field(None, min_length=1, max_length=3000)
    against_name: str | None = Field(None, max_length=200)
    against_place: str | None = Field(None, max_length=200)
    incident_date: datetime.date | None = None
    amount: float | None = Field(None, ge=0, le=100_000_000)
    status: str | None = Field(None, pattern="^(" + "|".join(STATUSES) + ")$")
    sent_via: str | None = Field(None, max_length=100)
    reference: str | None = Field(None, max_length=100)


def _require_user(db: Session, user_id: str) -> User:
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="Farmer not found. Verify OTP first.")
    return user


def _get_complaint(db: Session, user_id: str, complaint_id: str) -> Complaint:
    complaint = (
        db.query(Complaint).filter(Complaint.id == complaint_id, Complaint.user_id == user_id).first()
    )
    if not complaint:
        raise HTTPException(status_code=404, detail="Complaint not found.")
    return complaint


def _utc(dt: datetime.datetime | None) -> str | None:
    return dt.isoformat() + "Z" if dt else None  # stored as UTC


def _serialize(c: Complaint, with_photos: bool = False) -> dict:
    data = {
        "id": c.id,
        "category": c.category,
        "description": c.description,
        "against_name": c.against_name,
        "against_place": c.against_place,
        "incident_date": c.incident_date,
        "amount": c.amount,
        "status": c.status,
        "sent_via": c.sent_via,
        "reference": c.reference,
        "sent_at": _utc(c.sent_at),
        "created_at": _utc(c.created_at),
        "photo_count": len(c.photos),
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
            for p in sorted(c.photos, key=lambda p: p.taken_at)
        ]
    return data


@router.get("/{user_id}")
def list_complaints(user_id: str, db: Session = Depends(get_db)):
    _require_user(db, user_id)
    complaints = (
        db.query(Complaint).filter(Complaint.user_id == user_id).order_by(Complaint.created_at.desc()).all()
    )
    return [_serialize(c) for c in complaints]


@router.post("/{user_id}", status_code=201)
def create_complaint(user_id: str, payload: ComplaintIn, db: Session = Depends(get_db)):
    _require_user(db, user_id)
    data = payload.model_dump()
    data["description"] = data["description"].strip()
    complaint = Complaint(user_id=user_id, **data)
    db.add(complaint)
    db.commit()
    db.refresh(complaint)
    return _serialize(complaint, with_photos=True)


@router.get("/{user_id}/{complaint_id}")
def get_complaint(user_id: str, complaint_id: str, db: Session = Depends(get_db)):
    """The complaint, its photos, and the farmer details that go on the written complaint."""
    user = _require_user(db, user_id)
    complaint = _get_complaint(db, user_id, complaint_id)
    profile = db.query(FarmerProfile).filter(FarmerProfile.user_id == user_id).first()

    farmer = {"mobile": user.mobile}
    if profile:
        for field in ("name", "state", "district", "taluka", "village"):
            farmer[field] = getattr(profile, field)

    return {**_serialize(complaint, with_photos=True), "farmer": farmer}


@router.patch("/{user_id}/{complaint_id}")
def update_complaint(user_id: str, complaint_id: str, payload: ComplaintUpdate, db: Session = Depends(get_db)):
    complaint = _get_complaint(db, user_id, complaint_id)
    changes = payload.model_dump(exclude_unset=True)
    if changes.get("status") == "sent" and complaint.status == "draft":
        complaint.sent_at = datetime.datetime.utcnow()
    for field, value in changes.items():
        setattr(complaint, field, value)
    db.commit()
    db.refresh(complaint)
    return _serialize(complaint, with_photos=True)


@router.delete("/{user_id}/{complaint_id}", status_code=204)
def delete_complaint(user_id: str, complaint_id: str, db: Session = Depends(get_db)):
    complaint = _get_complaint(db, user_id, complaint_id)
    for photo in complaint.photos:
        (UPLOAD_DIR / complaint.id / photo.filename).unlink(missing_ok=True)
    db.delete(complaint)
    db.commit()


@router.post("/{user_id}/{complaint_id}/photos", status_code=201)
async def add_photo(
    user_id: str,
    complaint_id: str,
    image: UploadFile = File(...),
    taken_at: datetime.datetime = Form(...),
    latitude: float | None = Form(None),
    longitude: float | None = Form(None),
    accuracy_m: float | None = Form(None),
    db: Session = Depends(get_db),
):
    complaint = _get_complaint(db, user_id, complaint_id)

    if image.content_type not in PHOTO_TYPES:
        raise HTTPException(status_code=400, detail="Please upload a JPEG, PNG or WebP photo.")
    if len(complaint.photos) >= MAX_PHOTOS:
        raise HTTPException(status_code=400, detail=f"A complaint can have at most {MAX_PHOTOS} photos.")

    data = await image.read()
    if not data:
        raise HTTPException(status_code=400, detail="The photo is empty.")
    if len(data) > MAX_PHOTO_BYTES:
        raise HTTPException(status_code=400, detail="The photo is too large (8 MB maximum).")

    photo = ComplaintPhoto(
        complaint_id=complaint.id,
        filename="",
        latitude=latitude,
        longitude=longitude,
        accuracy_m=accuracy_m,
        taken_at=taken_at.replace(tzinfo=None),
    )
    db.add(photo)
    db.flush()  # assigns photo.id for the file name

    folder = UPLOAD_DIR / complaint.id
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


@router.get("/{user_id}/{complaint_id}/photos/{photo_id}")
def get_photo(user_id: str, complaint_id: str, photo_id: str, db: Session = Depends(get_db)):
    complaint = _get_complaint(db, user_id, complaint_id)
    photo = next((p for p in complaint.photos if p.id == photo_id), None)
    if not photo:
        raise HTTPException(status_code=404, detail="Photo not found.")
    return FileResponse(UPLOAD_DIR / complaint.id / photo.filename)


@router.delete("/{user_id}/{complaint_id}/photos/{photo_id}", status_code=204)
def delete_photo(user_id: str, complaint_id: str, photo_id: str, db: Session = Depends(get_db)):
    complaint = _get_complaint(db, user_id, complaint_id)
    photo = next((p for p in complaint.photos if p.id == photo_id), None)
    if not photo:
        raise HTTPException(status_code=404, detail="Photo not found.")
    (UPLOAD_DIR / complaint.id / photo.filename).unlink(missing_ok=True)
    db.delete(photo)
    db.commit()
