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
