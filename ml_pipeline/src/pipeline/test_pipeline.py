"""Évalue le modèle en Production sur un jeu de test."""
import os

import mlflow
import mlflow.sklearn
import pandas as pd
from dotenv import load_dotenv
from sklearn.metrics import classification_report, confusion_matrix, roc_auc_score
from sklearn.model_selection import train_test_split

from ml_pipeline.src.utils.data_loader import load_features, split_features_target

load_dotenv()

MLFLOW_URI = os.getenv("MLFLOW_TRACKING_URI_LOCAL", "http://localhost:5002")
MODEL_NAME = os.getenv("MLFLOW_MODEL_NAME", "churn-classifier")


def evaluate_production_model():
    mlflow.set_tracking_uri(MLFLOW_URI)

    print(f"Chargement du modèle '{MODEL_NAME}' en Production...")
    model = mlflow.sklearn.load_model(f"models:/{MODEL_NAME}@production")

    print("Chargement des données de test...")
    df = load_features()
    X, y = split_features_target(df)
    _, X_test, _, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)

    y_pred = model.predict(X_test)
    y_prob = model.predict_proba(X_test)[:, 1]

    auc = roc_auc_score(y_test, y_prob)

    print(f"\n{'='*50}")
    print(f"  AUC-ROC : {auc:.4f}")
    print(f"{'='*50}")
    print(classification_report(y_test, y_pred, target_names=["Retained", "Churned"]))
    print("Matrice de confusion :")
    print(confusion_matrix(y_test, y_pred))

    return {"auc": auc, "n_test": len(y_test)}


if __name__ == "__main__":
    evaluate_production_model()
