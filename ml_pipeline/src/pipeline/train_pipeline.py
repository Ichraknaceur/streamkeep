"""
Lance l'entraînement de tous les modèles, logue dans MLflow,
et promeut le meilleur en Production.

Usage :
    python -m ml_pipeline.src.pipeline.train_pipeline
"""
import os

import mlflow
import mlflow.sklearn
import numpy as np
from dotenv import load_dotenv
from sklearn.metrics import (
    classification_report,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)
from sklearn.model_selection import StratifiedKFold, cross_val_score, train_test_split

from ml_pipeline.src.pipeline.build_pipeline import MODELS, build_pipeline
from ml_pipeline.src.utils.data_loader import load_features, split_features_target

load_dotenv()

MLFLOW_URI = os.getenv("MLFLOW_TRACKING_URI_LOCAL", "http://localhost:5002")
EXPERIMENT = os.getenv("MLFLOW_EXPERIMENT_NAME", "streamkeep-churn")
MODEL_NAME = os.getenv("MLFLOW_MODEL_NAME", "churn-classifier")
AUC_THRESHOLD = 0.80


def evaluate(pipeline, X_test, y_test) -> dict:
    y_pred = pipeline.predict(X_test)
    y_prob = pipeline.predict_proba(X_test)[:, 1]
    return {
        "auc":       round(roc_auc_score(y_test, y_prob), 4),
        "f1":        round(f1_score(y_test, y_pred), 4),
        "precision": round(precision_score(y_test, y_pred), 4),
        "recall":    round(recall_score(y_test, y_pred), 4),
    }


def run_training(model_name: str | None = None) -> dict:
    mlflow.set_tracking_uri(MLFLOW_URI)
    mlflow.set_experiment(EXPERIMENT)

    print("Chargement des données...")
    df = load_features()
    X, y = split_features_target(df)
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )

    models_to_run = [model_name] if model_name else list(MODELS.keys())
    best_run = {"auc": 0, "run_id": None, "model_name": None, "metrics": {}}

    for name in models_to_run:
        print(f"\nEntraînement : {name}...")
        pipeline = build_pipeline(name)

        # Cross-validation (3 folds pour aller vite)
        cv_scores = cross_val_score(
            pipeline, X_train, y_train,
            cv=StratifiedKFold(n_splits=3, shuffle=True, random_state=42),
            scoring="roc_auc", n_jobs=-1,
        )

        with mlflow.start_run(run_name=name) as run:
            pipeline.fit(X_train, y_train)
            metrics = evaluate(pipeline, X_test, y_test)
            metrics["cv_auc_mean"] = round(cv_scores.mean(), 4)
            metrics["cv_auc_std"]  = round(cv_scores.std(), 4)

            # Log params + metrics
            mlflow.log_params({"model": name, **pipeline.named_steps["classifier"].get_params()})
            mlflow.log_metrics(metrics)

            # Log le modèle
            mlflow.sklearn.log_model(
                pipeline,
                artifact_path="model",
                registered_model_name=MODEL_NAME,
                input_example=X_test.head(3),
            )

            print(f"  AUC={metrics['auc']}  F1={metrics['f1']}  CV={metrics['cv_auc_mean']}±{metrics['cv_auc_std']}")

            if metrics["auc"] > best_run["auc"]:
                best_run = {
                    "auc":        metrics["auc"],
                    "run_id":     run.info.run_id,
                    "model_name": name,
                    "metrics":    metrics,
                }

    # Promote le meilleur en Production si AUC >= seuil
    client = mlflow.MlflowClient()
    versions = client.search_model_versions(f"name='{MODEL_NAME}'")

    if best_run["auc"] >= AUC_THRESHOLD and versions:
        best_version = max(versions, key=lambda v: int(v.version))
        # Retire l'alias 'production' des versions précédentes
        for v in versions:
            try:
                client.delete_registered_model_alias(MODEL_NAME, "production")
            except Exception:
                pass
            break
        client.set_registered_model_alias(MODEL_NAME, "production", best_version.version)
        print(f"\n✅  Modèle '{best_run['model_name']}' promu en Production (AUC={best_run['auc']})")
    else:
        print(f"\n⚠️  AUC={best_run['auc']} < seuil={AUC_THRESHOLD} — pas de promotion automatique")

    return {
        "run_id":     best_run["run_id"],
        "model_name": best_run["model_name"],
        **best_run["metrics"],
        "status": "completed",
    }


if __name__ == "__main__":
    result = run_training()
    print(f"\nRésultat final : {result}")
