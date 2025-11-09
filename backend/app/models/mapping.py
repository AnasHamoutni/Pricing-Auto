"""Mapping model."""

from sqlalchemy import Column, String, Integer, JSON, ForeignKey, Boolean
from sqlalchemy.orm import relationship
from ..database import Base
from .base import BaseModel


class Mapping(Base, BaseModel):
    """Mapping configuration table."""

    __tablename__ = "mappings"

    name = Column(String, nullable=False)
    description = Column(String)
    dataset_id = Column(Integer, ForeignKey("datasets.id"), nullable=False)
    is_active = Column(Boolean, default=True)

    # Mapping rules as JSON
    rules = Column(JSON, nullable=False)
    """
    Example structure:
    {
        "date_debut": {"source": "DATE_EFFET", "type": "date", "format": "%Y-%m-%d"},
        "date_fin": {"source": "DATE_ECHEANCE", "type": "date"},
        "prime_ttc": {"source": "PRIME_TTC", "type": "float"},
        "garantie": {"source": "CODE_GARANTIE", "type": "string"},
        ...
    }
    """

    # Relationships
    dataset = relationship("Dataset", back_populates="mappings")


class MappingRule(Base, BaseModel):
    """Individual mapping rule (alternative to JSON storage)."""

    __tablename__ = "mapping_rules"

    mapping_id = Column(Integer, ForeignKey("mappings.id"), nullable=False)
    target_field = Column(String, nullable=False)
    source_expression = Column(String, nullable=False)
    data_type = Column(String, nullable=False)
    transformation = Column(String)  # Optional transformation function
    is_required = Column(Boolean, default=False)
    validation_rule = Column(String)  # Optional validation expression
