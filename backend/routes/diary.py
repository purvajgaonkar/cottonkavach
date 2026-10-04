"""Farm diary (module 13) and season profit and loss (module 14)."""
from datetime import date

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from database.db import get_db
from models.models import FarmActivity, FarmerProfile, User
from models.schemas import ActivityIn, ActivityOut, FinanceSummary

router = APIRouter(prefix="/api/farmer", tags=["diary"])

# Kharif cotton is sown from May–July and picked until about February, so a
# season runs from 1 May to 30 April.
SEASON_START_MONTH = 5


def season_start(today: date | None = None) -> date:
    today = today or date.today()
    year = today.year if today.month >= SEASON_START_MONTH else today.year - 1
    return date(year, SEASON_START_MONTH, 1)


def _require_user(db: Session, user_id: str):
    if not db.query(User).filter(User.id == user_id).first():
        raise HTTPException(status_code=404, detail="Farmer not found. Verify OTP first.")


@router.get("/{user_id}/activities", response_model=list[ActivityOut])
def list_activities(user_id: str, db: Session = Depends(get_db)):
    _require_user(db, user_id)
    return (
        db.query(FarmActivity)
        .filter(FarmActivity.user_id == user_id)
        .order_by(FarmActivity.activity_date.desc(), FarmActivity.created_at.desc())
        .all()
    )


@router.post("/{user_id}/activities", response_model=ActivityOut, status_code=201)
def add_activity(user_id: str, payload: ActivityIn, db: Session = Depends(get_db)):
    _require_user(db, user_id)
    activity = FarmActivity(user_id=user_id, **payload.model_dump())
    db.add(activity)
    db.commit()
    db.refresh(activity)
    return activity


@router.delete("/{user_id}/activities/{activity_id}", status_code=204)
def delete_activity(user_id: str, activity_id: str, db: Session = Depends(get_db)):
    activity = (
        db.query(FarmActivity)
        .filter(FarmActivity.id == activity_id, FarmActivity.user_id == user_id)
        .first()
    )
    if not activity:
        raise HTTPException(status_code=404, detail="Entry not found.")
    db.delete(activity)
    db.commit()


@router.get("/{user_id}/finance", response_model=FinanceSummary)
def finance_summary(user_id: str, db: Session = Depends(get_db)):
    """Money spent and earned this season, and profit per acre."""

    _require_user(db, user_id)
    start = season_start()

    rows = (
        db.query(FarmActivity)
        .filter(FarmActivity.user_id == user_id, FarmActivity.activity_date >= start)
        .all()
    )

    spent_by_type: dict[str, float] = {}
    earned = 0.0
    for row in rows:
        amount = row.amount or 0
        if row.activity_type == "sale":
            earned += amount
        else:
            spent_by_type[row.activity_type] = spent_by_type.get(row.activity_type, 0) + amount

    spent = sum(spent_by_type.values())
    profit = earned - spent

    profile = db.query(FarmerProfile).filter(FarmerProfile.user_id == user_id).first()
    acres = profile.farm_size_acres if profile and profile.farm_size_acres else None

    return FinanceSummary(
        season=f"{start.year}-{str(start.year + 1)[-2:]}",
        season_start=start,
        spent=spent,
        earned=earned,
        profit=profit,
        farm_size_acres=acres,
        profit_per_acre=profit / acres if acres else None,
        spent_by_type={k: v for k, v in spent_by_type.items() if v > 0},
        entry_count=len(rows),
    )
