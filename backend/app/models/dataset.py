"""Dataset model."""

from sqlalchemy import Column, String, Integer, JSON, Enum as SQLEnum
from sqlalchemy.orm import relationship
import enum
from ..database import Base
from .base import BaseModel


class DatasetType(str, enum.Enum):
    """Dataset type enum."""

    PRIMES = "primes"
    SINISTRES = "sinistres"
    EXPERIENCE = "experience"


class DatasetStatus(str, enum.Enum):
    """Dataset status enum."""

    UPLOADED = "uploaded"
    VALIDATED = "validated"
    MAPPED = "mapped"
    ERROR = "error"


class Dataset(Base, BaseModel):
    """Dataset table."""

    __tablename__ = "datasets"

    name = Column(String, nullable=False)
    description = Column(String)
    file_path = Column(String, nullable=False)
    file_format = Column(String, nullable=False)  # csv, parquet, sas
    dataset_type = Column(SQLEnum(DatasetType), nullable=False)
    status = Column(SQLEnum(DatasetStatus), default=DatasetStatus.UPLOADED)

    # Metadata
    row_count = Column(Integer)
    column_count = Column(Integer)
    columns = Column(JSON)  # List of column names and types
    profiling = Column(JSON)  # Basic profiling info

    # Relationships
    mappings = relationship("Mapping", back_populates="dataset")
