from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from prometheus_fastapi_instrumentator import Instrumentator

from app.config import settings
from app.models import router as models_router
from app.predict import router as predict_router
from app.subscribers import router as subscribers_router
from app.training import router as training_router

app = FastAPI(
    title="StreamKeep API",
    description="Churn prediction & retention API for streaming platforms",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.FRONTEND_URL],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

Instrumentator().instrument(app).expose(app)

app.include_router(predict_router, prefix="/api/v1")
app.include_router(training_router, prefix="/api/v1")
app.include_router(subscribers_router)
app.include_router(models_router)


@app.get("/health")
def health():
    return {"status": "ok"}
