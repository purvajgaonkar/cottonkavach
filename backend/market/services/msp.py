"""
Cached MSP lookup from Agmarknet, shared by the MSP endpoint and price alerts.

MSP changes once a season, so results are cached for 12 hours rather than
calling Agmarknet on every page view.
"""
import time
from datetime import date, datetime

from market.config import get_settings
from market.services import agmarknet

CACHE_SECONDS = 12 * 3600

_cache: dict[tuple[str, str], tuple[float, dict]] = {}


class MspUnavailable(Exception):
    """Agmarknet could not be reached, or publishes no MSP for this state."""


def get_msp(state: str, commodity: str | None = None) -> dict:
    """{commodity, state, msp, season, state_avg_price, reported_date}."""

    settings = get_settings()
    commodity = commodity or settings.default_commodity

    key = (commodity.lower(), state.strip().lower())
    cached = _cache.get(key)
    if cached and time.time() - cached[0] < CACHE_SECONDS:
        return cached[1]

    try:
        commodity_id, state_id = agmarknet.lookup_ids(commodity, state, settings.request_timeout)
        summary = agmarknet.fetch_msp_summary(commodity_id, state_id, date.today(), settings.request_timeout)
    except agmarknet.AgmarknetError as exc:
        raise MspUnavailable(f"Could not fetch MSP from Agmarknet: {exc}") from exc

    if not summary:
        raise MspUnavailable(f"No MSP published for {commodity} in {state}.")

    result = {
        "commodity": commodity,
        "state": state,
        "msp": float(summary["msp"]) if summary["msp"] else None,
        "season": summary["season"],
        "state_avg_price": float(summary["state_avg_price"]) if summary["state_avg_price"] else None,
        "reported_date": (
            datetime.strptime(summary["reported_date"], "%d-%m-%Y").date()
            if summary["reported_date"]
            else None
        ),
    }
    _cache[key] = (time.time(), result)
    return result
