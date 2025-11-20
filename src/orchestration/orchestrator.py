"""Orchestrator for coordinating multiple agents and workflows."""

from typing import Any, Dict, List, Optional
from uuid import uuid4

from src.agents.base import BaseAgent
from src.orchestration.workflow import Workflow, WorkflowStep
from src.orchestration.state import StateManager, WorkflowState


class Orchestrator:
    """Multi-agent orchestrator for coordinating complex workflows.

    The orchestrator manages the execution of multi-step, multi-agent workflows,
    handling task delegation, inter-agent communication, and state management.
    """

    def __init__(self) -> None:
        """Initialize the orchestrator."""
        self.state_manager = StateManager()
        self._active_workflows: Dict[str, Workflow] = {}
        self._agents: Dict[str, BaseAgent] = {}

    def register_agent(self, name: str, agent: BaseAgent) -> None:
        """Register an agent with the orchestrator.

        Args:
            name: Unique name for the agent
            agent: Agent instance
        """
        self._agents[name] = agent

    def unregister_agent(self, name: str) -> None:
        """Unregister an agent.

        Args:
            name: Name of the agent to unregister
        """
        if name in self._agents:
            del self._agents[name]

    def get_agent(self, name: str) -> Optional[BaseAgent]:
        """Get a registered agent.

        Args:
            name: Agent name

        Returns:
            Agent instance or None
        """
        return self._agents.get(name)

    async def execute_workflow(
        self,
        workflow: Workflow,
        context: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """Execute a workflow.

        Args:
            workflow: Workflow to execute
            context: Optional initial context

        Returns:
            Workflow execution result
        """
        workflow_id = str(uuid4())
        self._active_workflows[workflow_id] = workflow

        # Initialize workflow state
        state = self.state_manager.create_state(
            workflow_id=workflow_id,
            workflow_name=workflow.name,
        )

        if context:
            state.context.update(context)

        try:
            # Execute workflow steps
            for step in workflow.steps:
                # Update state
                state.current_step = step.step_number
                state.state = WorkflowState.EXECUTING
                self.state_manager.update_state(state)

                # Execute step
                step_result = await self._execute_step(step, state)

                # Store result
                state.results[f"step_{step.step_number}"] = step_result

                # Check for failure
                if step_result.get("status") == "failed":
                    state.state = WorkflowState.FAILED
                    self.state_manager.update_state(state)
                    break

            # Mark as completed
            if state.state != WorkflowState.FAILED:
                state.state = WorkflowState.COMPLETED
                self.state_manager.update_state(state)

            return {
                "workflow_id": workflow_id,
                "status": state.state.value,
                "results": state.results,
            }

        except Exception as e:
            state.state = WorkflowState.FAILED
            state.error = str(e)
            self.state_manager.update_state(state)

            return {
                "workflow_id": workflow_id,
                "status": "failed",
                "error": str(e),
            }

        finally:
            # Cleanup
            if workflow_id in self._active_workflows:
                del self._active_workflows[workflow_id]

    async def _execute_step(
        self,
        step: WorkflowStep,
        state: Any,
    ) -> Dict[str, Any]:
        """Execute a single workflow step.

        Args:
            step: Workflow step to execute
            state: Current workflow state

        Returns:
            Step execution result
        """
        # Get the agent for this step
        agent = self.get_agent(step.agent_name)
        if agent is None:
            return {
                "status": "failed",
                "error": f"Agent '{step.agent_name}' not found",
            }

        try:
            # Execute the agent
            result = await agent.execute(
                goal=step.description,
                context=state.context,
            )

            return result

        except Exception as e:
            return {
                "status": "failed",
                "error": str(e),
            }

    def get_workflow_state(self, workflow_id: str) -> Optional[Any]:
        """Get the state of a workflow.

        Args:
            workflow_id: Workflow ID

        Returns:
            Workflow state or None
        """
        return self.state_manager.get_state(workflow_id)

    def list_active_workflows(self) -> List[str]:
        """List all active workflow IDs.

        Returns:
            List of workflow IDs
        """
        return list(self._active_workflows.keys())

    async def pause_workflow(self, workflow_id: str) -> bool:
        """Pause a workflow.

        Args:
            workflow_id: Workflow ID

        Returns:
            True if successful
        """
        state = self.state_manager.get_state(workflow_id)
        if state:
            state.state = WorkflowState.PAUSED
            self.state_manager.update_state(state)
            return True
        return False

    async def resume_workflow(self, workflow_id: str) -> bool:
        """Resume a paused workflow.

        Args:
            workflow_id: Workflow ID

        Returns:
            True if successful
        """
        state = self.state_manager.get_state(workflow_id)
        if state and state.state == WorkflowState.PAUSED:
            state.state = WorkflowState.EXECUTING
            self.state_manager.update_state(state)
            return True
        return False
