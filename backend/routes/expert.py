"""
Expert escalation (USP 3): when the two disease models disagree or are
unsure, the farmer can send the photo to a KVK expert instead of trusting a
guess. Expert answers are kept as labelled cases — the growing, verified
test set the research evaluation needs.

Farmer endpoints are keyed by user id like the rest of the API. Expert
endpoints need the EXPERT_ACCESS_CODE from backend/.env (header
`X-Expert-Code`, or `?code=` for image links); without it set, the expert
side is switched off.
"""
import csv
import datetime
import io
import json
import os
import secrets
from pathlib import Path

from fastapi import APIRouter, Depends, File, Form, Header, HTTPException, Query, UploadFile
from fastapi.responses import FileResponse, StreamingResponse
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from database.db import get_db
from models.models import ExpertQuery, FarmerProfile, Scan, SymptomCheck, User
from services import crop_stage

router = APIRouter(prefix="/api/expert", tags=["expert"])

UPLOAD_DIR = Path(__file__).resolve().parent.parent / "uploads" / "expert"
MAX_PHOTO_BYTES = 8 * 1024 * 1024
PHOTO_TYPES = {"image/jpeg": ".jpg", "image/png": ".png", "image/webp": ".webp"}
# CottonNet's five classes, so answered cases form a field test set for the
# model, plus answers for anything else. "unhealthy" is kept for answers given
# before CottonNet (binary model).
DISEASE_LABELS = ("healthy", "bacterial_blight", "curl_virus", "fusarium_wilt", "verticillium_wilt")
LABELS = DISEASE_LABELS + ("other_disease", "not_cotton", "unclear", "unhealthy")

# A scan is worth an expert's look when the photo was refused, the earlier
# model pair disagreed, or the confidence is below this.
LOW_CONFIDENCE = 0.7


def needs_expert(scan: Scan) -> bool:
    return scan.prediction in ("retake", "uncertain") or (scan.confidence or 0) < LOW_CONFIDENCE


def _scan_summary(scan: Scan) -> dict:
    return {
        "scan_id": scan.id,
        "prediction": scan.prediction,
        "confidence": scan.confidence,
        "is_demo": bool(scan.is_demo),
        "model_version": scan.model_version,
        "top": json.loads(scan.top_json) if scan.top_json else [],
        "reject_reason": scan.reject_reason,
        # Scans from the earlier ResNet-50 + ResNet-101 pair.
        "models": [
            {"name": scan.model1_name, "prediction": scan.model1_prediction, "confidence": scan.model1_confidence},
            {"name": scan.model2_name, "prediction": scan.model2_prediction, "confidence": scan.model2_confidence},
        ] if scan.model1_name else [],
        "scanned_at": scan.created_at.isoformat() + "Z",
    }


def _symptom_summary(check: SymptomCheck | None) -> dict | None:
    """The farmer's own description and what the symptom check made of it (English, for the expert)."""
    if check is None:
        return None
    ranking = json.loads(check.ranking_json or "[]")
    return {
        "description": check.description,
        "language": check.lang,
        "answers": json.loads(check.answers_json or "{}"),
        "likely": [{"condition": r["condition"], "level": r["level"]} for r in ranking],
        "verdict": check.verdict,
    }


def _symptom_columns(db: Session, check_id: str | None) -> list:
    """Export columns for the farmer's symptom check (empty if they did not describe the problem)."""
    check = db.query(SymptomCheck).filter(SymptomCheck.id == check_id).first() if check_id else None
    if check is None:
        return ["", "", "", "", ""]
    return [check.description or "", check.lang, check.top_condition or "", check.top_level or "", check.verdict or ""]


def _farmer_view(query: ExpertQuery) -> dict:
    return {
        "id": query.id,
        "scan_id": query.scan_id,
        "status": query.status,
        "note": query.note,
        "expert_label": query.expert_label,
        "expert_disease": query.expert_disease,
        "expert_reply": query.expert_reply,
        "expert_name": query.expert_name,
        "created_at": query.created_at.isoformat() + "Z",
        "answered_at": query.answered_at.isoformat() + "Z" if query.answered_at else None,
    }


# ---------------------------------------------------------------- farmer side

@router.post("/farmer/{user_id}/queries", status_code=201)
async def ask_expert(
    user_id: str,
    scan_id: str = Form(...),
    note: str | None = Form(None, max_length=1000),
    symptom_check_id: str | None = Form(None),
    image: UploadFile = File(...),
    db: Session = Depends(get_db),
):
    if not db.query(User).filter(User.id == user_id).first():
        raise HTTPException(status_code=404, detail="Farmer not found. Verify OTP first.")

    scan = db.query(Scan).filter(Scan.id == scan_id, Scan.user_id == user_id).first()
    if not scan:
        raise HTTPException(status_code=404, detail="Scan not found.")
    if db.query(ExpertQuery).filter(ExpertQuery.scan_id == scan_id).first():
        raise HTTPException(status_code=409, detail="This scan has already been sent to an expert.")

    if image.content_type not in PHOTO_TYPES:
        raise HTTPException(status_code=400, detail="Please upload a JPEG, PNG or WebP photo.")
    data = await image.read()
    if not data or len(data) > MAX_PHOTO_BYTES:
        raise HTTPException(status_code=400, detail="The photo is empty or larger than 8 MB.")

    if symptom_check_id and not db.query(SymptomCheck).filter(
        SymptomCheck.id == symptom_check_id, SymptomCheck.user_id == user_id
    ).first():
        raise HTTPException(status_code=404, detail="Symptom check not found.")

    query = ExpertQuery(
        user_id=user_id, scan_id=scan_id, symptom_check_id=symptom_check_id,
        image_filename="", note=(note or "").strip() or None,
    )
    db.add(query)
    db.flush()

    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
    query.image_filename = f"{query.id}{PHOTO_TYPES[image.content_type]}"
    (UPLOAD_DIR / query.image_filename).write_bytes(data)

    db.commit()
    return _farmer_view(query)


@router.get("/farmer/{user_id}/queries")
def my_queries(user_id: str, db: Session = Depends(get_db)):
    queries = (
        db.query(ExpertQuery)
        .filter(ExpertQuery.user_id == user_id)
        .order_by(ExpertQuery.created_at.desc())
        .all()
    )
    return [_farmer_view(q) for q in queries]


# ---------------------------------------------------------------- expert side

def require_expert(
    x_expert_code: str | None = Header(None),
    code: str | None = Query(None),
):
    expected = os.getenv("EXPERT_ACCESS_CODE", "")
    if not expected:
        raise HTTPException(status_code=503, detail="Expert review is not set up (EXPERT_ACCESS_CODE is empty).")
    given = x_expert_code or code or ""
    if not secrets.compare_digest(given, expected):
        raise HTTPException(status_code=401, detail="Wrong expert access code.")


class AnswerIn(BaseModel):
    label: str = Field(..., pattern="^(" + "|".join(LABELS) + ")$")
    disease: str | None = Field(None, max_length=100)
    reply: str = Field(..., min_length=1, max_length=2000)
    expert_name: str = Field(..., min_length=1, max_length=100)


@router.get("/review/queries", dependencies=[Depends(require_expert)])
def review_queue(status: str = Query("pending", pattern="^(pending|answered|all)$"), db: Session = Depends(get_db)):
    q = db.query(ExpertQuery)
    if status != "all":
        q = q.filter(ExpertQuery.status == status)

    results = []
    for query in q.order_by(ExpertQuery.created_at.asc()).all():
        profile = db.query(FarmerProfile).filter(FarmerProfile.user_id == query.user_id).first()
        sowing = crop_stage.parse_sowing_date(profile.sowing_date if profile else None)
        results.append(
            {
                **_farmer_view(query),
                "scan": _scan_summary(query.scan),
                "symptoms": _symptom_summary(
                    db.query(SymptomCheck).filter(SymptomCheck.id == query.symptom_check_id).first()
                    if query.symptom_check_id else None
                ),
                "farm": {
                    "district": profile.district if profile else None,
                    "state": profile.state if profile else None,
                    "variety": profile.cotton_variety if profile else None,
                    "stage": crop_stage.crop_stage(sowing)["stage"] if sowing else None,
                },
            }
        )
    return results


@router.get("/review/queries/{query_id}/image", dependencies=[Depends(require_expert)])
def review_image(query_id: str, db: Session = Depends(get_db)):
    query = db.query(ExpertQuery).filter(ExpertQuery.id == query_id).first()
    if not query:
        raise HTTPException(status_code=404, detail="Question not found.")
    return FileResponse(UPLOAD_DIR / query.image_filename)


@router.post("/review/queries/{query_id}/answer", dependencies=[Depends(require_expert)])
def answer(query_id: str, payload: AnswerIn, db: Session = Depends(get_db)):
    query = db.query(ExpertQuery).filter(ExpertQuery.id == query_id).first()
    if not query:
        raise HTTPException(status_code=404, detail="Question not found.")

    query.expert_label = payload.label
    query.expert_disease = (payload.disease or "").strip() or None
    query.expert_reply = payload.reply.strip()
    query.expert_name = payload.expert_name.strip()
    query.status = "answered"
    query.answered_at = datetime.datetime.utcnow()
    db.commit()
    return _farmer_view(query)


@router.get("/review/export.csv", dependencies=[Depends(require_expert)])
def export_labelled_cases(db: Session = Depends(get_db)):
    """Expert-labelled scans as a CSV test set, with the model's answer (CottonNet, or the earlier pair)."""

    out = io.StringIO()
    writer = csv.writer(out)
    writer.writerow([
        "query_id", "image_file", "answered_at", "district", "state",
        "model_version", "model_prediction", "model_confidence", "model_top3", "reject_reason",
        "model1", "model1_prediction", "model1_confidence",
        "model2", "model2_prediction", "model2_confidence",
        "final_prediction", "expert_label", "expert_disease", "expert_name",
        "farmer_description", "description_language", "symptom_check_top", "symptom_check_level", "photo_vs_description",
    ])
    answered = (
        db.query(ExpertQuery)
        .filter(ExpertQuery.status == "answered")
        .order_by(ExpertQuery.answered_at.asc())
        .all()
    )
    for query in answered:
        scan = query.scan
        profile = db.query(FarmerProfile).filter(FarmerProfile.user_id == query.user_id).first()
        writer.writerow([
            query.id, query.image_filename, query.answered_at.isoformat() if query.answered_at else "",
            profile.district if profile else "", profile.state if profile else "",
            scan.model_version, scan.prediction, scan.confidence,
            " | ".join(f"{t['label']} {t['probability']:.2f}" for t in json.loads(scan.top_json)) if scan.top_json else "",
            scan.reject_reason or "",
            scan.model1_name, scan.model1_prediction, scan.model1_confidence,
            scan.model2_name, scan.model2_prediction, scan.model2_confidence,
            scan.prediction, query.expert_label, query.expert_disease or "", query.expert_name,
            *_symptom_columns(db, query.symptom_check_id),
        ])

    out.seek(0)
    return StreamingResponse(
        iter([out.getvalue()]),
        media_type="text/csv",
        headers={"Content-Disposition": 'attachment; filename="cottonkavach_expert_labels.csv"'},
    )
