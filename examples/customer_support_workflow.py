"""Example: Customer Support Multi-Agent Workflow.

This workflow demonstrates multi-agent coordination for customer support,
with specialized agents for triage, research, and response.
"""

import asyncio
from src.agents.base import BaseAgent, AgentConfig
from src.agents.registry import agent_registry
from src.orchestration.orchestrator import Orchestrator
from src.orchestration.workflow import Workflow, WorkflowStep
from src.tools.integrations.email_tool import EmailTool
from src.tools.integrations.api_tool import APITool
from src.tools.registry import tool_registry


async def main():
    """Run the customer support workflow example."""

    # Register tools
    tool_registry.register(EmailTool())
    tool_registry.register(APITool())

    # Create specialized agents
    triage_config = AgentConfig(
        name="support_triage",
        description="Triages customer support tickets and routes them appropriately",
        tools=["call_api"],
    )

    research_config = AgentConfig(
        name="knowledge_researcher",
        description="Researches knowledge base and documentation to find solutions",
        tools=["call_api"],
        enable_memory=True,
    )

    response_config = AgentConfig(
        name="response_writer",
        description="Writes professional customer support responses",
        tools=["send_email"],
    )

    # Register agents
    for name, config in [
        ("support_triage", triage_config),
        ("knowledge_researcher", research_config),
        ("response_writer", response_config),
    ]:
        agent_registry.register(name, BaseAgent, config)

    # Create orchestrator
    orchestrator = Orchestrator()

    # Register agents with orchestrator
    orchestrator.register_agent("support_triage", agent_registry.create("support_triage"))
    orchestrator.register_agent("knowledge_researcher", agent_registry.create("knowledge_researcher"))
    orchestrator.register_agent("response_writer", agent_registry.create("response_writer"))

    # Define workflow
    workflow = Workflow(
        name="customer_support_resolution",
        description="End-to-end customer support ticket resolution",
        steps=[
            WorkflowStep(
                step_number=1,
                name="Triage",
                description="Analyze ticket and determine priority and category",
                agent_name="support_triage",
            ),
            WorkflowStep(
                step_number=2,
                name="Research",
                description="Search knowledge base for relevant solutions",
                agent_name="knowledge_researcher",
                dependencies=[1],
            ),
            WorkflowStep(
                step_number=3,
                name="Respond",
                description="Draft and send response to customer",
                agent_name="response_writer",
                dependencies=[2],
                require_approval=True,
            ),
        ],
    )

    # Execute workflow
    print("🚀 Starting Customer Support Workflow...")
    print("=" * 60)

    result = await orchestrator.execute_workflow(
        workflow=workflow,
        context={
            "ticket_id": "TKT-12345",
            "customer": "john.doe@example.com",
            "subject": "Unable to login to account",
            "message": "I've been trying to login but keep getting an error.",
        },
    )

    print("\n" + "=" * 60)
    print("📊 Workflow Result:")
    print(f"Workflow ID: {result['workflow_id']}")
    print(f"Status: {result['status']}")
    print("=" * 60)


if __name__ == "__main__":
    asyncio.run(main())
