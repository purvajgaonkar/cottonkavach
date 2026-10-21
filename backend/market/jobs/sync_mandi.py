import argparse
import logging
import sys
from collections import defaultdict
from datetime import datetime

from sqlalchemy.exc import IntegrityError

from database.db import SessionLocal, Base, engine

# Import models so SQLAlchemy knows about the tables.
from market.models import MandiPrice, SyncRun

from market.config import get_settings
from market.normalize import (
    FIELD_CANDIDATES,
    clean_value,
    find_field,
    normalize_record,
    parse_date,
    parse_price,
)
from market.services.datagov import (
    UpstreamError,
    iter_records,
)


logging.basicConfig(
    level=logging.INFO,
    format=(
        "%(asctime)s "
        "%(levelname)-8s "
        "%(name)s "
        "%(message)s"
    ),
)

logger = logging.getLogger(__name__)


def parse_args():

    parser = argparse.ArgumentParser(
        description=(
            "Sync AGMARKNET cotton mandi "
            "prices into CottonKavach."
        )
    )

    parser.add_argument(
        "--commodity",
        action="append",
        dest="commodities",
        help=(
            "Commodity to sync. "
            "Can be repeated."
        ),
    )

    parser.add_argument(
        "--state",
        action="append",
        dest="states",
        help=(
            "State to sync. "
            "Can be repeated."
        ),
    )

    parser.add_argument(
        "--limit",
        type=int,
        default=100,
        help="Records per API page.",
    )

    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Fetch but do not save.",
    )

    return parser.parse_args()


def extract_value(
    record: dict,
    field_name: str,
):

    key = find_field(
        record,
        *FIELD_CANDIDATES[field_name],
    )

    if key is None:
        return None

    return record.get(key)


def sync_one(
    commodity,
    state,
    settings,
    limit,
    dry_run,
    db,
):

    stats = {
        "fetched": 0,
        "inserted": 0,
        "skipped": 0,
        "skip_reasons": defaultdict(int),
        "error": None,
    }

    filters = {
        "commodity": commodity,
    }

    if state:
        filters["state"] = state

    try:

        records = iter_records(
            resource_id=(
                settings.datagov_resource_id
            ),
            api_key=(
                settings.datagov_api_key
            ),
            filters=filters,
            limit=limit,
            max_pages=settings.max_pages,
            timeout=settings.request_timeout,
        )

        for raw_record in records:

            stats["fetched"] += 1

            normalized = normalize_record(
                raw_record
            )

            date_value = extract_value(
                normalized,
                "date",
            )

            modal_value = extract_value(
                normalized,
                "modal",
            )

            arrival_date = parse_date(
                date_value
            )

            modal_price = parse_price(
                modal_value
            )

            if arrival_date is None:

                stats["skipped"] += 1
                stats["skip_reasons"][
                    "missing_date"
                ] += 1

                continue

            if modal_price is None:

                stats["skipped"] += 1
                stats["skip_reasons"][
                    "missing_modal_price"
                ] += 1

                continue

            state_value = (
                extract_value(
                    normalized,
                    "state",
                )
                or state
                or "Unknown"
            )

            district_value = (
                extract_value(
                    normalized,
                    "district",
                )
                or "Unknown"
            )

            market_value = (
                extract_value(
                    normalized,
                    "market",
                )
                or "Unknown"
            )

            commodity_value = (
                extract_value(
                    normalized,
                    "commodity",
                )
                or commodity
            )

            variety_value = extract_value(
                normalized,
                "variety",
            )

            grade_value = extract_value(
                normalized,
                "grade",
            )

            min_value = extract_value(
                normalized,
                "min",
            )

            max_value = extract_value(
                normalized,
                "max",
            )

            record = MandiPrice(
                arrival_date=arrival_date,

                state=clean_value(
                    str(state_value)
                ),

                district=clean_value(
                    str(district_value)
                ),

                market=clean_value(
                    str(market_value)
                ),

                commodity=clean_value(
                    str(commodity_value)
                ),

                variety=(
                    clean_value(
                        str(variety_value)
                    )
                    if variety_value
                    else None
                ),

                grade=(
                    str(grade_value).strip()
                    if grade_value
                    else None
                ),

                min_price=parse_price(
                    min_value
                ),

                max_price=parse_price(
                    max_value
                ),

                modal_price=modal_price,

                fetched_at=datetime.utcnow(),
            )

            if dry_run:

                stats["inserted"] += 1
                continue

            # Use a nested transaction so a duplicate
            # doesn't roll back earlier records.
            try:

                with db.begin_nested():

                    db.add(record)
                    db.flush()

                stats["inserted"] += 1

            except IntegrityError:

                stats["skipped"] += 1

                stats["skip_reasons"][
                    "duplicate"
                ] += 1

            except Exception as exc:

                stats["skipped"] += 1

                stats["skip_reasons"][
                    "db_error"
                ] += 1

                logger.warning(
                    "Database error: %s",
                    exc,
                )

    except UpstreamError as exc:

        stats["error"] = str(exc)

        logger.error(
            "Upstream error for "
            "%s/%s: %s",
            commodity,
            state,
            exc,
        )

    except Exception as exc:

        stats["error"] = str(exc)

        logger.exception(
            "Unexpected sync error"
        )

    return stats


def print_summary(results):

    print()
    print("=" * 75)

    print(
        f"{'COMMODITY':<18}"
        f"{'STATE':<20}"
        f"{'FETCHED':>10}"
        f"{'INSERTED':>10}"
        f"{'SKIPPED':>10}"
    )

    print("=" * 75)

    for (
        commodity,
        state,
    ), stats in sorted(
        results.items()
    ):

        print(
            f"{commodity:<18}"
            f"{str(state or '(all)'):<20}"
            f"{stats['fetched']:>10,}"
            f"{stats['inserted']:>10,}"
            f"{stats['skipped']:>10,}"
        )

        for (
            reason,
            count,
        ) in stats[
            "skip_reasons"
        ].items():

            print(
                f"    skip: "
                f"{reason} × {count:,}"
            )

    print("=" * 75)
    print()


def main():

    args = parse_args()

    settings = get_settings()

    if not settings.datagov_api_key:
        raise SystemExit("DATAGOV_API_KEY is not configured in backend/.env")

    # Make sure all tables exist.
    Base.metadata.create_all(
        bind=engine
    )

    commodities = (
        args.commodities
        or settings.commodity_aliases_list
    )

    states = (
        args.states
        or settings.target_states_list
        or [None]
    )

    started_at = datetime.utcnow()

    overall_status = "success"

    results = {}

    db = SessionLocal()

    try:

        for commodity in commodities:

            for state in states:

                logger.info(
                    "Syncing commodity=%s state=%s",
                    commodity,
                    state,
                )

                stats = sync_one(
                    commodity=commodity,
                    state=state,
                    settings=settings,
                    limit=args.limit,
                    dry_run=args.dry_run,
                    db=db,
                )

                results[
                    (commodity, state)
                ] = stats

                if stats["error"]:

                    overall_status = "partial"

                if not args.dry_run:

                    try:
                        db.commit()

                    except Exception as exc:

                        db.rollback()

                        logger.error(
                            "Commit failed: %s",
                            exc,
                        )

                        stats["error"] = str(
                            exc
                        )

                        overall_status = "partial"

        finished_at = datetime.utcnow()

        if not args.dry_run:

            total_fetched = sum(
                item["fetched"]
                for item in results.values()
            )

            total_inserted = sum(
                item["inserted"]
                for item in results.values()
            )

            total_skipped = sum(
                item["skipped"]
                for item in results.values()
            )

            errors = [
                item["error"]
                for item in results.values()
                if item["error"]
            ]

            sync_run = SyncRun(
                started_at=started_at,
                finished_at=finished_at,
                commodity=",".join(
                    commodities
                ),
                states_attempted=",".join(
                    str(state)
                    for state in states
                ),
                records_fetched=total_fetched,
                records_inserted=total_inserted,
                records_skipped=total_skipped,
                status=overall_status,
                error_message=(
                    "\n".join(errors)
                    if errors
                    else None
                ),
            )

            db.add(sync_run)
            db.commit()

    finally:

        db.close()

    print_summary(results)

    if args.dry_run:

        print(
            "DRY RUN: "
            "No database records were written."
        )

    if overall_status != "success":

        sys.exit(1)


if __name__ == "__main__":
    main()