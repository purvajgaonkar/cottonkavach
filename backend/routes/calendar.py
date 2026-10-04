"""
Farm calendar: the farmer's own day-to-day tasks and reminders, shown
together with crop-stage dates (from the sowing date) and farm diary entries.

Open to all of India.
"""
from datetime import date, timedelta
from typing import Literal

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from database.db import get_db
from models.models import CalendarTask, FarmActivity, FarmerProfile, User
from services import crop_stage

router = APIRouter(prefix="/api/calendar", tags=["calendar"])

CATEGORIES = (
    "spraying", "fertilizer", "irrigation", "weeding", "labour",
    "picking", "market", "purchase", "meeting", "other",
)
MAX_RANGE_DAYS = 62
MAX_REPEATS = 30
TIME_PATTERN = r"^([01]\d|2[0-3]):[0-5]\d$"


class TaskIn(BaseModel):
    title: str = Field(..., min_length=1, max_length=200)
    category: str = Field("other", pattern="^(" + "|".join(CATEGORIES) + ")$")
    task_date: date
    task_time: str | None = Field(None, pattern=TIME_PATTERN)
    notes: str | None = Field(None, max_length=500)
    # Repeat the task, e.g. "check traps" every week for the season.
    repeat: Literal["none", "daily", "weekly"] = "none"
    repeat_count: int = Field(1, ge=1, le=MAX_REPEATS)


class TaskUpdate(BaseModel):
    title: str | None = Field(None, min_length=1, max_length=200)
    category: str | None = Field(None, pattern="^(" + "|".join(CATEGORIES) + ")$")
    task_date: date | None = None
    task_time: str | None = Field(None, pattern=TIME_PATTERN)
    notes: str | None = Field(None, max_length=500)
    done: bool | None = None


def _require_user(db: Session, user_id: str):
    if not db.query(User).filter(User.id == user_id).first():
        raise HTTPException(status_code=404, detail="Farmer not found. Verify OTP first.")


def _serialize(task: CalendarTask) -> dict:
    return {
        "id": task.id,
        "title": task.title,
        "category": task.category,
        "task_date": task.task_date,
        "task_time": task.task_time,
        "notes": task.notes,
        "done": bool(task.done),
    }


def _stage_events(sowing: date | None, start: date, end: date) -> list[dict]:
    """The day each growth stage begins, from the sowing date."""
    if not sowing:
        return []
    events = [{"date": sowing, "stage": "sowing"}]
    events += [
        {"date": sowing + timedelta(days=stage.start_das), "stage": stage.key}
        for stage in crop_stage.STAGES
        if stage.start_das > 0
    ]
    return [e for e in events if start <= e["date"] <= end]


@router.get("/{user_id}")
def get_calendar(
    user_id: str,
    start: date = Query(..., description="First day, inclusive"),
    end: date = Query(..., description="Last day, inclusive"),
    db: Session = Depends(get_db),
):
    """Tasks, crop-stage dates and diary entries between `start` and `end`."""
    _require_user(db, user_id)
    if end < start or (end - start).days > MAX_RANGE_DAYS:
        raise HTTPException(status_code=400, detail=f"Ask for at most {MAX_RANGE_DAYS} days at a time.")

    tasks = (
        db.query(CalendarTask)
        .filter(CalendarTask.user_id == user_id, CalendarTask.task_date >= start, CalendarTask.task_date <= end)
        .order_by(CalendarTask.task_date, CalendarTask.task_time, CalendarTask.created_at)
        .all()
    )
    activities = (
        db.query(FarmActivity)
        .filter(
            FarmActivity.user_id == user_id,
            FarmActivity.activity_date >= start,
            FarmActivity.activity_date <= end,
        )
        .order_by(FarmActivity.activity_date)
        .all()
    )
    profile = db.query(FarmerProfile).filter(FarmerProfile.user_id == user_id).first()
    sowing = crop_stage.parse_sowing_date(profile.sowing_date if profile else None)

    return {
        "tasks": [_serialize(t) for t in tasks],
        "stage_events": _stage_events(sowing, start, end),
        "activities": [
            {
                "id": a.id,
                "date": a.activity_date,
                "activity_type": a.activity_type,
                "amount": a.amount,
                "notes": a.notes,
            }
            for a in activities
        ],
    }


@router.get("/{user_id}/upcoming")
def upcoming(user_id: str, days: int = Query(7, ge=1, le=31), db: Session = Depends(get_db)):
    """Tasks not yet done from today onward (and overdue ones), for the dashboard."""
    _require_user(db, user_id)
    today = date.today()
    tasks = (
        db.query(CalendarTask)
        .filter(
            CalendarTask.user_id == user_id,
            CalendarTask.done.is_not(True),
            CalendarTask.task_date <= today + timedelta(days=days),
            CalendarTask.task_date >= today - timedelta(days=7),
        )
        .order_by(CalendarTask.task_date, CalendarTask.task_time)
        .all()
    )
    return [_serialize(t) for t in tasks]


@router.post("/{user_id}", status_code=201)
def add_task(user_id: str, payload: TaskIn, db: Session = Depends(get_db)):
    """Add a task; with `repeat`, adds `repeat_count` copies a day or a week apart."""
    _require_user(db, user_id)
    step = {"none": None, "daily": timedelta(days=1), "weekly": timedelta(weeks=1)}[payload.repeat]
    count = payload.repeat_count if step else 1
    data = payload.model_dump(exclude={"repeat", "repeat_count"})

    created = []
    for i in range(count):
        task = CalendarTask(user_id=user_id, **{**data, "task_date": payload.task_date + (step * i if step else timedelta())})
        db.add(task)
        created.append(task)
    db.commit()
    return [_serialize(t) for t in created]


@router.patch("/{user_id}/{task_id}")
def update_task(user_id: str, task_id: str, payload: TaskUpdate, db: Session = Depends(get_db)):
    task = db.query(CalendarTask).filter(CalendarTask.id == task_id, CalendarTask.user_id == user_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found.")
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(task, field, value)
    db.commit()
    db.refresh(task)
    return _serialize(task)


@router.delete("/{user_id}/{task_id}", status_code=204)
def delete_task(user_id: str, task_id: str, db: Session = Depends(get_db)):
    task = db.query(CalendarTask).filter(CalendarTask.id == task_id, CalendarTask.user_id == user_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found.")
    db.delete(task)
    db.commit()
