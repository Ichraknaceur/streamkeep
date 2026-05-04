from datetime import datetime

from pydantic import BaseModel, Field


class SubscriberFeatures(BaseModel):
    subscriber_id: str
    watch_hours_30d: float = Field(..., ge=0)
    inactivity_days: int = Field(..., ge=0)
    plan_type: str = Field(..., pattern="^(free|basic|premium)$")
    nb_profiles: int = Field(..., ge=1, le=5)
    payment_failures: int = Field(..., ge=0)
    content_diversity: int = Field(..., ge=0)
    support_tickets: int = Field(..., ge=0)


class PredictionResponse(BaseModel):
    subscriber_id: str
    churn_probability: float
    churn_prediction: bool
    risk_level: str  # low / medium / high


class BatchPredictionRequest(BaseModel):
    subscribers: list[SubscriberFeatures]


class BatchPredictionResponse(BaseModel):
    predictions: list[PredictionResponse]
    total: int


class TrainingResponse(BaseModel):
    run_id: str
    auc: float
    f1: float
    status: str


# ─── Subscribers ─────────────────────────────────────────────────────────────

class SubscriberSummary(BaseModel):
    subscriber_id: str
    plan_type: str
    watch_hours_30d: float
    inactivity_days: int
    payment_failures: int
    churned: bool | None
    churn_probability: float | None
    risk_level: str | None
    predicted_at: datetime | None


class SubscriberDetail(BaseModel):
    subscriber_id: str
    plan_type: str
    watch_hours_30d: float
    inactivity_days: int
    nb_profiles: int
    payment_failures: int
    content_diversity: int
    support_tickets: int
    churned: bool | None
    computed_at: datetime | None
    churn_probability: float | None
    risk_level: str | None
    predicted_at: datetime | None


class SubscribersResponse(BaseModel):
    subscribers: list[SubscriberSummary]
    total: int
    page: int
    page_size: int


# ─── Stats ───────────────────────────────────────────────────────────────────

class PlanDistribution(BaseModel):
    free: int
    basic: int
    premium: int


class StatsResponse(BaseModel):
    total_subscribers: int
    churn_rate: float
    predicted_count: int
    high_risk: int
    medium_risk: int
    low_risk: int
    plan_distribution: PlanDistribution
