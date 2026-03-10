from pydantic import BaseModel
from typing import Optional, List

class QueryRequest(BaseModel):
    id: str
    entity_types: Optional[List[str]] = None
    depth: int = 3
