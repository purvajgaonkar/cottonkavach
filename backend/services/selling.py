"""
Selling help (modules 10 and 16): where the farmer's cotton would fetch the
most today, and whether storing it to sell later can pay.

Nobody can predict cotton prices, so the store-or-sell check does not guess
a future price. It works out what waiting costs (warehouse rent, handling
and loan interest) and so the price the cotton must reach before waiting
pays off. The farmer compares that with the price trend.
"""
from datetime import date, timedelta

from sqlalchemy import func
from sqlalchemy.orm import Session

from market.config import get_settings
from market.models import MandiPrice

PRICE_FRESH_DAYS = 10
HISTORY_DAYS = 90

# CCI buys seed cotton at full MSP up to 8% moisture; between 8% and 12% the
# price is cut for the extra moisture; above 12% it is not bought.
CCI_FULL_MSP_MOISTURE = 8
CCI_MAX_MOISTURE = 12


def latest_prices(db: Session, state: str, district: str | None = None, limit: int = 6) -> list[dict]:
    """Each mandi's latest cotton price in the state (last 10 days): the farmer's district first, then highest."""

    commodity = get_settings().default_commodity
    rows = (
        db.query(MandiPrice)
        .filter(
            MandiPrice.state.ilike(state),
            MandiPrice.commodity.ilike(f"%{commodity}%"),
            MandiPrice.arrival_date >= date.today() - timedelta(days=PRICE_FRESH_DAYS),
        )
        .order_by(MandiPrice.arrival_date.desc())
        .all()
    )
    latest: dict[str, MandiPrice] = {}
    for row in rows:
        latest.setdefault(row.market, row)
    district = (district or "").lower()
    ranked = sorted(
        latest.values(),
        key=lambda r: (not district or district not in (r.district or "").lower(), -float(r.modal_price)),
    )
    return [
        {
            "market": r.market,
            "district": r.district,
            "date": r.arrival_date.isoformat(),
            "modal_price": float(r.modal_price),
            "min_price": float(r.min_price) if r.min_price is not None else None,
            "max_price": float(r.max_price) if r.max_price is not None else None,
            "in_my_district": bool(district) and district in (r.district or "").lower(),
        }
        for r in ranked[:limit]
    ]


def price_range(db: Session, market: str, days: int = HISTORY_DAYS) -> dict | None:
    """Lowest and highest modal price at a mandi over the last `days` days."""

    commodity = get_settings().default_commodity
    low, high, points = (
        db.query(func.min(MandiPrice.modal_price), func.max(MandiPrice.modal_price), func.count(MandiPrice.id))
        .filter(
            MandiPrice.market == market,
            MandiPrice.commodity.ilike(f"%{commodity}%"),
            MandiPrice.arrival_date >= date.today() - timedelta(days=days),
        )
        .one()
    )
    if not points:
        return None
    return {"days": days, "low": float(low), "high": float(high), "points": points}


def storage_check(
    price_now: float,
    months: int,
    rent_per_quintal_month: float = 0,
    handling_per_quintal: float = 0,
    interest_percent_year: float = 0,
    quintals: float | None = None,
) -> dict:
    """What waiting `months` costs per quintal, and the price needed to come out ahead."""

    rent = rent_per_quintal_month * months
    interest = price_now * interest_percent_year / 100 * months / 12
    cost = rent + handling_per_quintal + interest
    break_even = price_now + cost
    return {
        "months": months,
        "cost_per_quintal": {
            "rent": round(rent),
            "handling": round(handling_per_quintal),
            "interest": round(interest),
            "total": round(cost),
        },
        "break_even_price": round(break_even),
        "rise_needed_percent": round(cost / price_now * 100, 1) if price_now else None,
        "cost_total": round(cost * quintals) if quintals else None,
    }
