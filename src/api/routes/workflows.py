"""Workflow management endpoints."""

from typing import Any, Dict, Optional
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from src.orchestration.workflow import Workflow
from src.orchestration.orchestrator import Orchestrator

router = APIRouter()

# Global orchestrator instance
orchestrator = Orchestrator()


class WorkflowExecuteRequest(BaseModel):
    """Request to execute a workflow."""

    workflow: Workflow
    context: Optional[Dict[str, Any]] = None


@router.post("/workflows/execute")
async def execute_workflow(request: WorkflowExecuteRequest):
    """Execute a workflow.

    Args:
        request: Workflow execution request

    Returns:
        Execution result
    """
    try:
        # Validate workflow
        if not request.workflow.validate_workflow():
            raise HTTPException(
                status_code=400,
                detail="Invalid workflow structure",
            )

        result = await orchestrator.execute_workflow(
            workflow=request.workflow,
            context=request.context,
        )

        return result

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Workflow execution failed: {str(e)}",
        )


@router.get("/workflows/active")
async def list_active_workflows():
    """List active workflows.

    Returns:
        List of active workflow IDs
    """
    workflows = orchestrator.list_active_workflows()
    return {
        "workflows": workflows,
        "count": len(workflows),
    }


@router.get("/workflows/{workflow_id}")
async def get_workflow_state(workflow_id: str):
    """Get workflow state.

    Args:
        workflow_id: Workflow ID

    Returns:
        Workflow state
    """
    state = orchestrator.get_workflow_state(workflow_id)
    if state is None:
        raise HTTPException(
            status_code=404,
            detail=f"Workflow '{workflow_id}' not found",
        )

    return state.dict()


@router.post("/workflows/{workflow_id}/pause")
async def pause_workflow(workflow_id: str):
    """Pause a workflow.

    Args:
        workflow_id: Workflow ID

    Returns:
        Success message
    """
    success = await orchestrator.pause_workflow(workflow_id)
    if not success:
        raise HTTPException(
            status_code=404,
            detail=f"Workflow '{workflow_id}' not found",
        )

    return {"message": f"Workflow '{workflow_id}' paused"}


@router.post("/workflows/{workflow_id}/resume")
async def resume_workflow(workflow_id: str):
    """Resume a paused workflow.

    Args:
        workflow_id: Workflow ID

    Returns:
        Success message
    """
    success = await orchestrator.resume_workflow(workflow_id)
    if not success:
        raise HTTPException(
            status_code=404,
            detail=f"Workflow '{workflow_id}' not found or not paused",
        )

    return {"message": f"Workflow '{workflow_id}' resumed"}
