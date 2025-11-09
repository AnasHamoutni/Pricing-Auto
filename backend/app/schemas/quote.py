"""Quote schemas."""

from pydantic import BaseModel
from typing import Optional, Dict, List, Any


class QuoteRequest(BaseModel):
    tariff_table_id: Optional[int] = None
    risk_features: Dict[str, Any]
    guarantees: List[str]
    options: Optional[Dict[str, Any]] = None


class QuoteResponse(BaseModel):
    tariff_table_id: int
    pure_premium: float
    commercial_premium: float
    premium_by_guarantee: Dict[str, float]
    loadings_applied: Dict[str, float]
