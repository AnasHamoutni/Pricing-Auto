"""Model schemas."""

from pydantic import BaseModel
from datetime import datetime
from typing import Optional, List, Dict, Any


class ModelRunCreate(BaseModel):
    name: str
    description: Optional[str] = None
    dataset_id: int
    model_type: str  # frequency, severity, combined
    model_family: str  # poisson, negbin, gamma, lognormal, tweedie
    features: List[str]
    formula: Optional[str] = None
    hyperparameters: Optional[Dict[str, Any]] = None


class ModelMetricsResponse(BaseModel):
    deviance: Optional[float] = None
    aic: Optional[float] = None
    bic: Optional[float] = None
    log_likelihood: Optional[float] = None
    cv_mean_score: Optional[float] = None
    cv_std_score: Optional[float] = None
    n_significant: Optional[int] = None
    n_total: Optional[int] = None
    additional_metrics: Optional[Dict[str, Any]] = None

    class Config:
        from_attributes = True


class ModelRunResponse(BaseModel):
    id: int
    name: str
    description: Optional[str] = None
    dataset_id: int
    model_type: str
    model_family: str
    features: List[str]
    formula: Optional[str] = None
    hyperparameters: Optional[Dict[str, Any]] = None
    status: str
    task_id: Optional[str] = None
    model_path: Optional[str] = None
    artifacts_path: Optional[str] = None
    metrics: Optional[ModelMetricsResponse] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class ModelListResponse(BaseModel):
    total: int
    runs: List[ModelRunResponse]
