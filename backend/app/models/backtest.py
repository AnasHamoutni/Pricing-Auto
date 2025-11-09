"""Backtesting reports."""

from sqlalchemy import Column, String, Integer, JSON, Float, ForeignKey, Date
from sqlalchemy.orm import relationship
from ..database import Base
from .base import BaseModel


class BacktestReport(Base, BaseModel):
    """Backtest report table."""

    __tablename__ = "backtest_reports"

    name = Column(String, nullable=False)
    description = Column(String)
    tariff_table_id = Column(Integer, ForeignKey("tariff_tables.id"), nullable=False)

    # Period
    start_date = Column(Date, nullable=False)
    end_date = Column(Date, nullable=False)

    # Aggregated results
    total_premium_before = Column(Float)
    total_premium_after = Column(Float)
    total_claims = Column(Float)
    loss_ratio_before = Column(Float)
    loss_ratio_after = Column(Float)
    profit_before = Column(Float)
    profit_after = Column(Float)

    # Detailed results
    by_segment = Column(JSON)
    """
    {
        "zone_1": {
            "premium_before": 1000000,
            "premium_after": 1100000,
            "claims": 800000,
            "loss_ratio_before": 0.80,
            "loss_ratio_after": 0.73
        },
        ...
    }
    """

    # Paths
    report_pdf_path = Column(String)
    report_excel_path = Column(String)
    detailed_data_path = Column(String)
