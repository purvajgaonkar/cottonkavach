"""Symptom check: describe the problem, answer a few questions, see the likely causes."""
import json
from typing import Literal

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from database.db import get_db
from models.models import ExpertQuery, Scan, SymptomCheck, User
from services import second_opinion, symptom_check, symptom_extract

router = APIRouter(prefix="/api/symptoms", tags=["symptoms"])

Answer = Literal["yes", "no", "unsure"]


class CheckIn(BaseModel):
    lang: Literal["en", "mr", "hi"] = "en"
    description: str | None = Field(None, max_length=1000)
    # Read the description for symptoms (first call only; later calls send answers).
    extract: bool = False
    group: str | None = Field(None, max_length=20)
    answers: dict[str, Answer] = Field(default_factory=dict)
    questions_asked: int = Field(0, ge=0, le=30)
    check_id: str | None = None
    scan_id: str | None = None


@router.get("/groups")
def list_groups(lang: Literal["en", "mr", "hi"] = "en"):
    """The "what do you see most?" choices."""
    return symptom_check.groups(lang)


@router.post("/{user_id}/check")
def check(user_id: str, payload: CheckIn, db: Session = Depends(get_db)):
    """One step of a symptom check: the ranking so far and the next question."""
    if not db.query(User).filter(User.id == user_id).first():
        raise HTTPException(status_code=404, detail="Farmer not found. Verify OTP first.")
    scan = None
    if payload.scan_id:
        scan = db.query(Scan).filter(Scan.id == payload.scan_id, Scan.user_id == user_id).first()
        if not scan:
            raise HTTPException(status_code=404, detail="Scan not found.")

    found, method = ({}, "none")
    if payload.extract and payload.description:
        found, method = symptom_extract.extract(payload.description)
    # What the farmer answered directly wins over what was read from the description.
    answers = {**found, **payload.answers}
    result = symptom_check.assess(answers, payload.lang, payload.questions_asked, payload.group)

    row = None
    if payload.check_id:
        row = db.query(SymptomCheck).filter(SymptomCheck.id == payload.check_id, SymptomCheck.user_id == user_id).first()
        if not row:
            raise HTTPException(status_code=404, detail="Symptom check not found.")
    if row is None:
        row = SymptomCheck(user_id=user_id, lang=payload.lang, scan_id=payload.scan_id, group=payload.group,
                           description=payload.description, extracted_by=method)
        db.add(row)
    elif payload.extract:
        row.description, row.extracted_by = payload.description, method
    top = result["ranking"][0] if result["ranking"] else None
    row.answers_json = json.dumps(answers)
    row.ranking_json = json.dumps(result["ranking"], ensure_ascii=False)
    row.top_condition = top["condition"] if top else None
    row.top_level = top["level"] if top else None
    row.done = result["done"]

    combined = None
    if scan is not None and result["done"]:
        combined = second_opinion.combine(
            {"prediction": scan.prediction, "confidence": scan.confidence or 0.0, "top": json.loads(scan.top_json or "[]")},
            result,
        )
        row.verdict = combined["verdict"]
        row.combined_json = json.dumps(combined, ensure_ascii=False)
        db.flush()
        # Already sent to a KVK expert from the scan result: let the expert see the description too.
        query = db.query(ExpertQuery).filter(ExpertQuery.scan_id == scan.id, ExpertQuery.symptom_check_id.is_(None)).first()
        if query:
            query.symptom_check_id = row.id
    db.commit()

    features = symptom_check.table()["features"]
    heard = [
        {"feature": f, "answer": a, "text": features[f]["fact"].get(payload.lang) or features[f]["fact"]["en"]}
        for f, a in found.items()
    ]
    return {
        "check_id": row.id, "found": found, "heard": heard, "extracted_by": row.extracted_by,
        "answers": answers, "combined": combined, **result,
    }
