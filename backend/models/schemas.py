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


class ModelPrediction(BaseModel):
    name: str
    prediction: str
    confidence: float


class PredictionComparison(BaseModel):
    agreement: bool
    final_prediction: str


class PredictResponse(BaseModel):
    model_config = {"protected_namespaces": ()}

    model1: ModelPrediction
    model2: ModelPrediction
    comparison: PredictionComparison
    status: str
    is_demo: bool

class ScanOut(BaseModel):
    model_config = {"protected_namespaces": (), "from_attributes": True}

    id: str
    date: str
    prediction: str
    confidence: float
    model_version: str
    is_demo: bool


class ScanListResponse(BaseModel):
    scans: List[ScanOut]
