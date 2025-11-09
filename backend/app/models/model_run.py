"""Model run tracking."""

from sqlalchemy import Column, String, Integer, JSON, Float, Enum as SQLEnum, ForeignKey
from sqlalchemy.orm import relationship
import enum
from ..database import Base
from .base import BaseModel


class ModelType(str, enum.Enum):
    """Model type enum."""

    FREQUENCY = "frequency"
    SEVERITY = "severity"
    COMBINED = "combined"


class ModelFamily(str, enum.Enum):
    """Model family enum."""

    POISSON = "poisson"
    NEGBIN = "negbin"
    GAMMA = "gamma"
    LOGNORMAL = "lognormal"
    TWEEDIE = "tweedie"


class ModelStatus(str, enum.Enum):
    """Model status enum."""

    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"


class ModelRun(Base, BaseModel):
    """Model run table."""

    __tablename__ = "model_runs"

    name = Column(String, nullable=False)
    description = Column(String)
    dataset_id = Column(Integer, ForeignKey("datasets.id"), nullable=False)

    # Model configuration
    model_type = Column(SQLEnum(ModelType), nullable=False)
    model_family = Column(SQLEnum(ModelFamily), nullable=False)
    features = Column(JSON, nullable=False)  # List of feature names
    formula = Column(String)  # R-style formula
    hyperparameters = Column(JSON)  # Model-specific parameters

    # Status and results
    status = Column(SQLEnum(ModelStatus), default=ModelStatus.PENDING)
    task_id = Column(String)  # Celery task ID

    # Paths
    model_path = Column(String)  # Path to saved model file
    artifacts_path = Column(String)  # Path to plots, diagnostics, etc.

    # Relationships
    metrics = relationship("ModelMetrics", back_populates="model_run", uselist=False)


class ModelMetrics(Base, BaseModel):
    """Model metrics table."""

    __tablename__ = "model_metrics"

    model_run_id = Column(Integer, ForeignKey("model_runs.id"), nullable=False)

    # Goodness of fit
    deviance = Column(Float)
    aic = Column(Float)
    bic = Column(Float)
    log_likelihood = Column(Float)

    # Cross-validation
    cv_mean_score = Column(Float)
    cv_std_score = Column(Float)

    # Coefficients significance
    n_significant = Column(Integer)
    n_total = Column(Integer)

    # Additional metrics
    additional_metrics = Column(JSON)
    """
    {
        "vif_max": 5.2,
        "calibration_slope": 0.98,
        "lift_decile_10": 2.3,
        ...
    }
    """

    # Relationships
    model_run = relationship("ModelRun", back_populates="metrics")
