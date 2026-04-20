from datetime import datetime
from typing import Any

from pydantic import BaseModel, EmailStr, Field


class FrictionRequest(BaseModel):
    active_clients: int = Field(ge=0, le=500)
    documents_per_client: int = Field(ge=1, le=100)
    followup_emails_per_client: int = Field(ge=0, le=20)
    request_method: str
    missing_doc_visibility: str
    confirmation_when_received: str
    email_threads_per_client: str
    incorrect_files_frequency: str
    status_update_requests: str
    single_place_visibility: str


class FrictionResponse(BaseModel):
    result_segment: str
    result_score: float
    raw_points: int
    monthly_burden: int
    baseline_burden: int
    multipliers: dict[str, float]
    highlights: list[str]
    friction_breakdown: dict[str, int]


class LeadCreate(BaseModel):
    email: EmailStr
    first_name: str = ""
    result_segment: str = ""
    result_score: float | None = None
    result_payload: dict[str, Any] = Field(default_factory=dict)


class LeadResponse(BaseModel):
    success: bool
    error: str | None = None
