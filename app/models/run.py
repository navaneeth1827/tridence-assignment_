from typing import Dict, Any, List
from pydantic import BaseModel


class RunRequest(BaseModel):
    graph_id: str
    initial_state: Dict[str, Any] = {}


class RunResponse(BaseModel):
    run_id: str
    final_state: Dict[str, Any]
    log: List[str]
    status: str  # "running", "completed", "failed"


class StateResponse(BaseModel):
    run_id: str
    state: Dict[str, Any]
    log: List[str]
    status: str
