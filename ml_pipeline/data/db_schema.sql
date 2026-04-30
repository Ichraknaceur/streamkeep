-- StreamKeep Database Schema
-- Run on PostgreSQL 16+

CREATE SCHEMA IF NOT EXISTS bronze;
CREATE SCHEMA IF NOT EXISTS silver;
CREATE SCHEMA IF NOT EXISTS gold;

-- ─── Bronze Layer (raw) ──────────────────────────────────────────────────────

CREATE TABLE IF NOT EXISTS subscribers (
    subscriber_id   VARCHAR(50) PRIMARY KEY,
    email           VARCHAR(255) UNIQUE NOT NULL,
    plan_type       VARCHAR(20) NOT NULL CHECK (plan_type IN ('free', 'basic', 'premium')),
    nb_profiles     INTEGER DEFAULT 1,
    created_at      TIMESTAMP DEFAULT NOW(),
    cancelled_at    TIMESTAMP
);

CREATE TABLE IF NOT EXISTS bronze.user_events (
    event_id        UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    subscriber_id   VARCHAR(50) REFERENCES subscribers(subscriber_id),
    event_type      VARCHAR(50) NOT NULL,
    genre           VARCHAR(50),
    watch_duration_minutes FLOAT,
    device          VARCHAR(20),
    created_at      TIMESTAMP DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS bronze.payment_events (
    payment_id      UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    subscriber_id   VARCHAR(50) REFERENCES subscribers(subscriber_id),
    amount          NUMERIC(10, 2),
    status          VARCHAR(20) NOT NULL CHECK (status IN ('success', 'failed', 'refunded')),
    created_at      TIMESTAMP DEFAULT NOW()
);

-- ─── Silver Layer (enriched by Spark) ────────────────────────────────────────

CREATE TABLE IF NOT EXISTS silver.enriched_events (
    subscriber_id           VARCHAR(50),
    event_date              DATE,
    total_watch_minutes     FLOAT,
    session_count           INTEGER,
    distinct_genres         INTEGER,
    device_types            TEXT[],
    processed_at            TIMESTAMP DEFAULT NOW(),
    PRIMARY KEY (subscriber_id, event_date)
);

-- ─── Gold Layer (ML feature store) ───────────────────────────────────────────

CREATE TABLE IF NOT EXISTS gold.subscriber_features (
    subscriber_id       VARCHAR(50) PRIMARY KEY REFERENCES subscribers(subscriber_id),
    watch_hours_30d     FLOAT NOT NULL DEFAULT 0,
    inactivity_days     INTEGER NOT NULL DEFAULT 0,
    plan_type           VARCHAR(20) NOT NULL,
    nb_profiles         INTEGER NOT NULL DEFAULT 1,
    payment_failures    INTEGER NOT NULL DEFAULT 0,
    content_diversity   INTEGER NOT NULL DEFAULT 0,
    support_tickets     INTEGER NOT NULL DEFAULT 0,
    churned             BOOLEAN,
    computed_at         TIMESTAMP DEFAULT NOW()
);

-- ─── Predictions ─────────────────────────────────────────────────────────────

CREATE TABLE IF NOT EXISTS churn_predictions (
    prediction_id       UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    subscriber_id       VARCHAR(50) REFERENCES subscribers(subscriber_id),
    churn_probability   FLOAT NOT NULL,
    risk_level          VARCHAR(10) NOT NULL CHECK (risk_level IN ('low', 'medium', 'high')),
    model_version       VARCHAR(50),
    predicted_at        TIMESTAMP DEFAULT NOW()
);

-- ─── Feedback ────────────────────────────────────────────────────────────────

CREATE TABLE IF NOT EXISTS feedback (
    feedback_id         UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    subscriber_id       VARCHAR(50) REFERENCES subscribers(subscriber_id),
    campaign_id         VARCHAR(50),
    response            VARCHAR(20) CHECK (response IN ('accepted', 'rejected', 'ignored')),
    created_at          TIMESTAMP DEFAULT NOW()
);

-- ─── Indexes ─────────────────────────────────────────────────────────────────

CREATE INDEX IF NOT EXISTS idx_user_events_subscriber ON bronze.user_events(subscriber_id);
CREATE INDEX IF NOT EXISTS idx_user_events_created ON bronze.user_events(created_at);
CREATE INDEX IF NOT EXISTS idx_predictions_subscriber ON churn_predictions(subscriber_id);
CREATE INDEX IF NOT EXISTS idx_predictions_risk ON churn_predictions(risk_level);
CREATE INDEX IF NOT EXISTS idx_features_churned ON gold.subscriber_features(churned);
