"""Celery tasks for GLM modeling."""

from celery import Task
from ..celery_app import celery_app
from ..services.glm import GLMService
from ..database import SessionLocal
from ..models.model_run import ModelRun, ModelMetrics, ModelStatus
from pathlib import Path
import uuid


class ModelTask(Task):
    """Base task for model training with database updates."""

    def on_failure(self, exc, task_id, args, kwargs, einfo):
        """Handle task failure."""
        model_run_id = kwargs.get("model_run_id")
        if model_run_id:
            db = SessionLocal()
            try:
                model_run = db.query(ModelRun).filter(ModelRun.id == model_run_id).first()
                if model_run:
                    model_run.status = ModelStatus.FAILED
                    db.commit()
            finally:
                db.close()


@celery_app.task(bind=True, base=ModelTask, name="app.tasks.glm_tasks.run_glm_model")
def run_glm_model(
    self,
    model_run_id: int,
    dataset_path: str,
    model_type: str,
    model_family: str,
    features: list,
    formula: str = None,
    hyperparameters: dict = None,
):
    """
    Train GLM model.

    This task runs in the background via Celery.
    """
    db = SessionLocal()
    glm_service = GLMService()

    try:
        # Update status
        model_run = db.query(ModelRun).filter(ModelRun.id == model_run_id).first()
        if not model_run:
            raise ValueError(f"Model run {model_run_id} not found")

        model_run.status = ModelStatus.RUNNING
        db.commit()

        # Update progress
        self.update_state(state="PROGRESS", meta={"stage": "loading_data", "progress": 10})

        # Train model
        if model_type == "frequency":
            result = glm_service.train_frequency_model(
                data_path=dataset_path,
                features=features,
                formula=formula,
                family=model_family,
                **(hyperparameters or {}),
            )
        elif model_type == "severity":
            result = glm_service.train_severity_model(
                data_path=dataset_path,
                features=features,
                formula=formula,
                family=model_family,
                **(hyperparameters or {}),
            )
        else:
            raise ValueError(f"Unsupported model type: {model_type}")

        self.update_state(state="PROGRESS", meta={"stage": "generating_diagnostics", "progress": 70})

        # Generate diagnostics
        artifacts_dir = Path(f"/models/saved/artifacts_{uuid.uuid4()}")
        diagnostics = glm_service.generate_diagnostics(
            result["model"], dataset_path, str(artifacts_dir)
        )

        self.update_state(state="PROGRESS", meta={"stage": "saving_results", "progress": 90})

        # Update model run
        model_run.model_path = result["model_path"]
        model_run.artifacts_path = str(artifacts_dir)
        model_run.status = ModelStatus.COMPLETED

        # Save metrics
        metrics = ModelMetrics(
            model_run_id=model_run_id,
            deviance=result["metrics"]["deviance"],
            aic=result["metrics"]["aic"],
            bic=result["metrics"]["bic"],
            log_likelihood=result["metrics"]["log_likelihood"],
            n_significant=result["metrics"]["n_significant"],
            n_total=result["metrics"]["n_total"],
        )
        db.add(metrics)
        db.commit()

        return {
            "model_run_id": model_run_id,
            "status": "completed",
            "metrics": result["metrics"],
        }

    except Exception as e:
        model_run.status = ModelStatus.FAILED
        db.commit()
        raise e

    finally:
        db.close()
