import httpx
import mlflow
import pandas as pd
import sqlalchemy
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
_engine: sqlalchemy.Engine | None = None


def _get_model():
    global _model
    if _model is None:
        mlflow.set_tracking_uri(settings.MLFLOW_TRACKING_URI)
        try:
            _model = mlflow.sklearn.load_model(f"models:/{settings.MLFLOW_MODEL_NAME}@production")
        except Exception:
            try:
                _model = mlflow.sklearn.load_model(f"models:/{settings.MLFLOW_MODEL_NAME}/Production")
            except Exception:
                raise HTTPException(status_code=503, detail="No production model available")
    return _model


def _get_engine() -> sqlalchemy.Engine:
    global _engine
    if _engine is None:
        _engine = sqlalchemy.create_engine(settings.database_url)
    return _engine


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


def _save_predictions(predictions: list[PredictionResponse]) -> None:
    rows = [
        {
            "subscriber_id": p.subscriber_id,
            "churn_probability": p.churn_probability,
            "risk_level": p.risk_level,
            "model_version": settings.MLFLOW_MODEL_NAME,
        }
        for p in predictions
    ]
    with _get_engine().begin() as conn:
        conn.execute(
            sqlalchemy.text("""
                INSERT INTO churn_predictions (subscriber_id, churn_probability, risk_level, model_version)
                VALUES (:subscriber_id, :churn_probability, :risk_level, :model_version)
            """),
            rows,
        )


@router.post("/predict", response_model=PredictionResponse)
async def predict_single(subscriber: SubscriberFeatures):
    df = pd.DataFrame([subscriber.model_dump(exclude={"subscriber_id"})])
    result = _predict_df(df)[0]
    response = PredictionResponse(subscriber_id=subscriber.subscriber_id, **result)

    _save_predictions([response])

    if result["risk_level"] == "high":
        await _trigger_n8n_webhook(subscriber.subscriber_id, result["churn_probability"])

    return response


@router.post("/predict/batch", response_model=BatchPredictionResponse)
async def predict_batch(request: BatchPredictionRequest):
    records = [s.model_dump(exclude={"subscriber_id"}) for s in request.subscribers]
    df = pd.DataFrame(records)
    results = _predict_df(df)

    predictions = [
        PredictionResponse(subscriber_id=s.subscriber_id, **r)
        for s, r in zip(request.subscribers, results)
    ]

    _save_predictions(predictions)

    return BatchPredictionResponse(predictions=predictions, total=len(predictions))


@router.post("/predict/all")
def predict_all():
    """Score tous les subscribers de la DB en batch et sauvegarde les résultats."""
    engine = _get_engine()

    with engine.connect() as conn:
        rows = conn.execute(sqlalchemy.text("""
            SELECT subscriber_id, watch_hours_30d, inactivity_days, plan_type,
                   nb_profiles, payment_failures, content_diversity, support_tickets
            FROM gold.subscriber_features
            WHERE churned IS NOT NULL
        """)).mappings().all()

    if not rows:
        return {"scored": 0, "message": "No subscribers found in DB"}

    df = pd.DataFrame([dict(r) for r in rows])
    subscriber_ids = df["subscriber_id"].tolist()
    features_df = df.drop(columns=["subscriber_id"])

    results = _predict_df(features_df)
    predictions = [
        PredictionResponse(subscriber_id=sid, **r)
        for sid, r in zip(subscriber_ids, results)
    ]

    _save_predictions(predictions)

    high = sum(1 for p in predictions if p.risk_level == "high")
    medium = sum(1 for p in predictions if p.risk_level == "medium")
    low = sum(1 for p in predictions if p.risk_level == "low")

    return {
        "scored": len(predictions),
        "high_risk": high,
        "medium_risk": medium,
        "low_risk": low,
    }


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
