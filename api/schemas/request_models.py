from pydantic import BaseModel, Field
from typing import Dict, List, Optional

class MachineParam(BaseModel):
    id: str
    process_time: float
    failure_prob: float

class OptimizationRequest(BaseModel):
    budget: float = Field(..., gt=0)
    machines: Optional[List[MachineParam]] = None

class SystemStatus(BaseModel):
    status: str
    db_connected: bool
    mlflow_tracking: str