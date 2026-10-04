"""
Price alerts (USP 9): tell the farmer when a mandi price reaches MSP or their
own target price.

Alerts are checked against the latest synced Agmarknet prices whenever the
farmer opens the app. Sending them by SMS or WhatsApp needs a messaging
account (Twilio / WhatsApp Business) and is not wired up yet.
"""
from datetime import date, timedelta
from typing import Literal, Optional

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field, model_validator
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from database.db import get_db
from market.config import get_settings
from market.models import MandiPrice
from market.services import msp
from models.models import PriceAlert, User

router = APIRouter(prefix="/api/alerts", tags=["alerts"])

# Only prices reported this recently can trigger an alert.
FRESH_DAYS = 7
MAX_ALERTS_PER_FARMER = 10


class AlertIn(BaseModel):
    state: str = Field(..., min_length=2, max_length=100)
    market: Optional[str] = Field(None, max_length=150)
    kind: Literal["above_msp", "above_target"]
    target_price: Optional[float] = Field(None, gt=0, le=100000)

    @model_validator(mode="after")
    def target_needed(self):
        if self.kind == "above_target" and self.target_price is None:
            raise ValueError("target_price is required for an above_target alert")
        return self


def _latest_fresh_prices(db: Session, state: str, market: str | None) -> list[MandiPrice]:
    """Each mandi's latest price, if reported in the last FRESH_DAYS days."""

    commodity = get_settings().default_commodity
    cutoff = date.today() - timedelta(days=FRESH_DAYS)

    latest = (
        select(MandiPrice.market, func.max(MandiPrice.arrival_date).label("latest"))
        .where(
            MandiPrice.state.ilike(state.strip()),
            MandiPrice.commodity.ilike(f"%{commodity}%"),
            MandiPrice.arrival_date >= cutoff,
        )
        .group_by(MandiPrice.market)
        .subquery()
    )
    query = select(MandiPrice).join(
        latest,
        (MandiPrice.market == latest.c.market) & (MandiPrice.arrival_date == latest.c.latest),
    )
    if market:
        query = query.where(MandiPrice.market == market)
    return list(db.execute(query).scalars())


def _evaluate(db: Session, alert: PriceAlert) -> dict:
    threshold = alert.target_price
    if alert.kind == "above_msp":
        try:
            threshold = msp.get_msp(alert.state)["msp"]
        except msp.MspUnavailable:
            threshold = None

    prices = _latest_fresh_prices(db, alert.state, alert.market)
    best = max(prices, key=lambda p: float(p.modal_price), default=None)
    hits = sorted(
        (p for p in prices if threshold is not None and float(p.modal_price) >= threshold),
        key=lambda p: float(p.modal_price),
        reverse=True,
    )

    return {
        "id": alert.id,
        "state": alert.state,
        "market": alert.market,
        "kind": alert.kind,
        "target_price": alert.target_price,
        "threshold": threshold,
        "triggered": bool(hits),
        "best": {
            "market": best.market,
            "district": best.district,
            "price": float(best.modal_price),
            "date": best.arrival_date,
        } if best else None,
        "matches": [
            {"market": p.market, "district": p.district, "price": float(p.modal_price), "date": p.arrival_date}
            for p in hits[:5]
        ],
    }


def _require_user(db: Session, user_id: str):
    if not db.query(User).filter(User.id == user_id).first():
        raise HTTPException(status_code=404, detail="Farmer not found. Verify OTP first.")


@router.get("/{user_id}")
def list_alerts(user_id: str, db: Session = Depends(get_db)):
    """The farmer's alerts, each checked against the latest prices."""
    _require_user(db, user_id)
    alerts = db.query(PriceAlert).filter(PriceAlert.user_id == user_id).order_by(PriceAlert.created_at).all()
    return [_evaluate(db, a) for a in alerts]


@router.post("/{user_id}", status_code=201)
def create_alert(user_id: str, payload: AlertIn, db: Session = Depends(get_db)):
    _require_user(db, user_id)
    if db.query(PriceAlert).filter(PriceAlert.user_id == user_id).count() >= MAX_ALERTS_PER_FARMER:
        raise HTTPException(status_code=400, detail=f"You can have at most {MAX_ALERTS_PER_FARMER} price alerts.")

    alert = PriceAlert(
        user_id=user_id,
        state=" ".join(payload.state.split()).title(),
        market=payload.market or None,
        kind=payload.kind,
        target_price=payload.target_price if payload.kind == "above_target" else None,
    )
    db.add(alert)
    db.commit()
    db.refresh(alert)
    return _evaluate(db, alert)


@router.delete("/{user_id}/{alert_id}", status_code=204)
def delete_alert(user_id: str, alert_id: str, db: Session = Depends(get_db)):
    alert = db.query(PriceAlert).filter(PriceAlert.id == alert_id, PriceAlert.user_id == user_id).first()
    if not alert:
        raise HTTPException(status_code=404, detail="Alert not found.")
    db.delete(alert)
    db.commit()
