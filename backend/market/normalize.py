import re
from datetime import date, datetime
from decimal import Decimal, InvalidOperation
from typing import Any


def normalize_key(key: str) -> str:
    key = key.strip()

    # Handles data.gov.in OData-style encoded spaces.
    key = re.sub(
        r"_x[0-9a-fA-F]{4}_",
        " ",
        key,
    )

    key = re.sub(
        r"[^a-zA-Z0-9]+",
        "_",
        key,
    )

    key = re.sub(
        r"_+",
        "_",
        key,
    )

    return key.strip("_").lower()


def normalize_record(raw: dict) -> dict:
    result = {}

    for key, value in raw.items():
        normalized_key = normalize_key(key)

        if isinstance(value, str):
            value = value.strip()

        result[normalized_key] = value

    return result


def find_field(
    record: dict,
    *candidates: str,
) -> str | None:

    for candidate in candidates:
        normalized = normalize_key(candidate)

        if normalized in record:
            return normalized

    return None


def clean_value(value: str) -> str:
    value = value.strip()
    value = re.sub(r"\s+", " ", value)

    return value.title()


def parse_price(value: Any) -> Decimal | None:

    if value is None:
        return None

    text = str(value).strip()

    if not text:
        return None

    if text.upper() in {
        "NA",
        "N/A",
        "-",
        "--",
        "NULL",
    }:
        return None

    text = text.replace(",", "")

    try:
        return Decimal(text)
    except InvalidOperation:
        return None


DATE_FORMATS = (
    "%d/%m/%Y",
    "%Y-%m-%d",
    "%d-%m-%Y",
    "%m/%d/%Y",
)


def parse_date(value: Any) -> date | None:

    if value is None:
        return None

    text = str(value).strip()

    if not text:
        return None

    for fmt in DATE_FORMATS:
        try:
            return datetime.strptime(
                text,
                fmt,
            ).date()

        except ValueError:
            continue

    return None


FIELD_CANDIDATES = {
    "date": (
        "arrival_date",
        "date",
        "price_date",
    ),

    "state": (
        "state",
        "state_name",
    ),

    "district": (
        "district",
        "district_name",
    ),

    "market": (
        "market",
        "market_name",
        "market_center",
    ),

    "commodity": (
        "commodity",
        "commodity_name",
    ),

    "variety": (
        "variety",
        "variety_name",
    ),

    "grade": (
        "grade",
    ),

    "min": (
        "min_price",
        "minimum_price",
    ),

    "max": (
        "max_price",
        "maximum_price",
    ),

    "modal": (
        "modal_price",
        "modal_price_rs_quintal",
    ),
}