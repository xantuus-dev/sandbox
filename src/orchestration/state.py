"""State management for workflows."""

from enum import Enum
from typing import Any, Dict, Optional
from datetime import datetime

from pydantic import BaseModel, Field


class WorkflowState(str, Enum):
    """Workflow execution states."""

    CREATED = "created"
    EXECUTING = "executing"
    PAUSED = "paused"
    WAITING_APPROVAL = "waiting_approval"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


class WorkflowStateData(BaseModel):
    """Complete state data for a workflow."""

    workflow_id: str = Field(..., description="Unique workflow ID")
    workflow_name: str = Field(..., description="Workflow name")
    state: WorkflowState = Field(default=WorkflowState.CREATED)
    current_step: int = Field(default=0, description="Current step number")
    context: Dict[str, Any] = Field(default_factory=dict, description="Workflow context")
    results: Dict[str, Any] = Field(default_factory=dict, description="Step results")
    error: Optional[str] = Field(default=None, description="Error message if failed")
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = Field(default_factory=datetime.now)


class StateManager:
    """Manager for workflow state persistence and retrieval.

    In production, this would use a database like Redis or PostgreSQL
    for persistent state storage.
    """

    def __init__(self) -> None:
        """Initialize the state manager."""
        self._states: Dict[str, WorkflowStateData] = {}

    def create_state(
        self,
        workflow_id: str,
        workflow_name: str,
    ) -> WorkflowStateData:
        """Create a new workflow state.

        Args:
            workflow_id: Unique workflow ID
            workflow_name: Workflow name

        Returns:
            New workflow state
        """
        state = WorkflowStateData(
            workflow_id=workflow_id,
            workflow_name=workflow_name,
        )
        self._states[workflow_id] = state
        return state

    def get_state(self, workflow_id: str) -> Optional[WorkflowStateData]:
        """Get workflow state.

        Args:
            workflow_id: Workflow ID

        Returns:
            Workflow state or None
        """
        return self._states.get(workflow_id)

    def update_state(self, state: WorkflowStateData) -> None:
        """Update workflow state.

        Args:
            state: Updated state
        """
        state.updated_at = datetime.now()
        self._states[state.workflow_id] = state

    def delete_state(self, workflow_id: str) -> bool:
        """Delete workflow state.

        Args:
            workflow_id: Workflow ID

        Returns:
            True if deleted, False if not found
        """
        if workflow_id in self._states:
            del self._states[workflow_id]
            return True
        return False

    def list_states(
        self,
        state_filter: Optional[WorkflowState] = None,
    ) -> list[WorkflowStateData]:
        """List all workflow states.

        Args:
            state_filter: Optional filter by state

        Returns:
            List of workflow states
        """
        states = list(self._states.values())

        if state_filter:
            states = [s for s in states if s.state == state_filter]

        return states
