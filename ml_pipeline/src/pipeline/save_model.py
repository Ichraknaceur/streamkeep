"""Télécharge le modèle Production depuis MLflow et le sauvegarde en local (.pkl)."""
import os
import pickle
from pathlib import Path

import mlflow
import mlflow.sklearn
from dotenv import load_dotenv

load_dotenv()

MLFLOW_URI = os.getenv("MLFLOW_TRACKING_URI_LOCAL", "http://localhost:5002")
MODEL_NAME = os.getenv("MLFLOW_MODEL_NAME", "churn-classifier")
ARTIFACTS_DIR = Path(__file__).resolve().parents[3] / "artifacts"


def save_production_model(output_path: Path | None = None) -> Path:
    mlflow.set_tracking_uri(MLFLOW_URI)

    output_path = output_path or ARTIFACTS_DIR / "churn_pipeline.pkl"
    output_path.parent.mkdir(parents=True, exist_ok=True)

    print(f"Téléchargement du modèle '{MODEL_NAME}' Production...")
    model = mlflow.sklearn.load_model(f"models:/{MODEL_NAME}@production")

    with open(output_path, "wb") as f:
        pickle.dump(model, f)

    print(f"✅  Modèle sauvegardé → {output_path}")
    return output_path


if __name__ == "__main__":
    save_production_model()
