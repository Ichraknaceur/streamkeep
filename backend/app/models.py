from datetime import datetime

import mlflow
from fastapi import APIRouter
from pydantic import BaseModel

from app.config import settings

router = APIRouter(prefix="/api/v1", tags=["Models"])


class ModelVersion(BaseModel):
    version: str
    aliases: list[str]
    run_id: str | None
    auc: float | None
    f1: float | None
    created_at: datetime | None
    is_production: bool


class ModelsResponse(BaseModel):
    model_name: str
    versions: list[ModelVersion]


@router.get("/models", response_model=ModelsResponse)
def list_models():
    mlflow.set_tracking_uri(settings.MLFLOW_TRACKING_URI)
    client = mlflow.MlflowClient()

    try:
        versions = client.search_model_versions(f"name='{settings.MLFLOW_MODEL_NAME}'")
    except Exception:
        return ModelsResponse(model_name=settings.MLFLOW_MODEL_NAME, versions=[])

    result = []
    for v in sorted(versions, key=lambda x: int(x.version), reverse=True):
        auc, f1 = None, None
        if v.run_id:
            try:
                run = client.get_run(v.run_id)
                auc = run.data.metrics.get("auc")
                f1 = run.data.metrics.get("f1")
            except Exception:
                pass

        aliases = v.aliases if hasattr(v, "aliases") else []
        result.append(ModelVersion(
            version=v.version,
            aliases=aliases,
            run_id=v.run_id,
            auc=auc,
            f1=f1,
            created_at=datetime.fromtimestamp(v.creation_timestamp / 1000) if v.creation_timestamp else None,
            is_production="production" in aliases,
        ))

    return ModelsResponse(model_name=settings.MLFLOW_MODEL_NAME, versions=result)
