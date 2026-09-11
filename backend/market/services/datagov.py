import logging
import time
from typing import Any, Iterator
from urllib.parse import urlencode

import httpx

logger = logging.getLogger(__name__)


BASE_URL = (
    "https://api.data.gov.in/resource/{resource_id}"
)

DEFAULT_PAGE_SIZE = 100

RETRY_DELAYS = (
    1.0,
    3.0,
)


class UpstreamError(Exception):

    def __init__(
        self,
        message: str,
        status_code: int | None = None,
    ):
        super().__init__(message)

        self.status_code = status_code


def _build_url(
    resource_id: str,
    params: dict[str, Any],
) -> str:

    return (
        f"https://api.data.gov.in/resource/"
        f"{resource_id}?"
        f"{urlencode(params)}"
    )


def _redact_url(
    url: str,
    api_key: str,
) -> str:

    return url.replace(
        api_key,
        "***REDACTED***",
    )


def fetch_page(
    resource_id: str,
    api_key: str,
    offset: int = 0,
    limit: int = DEFAULT_PAGE_SIZE,
    filters: dict[str, str] | None = None,
    timeout: int = 30,
) -> dict[str, Any]:

    params = {
        "api-key": api_key,
        "format": "json",
        "limit": limit,
        "offset": offset,
    }

    if filters:
        for key, value in filters.items():
            params[f"filters[{key}]"] = value

    url = _build_url(
        resource_id,
        params,
    )

    safe_url = _redact_url(
        url,
        api_key,
    )

    logger.info(
        "Requesting AGMARKNET data: %s",
        safe_url,
    )

    last_error = None

    for attempt, delay in enumerate(
        (*RETRY_DELAYS, None),
        start=1,
    ):

        try:

            with httpx.Client(
                timeout=timeout,
            ) as client:

                response = client.get(url)

            if response.status_code < 500:

                if response.status_code >= 400:
                    raise UpstreamError(
                        f"data.gov.in returned "
                        f"HTTP {response.status_code}",
                        response.status_code,
                    )

                return response.json()

            last_error = UpstreamError(
                f"data.gov.in returned "
                f"HTTP {response.status_code}",
                response.status_code,
            )

        except httpx.TimeoutException as exc:

            last_error = UpstreamError(
                f"Request timed out: {exc}"
            )

        except httpx.RequestError as exc:

            last_error = UpstreamError(
                f"Network error: {exc}"
            )

        if delay is not None:
            logger.warning(
                "Retrying market API in %.1f seconds...",
                delay,
            )

            time.sleep(delay)

    raise last_error or UpstreamError(
        "Unknown upstream API error"
    )


def iter_records(
    resource_id: str,
    api_key: str,
    filters: dict[str, str] | None = None,
    limit: int = DEFAULT_PAGE_SIZE,
    max_pages: int = 50,
    timeout: int = 30,
) -> Iterator[dict[str, Any]]:

    offset = 0
    pages = 0

    while pages < max_pages:

        data = fetch_page(
            resource_id=resource_id,
            api_key=api_key,
            offset=offset,
            limit=limit,
            filters=filters,
            timeout=timeout,
        )

        records = data.get(
            "records",
            [],
        )

        logger.info(
            "Market API page %d: %d records",
            pages + 1,
            len(records),
        )

        for record in records:
            yield record

        pages += 1

        if len(records) < limit:
            break

        offset += limit

    if pages >= max_pages:

        logger.warning(
            "Reached market API max_pages=%d",
            max_pages,
        )