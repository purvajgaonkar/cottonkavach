"""
Cure advice for a cotton problem (step 3 of the second-opinion plan).

Two parts, both from Govt. of India sources (knowledge/cures.json):
  - what to do without chemicals: the IPM practices of the IPM Package for
    Cotton (NIPHM / DPPQ&S), shown for every problem;
  - chemical / bio options: products the current CIB&RC "Major Uses of
    Pesticides" list registers for that problem on cotton, with the dose and
    waiting period as printed and the page, checked against the banned list.

The chemical part is gated, because a wrong spray costs money and can harm
the farmer. It unlocks only when the problem is confirmed:
  - the photo and the description agree on it (services/second_opinion.py), or
  - a KVK expert answered the scan with it, or
  - the description is a strong match for an insect pest or a nutrient
    problem, which the photo model cannot see at all.
CURE_ADVICE (backend/.env): gated (default) | always (demo: no gate) | off.
"""
import json
import os
from functools import lru_cache
from pathlib import Path

from sqlalchemy.orm import Session

from models.models import ExpertQuery, SymptomCheck

CURES_FILE = Path(__file__).resolve().parents[1] / "knowledge" / "cures.json"
NO_PHOTO_KINDS = ("pest", "disorder")


@lru_cache(maxsize=1)
def table() -> dict:
    return json.loads(CURES_FILE.read_text(encoding="utf-8"))


def mode() -> str:
    value = os.getenv("CURE_ADVICE", "gated").strip().lower()
    return value if value in ("gated", "always", "off") else "gated"


def _text(entry: dict | None, lang: str):
    if not entry:
        return None
    return entry.get(lang) or entry["en"]


def options_for(condition: str) -> list[dict]:
    """The verified options, following "options_from" (leaf curl -> its vector, whitefly)."""
    conditions = table()["conditions"]
    entry = conditions[condition]
    source = conditions[entry["options_from"]] if "options_from" in entry else entry
    files = table()["sources"]["mup"]["files"]
    return [{**o, "url": f"{files[o['list']]}#page={o['page']}"} for o in source.get("options", [])]


def unlock_reason(db: Session, user_id: str, condition: str, check_id: str | None) -> str | None:
    """Why the chemical options may be shown for this farmer's problem, or None."""
    current = mode()
    if current == "off":
        return None
    if current == "always":
        return "demo"
    if not check_id:
        return None
    check = db.query(SymptomCheck).filter(SymptomCheck.id == check_id, SymptomCheck.user_id == user_id).first()
    if check is None:
        return None

    combined = json.loads(check.combined_json) if check.combined_json else None
    if combined and combined["verdict"] == "agree" and combined["condition"] == condition:
        return "photo_and_description_agree"

    if check.scan_id:
        expert = db.query(ExpertQuery).filter(ExpertQuery.scan_id == check.scan_id, ExpertQuery.status == "answered").first()
        if expert and expert.expert_label == condition:
            return "expert_confirmed"

    from services import symptom_check

    kind = symptom_check.table()["conditions"].get(condition, {}).get("kind")
    if check.top_condition == condition and check.top_level == "strong" and kind in NO_PHOTO_KINDS:
        return "strong_match_photo_cannot_see"
    return None


def advice(db: Session, user_id: str, condition: str, lang: str = "en", check_id: str | None = None) -> dict:
    data = table()
    entry = data["conditions"][condition]
    options = options_for(condition)
    reason = unlock_reason(db, user_id, condition, check_id)
    return {
        "condition": condition,
        "ipm": _text(entry["ipm"], lang),
        "ipm_source": {**data["sources"]["ipm"], "pages": entry["ipm_pages"]},
        "note": _text(entry.get("note"), lang),
        "rules": _text(data["rules"], lang),
        "unlocked": reason is not None,
        "unlock_reason": reason,
        "registered_count": len(options),
        "options": options if reason else [],
        "options_source": data["sources"]["mup"],
        "banned_source": data["sources"]["banned"],
        "verification": data["verification"],
        "mode": mode(),
    }
