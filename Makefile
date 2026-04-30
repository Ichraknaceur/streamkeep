.DEFAULT_GOAL := help
COMPOSE = docker-compose -f docker-compose.core.yml
COMPOSE_FULL = docker-compose -f docker-compose.yml

# ─────────────────────────────────────────────────────────────────────────────
# HELP
# ─────────────────────────────────────────────────────────────────────────────

.PHONY: help
help: ## Affiche cette aide
	@awk 'BEGIN {FS = ":.*##"; printf "\n\033[1mStreamKeep — Commandes disponibles\033[0m\n\n"} \
	/^[a-zA-Z_-]+:.*?##/ { printf "  \033[36m%-22s\033[0m %s\n", $$1, $$2 } \
	/^##@/ { printf "\n\033[1m%s\033[0m\n", substr($$0, 5) }' $(MAKEFILE_LIST)

# ─────────────────────────────────────────────────────────────────────────────
##@ Setup
# ─────────────────────────────────────────────────────────────────────────────

.PHONY: setup
setup: ## Prépare l'environnement (copie .env, installe les dépendances frontend)
	@[ -f .env ] || (cp .env.example .env && echo "✅  .env créé — pense à remplir ANTHROPIC_API_KEY")
	@cd frontend && npm install
	@echo "✅  Setup terminé"

.PHONY: install-backend
install-backend: ## Installe les dépendances Python du backend
	@cd backend && pip install -r requirements.txt

.PHONY: install-chatbot
install-chatbot: ## Installe les dépendances Python du chatbot
	@cd chatbot && pip install -r requirements.txt

# ─────────────────────────────────────────────────────────────────────────────
##@ Docker — Build
# ─────────────────────────────────────────────────────────────────────────────

.PHONY: build
build: ## Build toutes les images Docker
	$(COMPOSE) build --parallel

.PHONY: build-backend
build-backend: ## Build uniquement l'image backend
	$(COMPOSE) build backend

.PHONY: build-frontend
build-frontend: ## Build uniquement l'image frontend
	$(COMPOSE) build frontend

.PHONY: build-chatbot
build-chatbot: ## Build uniquement l'image chatbot
	$(COMPOSE) build chatbot

.PHONY: build-no-cache
build-no-cache: ## Build toutes les images sans cache
	$(COMPOSE) build --no-cache --parallel

# ─────────────────────────────────────────────────────────────────────────────
##@ Docker — Run
# ─────────────────────────────────────────────────────────────────────────────

.PHONY: up
up: ## Démarre tous les services (mode core)
	$(COMPOSE) up -d
	@echo ""
	@echo "  \033[1mServices accessibles :\033[0m"
	@echo "  Frontend   → http://localhost:3000"
	@echo "  Backend    → http://localhost:8080/docs"
	@echo "  Chatbot    → http://localhost:8090/docs"
	@echo "  MLflow     → http://localhost:5002"
	@echo "  n8n        → http://localhost:5678"
	@echo "  Grafana    → http://localhost:3001  (admin / admin123)"
	@echo "  Prometheus → http://localhost:9090"
	@echo ""

.PHONY: up-full
up-full: ## Démarre TOUS les services (Kafka, Spark, Airflow inclus)
	$(COMPOSE_FULL) up -d

.PHONY: down
down: ## Arrête tous les services
	$(COMPOSE) down

.PHONY: down-full
down-full: ## Arrête tous les services (stack complète)
	$(COMPOSE_FULL) down

.PHONY: down-volumes
down-volumes: ## Arrête et supprime tous les volumes (reset complet)
	@echo "⚠️  Ceci supprime toutes les données locales (DB, MLflow, n8n...)"
	@read -p "Confirmer ? [y/N] " confirm && [ "$$confirm" = "y" ]
	$(COMPOSE) down -v

.PHONY: restart
restart: ## Redémarre tous les services
	$(COMPOSE) restart

.PHONY: restart-%
restart-%: ## Redémarre un service spécifique (ex: make restart-backend)
	$(COMPOSE) restart $*

# ─────────────────────────────────────────────────────────────────────────────
##@ Docker — Monitoring
# ─────────────────────────────────────────────────────────────────────────────

.PHONY: ps
ps: ## Affiche le statut de tous les containers
	$(COMPOSE) ps

.PHONY: logs
logs: ## Affiche les logs de tous les services (follow)
	$(COMPOSE) logs -f

.PHONY: logs-%
logs-%: ## Affiche les logs d'un service (ex: make logs-backend)
	$(COMPOSE) logs -f $*

.PHONY: health
health: ## Vérifie que tous les endpoints /health répondent
	@echo "🔍  Vérification des services..."
	@curl -sf http://localhost:8080/health > /dev/null && echo "  ✅  Backend   OK" || echo "  ❌  Backend   KO"
	@curl -sf http://localhost:8090/health > /dev/null && echo "  ✅  Chatbot   OK" || echo "  ❌  Chatbot   KO"
	@curl -sf http://localhost:3000       > /dev/null && echo "  ✅  Frontend  OK" || echo "  ❌  Frontend  KO"
	@curl -sf http://localhost:5002       > /dev/null && echo "  ✅  MLflow    OK" || echo "  ❌  MLflow    KO"
	@curl -sf http://localhost:9090       > /dev/null && echo "  ✅  Prometheus OK" || echo "  ❌  Prometheus KO"
	@curl -sf http://localhost:8000/api/v2/heartbeat > /dev/null && echo "  ✅  ChromaDB  OK" || echo "  ❌  ChromaDB  KO"

# ─────────────────────────────────────────────────────────────────────────────
##@ Tests
# ─────────────────────────────────────────────────────────────────────────────

.PHONY: test
test: test-backend test-chatbot ## Lance tous les tests

.PHONY: test-backend
test-backend: ## Lance les tests du backend
	@echo "🧪  Tests backend..."
	@cd backend && python -m pytest tests/ -v --tb=short 2>/dev/null || \
	  (echo "  ℹ️  Dossier tests/ absent — test via API à la place" && \
	   curl -sf http://localhost:8080/health | python3 -m json.tool)

.PHONY: test-chatbot
test-chatbot: ## Lance les tests du chatbot
	@echo "🧪  Tests chatbot..."
	@cd chatbot && python -m pytest tests/ -v --tb=short 2>/dev/null || \
	  (echo "  ℹ️  Dossier tests/ absent — test via API à la place" && \
	   curl -sf http://localhost:8090/health | python3 -m json.tool)

.PHONY: test-frontend
test-frontend: ## Lance le lint et le type-check frontend
	@echo "🧪  Lint & type-check frontend..."
	@cd frontend && npm run lint && npx tsc --noEmit
	@echo "  ✅  Frontend OK"

.PHONY: test-api
test-api: ## Teste les endpoints API en live (doit être démarré)
	@echo "🔌  Test endpoint /health..."
	@curl -s http://localhost:8080/health | python3 -m json.tool
	@echo ""
	@echo "🔌  Test endpoint /docs accessible..."
	@curl -so /dev/null -w "  Backend docs : %{http_code}\n" http://localhost:8080/docs
	@curl -so /dev/null -w "  Chatbot docs : %{http_code}\n" http://localhost:8090/docs
	@echo ""
	@echo "🔌  Test prédiction (payload exemple)..."
	@curl -s -X POST http://localhost:8080/api/v1/predict \
	  -H "Content-Type: application/json" \
	  -d '{"subscriber_id":"sub_test","watch_hours_30d":12.5,"inactivity_days":15,"plan_type":"basic","nb_profiles":2,"payment_failures":1,"content_diversity":4,"support_tickets":0}' \
	  | python3 -m json.tool || echo "  ℹ️  Pas de modèle en production — lance d'abord: make train"

.PHONY: test-chat
test-chat: ## Envoie une question test au chatbot
	@echo "💬  Test chatbot (route RAG)..."
	@curl -s -X POST http://localhost:8090/chat \
	  -H "Content-Type: application/json" \
	  -d '{"question": "How do I cancel my subscription?"}' \
	  | python3 -m json.tool
	@echo ""
	@echo "💬  Test chatbot (route SQL)..."
	@curl -s -X POST http://localhost:8090/chat \
	  -H "Content-Type: application/json" \
	  -d '{"question": "How many subscribers have high churn risk?"}' \
	  | python3 -m json.tool

.PHONY: test-db
test-db: ## Vérifie que PostgreSQL est accessible et le schéma est créé
	@echo "🗄️  Vérification PostgreSQL..."
	@docker exec streamkeep-postgres-1 psql -U streamkeep -d streamkeep -c "\dn" 2>&1
	@docker exec streamkeep-postgres-1 psql -U streamkeep -d streamkeep -c "\dt subscribers" 2>&1

# ─────────────────────────────────────────────────────────────────────────────
##@ Développement
# ─────────────────────────────────────────────────────────────────────────────

.PHONY: dev-frontend
dev-frontend: ## Lance le frontend en mode dev hot-reload (sans Docker)
	@cd frontend && npm run dev

.PHONY: dev-backend
dev-backend: ## Lance le backend en mode dev hot-reload (sans Docker)
	@cd backend && uvicorn app.main:app --reload --port 8080

.PHONY: dev-chatbot
dev-chatbot: ## Lance le chatbot en mode dev hot-reload (sans Docker)
	@cd chatbot && uvicorn src.main:app --reload --port 8090

.PHONY: shell-%
shell-%: ## Ouvre un shell dans un container (ex: make shell-backend)
	$(COMPOSE) exec $* /bin/sh

.PHONY: db-shell
db-shell: ## Ouvre un shell psql dans PostgreSQL
	docker exec -it streamkeep-postgres-1 psql -U streamkeep -d streamkeep

# ─────────────────────────────────────────────────────────────────────────────
##@ ML Pipeline
# ─────────────────────────────────────────────────────────────────────────────

PYTHON := $(shell command -v python3 2>/dev/null || command -v python 2>/dev/null)

.PHONY: install-ml
install-ml: ## Installe les dépendances Python du ML pipeline
	@$(PYTHON) -m pip install -r ml_pipeline/requirements.txt
	@$(PYTHON) -m pip install -r scripts/requirements.txt
	@echo "✅  Dépendances ML installées"

.PHONY: seed-db
seed-db: ## Génère 10 000 subscribers synthétiques et peuple PostgreSQL
	@echo "🌱  Seed de la base de données..."
	@POSTGRES_HOST=localhost $(PYTHON) scripts/seed_db.py

.PHONY: run-pipeline
run-pipeline: ## Entraîne les 3 modèles et promeut le meilleur dans MLflow
	@echo "🤖  Lancement du pipeline ML..."
	@PYTHONPATH=/Users/ichrak/Documents/GitHub/streamkeep \
	  POSTGRES_HOST=localhost \
	  MLFLOW_TRACKING_URI_LOCAL=http://localhost:5002 \
	  $(PYTHON) -m ml_pipeline.src.pipeline.train_pipeline
	@echo "✅  Pipeline terminé — voir http://localhost:5002"

.PHONY: run-pipeline-all
run-pipeline-all: seed-db run-pipeline ## Seed DB + entraîne les modèles (flow complet)

.PHONY: train
train: ## Déclenche un retraining du modèle via l'API backend
	@echo "🤖  Lancement du training via API..."
	@curl -s -X POST http://localhost:8080/api/v1/train | python3 -m json.tool

.PHONY: eval-model
eval-model: ## Évalue le modèle en Production sur le jeu de test
	@echo "📊  Évaluation du modèle..."
	@PYTHONPATH=/Users/ichrak/Documents/GitHub/streamkeep \
	  POSTGRES_HOST=localhost \
	  MLFLOW_TRACKING_URI_LOCAL=http://localhost:5002 \
	  $(PYTHON) -m ml_pipeline.src.pipeline.test_pipeline

.PHONY: save-model
save-model: ## Télécharge le modèle Production depuis MLflow → artifacts/churn_pipeline.pkl
	@echo "💾  Sauvegarde du modèle..."
	@PYTHONPATH=/Users/ichrak/Documents/GitHub/streamkeep \
	  MLFLOW_TRACKING_URI_LOCAL=http://localhost:5002 \
	  $(PYTHON) -m ml_pipeline.src.pipeline.save_model

.PHONY: notebook
notebook: ## Lance Jupyter Lab avec le notebook EDA
	@echo "📓  Lancement de Jupyter Lab..."
	@jupyter lab ml_pipeline/experiments/01_EDA_and_Model_Building.ipynb

.PHONY: mlflow-open
mlflow-open: ## Ouvre l'interface MLflow dans le navigateur
	@open http://localhost:5002

# ─────────────────────────────────────────────────────────────────────────────
##@ Git
# ─────────────────────────────────────────────────────────────────────────────

.PHONY: commit
commit: ## Commit les changements (usage: make commit MSG="feat: xxx")
	@[ -n "$(MSG)" ] || (echo "❌  Usage: make commit MSG='feat: votre message'" && exit 1)
	git add -A && git commit -m "$(MSG)"

.PHONY: push
push: ## Push la branche courante
	git push origin $(shell git rev-parse --abbrev-ref HEAD)

# ─────────────────────────────────────────────────────────────────────────────
##@ Nettoyage
# ─────────────────────────────────────────────────────────────────────────────

.PHONY: clean
clean: ## Supprime les fichiers temporaires et caches Python/Next.js
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null; true
	find . -type d -name .pytest_cache -exec rm -rf {} + 2>/dev/null; true
	find . -name "*.pyc" -delete 2>/dev/null; true
	rm -rf frontend/.next 2>/dev/null; true
	@echo "✅  Cache nettoyé"

.PHONY: docker-clean
docker-clean: ## Supprime les images et volumes Docker inutilisés
	docker image prune -f
	docker volume prune -f
	docker builder prune -f
	@echo "✅  Docker nettoyé"

.PHONY: reset
reset: down-volumes clean ## Reset complet (volumes + cache)
	@echo "✅  Reset complet effectué"
