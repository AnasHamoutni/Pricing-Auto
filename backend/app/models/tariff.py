"""Tariff tables and coefficients."""

from sqlalchemy import Column, String, Integer, JSON, Float, ForeignKey, Boolean
from sqlalchemy.orm import relationship
from ..database import Base
from .base import BaseModel


class TariffTable(Base, BaseModel):
    """Tariff table configuration."""

    __tablename__ = "tariff_tables"

    name = Column(String, nullable=False)
    description = Column(String)
    model_run_id = Column(Integer, ForeignKey("model_runs.id"), nullable=False)

    # Configuration
    base_premium_type = Column(String, default="pure_premium")  # pure_premium, commercial
    loadings = Column(JSON)
    """
    {
        "frais_gestion": 0.15,
        "commissions": 0.12,
        "marge": 0.10,
        "taxes": 0.14
    }
    """

    # Paths
    table_path = Column(String)  # Path to full tariff table (CSV/Parquet)
    is_active = Column(Boolean, default=True)

    # Relationships
    coefficients = relationship("TariffCoefficient", back_populates="tariff_table")


class TariffCoefficient(Base, BaseModel):
    """Individual tariff coefficient."""

    __tablename__ = "tariff_coefficients"

    tariff_table_id = Column(Integer, ForeignKey("tariff_tables.id"), nullable=False)

    # Coefficient identification
    variable_name = Column(String, nullable=False)
    variable_value = Column(String, nullable=False)  # Stored as string for flexibility
    coefficient = Column(Float, nullable=False)
    standard_error = Column(Float)

    # For options (franchise, plafond)
    is_option = Column(Boolean, default=False)
    option_type = Column(String)  # franchise, plafond
    guarantee = Column(String)  # RC, Collision, etc.

    # Additional metadata
    metadata = Column(JSON)

    # Relationships
    tariff_table = relationship("TariffTable", back_populates="coefficients")
