"""
Weekly voice bulletin (USP 8): this week for the farmer's own field, in a
few short points the app reads aloud and the farmer can share.

Built from the app's own modules, so it works without an AI model: crop
stage and this week's tasks, the 7-day weather and spray days, pest risk
(Maharashtra), the cotton price and its change over the week, and the
farmer's calendar. The wording is in the frontend (`bulletin.*`).
"""
from datetime import date, timedelta

from fastapi import HTTPException
from sqlalchemy.orm import Session

from market.config import get_settings
from market.models import MandiPrice
from models.models import CalendarTask, FarmerProfile
from services import crop_stage, regions, selling, weather

RAINY_DAY_MM = 2.5  # IMD's "rainy day"
WEEK_TASKS = 3


def week_key(today: date) -> str:
    year, week, _ = today.isocalendar()
    return f"{year}-W{week:02d}"


def _weather(profile: FarmerProfile, stage: str | None) -> dict | None:
    try:
        data = weather.farm_weather(profile.district, profile.state, stage)
    except weather.WeatherError:
        return None
    days = data["daily"][:7]
    return {
        "rain_mm": round(sum(d["rain_mm"] or 0 for d in days)),
        "rainy_days": sum((d["rain_mm"] or 0) >= RAINY_DAY_MM for d in days),
        "max_temp": round(max((d["temp_max"] or 0) for d in days)) if days else None,
        "spray_days": [s["date"] for s in data["spray"] if s["windows"]],
        "alerts": [{"type": a["type"], "date": a["date"], "value": a.get("value")} for a in data["alerts"]],
    }


def _pests(db: Session, user_id: str, profile: FarmerProfile) -> list[dict] | None:
    if not regions.features_for_state(profile.state)["pest_warning"]:
        return None
    from routes.pests import get_pest_risk

    try:
        data = get_pest_risk(user_id, db)
    except HTTPException:
        return None
    return [{"pest": p["pest"], "level": p["level"]} for p in data["pests"] if p["level"] != "low"]


def _price(db: Session, profile: FarmerProfile, today: date) -> dict | None:
    markets = selling.latest_prices(db, profile.state or "Maharashtra", profile.district, limit=20)
    if not markets:
        return None
    nearby = [m for m in markets if m["in_my_district"]] or markets
    market = max(nearby, key=lambda m: m["modal_price"])

    week_ago = (
        db.query(MandiPrice)
        .filter(
            MandiPrice.market == market["market"],
            MandiPrice.commodity.ilike(f"%{get_settings().default_commodity}%"),
            MandiPrice.arrival_date <= today - timedelta(days=6),
            MandiPrice.arrival_date >= today - timedelta(days=14),
        )
        .order_by(MandiPrice.arrival_date.desc())
        .first()
    )
    return {
        "market": market["market"],
        "price": market["modal_price"],
        "date": market["date"],
        "change": round(market["modal_price"] - float(week_ago.modal_price)) if week_ago else None,
    }


def _tasks(db: Session, user_id: str, today: date) -> list[dict]:
    tasks = (
        db.query(CalendarTask)
        .filter(
            CalendarTask.user_id == user_id,
            CalendarTask.done.is_not(True),
            CalendarTask.task_date >= today,
            CalendarTask.task_date < today + timedelta(days=7),
        )
        .order_by(CalendarTask.task_date, CalendarTask.task_time)
        .limit(WEEK_TASKS)
        .all()
    )
    return [{"title": t.title, "date": t.task_date.isoformat()} for t in tasks]


def for_farmer(db: Session, user_id: str, today: date | None = None) -> dict:
    today = today or date.today()
    profile = db.query(FarmerProfile).filter(FarmerProfile.user_id == user_id).first()
    if not profile:
        return {"key": f"bulletin:{week_key(today)}", "week": week_key(today), "profile": False}

    sowing = crop_stage.parse_sowing_date(profile.sowing_date)
    stage = crop_stage.crop_stage(sowing, today) if sowing else None

    return {
        "key": f"bulletin:{week_key(today)}",
        "week": week_key(today),
        "date": today.isoformat(),
        "profile": True,
        "name": profile.name,
        "stage": {k: stage[k] for k in ("stage", "das", "next_stage", "days_to_next_stage")} if stage else None,
        "weather": _weather(profile, stage["stage"] if stage else None),
        "pests": _pests(db, user_id, profile),
        "price": _price(db, profile, today),
        "tasks": _tasks(db, user_id, today),
    }
