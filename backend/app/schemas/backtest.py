"""Backtest schemas."""

from pydantic import BaseModel
from datetime import date, datetime
from typing import Optional, List, Dict, Any


class BacktestRequest(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    tariff_table_id: int
    historical_data_path: str
    start_date: date
    end_date: date
    segments: Optional[List[str]] = None


class BacktestResponse(BaseModel):
    id: int
    name: str
    description: Optional[str] = None
    tariff_table_id: int
    start_date: date
    end_date: date
    total_premium_before: Optional[float] = None
    total_premium_after: Optional[float] = None
    total_claims: Optional[float] = None
    loss_ratio_before: Optional[float] = None
    loss_ratio_after: Optional[float] = None
    profit_before: Optional[float] = None
    profit_after: Optional[float] = None
    by_segment: Optional[Dict[str, Any]] = None
    report_pdf_path: Optional[str] = None
    report_excel_path: Optional[str] = None
    detailed_data_path: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
