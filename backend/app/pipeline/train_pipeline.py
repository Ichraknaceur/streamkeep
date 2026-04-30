import mlflow
import mlflow.sklearn
import pandas as pd
from sklearn.metrics import f1_score, roc_auc_score
from sklearn.model_selection import train_test_split

from app.config import settings
from app.pipeline.build_pipeline import build_pipeline
from app.utils import load_features_from_db


def run_training() -> dict:
    mlflow.set_tracking_uri(settings.MLFLOW_TRACKING_URI)
    mlflow.set_experiment("streamkeep-churn")

    df = load_features_from_db()
    X = df.drop(columns=["churned", "subscriber_id"])
    y = df["churned"]

    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)

    with mlflow.start_run() as run:
        pipeline = build_pipeline()
        pipeline.fit(X_train, y_train)

        y_pred = pipeline.predict(X_test)
        y_prob = pipeline.predict_proba(X_test)[:, 1]

        auc = roc_auc_score(y_test, y_prob)
        f1 = f1_score(y_test, y_pred)

        mlflow.log_params(pipeline.named_steps["classifier"].get_params())
        mlflow.log_metrics({"auc": auc, "f1": f1})
        mlflow.sklearn.log_model(
            pipeline,
            artifact_path="model",
            registered_model_name=settings.MLFLOW_MODEL_NAME,
        )

        if auc >= 0.80:
            client = mlflow.MlflowClient()
            versions = client.search_model_versions(f"name='{settings.MLFLOW_MODEL_NAME}'")
            if versions:
                best_version = max(versions, key=lambda v: int(v.version))
                try:
                    client.delete_registered_model_alias(settings.MLFLOW_MODEL_NAME, "production")
                except Exception:
                    pass
                client.set_registered_model_alias(settings.MLFLOW_MODEL_NAME, "production", best_version.version)

        return {"run_id": run.info.run_id, "auc": auc, "f1": f1, "status": "completed"}
