import pandas as pd
import sqlalchemy

from app.config import settings


def load_features_from_db() -> pd.DataFrame:
    engine = sqlalchemy.create_engine(settings.database_url)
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
        return pd.read_sql(query, conn)
