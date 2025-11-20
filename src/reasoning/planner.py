"""Planning and task decomposition strategies."""

from enum import Enum
from typing import Any, Dict, List, Optional

from pydantic import BaseModel

from src.reasoning.llm_client import LLMClient, LLMMessage


class PlanningStrategy(str, Enum):
    """Supported planning strategies."""

    REACT = "react"  # Reasoning + Acting
    TREE_OF_THOUGHTS = "tree_of_thoughts"  # Tree-based exploration
    CHAIN_OF_THOUGHT = "chain_of_thought"  # Sequential reasoning
    DIRECT = "direct"  # Direct execution without complex planning


class PlanStep(BaseModel):
    """A single step in a plan."""

    step_number: int
    description: str
    tool: Optional[str] = None
    parameters: Dict[str, Any] = {}
    dependencies: List[int] = []  # Step numbers this depends on
    is_approval_required: bool = False


class Plan(BaseModel):
    """A complete execution plan."""

    goal: str
    strategy: PlanningStrategy
    steps: List[PlanStep]
    estimated_time: Optional[int] = None
    confidence: Optional[float] = None


class Planner:
    """Planning engine for task decomposition and reasoning.

    The Planner uses various strategies (ReAct, Tree of Thoughts, etc.) to
    decompose complex goals into executable steps.
    """

    def __init__(
        self,
        llm_client: LLMClient,
        strategy: PlanningStrategy = PlanningStrategy.REACT,
    ) -> None:
        """Initialize the planner.

        Args:
            llm_client: LLM client for generating plans
            strategy: Planning strategy to use
        """
        self.llm_client = llm_client
        self.strategy = strategy

    async def create_plan(
        self,
        goal: str,
        context: Optional[Dict[str, Any]] = None,
        available_tools: Optional[List[str]] = None,
    ) -> Plan:
        """Create a plan to achieve a goal.

        Args:
            goal: The goal to plan for
            context: Optional context information
            available_tools: List of available tool names

        Returns:
            A complete execution plan
        """
        if self.strategy == PlanningStrategy.REACT:
            return await self._plan_react(goal, context, available_tools)
        elif self.strategy == PlanningStrategy.CHAIN_OF_THOUGHT:
            return await self._plan_chain_of_thought(goal, context, available_tools)
        elif self.strategy == PlanningStrategy.DIRECT:
            return self._plan_direct(goal)
        else:
            raise ValueError(f"Unsupported planning strategy: {self.strategy}")

    async def _plan_react(
        self,
        goal: str,
        context: Optional[Dict[str, Any]],
        available_tools: Optional[List[str]],
    ) -> Plan:
        """Create a plan using ReAct (Reasoning + Acting) strategy.

        ReAct interleaves reasoning and action steps to solve problems.

        Args:
            goal: The goal to achieve
            context: Optional context
            available_tools: Available tools

        Returns:
            ReAct-based plan
        """
        tools_str = ", ".join(available_tools) if available_tools else "none"
        context_str = str(context) if context else "none"

        prompt = f"""You are a planning assistant. Create a detailed step-by-step plan to achieve the following goal.

Goal: {goal}

Available Tools: {tools_str}
Context: {context_str}

Instructions:
1. Break down the goal into clear, actionable steps
2. For each step, identify which tool (if any) should be used
3. Specify any dependencies between steps
4. Identify steps that require human approval
5. Use ReAct strategy: alternate between reasoning about what to do and taking actions

Provide the plan in the following format:
Step 1: [Description] [Tool: tool_name if applicable] [Requires approval: yes/no]
Step 2: [Description] [Tool: tool_name if applicable] [Depends on: step numbers]
...

Plan:"""

        messages = [
            LLMMessage(role="system", content="You are an expert planning assistant."),
            LLMMessage(role="user", content=prompt),
        ]

        response = await self.llm_client.complete(messages, max_tokens=1000)

        # Parse the response into structured steps
        steps = self._parse_plan_response(response.content)

        return Plan(
            goal=goal,
            strategy=self.strategy,
            steps=steps,
            confidence=0.8,  # TODO: Calculate actual confidence
        )

    async def _plan_chain_of_thought(
        self,
        goal: str,
        context: Optional[Dict[str, Any]],
        available_tools: Optional[List[str]],
    ) -> Plan:
        """Create a plan using Chain of Thought strategy.

        CoT breaks down reasoning into sequential logical steps.

        Args:
            goal: The goal to achieve
            context: Optional context
            available_tools: Available tools

        Returns:
            CoT-based plan
        """
        # Similar to ReAct but more focused on reasoning chains
        # TODO: Implement full CoT strategy
        return await self._plan_react(goal, context, available_tools)

    def _plan_direct(self, goal: str) -> Plan:
        """Create a simple direct execution plan.

        Args:
            goal: The goal to achieve

        Returns:
            Direct execution plan
        """
        return Plan(
            goal=goal,
            strategy=self.strategy,
            steps=[
                PlanStep(
                    step_number=1,
                    description=f"Execute: {goal}",
                    tool=None,
                    parameters={},
                )
            ],
        )

    def _parse_plan_response(self, response: str) -> List[PlanStep]:
        """Parse LLM response into structured plan steps.

        Args:
            response: LLM response text

        Returns:
            List of plan steps
        """
        steps = []
        lines = response.strip().split("\n")

        for i, line in enumerate(lines, 1):
            if line.strip() and ("step" in line.lower() or i <= 10):
                # Extract step information
                # This is a simple parser - in production, use more robust parsing
                step = PlanStep(
                    step_number=i,
                    description=line.strip(),
                    tool=None,
                    parameters={},
                )
                steps.append(step)

        return steps if steps else [
            PlanStep(step_number=1, description="Execute task", tool=None, parameters={})
        ]

    async def refine_plan(self, plan: Plan, feedback: str) -> Plan:
        """Refine an existing plan based on feedback.

        Args:
            plan: The plan to refine
            feedback: Feedback or new information

        Returns:
            Refined plan
        """
        # TODO: Implement plan refinement
        return plan
