"""
Sync cotton mandi prices from Agmarknet 2.0 into mandi_prices.

    python -m market.jobs.sync_agmarknet              # last 3 days
    python -m market.jobs.sync_agmarknet --days 90    # backfill 90 days

Re-running is safe: an existing (date, state, market, commodity) row is
updated in place instead of duplicated.
"""
import argparse
import logging
import re
import time
from datetime import date, datetime, timedelta

from database.db import Base, SessionLocal, engine
from market.config import get_settings
from market.models import MandiPrice, SyncRun
from market.normalize import parse_price
from market.services.agmarknet import (
    AgmarknetError,
    fetch_market_prices,
    lookup_ids,
)

logger = logging.getLogger(__name__)

# Agmarknet's dashboard API is shared public infrastructure; pause between
# per-day requests so a backfill doesn't hammer it.
REQUEST_PAUSE_SECONDS = 0.3


def _clean(value: str) -> str:
    return re.sub(r"\s+", " ", value).strip()


def _upsert(db, arrival_date: date, commodity: str, item: dict) -> bool:
    """Insert or update one price row. Returns True if a new row was added."""

    market = _clean(item["market"])
    state = _clean(item["state"])
    modal_price = parse_price(item["modal_price"])

    if modal_price is None:
        return False

    # variety is NULL for this source, and NULLs never collide in a UNIQUE
    # constraint, so look the row up explicitly instead of relying on it.
    existing = (
        db.query(MandiPrice)
        .filter(
            MandiPrice.arrival_date == arrival_date,
            MandiPrice.state == state,
            MandiPrice.market == market,
            MandiPrice.commodity == commodity,
            MandiPrice.variety.is_(None),
        )
        .first()
    )

    if existing:
        existing.modal_price = modal_price
        existing.district = _clean(item["district"])
        existing.fetched_at = datetime.utcnow()
        return False

    db.add(
        MandiPrice(
            arrival_date=arrival_date,
            state=state,
            district=_clean(item["district"]),
            market=market,
            commodity=commodity,
            modal_price=modal_price,
            fetched_at=datetime.utcnow(),
        )
    )
    return True


def sync(days: int = 3, commodity: str | None = None, states: list[str] | None = None) -> dict:
    """Fetch the last `days` days (including today) and store them."""

    settings = get_settings()
    commodity = commodity or settings.default_commodity
    states = states or settings.target_states_list

    Base.metadata.create_all(bind=engine)

    stats = {"days": days, "fetched": 0, "inserted": 0, "errors": []}
    started_at = datetime.utcnow()
    today = date.today()

    db = SessionLocal()

    try:
        commodity_id = None
        state_ids = []

        for state in states:
            try:
                commodity_id, state_id = lookup_ids(
                    commodity, state, settings.request_timeout
                )
                state_ids.append(state_id)
            except AgmarknetError as exc:
                stats["errors"].append(f"{state}: {exc}")
                logger.error("Agmarknet lookup failed for %s: %s", state, exc)

        # One request per day covers every state.
        for offset in range(days if state_ids else 0):
            day = today - timedelta(days=offset)

            try:
                items = fetch_market_prices(
                    day, commodity_id, state_ids, settings.request_timeout
                )
            except AgmarknetError as exc:
                stats["errors"].append(f"{day}: {exc}")
                logger.warning("Agmarknet fetch failed for %s: %s", day, exc)
                continue

            stats["fetched"] += len(items)

            for item in items:
                if _upsert(db, day, commodity, item):
                    stats["inserted"] += 1

            db.commit()
            time.sleep(REQUEST_PAUSE_SECONDS)

        db.add(
            SyncRun(
                started_at=started_at,
                finished_at=datetime.utcnow(),
                commodity=f"{commodity} (agmarknet)",
                states_attempted=",".join(states),
                records_fetched=stats["fetched"],
                records_inserted=stats["inserted"],
                records_skipped=0,
                status="partial" if stats["errors"] else "success",
                error_message="\n".join(stats["errors"][:50]) or None,
            )
        )
        db.commit()

    finally:
        db.close()

    logger.info(
        "Agmarknet sync: %d days, %d prices fetched, %d new, %d errors",
        days,
        stats["fetched"],
        stats["inserted"],
        len(stats["errors"]),
    )
    return stats


def states_without_data(commodity: str | None = None) -> list[str]:
    """Target states that have no stored prices yet and so need a backfill."""

    settings = get_settings()
    commodity = commodity or settings.default_commodity

    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        stored = {
            row[0].lower()
            for row in db.query(MandiPrice.state)
            .filter(MandiPrice.commodity == commodity)
            .distinct()
        }
    finally:
        db.close()

    return [s for s in settings.target_states_list if s.lower() not in stored]


def main():
    parser = argparse.ArgumentParser(description="Sync cotton prices from Agmarknet 2.0.")
    parser.add_argument("--days", type=int, default=3, help="How many days back to fetch (default 3).")
    parser.add_argument("--commodity", help="Commodity name, e.g. Cotton.")
    parser.add_argument("--state", action="append", dest="states", help="State name. Can be repeated.")
    args = parser.parse_args()

    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)-8s %(message)s")

    stats = sync(days=args.days, commodity=args.commodity, states=args.states)

    print(
        f"\nDone: {stats['fetched']} prices fetched, {stats['inserted']} new rows, "
        f"{len(stats['errors'])} errors."
    )
    for error in stats["errors"][:10]:
        print("  error:", error)


if __name__ == "__main__":
    main()
