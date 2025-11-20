"""Example: Invoice Processing Agent.

This agent demonstrates automated invoice processing - a high-value use case
for agentic automation that goes beyond simple RPA.
"""

import asyncio
from src.agents.base import BaseAgent, AgentConfig
from src.agents.registry import agent_registry
from src.tools.integrations.email_tool import EmailTool
from src.tools.integrations.database_tool import DatabaseQueryTool
from src.tools.registry import tool_registry


async def main():
    """Run the invoice processing agent example."""

    # Register tools
    tool_registry.register(EmailTool())
    tool_registry.register(DatabaseQueryTool())

    # Create agent configuration
    config = AgentConfig(
        name="invoice_processor",
        description="Processes invoices end-to-end: extraction, validation, and payment",
        llm_model="gpt-4-turbo-preview",
        temperature=0.3,  # Lower temperature for more deterministic behavior
        tools=["send_email", "query_database"],
        enable_memory=True,
        require_approval=True,  # Requires human approval before payment
    )

    # Register the agent
    agent_registry.register(
        name="invoice_processor",
        agent_class=BaseAgent,
        config=config,
    )

    # Create agent instance
    agent = agent_registry.create("invoice_processor")
    agent.set_tools_registry(tool_registry)

    # Execute the agent
    print("🚀 Starting Invoice Processing Agent...")
    print("=" * 60)

    result = await agent.execute(
        goal="Process invoice INV-2024-001: Extract data, validate against PO, and initiate payment",
        context={
            "invoice_id": "INV-2024-001",
            "vendor": "Acme Corp",
            "amount": 15000.00,
            "currency": "USD",
        },
    )

    print("\n" + "=" * 60)
    print("📊 Execution Result:")
    print(f"Status: {result['status']}")
    print(f"Agent ID: {result['agent_id']}")
    print(f"Actions Taken: {len(result.get('actions_taken', []))}")
    print("=" * 60)


if __name__ == "__main__":
    asyncio.run(main())
