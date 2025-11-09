"""Dataset schemas."""

from pydantic import BaseModel
from datetime import datetime
from typing import Optional, List, Dict, Any


class DatasetBase(BaseModel):
    name: str
    description: Optional[str] = None


class DatasetCreate(DatasetBase):
    pass


class DatasetResponse(DatasetBase):
    id: int
    file_path: str
    file_format: str
    dataset_type: str
    status: str
    row_count: Optional[int] = None
    column_count: Optional[int] = None
    columns: Optional[List[Dict[str, Any]]] = None
    profiling: Optional[Dict[str, Any]] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class DatasetListResponse(BaseModel):
    total: int
    datasets: List[DatasetResponse]
