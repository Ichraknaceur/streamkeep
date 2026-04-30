from sklearn.ensemble import GradientBoostingClassifier, RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline

from ml_pipeline.src.pipeline.preprocess import build_preprocessor

MODELS = {
    "logistic_regression": LogisticRegression(max_iter=1000, random_state=42),
    "random_forest": RandomForestClassifier(n_estimators=200, max_depth=8, random_state=42, n_jobs=-1),
    "gradient_boosting": GradientBoostingClassifier(n_estimators=200, max_depth=4, learning_rate=0.05, random_state=42),
}


def build_pipeline(model_name: str = "gradient_boosting") -> Pipeline:
    if model_name not in MODELS:
        raise ValueError(f"Model '{model_name}' inconnu. Choix : {list(MODELS)}")
    return Pipeline(
        steps=[
            ("preprocessor", build_preprocessor()),
            ("classifier", MODELS[model_name]),
        ]
    )
