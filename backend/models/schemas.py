from datetime import date
from typing import Optional, List
from pydantic import BaseModel, Field


class SendOtpRequest(BaseModel):
    mobile: str = Field(..., min_length=10, max_length=10)


class VerifyOtpRequest(BaseModel):
    mobile: str
    otp: str


class VerifyOtpResponse(BaseModel):
    user_id: str
    mobile: str
    is_new_user: bool
    token: str  # send as "Authorization: Bearer <token>" (services/sessions.py)


class ProfileIn(BaseModel):
    name: Optional[str] = None
    state: Optional[str] = None
    district: Optional[str] = None
    taluka: Optional[str] = None
    village: Optional[str] = None
    farming_experience_years: Optional[int] = None
    farm_size_acres: Optional[float] = None
    soil_type: Optional[str] = None
    irrigation_method: Optional[str] = None
    cotton_variety: Optional[str] = None
    previous_crop: Optional[str] = None
    sowing_date: Optional[str] = None


class ProfileOut(ProfileIn):
    id: str
    user_id: str

    class Config:
        from_attributes = True


class ProfileSaveResponse(BaseModel):
    status: str
    profile: ProfileOut


class TopPrediction(BaseModel):
    label: str
    probability: float


class ModelInfo(BaseModel):
    name: str
    version: str


class PredictResponse(BaseModel):
    """One CottonNet scan (services/disease_detection.py)."""

    model_config = {"protected_namespaces": ()}

    scan_id: Optional[str] = None
    model: ModelInfo
    prediction: str  # disease key, or "retake"
    health: Optional[str] = None  # healthy | unhealthy; None when refused
    confidence: float
    top: List[TopPrediction]
    reject_reason: Optional[str] = None
    status: str
    is_demo: bool


class ScanOut(BaseModel):
    model_config = {"protected_namespaces": (), "from_attributes": True}

    id: str
    date: str
    created_at: Optional[str] = None  # ISO date-time, for localized display
    prediction: str
    confidence: float
    model_version: str
    is_demo: bool
    reject_reason: Optional[str] = None


class ScanListResponse(BaseModel):
    scans: List[ScanOut]


class CropStatusResponse(BaseModel):
    state: Optional[str] = None
    supported_region: bool
    features: dict[str, bool]

    sowing_date: Optional[str] = None
    das: Optional[int] = None
    stage: Optional[str] = None
    stage_index: Optional[int] = None
    stage_count: int
    days_into_stage: Optional[int] = None
    stage_length: Optional[int] = None
    next_stage: Optional[str] = None
    days_to_next_stage: Optional[int] = None


ACTIVITY_TYPES = (
    "seed", "sowing", "fertilizer", "spraying", "irrigation",
    "weeding", "labour", "picking", "sale", "other",
)


class ActivityIn(BaseModel):
    activity_type: str = Field(..., pattern="^(" + "|".join(ACTIVITY_TYPES) + ")$")
    activity_date: date
    amount: Optional[float] = Field(None, ge=0)
    quantity: Optional[float] = Field(None, ge=0)
    unit: Optional[str] = Field(None, max_length=20)
    notes: Optional[str] = Field(None, max_length=500)


class ActivityOut(ActivityIn):
    model_config = {"from_attributes": True}

    id: str


class FinanceSummary(BaseModel):
    season: str
    season_start: date
    spent: float
    earned: float
    profit: float
    farm_size_acres: Optional[float] = None
    profit_per_acre: Optional[float] = None
    spent_by_type: dict[str, float]
    entry_count: int
