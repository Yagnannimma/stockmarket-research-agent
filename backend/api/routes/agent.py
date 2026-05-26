from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from backend.api.dependencies import get_db, get_current_active_user
from backend.schemas.agent import AgentRunRequest, AgentStatusResponse, WorkflowLogItem
from backend.services.agent import run_agent_workflow, get_workflow_status, get_workflow_logs

router = APIRouter()


@router.post("/run", response_model=AgentStatusResponse)
async def run_workflow(payload: AgentRunRequest, user=Depends(get_current_active_user), db: AsyncSession = Depends(get_db)):
    workflow_id = await run_agent_workflow(symbol=payload.symbol, query=payload.query, user_id=user.id, db=db)
    status = await get_workflow_status(db, workflow_id)
    return status


@router.get("/status/{workflow_id}", response_model=AgentStatusResponse)
async def workflow_status(workflow_id: str, user=Depends(get_current_active_user), db: AsyncSession = Depends(get_db)):
    status = await get_workflow_status(db, workflow_id)
    if status is None:
        raise HTTPException(status_code=404, detail="Workflow not found")
    return status


@router.get("/logs/{workflow_id}", response_model=list[WorkflowLogItem])
async def workflow_logs(workflow_id: str, user=Depends(get_current_active_user), db: AsyncSession = Depends(get_db)):
    logs = await get_workflow_logs(db, workflow_id)
    return logs
