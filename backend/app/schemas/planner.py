from typing import Literal

from pydantic import BaseModel, Field


class PlannerRequest(BaseModel):
    query: str = Field(max_length=500)
    top_k: int = Field(default=5, ge=1, le=20)


class PlannerPreferences(BaseModel):
    budget_npr: int | None = None
    duration_days: int | None = None
    style: list[str] = Field(default_factory=list)
    region: str | None = None
    activities: list[str] = Field(default_factory=list)
    month: int | None = None
    month_name: str | None = None


class PlannerResult(BaseModel):
    destination_id: int
    destination_name: str
    province: str
    district: str
    region: str | None = None
    category: str | None = None
    travel_type: str | None = None
    activities: list[str] = Field(default_factory=list)
    best_season: str | None = None
    estimated_budget_npr: int | None = None
    average_duration_days: int | None = None
    difficulty_level: str | None = None
    family_friendly: str | None = None
    average_rating: float | None = None
    review_count: int | None = None
    popularity_score: float | None = None
    description: str | None = None
    image_url: str | None = None
    score: float
    reasons: list[str] = Field(default_factory=list)


class PlannerResponse(BaseModel):
    query: str
    preferences: PlannerPreferences
    results: list[PlannerResult]
    message: str
    response_type: str
    model_version: str
    latency_ms: float
    log_id: int | None = None


class PlannerFeedbackRequest(BaseModel):
    log_id: int = Field(gt=0)
    feedback: Literal["helpful", "not_helpful"]


class PlannerFeedbackResponse(BaseModel):
    log_id: int
    feedback: str
    message: str


class PlannerAddToTripRequest(BaseModel):
    destination_id: int = Field(gt=0)


class PlannerAddToTripResponse(BaseModel):
    trip_id: int
    trip_title: str
    destination_id: int
    destination_name: str
    added: bool
    item_count: int
    message: str
