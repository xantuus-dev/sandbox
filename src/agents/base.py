"""Base Agent class for Xantuus AI platform.

This module provides the foundational Agent class that all specialized agents inherit from.
It includes reasoning capabilities, tool usage, and memory management.
"""

from enum import Enum
from typing import Any, Dict, List, Optional
from uuid import uuid4

from pydantic import BaseModel, Field


class AgentState(str, Enum):
    """Agent execution states."""

    IDLE = "idle"
    PLANNING = "planning"
    EXECUTING = "executing"
    WAITING_FOR_APPROVAL = "waiting_for_approval"
    COMPLETED = "completed"
    FAILED = "failed"
    PAUSED = "paused"


class AgentConfig(BaseModel):
    """Configuration for an agent."""

    name: str = Field(..., description="Unique name for the agent")
    description: str = Field(..., description="Description of the agent's purpose")
    llm_provider: str = Field(default="openai", description="LLM provider to use")
    llm_model: str = Field(default="gpt-4-turbo-preview", description="LLM model to use")
    temperature: float = Field(default=0.7, ge=0.0, le=2.0, description="LLM temperature")
    max_iterations: int = Field(default=10, ge=1, description="Maximum reasoning iterations")
    timeout: int = Field(default=300, ge=1, description="Timeout in seconds")
    tools: List[str] = Field(default_factory=list, description="Available tool names")
    enable_memory: bool = Field(default=True, description="Enable memory/RAG")
    require_approval: bool = Field(default=False, description="Require human approval")


class AgentContext(BaseModel):
    """Runtime context for an agent."""

    agent_id: str = Field(default_factory=lambda: str(uuid4()))
    state: AgentState = Field(default=AgentState.IDLE)
    goal: Optional[str] = None
    plan: List[str] = Field(default_factory=list)
    current_step: int = 0
    observations: List[str] = Field(default_factory=list)
    actions_taken: List[Dict[str, Any]] = Field(default_factory=list)
    metadata: Dict[str, Any] = Field(default_factory=dict)


class BaseAgent:
    """Base Agent class with reasoning and tool execution capabilities.

    This class provides the core functionality for all agents in the Xantuus AI platform:
    - Task planning and decomposition
    - Tool/skill execution
    - Memory and context management
    - State tracking
    - Human-in-the-loop integration points
    """

    def __init__(self, config: AgentConfig) -> None:
        """Initialize the agent.

        Args:
            config: Agent configuration
        """
        self.config = config
        self.context = AgentContext()
        self._tools_registry: Optional[Any] = None
        self._memory: Optional[Any] = None
        self._llm_client: Optional[Any] = None

    def set_tools_registry(self, registry: Any) -> None:
        """Set the tools registry for this agent.

        Args:
            registry: Tools registry instance
        """
        self._tools_registry = registry

    def set_memory(self, memory: Any) -> None:
        """Set the memory system for this agent.

        Args:
            memory: Memory system instance
        """
        self._memory = memory

    def set_llm_client(self, client: Any) -> None:
        """Set the LLM client for this agent.

        Args:
            client: LLM client instance
        """
        self._llm_client = client

    async def execute(self, goal: str, context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Execute the agent to achieve a goal.

        Args:
            goal: The goal or task to accomplish
            context: Optional additional context

        Returns:
            Result dictionary with outcome and metadata
        """
        self.context.goal = goal
        self.context.state = AgentState.PLANNING
        self.context.metadata.update(context or {})

        try:
            # Phase 1: Planning
            plan = await self._create_plan(goal)
            self.context.plan = plan

            # Phase 2: Execution
            self.context.state = AgentState.EXECUTING
            result = await self._execute_plan(plan)

            self.context.state = AgentState.COMPLETED
            return {
                "status": "success",
                "result": result,
                "agent_id": self.context.agent_id,
                "actions_taken": self.context.actions_taken,
            }

        except Exception as e:
            self.context.state = AgentState.FAILED
            return {
                "status": "failed",
                "error": str(e),
                "agent_id": self.context.agent_id,
            }

    async def _create_plan(self, goal: str) -> List[str]:
        """Create a plan to achieve the goal.

        This uses the LLM to decompose the goal into actionable steps.

        Args:
            goal: The goal to plan for

        Returns:
            List of planned steps
        """
        # TODO: Implement actual LLM-based planning
        # For now, return a simple single-step plan
        return [f"Execute: {goal}"]

    async def _execute_plan(self, plan: List[str]) -> Any:
        """Execute the planned steps.

        Args:
            plan: List of steps to execute

        Returns:
            Final execution result
        """
        results = []

        for i, step in enumerate(plan):
            self.context.current_step = i

            # Check if approval is required
            if self.config.require_approval:
                self.context.state = AgentState.WAITING_FOR_APPROVAL
                # TODO: Implement actual approval mechanism

            # Execute the step
            step_result = await self._execute_step(step)
            results.append(step_result)

            # Record action
            self.context.actions_taken.append({
                "step": i,
                "action": step,
                "result": step_result,
            })

        return results

    async def _execute_step(self, step: str) -> Any:
        """Execute a single step.

        Args:
            step: The step to execute

        Returns:
            Step execution result
        """
        # TODO: Implement actual step execution with tool calling
        return {"step": step, "status": "executed"}

    def get_state(self) -> Dict[str, Any]:
        """Get the current state of the agent.

        Returns:
            Dictionary representation of agent state
        """
        return {
            "agent_id": self.context.agent_id,
            "name": self.config.name,
            "state": self.context.state.value,
            "goal": self.context.goal,
            "current_step": self.context.current_step,
            "total_steps": len(self.context.plan),
            "actions_taken": len(self.context.actions_taken),
        }

    def pause(self) -> None:
        """Pause the agent execution."""
        self.context.state = AgentState.PAUSED

    def resume(self) -> None:
        """Resume the agent execution."""
        self.context.state = AgentState.EXECUTING
