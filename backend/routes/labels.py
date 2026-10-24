"""Pesticide and seed label check (USP 6)."""
from fastapi import APIRouter
from pydantic import BaseModel, Field

from services import labels

router = APIRouter(prefix="/api/labels", tags=["labels"])


class LabelIn(BaseModel):
    text: str = Field(..., min_length=2, max_length=300)


@router.post("/pesticide")
def check_pesticide(payload: LabelIn):
    """Is each active ingredient on the label banned, restricted, or registered for cotton (CIB&RC)?"""
    return labels.check_pesticide(payload.text)


@router.post("/seed")
def check_seed(payload: LabelIn):
    """Does the seed packet text point to unapproved herbicide-tolerant (HTBt) cotton?"""
    return labels.check_seed(payload.text)
