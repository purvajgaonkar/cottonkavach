import statistics
from datetime import date, timedelta
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from database.db import get_db
from market.config import get_settings
from market.models import MandiPrice
from market.schemas import (
    CurrentPricesResponse,
    MarketPricePoint,
    MspResponse,
    PriceHistoryPoint,
    PriceHistoryResponse,
    PriceStats,
    SignalResponse,
)
from market.services import msp
from market.services.signal import compute_signal


router = APIRouter(
    prefix="/api/market/prices",
    tags=["market"],
)


@router.get(
    "/current",
    response_model=CurrentPricesResponse,
)
def get_current_prices(
    state: str = Query(
        "Maharashtra",
        description="State name",
    ),
    district: Optional[str] = Query(
        None,
    ),
    market: Optional[str] = Query(
        None,
    ),
    commodity: Optional[str] = Query(
        None,
    ),
    db: Session = Depends(get_db),
):

    settings = get_settings()

    effective_commodity = (
        commodity
        or settings.default_commodity
    )

    latest_dates = (
        select(
            MandiPrice.market,
            func.max(
                MandiPrice.arrival_date
            ).label("latest_date"),
        )
        .where(
            MandiPrice.state.ilike(
                f"%{state.strip()}%"
            ),
            MandiPrice.commodity.ilike(
                f"%{effective_commodity.strip()}%"
            ),
        )
        .group_by(
            MandiPrice.market
        )
        .subquery()
    )

    query = (
        select(MandiPrice)
        .join(
            latest_dates,
            (
                MandiPrice.market
                == latest_dates.c.market
            )
            & (
                MandiPrice.arrival_date
                == latest_dates.c.latest_date
            ),
        )
    )

    if district:

        query = query.where(
            MandiPrice.district.ilike(
                f"%{district.strip()}%"
            )
        )

    if market:

        query = query.where(
            MandiPrice.market.ilike(
                f"%{market.strip()}%"
            )
        )

    rows = (
        db.execute(
            query.order_by(
                MandiPrice.market
            )
        )
        .scalars()
        .all()
    )

    today = date.today()

    markets = []

    for row in rows:

        markets.append(
            MarketPricePoint(
                market=row.market,
                district=row.district,
                arrival_date=row.arrival_date,
                days_stale=(
                    today - row.arrival_date
                ).days,
                min_price=(
                    float(row.min_price)
                    if row.min_price is not None
                    else None
                ),
                max_price=(
                    float(row.max_price)
                    if row.max_price is not None
                    else None
                ),
                modal_price=float(
                    row.modal_price
                ),
                variety=row.variety,
            )
        )

    as_of = max(
        (
            item.arrival_date
            for item in markets
        ),
        default=today,
    )

    return CurrentPricesResponse(
        commodity=effective_commodity,
        state=state,
        as_of=as_of,
        count=len(markets),
        markets=markets,
    )


@router.get(
    "/history",
    response_model=PriceHistoryResponse,
)
def get_price_history(
    market: str = Query(
        ...,
        description="Market name",
    ),
    commodity: Optional[str] = Query(
        None,
    ),
    days: int = Query(
        90,
        ge=1,
        le=365,
    ),
    db: Session = Depends(get_db),
):

    settings = get_settings()

    effective_commodity = (
        commodity
        or settings.default_commodity
    )

    cutoff = (
        date.today()
        - timedelta(days=days)
    )

    rows = (
        db.execute(
            select(MandiPrice)
            .where(
                MandiPrice.market.ilike(
                    f"%{market.strip()}%"
                ),
                MandiPrice.commodity.ilike(
                    f"%{effective_commodity.strip()}%"
                ),
                MandiPrice.arrival_date >= cutoff,
            )
            .order_by(
                MandiPrice.arrival_date.asc()
            )
        )
        .scalars()
        .all()
    )

    points = [
        PriceHistoryPoint(
            arrival_date=row.arrival_date,
            modal_price=float(
                row.modal_price
            ),
            min_price=(
                float(row.min_price)
                if row.min_price is not None
                else None
            ),
            max_price=(
                float(row.max_price)
                if row.max_price is not None
                else None
            ),
        )
        for row in rows
    ]

    stats = None

    if points:

        prices = [
            point.modal_price
            for point in points
        ]

        ma_7 = None
        ma_30 = None

        if len(prices) >= 7:
            ma_7 = round(
                sum(prices[-7:]) / 7,
                2,
            )

        if len(prices) >= 30:
            ma_30 = round(
                sum(prices[-30:]) / 30,
                2,
            )

        stats = PriceStats(
            current=prices[-1],
            min=min(prices),
            max=max(prices),
            mean=round(
                statistics.mean(prices),
                2,
            ),
            ma_7=ma_7,
            ma_30=ma_30,
        )

    return PriceHistoryResponse(
        market=market,
        commodity=effective_commodity,
        days=days,
        points=points,
        stats=stats,
    )


@router.get(
    "/signal",
    response_model=SignalResponse,
)
def get_market_signal(
    market: str = Query(
        ...,
        description="Market name",
    ),
    commodity: Optional[str] = Query(
        None,
    ),
    db: Session = Depends(get_db),
):

    settings = get_settings()

    effective_commodity = (
        commodity
        or settings.default_commodity
    )

    cutoff = (
        date.today()
        - timedelta(days=90)
    )

    rows = (
        db.execute(
            select(MandiPrice)
            .where(
                MandiPrice.market.ilike(
                    f"%{market.strip()}%"
                ),
                MandiPrice.commodity.ilike(
                    f"%{effective_commodity.strip()}%"
                ),
                MandiPrice.arrival_date >= cutoff,
            )
            .order_by(
                MandiPrice.arrival_date.asc()
            )
        )
        .scalars()
        .all()
    )

    price_points = [
        (
            row.arrival_date,
            float(row.modal_price),
        )
        for row in rows
    ]

    result = compute_signal(
        market,
        effective_commodity,
        price_points,
    )

    return SignalResponse(
        **result
    )

@router.get(
    "/msp",
    response_model=MspResponse,
)
def get_msp(
    state: str = Query(
        "Maharashtra",
        description="State name",
    ),
    commodity: Optional[str] = Query(
        None,
    ),
):
    try:
        return MspResponse(**msp.get_msp(state, commodity))
    except msp.MspUnavailable as exc:
        raise HTTPException(
            status_code=502,
            detail=str(exc),
        ) from exc


@router.get(
    "/states",
    response_model=list[str],
)
def get_states_with_prices(
    commodity: Optional[str] = Query(
        None,
    ),
    db: Session = Depends(get_db),
):
    """States that have stored prices for the commodity, for the state picker."""

    settings = get_settings()

    effective_commodity = (
        commodity
        or settings.default_commodity
    )

    rows = db.execute(
        select(MandiPrice.state)
        .where(
            MandiPrice.commodity.ilike(
                f"%{effective_commodity.strip()}%"
            )
        )
        .distinct()
        .order_by(MandiPrice.state)
    ).scalars()

    return list(rows)
