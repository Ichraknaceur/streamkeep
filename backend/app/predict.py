import httpx
import mlflow
import pandas as pd
from fastapi import APIRouter, HTTPException

from app.config import settings
from app.schemas import (
    BatchPredictionRequest,
    BatchPredictionResponse,
    PredictionResponse,
    SubscriberFeatures,
)

router = APIRouter(tags=["Prediction"])

_model = None


def _get_model():
    global _model
    if _model is None:
        mlflow.set_tracking_uri(settings.MLFLOW_TRACKING_URI)
        client = mlflow.MlflowClient()
        latest = client.get_latest_versions(settings.MLFLOW_MODEL_NAME, stages=["Production"])
        if not latest:
            raise HTTPException(status_code=503, detail="No production model available")
        _model = mlflow.sklearn.load_model(f"models:/{settings.MLFLOW_MODEL_NAME}/Production")
    return _model


def _risk_level(prob: float) -> str:
    if prob >= 0.75:
        return "high"
    if prob >= 0.45:
        return "medium"
    return "low"


def _predict_df(df: pd.DataFrame) -> list[dict]:
    model = _get_model()
    probs = model.predict_proba(df)[:, 1]
    return [
        {
            "churn_probability": float(p),
            "churn_prediction": bool(p >= 0.5),
            "risk_level": _risk_level(p),
        }
        for p in probs
    ]


@router.post("/predict", response_model=PredictionResponse)
async def predict_single(subscriber: SubscriberFeatures):
    df = pd.DataFrame([subscriber.model_dump(exclude={"subscriber_id"})])
    result = _predict_df(df)[0]

    if result["risk_level"] == "high":
        await _trigger_n8n_webhook(subscriber.subscriber_id, result["churn_probability"])

    return PredictionResponse(subscriber_id=subscriber.subscriber_id, **result)


@router.post("/predict/batch", response_model=BatchPredictionResponse)
async def predict_batch(request: BatchPredictionRequest):
    records = [s.model_dump(exclude={"subscriber_id"}) for s in request.subscribers]
    df = pd.DataFrame(records)
    results = _predict_df(df)

    predictions = [
        PredictionResponse(subscriber_id=s.subscriber_id, **r)
        for s, r in zip(request.subscribers, results)
    ]
    return BatchPredictionResponse(predictions=predictions, total=len(predictions))


async def _trigger_n8n_webhook(subscriber_id: str, score: float):
    try:
        async with httpx.AsyncClient(timeout=5.0) as client:
            await client.post(
                f"{settings.N8N_URL}/webhook/churn-alert",
                json={"subscriber_id": subscriber_id, "churn_probability": score},
                headers={"Authorization": f"Bearer {settings.N8N_WEBHOOK_TOKEN}"},
            )
    except Exception:
        pass
