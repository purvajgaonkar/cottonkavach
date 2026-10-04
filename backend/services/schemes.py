"""
Government scheme advisor (module 11).

Central schemes are shown to every farmer; Maharashtra schemes only to
Maharashtra farms (project decision: "state schemes for Maharashtra only").
Each scheme can carry `reasons` explaining why it matters to this farmer
now, and relevant schemes are listed first.

Scheme names, benefits and how-to-apply text live in the frontend
translations (`scheme.<id>.*`) so they can be shown in Marathi and Hindi.
Rules and amounts change every season — re-check them against the official
sites in `url` before each release.
"""
from datetime import date

from services import regions

SCHEMES = (
    {"id": "pmfby", "scope": "india", "url": "https://pmfby.gov.in"},
    {"id": "pmkisan", "scope": "india", "url": "https://pmkisan.gov.in"},
    {"id": "cci_msp", "scope": "india", "url": "https://cotcorp.org.in"},
    {"id": "kcc", "scope": "india", "url": None},
    {"id": "soil_health", "scope": "india", "url": "https://soilhealth.dac.gov.in"},
    {"id": "pmksy_drip", "scope": "india", "url": "https://pmksy.gov.in"},
    {"id": "namo_shetkari", "scope": "maharashtra", "url": None},
    {"id": "mahadbt", "scope": "maharashtra", "url": "https://mahadbt.maharashtra.gov.in"},
    {"id": "crop_relief", "scope": "maharashtra", "url": None},
    {"id": "apghat", "scope": "maharashtra", "url": None},
)

HELPLINES = (
    {"id": "crop_insurance", "number": "14447"},
    {"id": "kisan_call_centre", "number": "1800-180-1551"},
)

GROWING_STAGES = {"not_sown", "emergence", "vegetative", "squaring", "flowering", "boll_development"}
SELLING_STAGES = {"boll_opening", "season_end"}


def _reasons(scheme_id: str, stage: str | None, irrigation: str | None, today: date) -> list[str]:
    reasons = []

    if scheme_id == "pmfby" and today.month <= 7 and (stage is None or stage in GROWING_STAGES):
        reasons.append("enrol_before_deadline")
    if scheme_id == "pmfby" and stage in GROWING_STAGES - {"not_sown"}:
        reasons.append("crop_in_field")

    if scheme_id == "cci_msp" and (stage in SELLING_STAGES or today.month >= 10 or today.month <= 3):
        reasons.append("selling_season")

    if scheme_id == "pmksy_drip" and irrigation and irrigation != "Drip irrigation":
        reasons.append("no_drip_yet")

    if scheme_id == "soil_health" and stage in (None, "not_sown", "season_end"):
        reasons.append("before_next_sowing")

    return reasons


def schemes_for(state: str | None, stage: str | None, irrigation: str | None, today: date | None = None) -> dict:
    today = today or date.today()
    in_maharashtra = regions.is_supported_region(state)

    found = []
    for scheme in SCHEMES:
        if scheme["scope"] == "maharashtra" and not in_maharashtra:
            continue
        found.append({**scheme, "reasons": _reasons(scheme["id"], stage, irrigation, today)})

    # Relevant-now schemes first; otherwise keep the listed order.
    found.sort(key=lambda s: not s["reasons"])

    return {
        "state_schemes_included": in_maharashtra,
        "schemes": found,
        "helplines": list(HELPLINES),
    }
