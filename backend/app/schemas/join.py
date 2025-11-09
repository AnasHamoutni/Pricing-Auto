"""Join schemas."""

from pydantic import BaseModel
from typing import Optional, List, Dict, Any


class JoinRequest(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    primes_dataset_id: int
    sinistres_dataset_id: int
    join_keys: List[str]


class JoinResponse(BaseModel):
    dataset_id: int
    output_path: str
    row_count: int
    join_stats: Dict[str, Any]
