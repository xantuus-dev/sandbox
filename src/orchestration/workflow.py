"""Workflow definitions for multi-step processes."""

from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field


class WorkflowStep(BaseModel):
    """A single step in a workflow."""

    step_number: int = Field(..., description="Step number in sequence")
    name: str = Field(..., description="Step name")
    description: str = Field(..., description="Step description")
    agent_name: str = Field(..., description="Name of agent to execute this step")
    parameters: Dict[str, Any] = Field(default_factory=dict, description="Step parameters")
    dependencies: List[int] = Field(
        default_factory=list,
        description="Step numbers this depends on",
    )
    require_approval: bool = Field(
        default=False,
        description="Whether this step requires human approval",
    )
    timeout: Optional[int] = Field(
        default=None,
        description="Timeout in seconds",
    )


class Workflow(BaseModel):
    """A complete workflow definition."""

    name: str = Field(..., description="Workflow name")
    description: str = Field(..., description="Workflow description")
    steps: List[WorkflowStep] = Field(..., description="Workflow steps")
    metadata: Dict[str, Any] = Field(
        default_factory=dict,
        description="Additional metadata",
    )

    def validate_workflow(self) -> bool:
        """Validate the workflow structure.

        Returns:
            True if valid, False otherwise
        """
        # Check for duplicate step numbers
        step_numbers = [s.step_number for s in self.steps]
        if len(step_numbers) != len(set(step_numbers)):
            return False

        # Check dependencies are valid
        for step in self.steps:
            for dep in step.dependencies:
                if dep not in step_numbers or dep >= step.step_number:
                    return False

        return True

    def get_step(self, step_number: int) -> Optional[WorkflowStep]:
        """Get a specific step.

        Args:
            step_number: Step number

        Returns:
            Workflow step or None
        """
        for step in self.steps:
            if step.step_number == step_number:
                return step
        return None

    def get_next_steps(self, current_step: int) -> List[WorkflowStep]:
        """Get the next steps that can be executed.

        Args:
            current_step: Current step number

        Returns:
            List of next executable steps
        """
        next_steps = []
        for step in self.steps:
            if step.step_number > current_step:
                # Check if all dependencies are satisfied
                if all(dep <= current_step for dep in step.dependencies):
                    next_steps.append(step)

        return next_steps
