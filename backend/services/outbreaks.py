"""
Pest outbreak map (USP 2): which districts have pest counts at or near the
action level, from the trap and field counts farmers record in the app.

Privacy: only district totals are shown — the number of farms that counted
and how many were above or near the action level. No farm, village or name;
a district holds thousands of farms, so a total does not point to one.
Raise MIN_FARMS to hide districts where only a few farms have counted.

Maharashtra only, like the pest warnings (services/regions.py).
"""
from datetime import date, timedelta

from sqlalchemy.orm import Session

from models.models import FarmerProfile, PestObservation
from services import regions, weather
from services.pest_risk import OBSERVATIONS

DAYS = 14
MIN_FARMS = 1
PESTS = ("pink_bollworm", "whitefly", "jassid")


def _level(above: int, near: int) -> str:
    if above:
        return "high"
    if near:
        return "medium"
    return "low"


def district_summary(db: Session, days: int = DAYS, today: date | None = None) -> list[dict]:
    """Per district: farms counting, and per pest how many farms were above / near the action level."""

    today = today or date.today()
    rows = (
        db.query(PestObservation, FarmerProfile.state, FarmerProfile.district)
        .join(FarmerProfile, FarmerProfile.user_id == PestObservation.user_id)
        .filter(PestObservation.observed_on >= today - timedelta(days=days))
        .order_by(PestObservation.observed_on.desc())
        .all()
    )

    # Each farm's latest count of each kind.
    latest: dict[tuple, PestObservation] = {}
    place: dict[str, tuple[str, str]] = {}
    for obs, state, district in rows:
        if not district or not regions.features_for_state(state)["pest_warning"]:
            continue
        place[obs.user_id] = (state, district.strip().title())
        latest.setdefault((obs.user_id, obs.pest), obs)

    districts: dict[tuple[str, str], dict] = {}
    for (user_id, kind), obs in latest.items():
        spec = OBSERVATIONS.get(kind)
        if not spec:
            continue
        state, district = place[user_id]
        d = districts.setdefault((state, district), {
            "state": state, "district": district, "farms": set(),
            "pests": {p: {"above": set(), "near": set()} for p in PESTS},
        })
        d["farms"].add(user_id)
        if obs.count >= spec["etl"]:
            d["pests"][spec["pest"]]["above"].add(user_id)
        elif obs.count >= spec["etl"] / 2:
            d["pests"][spec["pest"]]["near"].add(user_id)

    summary = []
    for d in districts.values():
        if len(d["farms"]) < MIN_FARMS:
            continue
        pests = {}
        for pest, counts in d["pests"].items():
            above = len(counts["above"])
            near = len(counts["near"] - counts["above"])
            pests[pest] = {"above": above, "near": near, "level": _level(above, near)}
        levels = [p["level"] for p in pests.values()]
        summary.append({
            "state": d["state"],
            "district": d["district"],
            "farms": len(d["farms"]),
            "pests": pests,
            "level": "high" if "high" in levels else "medium" if "medium" in levels else "low",
        })
    summary.sort(key=lambda d: ({"high": 0, "medium": 1, "low": 2}[d["level"]], d["district"]))
    return summary


def with_locations(summary: list[dict]) -> list[dict]:
    """Add map coordinates (district centre) where they can be found."""
    for d in summary:
        try:
            place = weather.geocode(d["district"], d["state"])
        except weather.WeatherError:
            place = None
        d["location"] = {"latitude": place["latitude"], "longitude": place["longitude"]} if place else None
    return summary


def nearby_outbreaks(db: Session, user_id: str, profile: FarmerProfile | None, days: int = 7) -> list[str]:
    """Pests above the action level on other farms in the farmer's district this week."""

    if not profile or not profile.district or not regions.features_for_state(profile.state)["pest_warning"]:
        return []
    rows = (
        db.query(PestObservation)
        .join(FarmerProfile, FarmerProfile.user_id == PestObservation.user_id)
        .filter(
            FarmerProfile.district.ilike(profile.district.strip()),
            FarmerProfile.state == profile.state,
            PestObservation.user_id != user_id,
            PestObservation.observed_on >= date.today() - timedelta(days=days),
        )
        .all()
    )
    return sorted({
        OBSERVATIONS[o.pest]["pest"]
        for o in rows
        if o.pest in OBSERVATIONS and o.count >= OBSERVATIONS[o.pest]["etl"]
    })
