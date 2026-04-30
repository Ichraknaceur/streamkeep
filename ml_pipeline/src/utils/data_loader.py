import os

import pandas as pd
import sqlalchemy
from dotenv import load_dotenv

load_dotenv()


def get_engine() -> sqlalchemy.Engine:
    url = (
        f"postgresql://{os.getenv('POSTGRES_USER', 'streamkeep')}:"
        f"{os.getenv('POSTGRES_PASSWORD', 'streamkeep123')}@"
        f"{os.getenv('POSTGRES_HOST', 'localhost')}:"
        f"{os.getenv('POSTGRES_PORT', '5432')}/"
        f"{os.getenv('POSTGRES_DB', 'streamkeep')}"
    )
    return sqlalchemy.create_engine(url)


def load_features(engine: sqlalchemy.Engine | None = None) -> pd.DataFrame:
    if engine is None:
        engine = get_engine()

    query = """
        SELECT
            subscriber_id,
            watch_hours_30d,
            inactivity_days,
            plan_type,
            nb_profiles,
            payment_failures,
            content_diversity,
            support_tickets,
            churned
        FROM gold.subscriber_features
        WHERE churned IS NOT NULL
    """
    with engine.connect() as conn:
        df = pd.read_sql(query, conn)

    print(f"  {len(df):,} lignes chargées — churn rate : {df['churned'].mean()*100:.1f}%")
    return df


def split_features_target(df: pd.DataFrame):
    X = df.drop(columns=["churned", "subscriber_id"])
    y = df["churned"].astype(int)
    return X, y
