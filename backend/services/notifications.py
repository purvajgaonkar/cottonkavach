"""
Notifications for a farmer: everything that needs attention, gathered from
the app's modules each time the app (or the phone's background sync) asks.

Each notification has a stable `key`, so the app shows it on the phone once
and the farmer can mark it seen. Wording lives in the frontend
(`notif.<kind>`), filled in from `params`.

Kinds:
  price_alert      a price alert's mandi reached MSP or the target price
  task_today       a calendar task due today
  task_overdue     a task from the last 3 days not marked done
  weather          heavy rain / heat / strong wind / pick before rain (next 3 days)
  pest_high        pest count above the action level (Maharashtra)
  claim_deadline   a crop-damage report not yet reported, under 24 h left
  expert_answer    a KVK expert answered a scan (last 14 days)
  community_reply  another farmer answered your post (last 7 days)
  outbreak_nearby  another farm in your district counted a pest above the action level
  bulletin         this week's voice bulletin is ready
"""
import datetime
from datetime import date, timedelta

from fastapi import HTTPException
from sqlalchemy.orm import Session

from models.models import CalendarTask, CommunityPost, CommunityReply, CropClaim, ExpertQuery, FarmerProfile
from services import crop_stage, regions, weather

CLAIM_WINDOW = timedelta(hours=72)
CLAIM_WARN_BEFORE = timedelta(hours=24)
OVERDUE_DAYS = 3
WEATHER_DAYS = 3
EXPERT_DAYS = 14
REPLY_DAYS = 7
MAX_REPLIES = 5


def _item(key: str, kind: str, link: str, at, icon: str, **params) -> dict:
    return {"key": key, "kind": kind, "link": link, "at": at, "icon": icon, "params": params}


def _price_alerts(db: Session, user_id: str) -> list[dict]:
    from market.routes.alerts import list_alerts

    items = []
    for alert in list_alerts(user_id, db):
        if alert["triggered"]:
            top = alert["matches"][0]
            items.append(_item(
                f"price:{alert['id']}:{top['date']}:{top['market']}", "price_alert", "/market", top["date"], "🔔",
                market=top["market"], price=top["price"], alert_kind=alert["kind"],
            ))
    return items


def _tasks(db: Session, user_id: str, today: date) -> list[dict]:
    tasks = (
        db.query(CalendarTask)
        .filter(
            CalendarTask.user_id == user_id,
            CalendarTask.done.is_not(True),
            CalendarTask.task_date <= today,
            CalendarTask.task_date >= today - timedelta(days=OVERDUE_DAYS),
        )
        .order_by(CalendarTask.task_date.desc(), CalendarTask.task_time)
        .all()
    )
    return [
        _item(
            f"task:{t.id}:{t.task_date}", "task_today" if t.task_date == today else "task_overdue", "/calendar",
            t.task_date, "📅", title=t.title, time=t.task_time, date=t.task_date,
        )
        for t in tasks
    ]


def _weather(profile: FarmerProfile | None, stage: str | None) -> list[dict]:
    if not profile or not (profile.district or profile.state):
        return []
    try:
        data = weather.farm_weather(profile.district, profile.state, stage)
    except weather.WeatherError:
        return []
    last_day = (date.today() + timedelta(days=WEATHER_DAYS - 1)).isoformat()
    return [
        _item(f"weather:{a['type']}:{a['date']}", "weather", "/weather", a["date"], "🌦", type=a["type"], day=a["date"], value=a.get("value"))
        for a in data["alerts"]
        if a["date"] <= last_day
    ]


def _pests(db: Session, user_id: str, profile: FarmerProfile | None) -> list[dict]:
    if not regions.features_for_state(profile.state if profile else None)["pest_warning"]:
        return []
    from routes.pests import get_pest_risk

    try:
        data = get_pest_risk(user_id, db)
    except HTTPException:
        return []
    return [
        _item(f"pest:{p['pest']}:{date.today()}", "pest_high", "/pests", date.today(), "🐛", pest=p["pest"])
        for p in data["pests"]
        if p["level"] == "high"
    ]


def _claims(db: Session, user_id: str, now: datetime.datetime) -> list[dict]:
    items = []
    for claim in db.query(CropClaim).filter(CropClaim.user_id == user_id, CropClaim.reported.is_not(True)).all():
        deadline = claim.noticed_at + CLAIM_WINDOW
        if now < deadline <= now + CLAIM_WARN_BEFORE:
            hours = max(1, int((deadline - now).total_seconds() // 3600))
            items.append(_item(f"claim:{claim.id}", "claim_deadline", f"/claim/{claim.id}", now, "⏱", hours=hours, cause=claim.cause))
    return items


def _expert_answers(db: Session, user_id: str, now: datetime.datetime) -> list[dict]:
    answered = (
        db.query(ExpertQuery)
        .filter(
            ExpertQuery.user_id == user_id,
            ExpertQuery.status == "answered",
            ExpertQuery.answered_at >= now - timedelta(days=EXPERT_DAYS),
        )
        .all()
    )
    return [_item(f"expert:{q.id}", "expert_answer", "/history", q.answered_at, "👩‍🌾", label=q.expert_label) for q in answered]


def _community_replies(db: Session, user_id: str, now: datetime.datetime) -> list[dict]:
    replies = (
        db.query(CommunityReply)
        .join(CommunityPost, CommunityReply.post_id == CommunityPost.id)
        .filter(
            CommunityPost.user_id == user_id,
            CommunityReply.user_id != user_id,
            CommunityReply.created_at >= now - timedelta(days=REPLY_DAYS),
        )
        .order_by(CommunityReply.created_at.desc())
        .limit(MAX_REPLIES)
        .all()
    )
    return [
        _item(f"reply:{r.id}", "community_reply", f"/community/{r.post_id}", r.created_at, "💬", preview=r.body[:80])
        for r in replies
    ]


def _outbreaks(db: Session, user_id: str, profile: FarmerProfile | None, today: date) -> list[dict]:
    from services.outbreaks import nearby_outbreaks

    return [
        _item(f"outbreak:{pest}:{today.isocalendar()[1]}", "outbreak_nearby", "/outbreaks", today, "🗺", pest=pest, district=profile.district)
        for pest in nearby_outbreaks(db, user_id, profile)
    ]


def _bulletin(profile: FarmerProfile | None, today: date) -> list[dict]:
    if not profile:
        return []
    from services.bulletin import week_key

    return [_item(f"bulletin:{week_key(today)}", "bulletin", "/bulletin", today, "📻")]


def for_farmer(db: Session, user_id: str) -> list[dict]:
    """All current notifications, most urgent kinds first."""

    profile = db.query(FarmerProfile).filter(FarmerProfile.user_id == user_id).first()
    sowing = crop_stage.parse_sowing_date(profile.sowing_date if profile else None)
    stage = crop_stage.crop_stage(sowing)["stage"] if sowing else None
    today = date.today()
    # Claim times are the phone's local time; the server runs in the same time zone (IST).
    now = datetime.datetime.now()
    utc_now = datetime.datetime.utcnow()  # expert answers and replies are stored in UTC

    items = (
        _claims(db, user_id, now)
        + _pests(db, user_id, profile)
        + _outbreaks(db, user_id, profile, today)
        + _weather(profile, stage)
        + _price_alerts(db, user_id)
        + _tasks(db, user_id, today)
        + _expert_answers(db, user_id, utc_now)
        + _community_replies(db, user_id, utc_now)
        + _bulletin(profile, today)
    )
    return items
