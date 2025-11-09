"""Mapping schemas."""

from pydantic import BaseModel
from datetime import datetime
from typing import Optional, List, Dict, Any


class MappingCreate(BaseModel):
    name: str
    description: Optional[str] = None
    dataset_id: int
    rules: Dict[str, Any]


class MappingResponse(BaseModel):
    id: int
    name: str
    description: Optional[str] = None
    dataset_id: int
    rules: Dict[str, Any]
    is_active: bool
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class MappingListResponse(BaseModel):
    total: int
    mappings: List[MappingResponse]
