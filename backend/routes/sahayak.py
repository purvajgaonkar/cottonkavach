"""Kapas Sahayak: the cotton assistant (new module in the project plan)."""
import json
from typing import Literal

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from database.db import get_db
from models.models import FarmerProfile, SahayakMessage, User
from services.sahayak import agent, gemini, knowledge, tools

router = APIRouter(prefix="/api/sahayak", tags=["sahayak"])

HISTORY_LIMIT = 40


class AskIn(BaseModel):
    question: str = Field(..., min_length=2, max_length=500)
    lang: Literal["en", "mr", "hi"] = "en"


def _require_user(db: Session, user_id: str):
    if not db.query(User).filter(User.id == user_id).first():
        raise HTTPException(status_code=404, detail="Farmer not found. Verify OTP first.")


def _serialize(message: SahayakMessage) -> dict:
    return {
        "id": message.id,
        "role": message.role,
        "text": message.text,
        "lang": message.lang,
        "mode": message.mode,
        "sources": json.loads(message.sources_json) if message.sources_json else [],
        "needs_expert": message.needs_expert,
        "created_at": message.created_at,
    }


@router.get("/status")
def status():
    """Whether AI answers are on, and the size of the knowledge base."""
    return {"ai_enabled": gemini.enabled(), "model": gemini.model_name() if gemini.enabled() else None, **knowledge.stats()}


@router.get("/{user_id}/messages")
def list_messages(user_id: str, db: Session = Depends(get_db)):
    _require_user(db, user_id)
    rows = (
        db.query(SahayakMessage)
        .filter(SahayakMessage.user_id == user_id)
        .order_by(SahayakMessage.created_at.desc())
        .limit(HISTORY_LIMIT)
        .all()
    )
    return [_serialize(m) for m in reversed(rows)]


@router.post("/{user_id}/ask")
def ask(user_id: str, payload: AskIn, db: Session = Depends(get_db)):
    _require_user(db, user_id)
    question = " ".join(payload.question.split())

    earlier = (
        db.query(SahayakMessage)
        .filter(SahayakMessage.user_id == user_id)
        .order_by(SahayakMessage.created_at.desc())
        .limit(agent.HISTORY_MESSAGES)
        .all()
    )
    history = [{"role": m.role, "text": m.text} for m in reversed(earlier)]

    ctx = tools.Context(
        db=db,
        user_id=user_id,
        lang=payload.lang,
        profile=db.query(FarmerProfile).filter(FarmerProfile.user_id == user_id).first(),
        citations=tools.Citations(),
    )
    result = agent.ask(ctx, question, history)

    asked = SahayakMessage(user_id=user_id, role="user", text=question, lang=payload.lang)
    db.add(asked)
    db.flush()  # gives the question an earlier timestamp than the answer
    answer = SahayakMessage(
        user_id=user_id,
        role="assistant",
        text=result["answer"],
        lang=payload.lang,
        mode=result["mode"],
        sources_json=json.dumps(result["sources"], ensure_ascii=False, default=str),
        tools_used=",".join(result["tools_used"]),
        needs_expert=result["needs_expert"],
    )
    db.add(answer)
    db.commit()
    db.refresh(answer)

    return {**_serialize(answer), "notice": result.get("notice"), "tools_used": result["tools_used"]}


@router.delete("/{user_id}/messages")
def clear_messages(user_id: str, db: Session = Depends(get_db)):
    _require_user(db, user_id)
    deleted = db.query(SahayakMessage).filter(SahayakMessage.user_id == user_id).delete()
    db.commit()
    return {"deleted": deleted}
