"""
Génère 10 000 subscribers synthétiques et peuple la base PostgreSQL.
Usage : python scripts/seed_db.py
"""
import os
import sys
import uuid
from datetime import datetime, timedelta

import numpy as np
import pandas as pd
import sqlalchemy
from dotenv import load_dotenv

load_dotenv()

DB_URL = (
    f"postgresql://{os.getenv('POSTGRES_USER', 'streamkeep')}:"
    f"{os.getenv('POSTGRES_PASSWORD', 'streamkeep123')}@"
    f"{os.getenv('POSTGRES_HOST', 'localhost')}:"
    f"{os.getenv('POSTGRES_PORT', '5432')}/"
    f"{os.getenv('POSTGRES_DB', 'streamkeep')}"
)

N = 10_000
RNG = np.random.default_rng(42)


def generate_subscribers(n: int) -> pd.DataFrame:
    plan_types = RNG.choice(["free", "basic", "premium"], size=n, p=[0.30, 0.45, 0.25])
    created_days_ago = RNG.integers(30, 730, size=n)

    subscribers = pd.DataFrame({
        "subscriber_id": [f"sub_{str(uuid.uuid4())[:8]}" for _ in range(n)],
        "email": [f"user_{i}@streamkeep.io" for i in range(n)],
        "plan_type": plan_types,
        "nb_profiles": RNG.integers(1, 6, size=n),
        "created_at": [
            datetime.now() - timedelta(days=int(d)) for d in created_days_ago
        ],
    })
    return subscribers


def generate_features(subscribers: pd.DataFrame) -> pd.DataFrame:
    n = len(subscribers)
    plan_types = subscribers["plan_type"].values

    # Base watch hours selon le plan
    base_watch = np.where(plan_types == "premium", 60,
                 np.where(plan_types == "basic",   35, 15))
    watch_hours_30d = np.clip(
        base_watch + RNG.normal(0, 15, size=n), 0, 200
    ).round(1)

    inactivity_days = np.clip(
        np.where(plan_types == "free",    RNG.integers(0, 45, size=n),
        np.where(plan_types == "basic",   RNG.integers(0, 30, size=n),
                                           RNG.integers(0, 15, size=n))),
        0, 90
    ).astype(int)

    payment_failures = np.clip(
        np.where(plan_types == "free",    RNG.poisson(0.8, size=n),
        np.where(plan_types == "basic",   RNG.poisson(0.4, size=n),
                                           RNG.poisson(0.1, size=n))),
        0, 8
    ).astype(int)

    content_diversity = np.clip(
        np.where(plan_types == "premium", RNG.integers(6, 15, size=n),
        np.where(plan_types == "basic",   RNG.integers(3, 10, size=n),
                                           RNG.integers(1, 6, size=n))),
        1, 20
    ).astype(int)

    support_tickets = np.clip(RNG.poisson(0.3, size=n), 0, 8).astype(int)

    # Calcul probabilité de churn
    churn_logit = (
        -2.0
        + 0.05 * inactivity_days
        - 0.03 * watch_hours_30d
        + 0.8  * payment_failures
        - 0.1  * content_diversity
        + 0.5  * support_tickets
        + np.where(plan_types == "free",    0.9, 0)
        + np.where(plan_types == "basic",   0.3, 0)
        + RNG.normal(0, 0.5, size=n)  # bruit
    )
    churn_prob = 1 / (1 + np.exp(-churn_logit))
    churned = (RNG.random(n) < churn_prob).astype(bool)

    return pd.DataFrame({
        "subscriber_id": subscribers["subscriber_id"].values,
        "watch_hours_30d": watch_hours_30d,
        "inactivity_days": inactivity_days,
        "plan_type": plan_types,
        "nb_profiles": subscribers["nb_profiles"].values,
        "payment_failures": payment_failures,
        "content_diversity": content_diversity,
        "support_tickets": support_tickets,
        "churned": churned,
        "computed_at": datetime.now(),
    })


def main():
    print(f"Connexion à {DB_URL.split('@')[1]}...")
    engine = sqlalchemy.create_engine(DB_URL)

    print(f"Génération de {N:,} subscribers...")
    subscribers = generate_subscribers(N)
    features = generate_features(subscribers)

    churn_rate = features["churned"].mean() * 100
    print(f"  Taux de churn simulé : {churn_rate:.1f}%")
    print(f"  Plan free : {(subscribers['plan_type'] == 'free').sum():,}")
    print(f"  Plan basic : {(subscribers['plan_type'] == 'basic').sum():,}")
    print(f"  Plan premium : {(subscribers['plan_type'] == 'premium').sum():,}")

    with engine.begin() as conn:
        # Vider les tables existantes pour éviter les doublons
        conn.execute(sqlalchemy.text("TRUNCATE TABLE gold.subscriber_features, subscribers CASCADE"))

    print("Insertion dans subscribers...")
    subscribers.to_sql("subscribers", engine, if_exists="append", index=False)

    print("Insertion dans gold.subscriber_features...")
    features.to_sql(
        "subscriber_features",
        engine,
        schema="gold",
        if_exists="append",
        index=False,
    )

    print(f"\n✅  Seed terminé — {N:,} subscribers insérés.")


if __name__ == "__main__":
    main()
