# StreamKeep — Architecture Decision Records

## 1. System Overview

StreamKeep is built around three core concerns:
1. **Real-time churn prediction** — scoring subscribers as they interact with the platform
2. **Proactive retention** — automated workflows triggered by churn risk scores
3. **Operational intelligence** — a chatbot + dashboard for customer success teams

---

## 2. Data Flow

```
User Activity Events (watch, pause, cancel...)
        │
        ▼
┌───────────────┐
│ Kafka Producer │  ← simulates or receives real platform events
└───────┬───────┘
        │  topic: user-events
        ▼
┌─────────────────────┐
│ Spark Structured     │  ← consumes, enriches, writes to silver layer
│ Streaming Consumer   │
└──────────┬──────────┘
           │  writes to
           ▼
┌──────────────────┐
│   PostgreSQL DB   │  ← silver table: enriched_events
└──────────┬───────┘
           │
    ┌──────┴──────┐
    │             │
    ▼             ▼
┌────────┐  ┌───────────────────┐
│Backend │  │  Airflow DAG       │
│FastAPI │  │  (weekly retrain)  │
└───┬────┘  └────────┬──────────┘
    │                │
    │         ┌──────▼──────┐
    │         │   MLflow     │  ← experiment tracking + model registry
    │         └──────┬───────┘
    │                │  promotes model
    ▼                ▼
┌─────────────────────────┐
│    Churn Prediction      │  ← /predict endpoint
│    (sklearn pipeline)    │
└──────────┬──────────────┘
           │  risk_score
           ▼
┌──────────────────┐     ┌─────────────┐
│  n8n Workflows   │     │  Frontend   │
│  (email alerts)  │     │  Dashboard  │
└──────────────────┘     └─────────────┘
```

---

## 3. Component Decisions

### 3.1 Backend — FastAPI
- **Why FastAPI**: async-native, auto-generated OpenAPI docs, Pydantic validation
- **Key endpoints**:
  - `POST /predict` — single or batch subscriber churn prediction
  - `POST /train` — trigger model retraining
  - `GET /health` — liveness probe
  - `GET /metrics` — Prometheus scraping endpoint
- **OpenTelemetry**: distributed tracing on all endpoints, exported to Tempo

### 3.2 ML Pipeline — scikit-learn + MLflow
- **Pipeline**: `ColumnTransformer` → `StandardScaler` + `OneHotEncoder` → `GradientBoostingClassifier`
- **Features**:
  - `watch_hours_30d` — total watch hours last 30 days
  - `inactivity_days` — days since last session
  - `plan_type` — free / basic / premium
  - `nb_profiles` — number of active profiles
  - `payment_failures` — failed payments last 90 days
  - `content_diversity` — distinct genres watched
  - `support_tickets` — support contacts last 6 months
- **MLflow tracking**: every run logs params, metrics (AUC, F1, precision, recall), and the fitted pipeline artifact
- **Model registry**: `Staging` → `Production` promotion via Airflow DAG after threshold check

### 3.3 Streaming — Kafka + Spark
- **Kafka topic** `user-events`: raw activity events (JSON)
- **Spark Structured Streaming**: 
  - Reads from Kafka
  - Enriches with subscriber profile from PostgreSQL (broadcast join)
  - Writes to `silver.enriched_events` table
  - Windowed aggregations (30-day rolling features) written to `gold.subscriber_features`
- **Why Spark**: scalable stateful stream processing; window operations are first-class

### 3.4 Chatbot — Hybrid RAG + SQL
- **Router LLM**: classifies query as `sql` or `rag`
- **SQL path**: NL → SQL via few-shot prompting → execute on PostgreSQL → synthesize answer
- **RAG path**: embed query → ChromaDB similarity search → LangChain chain → answer
- **Knowledge base**: subscriber FAQs, content catalogue, plan details, troubleshooting guides
- **LLM**: Claude API (claude-sonnet-4-6) for generation; Google Vertex AI embeddings

### 3.5 Orchestration — Airflow
- **`retrain_dag.py`**: weekly DAG — extract features → train → evaluate → promote model if AUC > 0.80 → notify Slack
- **`data_pipeline_dag.py`**: daily DAG — refresh PostgreSQL aggregates → update ChromaDB index

### 3.6 Automation — n8n
- **`notify-churn-email.json`**: webhook triggered by backend when `risk_score > 0.75` → send personalized retention email
- **`register-feedback.json`**: customer responds to email → feedback stored in DB → model retraining signal

---

## 4. Infrastructure

### 4.1 Kubernetes — Helm + ArgoCD (GitOps)

```
GitHub repo (helm/streamkeep/)
        │
        │  ArgoCD watches for changes
        ▼
┌──────────────────────────────────────┐
│        GKE Cluster                   │
│                                      │
│  ┌────────────────────────────────┐  │
│  │  Namespace: streamkeep-prod    │  │
│  │  - backend (2 replicas + HPA)  │  │
│  │  - frontend (2 replicas + HPA) │  │
│  │  - chatbot (1 replica)         │  │
│  │  - n8n (1 replica + PVC)       │  │
│  │  - Ingress (Nginx + TLS)       │  │
│  └────────────────────────────────┘  │
│                                      │
│  ┌─────────────────────────────────┐ │
│  │  Namespace: streamkeep-staging  │ │
│  └─────────────────────────────────┘ │
│                                      │
│  ┌──────────────────────────────┐    │
│  │  Namespace: streamkeep-dev   │    │
│  └──────────────────────────────┘    │
└──────────────────────────────────────┘
```

**Enterprise patterns used:**
- **Helm charts** with per-environment `values-{env}.yaml` overrides
- **Ingress + TLS**: single entry point via Nginx Ingress Controller + cert-manager (Let's Encrypt)
- **HPA**: auto-scale backend & frontend on CPU > 70%
- **NetworkPolicy**: deny all ingress by default, whitelist pod-to-pod communication
- **Sealed Secrets**: secrets encrypted in git, decrypted in cluster by sealed-secrets controller
- **Resource requests/limits**: on every container

### 4.2 CI/CD Pipeline

```
git push
    │
    ▼
GitHub Actions CI (ci.yml)
    ├── pytest (backend unit tests)
    ├── eslint + tsc (frontend)
    ├── docker build (multi-stage)
    └── trivy (container security scan)
    │
    ▼ (on main / develop)
GitHub Actions CD (cd.yml)
    ├── docker push → GCR
    └── update image tag in helm/streamkeep/values-{env}.yaml
    │
    ▼
ArgoCD detects values.yaml change
    └── kubectl apply (rolling update, zero downtime)
```

---

## 5. Observability

| Signal | Tool | Purpose |
|---|---|---|
| Metrics | Prometheus | Scrapes `/metrics` on all services |
| Dashboards | Grafana | Business KPIs + infra metrics |
| Logs | Loki | Aggregated logs from all pods |
| Alerts | AlertManager | Churn spike, model drift, pod crash |
| Traces | Tempo + OpenTelemetry | Distributed tracing across services |

**Key alerts configured:**
- `ChurnRateSpike`: churn predictions > 15% in 1h window
- `ModelDrift`: model AUC drops below 0.75 (detected by retraining DAG)
- `BackendDown`: backend pod not ready for > 2 minutes
- `KafkaConsumerLag`: Spark consumer lag > 10,000 messages

---

## 6. Data Model (PostgreSQL)

```sql
-- Core tables (see ml_pipeline/data/db_schema.sql for full schema)

subscribers         -- subscriber profile + plan info
user_events         -- raw activity events (bronze)
enriched_events     -- Spark-processed events (silver)
subscriber_features -- ML feature store (gold)
churn_predictions   -- prediction history + scores
feedback            -- retention campaign responses
```
