# 🎬 StreamKeep

> **AI-Driven Subscriber Retention Platform for Streaming Services**

StreamKeep is an enterprise-grade machine learning platform that predicts subscriber churn in real-time for streaming platforms. It combines advanced ML, real-time data streaming, and automated retention workflows to help streaming services proactively retain customers.

---

## 🏗️ Architecture Overview

```
┌─────────────────────────────────────────────────────────────────────┐
│                         StreamKeep Platform                          │
├──────────────┬──────────────┬──────────────┬────────────────────────┤
│   Frontend   │   Backend    │   Chatbot    │     ML Pipeline        │
│  (Next.js)   │  (FastAPI)   │ (RAG + SQL)  │  (scikit-learn+MLflow) │
├──────────────┴──────────────┴──────────────┴────────────────────────┤
│                      Data Streaming Layer                            │
│              Apache Kafka  +  Apache Spark                          │
├─────────────────────────────────────────────────────────────────────┤
│                      Orchestration Layer                             │
│                    Apache Airflow  +  n8n                           │
├─────────────────────────────────────────────────────────────────────┤
│                      Observability Stack                             │
│         Prometheus  +  Grafana  +  Loki  +  AlertManager           │
├─────────────────────────────────────────────────────────────────────┤
│                      Infrastructure Layer                            │
│              Kubernetes (GKE)  +  Helm  +  ArgoCD                  │
└─────────────────────────────────────────────────────────────────────┘
```

---

## 🚀 Tech Stack

### Application
![Next JS](https://img.shields.io/badge/Next-black?style=for-the-badge&logo=next.js&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-005571?style=for-the-badge&logo=fastapi)
![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)
![TypeScript](https://img.shields.io/badge/TypeScript-007ACC?style=for-the-badge&logo=typescript&logoColor=white)

### ML & Data
![Scikit-Learn](https://img.shields.io/badge/scikit_learn-F7931E?style=for-the-badge&logo=scikit-learn&logoColor=white)
![MLflow](https://img.shields.io/badge/MLflow-0194E2?style=for-the-badge&logo=mlflow&logoColor=white)
![Apache Spark](https://img.shields.io/badge/Apache_Spark-E25A1C?style=for-the-badge&logo=apache-spark&logoColor=white)
![Apache Kafka](https://img.shields.io/badge/Apache_Kafka-000000?style=for-the-badge&logo=apache-kafka&logoColor=white)
![Apache Airflow](https://img.shields.io/badge/Apache_Airflow-017CEE?style=for-the-badge&logo=apache-airflow&logoColor=white)

### AI / Chatbot
![LangChain](https://img.shields.io/badge/🦜_LangChain-1C3C3C?style=for-the-badge)
![ChromaDB](https://img.shields.io/badge/ChromaDB-FF6B35?style=for-the-badge)

### Infrastructure
![Kubernetes](https://img.shields.io/badge/Kubernetes-326CE5?style=for-the-badge&logo=kubernetes&logoColor=white)
![Helm](https://img.shields.io/badge/Helm-0F1689?style=for-the-badge&logo=helm&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-2496ED?style=for-the-badge&logo=docker&logoColor=white)
![Google Cloud](https://img.shields.io/badge/Google_Cloud-4285F4?style=for-the-badge&logo=google-cloud&logoColor=white)
![GitHub Actions](https://img.shields.io/badge/GitHub_Actions-2088FF?style=for-the-badge&logo=github-actions&logoColor=white)

### Observability
![Prometheus](https://img.shields.io/badge/Prometheus-E6522C?style=for-the-badge&logo=prometheus&logoColor=white)
![Grafana](https://img.shields.io/badge/Grafana-F46800?style=for-the-badge&logo=grafana&logoColor=white)

### Automation
![n8n](https://img.shields.io/badge/n8n-FF6584?style=for-the-badge&logo=n8n&logoColor=white)

---

## 📁 Project Structure

```
streamkeep/
├── .github/workflows/       # CI/CD — GitHub Actions
│   ├── ci.yml               # Test → Lint → Build → Security scan
│   └── cd.yml               # Push to GCR → Deploy via ArgoCD
│
├── backend/                 # FastAPI — Prediction & Training API
│   ├── app/
│   │   ├── pipeline/        # ML pipeline (preprocess, train, save)
│   │   ├── main.py          # FastAPI app + OpenTelemetry
│   │   ├── predict.py       # /predict endpoint
│   │   ├── training.py      # /train endpoint
│   │   └── schemas.py       # Pydantic models
│   └── Dockerfile
│
├── frontend/                # Next.js 14 — Dashboard
│   ├── app/
│   │   └── customers/       # Customer list + detail pages
│   ├── components/          # shadcn/ui components
│   └── Dockerfile
│
├── chatbot/                 # RAG + SQL hybrid chatbot
│   ├── src/
│   │   ├── rag_service.py   # ChromaDB + LangChain
│   │   └── sql_service.py   # NL → SQL generation
│   ├── prompts/             # LLM prompt templates
│   └── Dockerfile
│
├── ml_pipeline/             # Standalone ML pipeline + MLflow
│   ├── src/pipeline/        # Build, train, test, save
│   ├── src/utils/           # Data loader
│   └── experiments/         # Jupyter notebooks
│
├── pipeline/                # Real-time streaming
│   ├── producer/            # Kafka producer (user events)
│   └── consumer/            # Spark Structured Streaming
│
├── airflow/                 # Orchestration — scheduled retraining
│   └── dags/
│       ├── retrain_dag.py   # Weekly model retraining
│       └── data_pipeline_dag.py
│
├── n8n/                     # Automation workflows
│   └── workflows/
│       ├── notify-churn-email.json
│       └── register-feedback.json
│
├── reporting/               # Observability stack
│   ├── prometheus/          # Metrics scraping + alert rules
│   ├── alertmanager/        # Alert routing
│   ├── grafana/             # Dashboards + provisioning
│   └── loki/                # Log aggregation
│
├── helm/streamkeep/         # Helm chart (enterprise K8S deploy)
│   ├── values.yaml          # Base values
│   ├── values-dev.yaml
│   ├── values-staging.yaml
│   ├── values-prod.yaml
│   └── templates/           # K8S manifests (Deployment, Service, Ingress, HPA...)
│
├── argocd/                  # GitOps — ArgoCD applications
│   ├── application-dev.yaml
│   ├── application-staging.yaml
│   └── application-prod.yaml
│
├── k8s/                     # Raw K8S manifests (simple deploy reference)
│
├── docker-compose.yml       # Local development (all services)
├── .env.example             # Environment variables template
└── ARCHITECTURE.md          # Detailed architecture decisions
```

---

## ⚡ Quick Start (Local Dev)

### Prerequisites
- Docker & Docker Compose
- Node.js 18+
- Python 3.11+

### 1. Clone & Configure
```bash
git clone https://github.com/<YOUR_GITHUB_USERNAME>/streamkeep.git
cd streamkeep
cp .env.example .env
# Edit .env with your values
```

### 2. Start All Services
```bash
docker-compose up --build
```

### 3. Access
| Service | URL |
|---|---|
| Frontend Dashboard | http://localhost:3000 |
| Backend API Docs | http://localhost:8080/docs |
| Chatbot API | http://localhost:8090/docs |
| MLflow UI | http://localhost:5000 |
| Airflow UI | http://localhost:8090 |
| n8n Automation | http://localhost:5678 |
| Grafana | http://localhost:3001 |
| Prometheus | http://localhost:9090 |
| Kafka UI | http://localhost:8085 |

---

## ☸️ Kubernetes Deployment (GKE)

See [`helm/streamkeep/README.md`](helm/streamkeep/README.md) for Helm-based deployment and [`argocd/README.md`](argocd/README.md) for GitOps setup.

### Environments
| Env | Namespace | Trigger |
|---|---|---|
| `dev` | `streamkeep-dev` | Push to `develop` branch |
| `staging` | `streamkeep-staging` | Push to `main` branch |
| `prod` | `streamkeep-prod` | Manual approval |

---

## 🤝 Contributing

1. Branch from `develop`
2. PR into `develop` → auto-deploys to `dev`
3. Merge `develop` into `main` → auto-deploys to `staging`
4. Tag release → manual prod deploy

---

## 📄 License

MIT
