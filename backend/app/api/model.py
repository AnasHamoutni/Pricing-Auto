"""GLM modeling endpoints."""

from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.orm import Session
from typing import List, Optional

from ..database import get_db
from ..models.model_run import ModelRun, ModelType, ModelFamily, ModelStatus
from ..models.dataset import Dataset
from ..schemas.model import ModelRunCreate, ModelRunResponse, ModelListResponse
from ..tasks.glm_tasks import run_glm_model
from ..celery_app import celery_app

router = APIRouter()


@router.post("/run_glm", response_model=ModelRunResponse)
async def run_glm(
    model_config: ModelRunCreate,
    db: Session = Depends(get_db),
):
    """
    Run GLM model.

    Launches a Celery task for model training.
    Returns model_run_id for tracking.
    """
    # Verify dataset exists
    dataset = db.query(Dataset).filter(Dataset.id == model_config.dataset_id).first()
    if not dataset:
        raise HTTPException(status_code=404, detail="Dataset not found")

    # Create model run record
    model_run = ModelRun(
        name=model_config.name,
        description=model_config.description,
        dataset_id=model_config.dataset_id,
        model_type=model_config.model_type,
        model_family=model_config.model_family,
        features=model_config.features,
        formula=model_config.formula,
        hyperparameters=model_config.hyperparameters or {},
        status=ModelStatus.PENDING,
    )
    db.add(model_run)
    db.commit()
    db.refresh(model_run)

    # Launch Celery task
    task = run_glm_model.delay(
        model_run_id=model_run.id,
        dataset_path=dataset.file_path,
        model_type=model_config.model_type.value,
        model_family=model_config.model_family.value,
        features=model_config.features,
        formula=model_config.formula,
        hyperparameters=model_config.hyperparameters or {},
    )

    model_run.task_id = task.id
    model_run.status = ModelStatus.RUNNING
    db.commit()
    db.refresh(model_run)

    return model_run


@router.get("/runs", response_model=ModelListResponse)
async def list_model_runs(
    dataset_id: Optional[int] = None,
    model_type: Optional[ModelType] = None,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
):
    """List all model runs."""
    query = db.query(ModelRun)

    if dataset_id:
        query = query.filter(ModelRun.dataset_id == dataset_id)
    if model_type:
        query = query.filter(ModelRun.model_type == model_type)

    total = query.count()
    runs = query.order_by(ModelRun.created_at.desc()).offset(skip).limit(limit).all()

    return {"total": total, "runs": runs}


@router.get("/runs/{model_run_id}", response_model=ModelRunResponse)
async def get_model_run(model_run_id: int, db: Session = Depends(get_db)):
    """Get model run details."""
    model_run = db.query(ModelRun).filter(ModelRun.id == model_run_id).first()
    if not model_run:
        raise HTTPException(status_code=404, detail="Model run not found")
    return model_run


@router.get("/runs/{model_run_id}/status")
async def get_model_status(model_run_id: int, db: Session = Depends(get_db)):
    """Get model run status and progress."""
    model_run = db.query(ModelRun).filter(ModelRun.id == model_run_id).first()
    if not model_run:
        raise HTTPException(status_code=404, detail="Model run not found")

    status_info = {
        "model_run_id": model_run.id,
        "status": model_run.status.value,
        "task_id": model_run.task_id,
    }

    # Get Celery task status if available
    if model_run.task_id:
        task_result = celery_app.AsyncResult(model_run.task_id)
        status_info["celery_status"] = task_result.status
        if task_result.info:
            status_info["progress"] = task_result.info

    return status_info


@router.get("/best/{criteria}")
async def get_best_model(
    criteria: str,
    dataset_id: Optional[int] = None,
    model_type: Optional[ModelType] = None,
    db: Session = Depends(get_db),
):
    """
    Get best model by criteria (aic, bic, deviance, cv_score).
    """
    from ..models.model_run import ModelMetrics

    query = db.query(ModelRun).join(ModelMetrics).filter(
        ModelRun.status == ModelStatus.COMPLETED
    )

    if dataset_id:
        query = query.filter(ModelRun.dataset_id == dataset_id)
    if model_type:
        query = query.filter(ModelRun.model_type == model_type)

    # Order by criteria (lower is better for AIC, BIC, deviance)
    if criteria == "aic":
        model_run = query.order_by(ModelMetrics.aic).first()
    elif criteria == "bic":
        model_run = query.order_by(ModelMetrics.bic).first()
    elif criteria == "deviance":
        model_run = query.order_by(ModelMetrics.deviance).first()
    elif criteria == "cv_score":
        model_run = query.order_by(ModelMetrics.cv_mean_score.desc()).first()
    else:
        raise HTTPException(status_code=400, detail=f"Unknown criteria: {criteria}")

    if not model_run:
        raise HTTPException(status_code=404, detail="No completed models found")

    return model_run


@router.get("/runs/{model_run_id}/diagnostics")
async def get_diagnostics(model_run_id: int, db: Session = Depends(get_db)):
    """Get model diagnostics and plots."""
    model_run = db.query(ModelRun).filter(ModelRun.id == model_run_id).first()
    if not model_run:
        raise HTTPException(status_code=404, detail="Model run not found")

    if model_run.status != ModelStatus.COMPLETED:
        raise HTTPException(status_code=400, detail="Model not yet completed")

    # Return paths to diagnostic plots and metrics
    return {
        "model_run_id": model_run.id,
        "artifacts_path": model_run.artifacts_path,
        "metrics": model_run.metrics.__dict__ if model_run.metrics else None,
    }
