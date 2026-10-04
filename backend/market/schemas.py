from datetime import date, datetime
from typing import List, Optional

from pydantic import BaseModel


class MarketPricePoint(BaseModel):
    market: str
    district: str
    arrival_date: date
    days_stale: int

    min_price: Optional[float] = None
    max_price: Optional[float] = None

    modal_price: float

    variety: Optional[str] = None


class CurrentPricesResponse(BaseModel):
    commodity: str
    state: str
    as_of: date
    count: int
    markets: List[MarketPricePoint]


class PriceHistoryPoint(BaseModel):
    arrival_date: date
    modal_price: float

    min_price: Optional[float] = None
    max_price: Optional[float] = None


class PriceStats(BaseModel):
    current: float
    min: float
    max: float
    mean: float

    ma_7: Optional[float] = None
    ma_30: Optional[float] = None


class PriceHistoryResponse(BaseModel):
    market: str
    commodity: str
    days: int

    points: List[PriceHistoryPoint]

    stats: Optional[PriceStats] = None


class SignalResponse(BaseModel):
    market: str
    commodity: str

    current_price: Optional[float] = None
    as_of: Optional[date] = None

    recommendation: str
    confidence: str

    percentile: Optional[float] = None
    trend: Optional[str] = None

    ma_7: Optional[float] = None
    ma_30: Optional[float] = None

    change_14d_pct: Optional[float] = None

    data_points: int

    explanation: str


class LastSyncResponse(BaseModel):
    finished_at: Optional[datetime] = None
    status: Optional[str] = None


class MarketCoverageResponse(BaseModel):
    commodities: List[str]
    states: List[str]
    total_records: int
    last_sync: LastSyncResponse

class MspResponse(BaseModel):
    commodity: str
    state: str
    msp: Optional[float] = None
    season: Optional[str] = None
    state_avg_price: Optional[float] = None
    reported_date: Optional[date] = None
    source: str = "Agmarknet"
