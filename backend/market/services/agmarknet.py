"""
Client for the Agmarknet 2.0 public API (api.agmarknet.gov.in).

This is the API behind agmarknet.gov.in's own "Market Profile" dashboard. It
needs no API key, and returns the weighted modal price for every market in a
state that reported trades in a commodity on a given date.

It is undocumented, so it may change without notice. data.gov.in
(services/datagov.py) remains the documented alternative where reachable.
"""
import logging
import time
from datetime import date
from typing import Any

import httpx

logger = logging.getLogger(__name__)

BASE_URL = "https://api.agmarknet.gov.in/v1"

HEADERS = {
    "Content-Type": "application/json",
    "Origin": "https://agmarknet.gov.in",
    "Referer": "https://agmarknet.gov.in/",
    "User-Agent": "CottonKavach/0.1 (cotton price advisory)",
}

RETRY_DELAYS = (1.0, 3.0)

_filters_cache: dict[str, Any] | None = None


class AgmarknetError(Exception):
    pass


def _request(method: str, path: str, timeout: int, **kwargs) -> dict[str, Any]:
    last_error: Exception | None = None

    for delay in (*RETRY_DELAYS, None):
        try:
            with httpx.Client(timeout=timeout, headers=HEADERS) as client:
                response = client.request(method, f"{BASE_URL}{path}", **kwargs)

            if response.status_code < 500:
                if response.status_code >= 400:
                    raise AgmarknetError(
                        f"Agmarknet returned HTTP {response.status_code}: "
                        f"{response.text[:200]}"
                    )
                return response.json()

            last_error = AgmarknetError(
                f"Agmarknet returned HTTP {response.status_code}"
            )

        except httpx.RequestError as exc:
            last_error = AgmarknetError(f"Network error: {exc}")

        if delay is not None:
            logger.warning("Retrying Agmarknet in %.1f seconds...", delay)
            time.sleep(delay)

    raise last_error or AgmarknetError("Unknown Agmarknet error")


def _filters(timeout: int) -> dict[str, Any]:
    global _filters_cache

    if _filters_cache is None:
        body = _request("GET", "/daily-price-arrival/filters", timeout)
        if not body.get("status"):
            raise AgmarknetError(f"Filter lookup failed: {body.get('message')}")
        _filters_cache = body["data"]

    return _filters_cache


def lookup_ids(commodity: str, state: str, timeout: int = 30) -> tuple[int, int]:
    """Resolve Agmarknet's numeric IDs for a commodity and state name."""

    data = _filters(timeout)

    commodity_id = next(
        (
            item["cmdt_id"]
            for item in data["cmdt_data"]
            if item["cmdt_name"].strip().lower() == commodity.strip().lower()
        ),
        None,
    )
    state_id = next(
        (
            item["state_id"]
            for item in data["state_data"]
            if item["state_name"].strip().lower() == state.strip().lower()
        ),
        None,
    )

    if commodity_id is None:
        raise AgmarknetError(f"Unknown Agmarknet commodity: {commodity}")
    if state_id is None:
        raise AgmarknetError(f"Unknown Agmarknet state: {state}")

    return commodity_id, state_id


def fetch_market_prices(
    day: date,
    commodity_id: int,
    state_ids: list[int],
    timeout: int = 30,
) -> list[dict[str, Any]]:
    """
    Markets in any of `state_ids` that reported trades on `day`. Each item
    has: market, district, state, modal_price (Rs./quintal) and arrival_qty
    (metric tonnes).
    """

    results = []
    page = 1

    # The API caps a page at 500 rows, and lists non-trading markets too, so
    # several states together can span more than one page.
    while True:
        body = _request(
            "POST",
            "/dashboard-data/",
            timeout,
            json={
                "dashboard": "market_details_sp",
                "date": day.isoformat(),
                "commodity": [commodity_id],
                "state": state_ids,
                "page": page,
                "limit": 500,
                "format": "json",
            },
        )

        # A day with no trades comes back as status=false, "No data available."
        if body.get("status") != "success":
            break

        for record in body["data"].get("records", []):
            if record.get("status") != "Reported Markets":
                continue
            if not record.get("modal_price_wt"):
                continue

            results.append(
                {
                    "market": record["mkt_name"],
                    "district": record.get("district_name") or "Unknown",
                    "state": record.get("state_name") or "Unknown",
                    "modal_price": record["modal_price_wt"],
                    "arrival_qty": record.get("arrival_qty"),
                }
            )

        if not (body.get("pagination") or {}).get("next_page"):
            break
        page += 1

    return results


def fetch_msp_summary(
    commodity_id: int,
    state_id: int,
    day: date,
    timeout: int = 30,
) -> dict[str, Any] | None:
    """
    The commodity's MSP (Rs./quintal) and the state's average price on the
    latest reported day, from Agmarknet's market-wise price dashboard.
    """

    body = _request(
        "POST",
        "/dashboard-data/",
        timeout,
        json={
            "dashboard": "marketwise_price_arrival",
            "date": day.isoformat(),
            "commodity": [commodity_id],
            "state": state_id,
            "page": 1,
            "limit": 10,
            "format": "json",
        },
    )

    if body.get("status") != "success":
        return None

    records = body["data"].get("records") or []
    if not records:
        return None

    record = records[0]

    # The MSP column title carries the season, e.g. "MSP (Rs./Quintal) 2026-27".
    season = None
    for group in body["data"].get("columns", []):
        for column in group.get("columns", []):
            if column.get("key") == "msp_price":
                season = column.get("title", "").rsplit(" ", 1)[-1] or None

    return {
        "msp": record.get("msp_price"),
        "season": season,
        "state_avg_price": record.get("as_on_price"),
        "reported_date": record.get("reported_date"),
    }
