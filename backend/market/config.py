import os
from typing import List

from dotenv import load_dotenv

load_dotenv()


def _csv(value: str) -> List[str]:
    return [item.strip() for item in value.split(",") if item.strip()]


class MarketSettings:
    def __init__(self):
        self.datagov_api_key = os.getenv("DATAGOV_API_KEY", "").strip()

        self.datagov_resource_id = os.getenv(
            "DATAGOV_RESOURCE_ID",
            "9ef84268-d588-465a-a308-a864a43d0070",
        )

        self.default_commodity = os.getenv(
            "MARKET_DEFAULT_COMMODITY",
            "Cotton",
        )

        self.commodity_aliases = os.getenv(
            "MARKET_COMMODITY_ALIASES",
            "Cotton,Kapas",
        )

        self.target_states = os.getenv(
            "MARKET_TARGET_STATES",
            "Maharashtra,Gujarat,Telangana,Rajasthan,Karnataka,Andhra Pradesh,Madhya Pradesh,Haryana,Punjab,Odisha,Tamil Nadu",
        )

        self.request_timeout = int(
            os.getenv("MARKET_REQUEST_TIMEOUT", "30")
        )

        self.max_pages = int(
            os.getenv("MARKET_MAX_PAGES", "50")
        )

    @property
    def commodity_aliases_list(self) -> List[str]:
        return _csv(self.commodity_aliases)

    @property
    def target_states_list(self) -> List[str]:
        return _csv(self.target_states)


_settings = None


def get_settings() -> MarketSettings:
    global _settings

    if _settings is None:
        _settings = MarketSettings()

    # DATAGOV_API_KEY is only needed by the data.gov.in sync job
    # (market/jobs/sync_mandi.py), which checks it itself; Agmarknet needs no key.
    return _settings