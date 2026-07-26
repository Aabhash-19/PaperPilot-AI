from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional

class SensorReadingInput(BaseModel):
    transition_id: str = Field(..., example="TR_0001")
    timestamp: str
    basis_weight: float
    stock_flow: float
    filler_flow: float
    steam_pressure: float
    speed: float
    moisture: float
    ash: float
    caliper: float
    current_grade: Optional[str] = "Grade_60GSM"
    target_grade: Optional[str] = "Grade_80GSM"
    data_stale: Optional[bool] = False
    sensor_fault: Optional[bool] = False

class PredictRequest(BaseModel):
    current_state: SensorReadingInput
    recent_history: Optional[List[SensorReadingInput]] = []

class ForecastRequest(BaseModel):
    current_state: SensorReadingInput
    recent_history: Optional[List[SensorReadingInput]] = []

class RecommendRequest(BaseModel):
    current_state: SensorReadingInput
    recent_history: Optional[List[SensorReadingInput]] = []

class OperatorFeedbackInput(BaseModel):
    recommendation_id: str
    decision: str # Accept, Reject, Modify, Already Performed, Not Safe, Not Relevant
    modified_action: Optional[Dict[str, Any]] = None
    rejection_reason: Optional[str] = None
    observed_result: Optional[str] = None

class ActionItem(BaseModel):
    variable: str
    current: Any
    recommended: Any
    unit: str
    safe_range: str
    action_type: str
    reason: str

class RecommendationResponse(BaseModel):
    recommendation_id: str
    status: str
    actions: List[ActionItem]
    risk_before: float
    risk_after: float
    stab_time_before_min: float
    stab_time_after_min: float
    confidence: float
    evidence_summary: Optional[str] = None
    sources: Optional[List[str]] = []
    explanation: Optional[Dict[str, Any]] = None
