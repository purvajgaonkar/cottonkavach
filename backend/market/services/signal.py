from datetime import date, timedelta
from typing import Optional


def _moving_average(
    prices: list[float],
    window: int,
) -> Optional[float]:

    if len(prices) < window:
        return None

    values = prices[-window:]

    return round(
        sum(values) / len(values),
        2,
    )


def _percentile_rank(
    value: float,
    series: list[float],
) -> float:

    if not series:
        return 0.0

    below_or_equal = sum(
        1
        for item in series
        if item <= value
    )

    return round(
        below_or_equal / len(series) * 100,
        1,
    )


def _find_nearest_price(
    points: list[tuple[date, float]],
    target_days_back: int,
    tolerance: int = 3,
) -> Optional[float]:

    if not points:
        return None

    latest_date = points[-1][0]

    target_date = (
        latest_date
        - timedelta(days=target_days_back)
    )

    best_price = None
    best_delta = tolerance + 1

    for current_date, price in points:

        delta = abs(
            (current_date - target_date).days
        )

        if delta <= tolerance and delta < best_delta:

            best_delta = delta
            best_price = price

    return best_price


def compute_signal(
    market: str,
    commodity: str,
    points: list[tuple[date, float]],
) -> dict:

    count = len(points)

    result = {
        "market": market,
        "commodity": commodity,
        "data_points": count,
        "current_price": None,
        "as_of": None,
        "recommendation": "INSUFFICIENT_DATA",
        "confidence": "none",
        "percentile": None,
        "trend": None,
        "ma_7": None,
        "ma_30": None,
        "change_14d_pct": None,
        "explanation": (
            f"Not enough price history for "
            f"{market}. "
            f"{count} data point"
            f"{'s' if count != 1 else ''} available."
        ),
    }

    if count < 5:
        return result

    prices = [
        price
        for _, price in points
    ]

    current_price = prices[-1]
    as_of = points[-1][0]

    ma_7 = _moving_average(
        prices,
        7,
    )

    ma_30 = _moving_average(
        prices,
        30,
    )

    cutoff = (
        as_of
        - timedelta(days=90)
    )

    recent_prices = [
        price
        for current_date, price in points
        if current_date >= cutoff
    ]

    percentile = _percentile_rank(
        current_price,
        recent_prices,
    )

    price_14d = _find_nearest_price(
        points,
        14,
    )

    change_14d_pct = None

    if price_14d is not None and price_14d != 0:

        change_14d_pct = round(
            (
                (current_price - price_14d)
                / price_14d
            )
            * 100,
            1,
        )

    trend = None

    if (
        ma_7 is not None
        and ma_30 is not None
        and ma_30 != 0
    ):

        ratio = (
            (ma_7 - ma_30)
            / ma_30
        )

        if ratio > 0.01:
            trend = "rising"

        elif ratio < -0.01:
            trend = "falling"

        else:
            trend = "flat"

    if count < 14:
        confidence = "low"

    elif count < 45:
        confidence = "medium"

    else:
        confidence = "high"

    if trend is not None:

        if (
            percentile >= 70
            and trend != "falling"
        ):
            recommendation = "SELL"

        elif (
            percentile <= 30
            and trend != "falling"
        ):
            recommendation = "HOLD"

        elif (
            percentile <= 30
            and trend == "falling"
        ):
            recommendation = "WATCH"

        else:
            recommendation = "NEUTRAL"

    else:
        recommendation = "NEUTRAL"

    explanation = (
        f"Current price is ₹{current_price:,.0f}, "
        f"which is higher than "
        f"{percentile:.0f}% of prices "
        f"in the recent 90-day window."
    )

    if change_14d_pct is not None:

        direction = (
            "risen"
            if change_14d_pct >= 0
            else "fallen"
        )

        explanation += (
            f" Price has {direction} "
            f"{abs(change_14d_pct):.1f}% "
            f"in the past two weeks."
        )

    if trend:

        explanation += (
            f" The short-term trend is {trend}."
        )

    return {
        **result,
        "current_price": current_price,
        "as_of": as_of,
        "recommendation": recommendation,
        "confidence": confidence,
        "percentile": percentile,
        "trend": trend,
        "ma_7": ma_7,
        "ma_30": ma_30,
        "change_14d_pct": change_14d_pct,
        "explanation": explanation,
    }