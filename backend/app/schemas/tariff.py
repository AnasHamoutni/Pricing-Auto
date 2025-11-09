"""Tariff schemas."""

from pydantic import BaseModel
from datetime import datetime
from typing import Optional, Dict, Any


class TariffTableCreate(BaseModel):
    name: str
    description: Optional[str] = None
    model_run_id: int
    loadings: Dict[str, float]
    options_config: Optional[Dict[str, Any]] = None


class TariffTableResponse(BaseModel):
    id: int
    name: str
    description: Optional[str] = None
    model_run_id: int
    base_premium_type: str
    loadings: Dict[str, float]
    table_path: Optional[str] = None
    is_active: bool
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
