from fastapi import APIRouter, BackgroundTasks

from app.pipeline.train_pipeline import run_training
from app.schemas import TrainingResponse

router = APIRouter(tags=["Training"])


@router.post("/train", response_model=TrainingResponse)
async def trigger_training(background_tasks: BackgroundTasks):
    result = run_training()
    return TrainingResponse(**result)
