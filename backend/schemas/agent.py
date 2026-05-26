from pydantic import BaseModel
from typing import Dict, Optional
from datetime import datetime


class AgentRunRequest(BaseModel):
    symbol: str
    query: Optional[str] = None


class AgentStatusResponse(BaseModel):
    workflow_id: str
    status: str
    last_updated: datetime


class WorkflowLogItem(BaseModel):
    workflow_id: str
    agent_name: str
    status: str
    result: Optional[str]
    created_at: datetime
