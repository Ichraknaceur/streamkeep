from typing import Literal

import sqlalchemy
from fastapi import APIRouter, HTTPException, Query

from app.config import settings
from app.schemas import (
    StatsResponse,
    SubscriberDetail,
    SubscribersResponse,
    PlanDistribution,
)

router = APIRouter(prefix="/api/v1", tags=["Subscribers"])

_engine: sqlalchemy.Engine | None = None


def _get_engine() -> sqlalchemy.Engine:
    global _engine
    if _engine is None:
        _engine = sqlalchemy.create_engine(settings.database_url)
    return _engine


_LATEST_PREDICTION = """
    SELECT DISTINCT ON (subscriber_id)
        subscriber_id, churn_probability, risk_level, predicted_at
    FROM churn_predictions
    ORDER BY subscriber_id, predicted_at DESC
"""

_BASE_SELECT = f"""
    SELECT
        sf.subscriber_id,
        sf.plan_type,
        sf.watch_hours_30d,
        sf.inactivity_days,
        sf.nb_profiles,
        sf.payment_failures,
        sf.content_diversity,
        sf.support_tickets,
        sf.churned,
        sf.computed_at,
        cp.churn_probability,
        cp.risk_level,
        cp.predicted_at
    FROM gold.subscriber_features sf
    LEFT JOIN ({_LATEST_PREDICTION}) cp USING (subscriber_id)
"""


@router.get("/subscribers", response_model=SubscribersResponse)
def list_subscribers(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    plan_type: str | None = Query(None, pattern="^(free|basic|premium)$"),
    risk_level: str | None = Query(None, pattern="^(low|medium|high)$"),
    churned: bool | None = Query(None),
    search: str | None = Query(None, description="Filtre par subscriber_id (préfixe)"),
):
    engine = _get_engine()

    conditions = []
    params: dict = {}

    if plan_type:
        conditions.append("sf.plan_type = :plan_type")
        params["plan_type"] = plan_type
    if risk_level:
        conditions.append("cp.risk_level = :risk_level")
        params["risk_level"] = risk_level
    if churned is not None:
        conditions.append("sf.churned = :churned")
        params["churned"] = churned
    if search:
        conditions.append("sf.subscriber_id ILIKE :search")
        params["search"] = f"{search}%"

    where = f"WHERE {' AND '.join(conditions)}" if conditions else ""

    count_query = f"SELECT COUNT(*) FROM gold.subscriber_features sf LEFT JOIN ({_LATEST_PREDICTION}) cp USING (subscriber_id) {where}"
    data_query = f"{_BASE_SELECT} {where} ORDER BY cp.churn_probability DESC NULLS LAST LIMIT :limit OFFSET :offset"

    params["limit"] = page_size
    params["offset"] = (page - 1) * page_size

    with engine.connect() as conn:
        total = conn.execute(sqlalchemy.text(count_query), params).scalar()
        rows = conn.execute(sqlalchemy.text(data_query), params).mappings().all()

    return SubscribersResponse(
        subscribers=[dict(r) for r in rows],
        total=total,
        page=page,
        page_size=page_size,
    )


@router.get("/subscribers/{subscriber_id}", response_model=SubscriberDetail)
def get_subscriber(subscriber_id: str):
    engine = _get_engine()
    query = f"{_BASE_SELECT} WHERE sf.subscriber_id = :subscriber_id"

    with engine.connect() as conn:
        row = conn.execute(
            sqlalchemy.text(query), {"subscriber_id": subscriber_id}
        ).mappings().first()

    if row is None:
        raise HTTPException(status_code=404, detail="Subscriber not found")

    return dict(row)


@router.get("/stats", response_model=StatsResponse)
def get_stats():
    engine = _get_engine()

    with engine.connect() as conn:
        totals = conn.execute(sqlalchemy.text("""
            SELECT
                COUNT(*)                                    AS total_subscribers,
                ROUND(AVG(churned::int)::numeric, 4)        AS churn_rate,
                SUM(CASE WHEN plan_type = 'free'    THEN 1 ELSE 0 END) AS free_count,
                SUM(CASE WHEN plan_type = 'basic'   THEN 1 ELSE 0 END) AS basic_count,
                SUM(CASE WHEN plan_type = 'premium' THEN 1 ELSE 0 END) AS premium_count
            FROM gold.subscriber_features
        """)).mappings().first()

        risk_counts = conn.execute(sqlalchemy.text(f"""
            SELECT
                COUNT(*)                                                              AS predicted_count,
                COALESCE(SUM(CASE WHEN cp.risk_level = 'high'   THEN 1 ELSE 0 END), 0) AS high_risk,
                COALESCE(SUM(CASE WHEN cp.risk_level = 'medium' THEN 1 ELSE 0 END), 0) AS medium_risk,
                COALESCE(SUM(CASE WHEN cp.risk_level = 'low'    THEN 1 ELSE 0 END), 0) AS low_risk
            FROM ({_LATEST_PREDICTION}) cp
        """)).mappings().first()

    return StatsResponse(
        total_subscribers=totals["total_subscribers"],
        churn_rate=float(totals["churn_rate"] or 0),
        predicted_count=risk_counts["predicted_count"],
        high_risk=risk_counts["high_risk"],
        medium_risk=risk_counts["medium_risk"],
        low_risk=risk_counts["low_risk"],
        plan_distribution=PlanDistribution(
            free=totals["free_count"],
            basic=totals["basic_count"],
            premium=totals["premium_count"],
        ),
    )
