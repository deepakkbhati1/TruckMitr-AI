from pydantic import BaseModel, Field
from typing import List, Optional
from enum import Enum

class FuelType(str, Enum):
    DIESEL = "Diesel"
    PETROL = "Petrol"
    CNG = "CNG"
    ELECTRIC = "Electric"

class BodyType(str, Enum):
    OPEN_BODY = "Open Body"
    CONTAINER = "Container"
    TANKER = "Tanker"
    TIPPER = "Tipper"
    TRAILER = "Trailer"

class TruckDetails(BaseModel):
    brand: str = Field(..., example="Tata")
    model: str = Field(..., example="LPT 1613")
    year: int = Field(..., ge=1990, le=2026)
    km_driven: int = Field(..., ge=0)
    owner_count: int = Field(..., ge=1)
    fuel_type: FuelType
    body_type: BodyType
    location: str = Field(..., example="Mumbai")
    accident_history: bool = False

class ImageAnalysis(BaseModel):
    damage_score: int
    image_quality_score: int
    damage_summary: List[str]

class ConditionInfo(BaseModel):
    condition_score: int
    condition_label: str

class ValuationInfo(BaseModel):
    fair_market_value: int
    quick_sale_price: int
    min_price: int
    max_price: int
    price_range: str

class ConfidenceInfo(BaseModel):
    confidence_score: int

class ValuationResponse(BaseModel):
    session_id: str
    truck_info: dict
    image_analysis: dict
    condition: ConditionInfo
    valuation: ValuationInfo
    confidence: ConfidenceInfo

class FeedbackRequest(BaseModel):
    session_id: str
    expert_score: int # 0-100
    comments: Optional[str] = None
