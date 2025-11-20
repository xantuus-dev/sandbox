# Xantuus AI - Quick Start Guide

Get up and running with the Xantuus AI Agentic Process Automation platform in minutes.

## Prerequisites

- Python 3.11 or higher
- Docker and Docker Compose (optional, for full stack)
- API keys for LLM providers (OpenAI, Anthropic, or Google)

## Installation

### 1. Clone the Repository

```bash
git clone <repository-url>
cd xantuus-ai
```

### 2. Create Virtual Environment

```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment

```bash
cp .env.example .env
# Edit .env and add your API keys
```

Required environment variables:
- `OPENAI_API_KEY` - Your OpenAI API key
- `ANTHROPIC_API_KEY` - Your Anthropic API key (optional)
- `GOOGLE_API_KEY` - Your Google API key (optional)

## Running the Platform

### Option 1: Run API Server

```bash
python -m src.api.main
```

The API will be available at `http://localhost:8000`

API Documentation: `http://localhost:8000/docs`

### Option 2: Run with Docker Compose

```bash
docker-compose up -d
```

This starts:
- Xantuus AI API
- PostgreSQL database
- Redis cache
- ChromaDB vector database

### Option 3: Run Examples

```bash
# Invoice Processing Agent
python examples/invoice_processing_agent.py

# Customer Support Workflow
python examples/customer_support_workflow.py
```

## Quick Examples

### 1. Create and Execute a Simple Agent

```python
import asyncio
from src.agents.base import BaseAgent, AgentConfig

async def main():
    # Configure agent
    config = AgentConfig(
        name="data_analyst",
        description="Analyzes data and generates insights",
        llm_model="gpt-4-turbo-preview",
        tools=["query_database"],
    )

    # Create and execute
    agent = BaseAgent(config)
    result = await agent.execute(
        goal="Analyze sales data for Q4 2024",
        context={"year": 2024, "quarter": 4}
    )

    print(f"Status: {result['status']}")
    print(f"Result: {result}")

asyncio.run(main())
```

### 2. Use the REST API

```bash
# Check health
curl http://localhost:8000/api/v1/health

# List available agents
curl http://localhost:8000/api/v1/agents

# Execute an agent
curl -X POST http://localhost:8000/api/v1/agents/invoice_processor/execute \
  -H "Content-Type: application/json" \
  -d '{"goal": "Process invoice INV-001", "context": {"invoice_id": "INV-001"}}'
```

### 3. Create a Multi-Agent Workflow

```python
from src.orchestration.workflow import Workflow, WorkflowStep
from src.orchestration.orchestrator import Orchestrator

workflow = Workflow(
    name="data_pipeline",
    description="Extract, transform, and load data",
    steps=[
        WorkflowStep(
            step_number=1,
            name="Extract",
            description="Extract data from source",
            agent_name="data_extractor",
        ),
        WorkflowStep(
            step_number=2,
            name="Transform",
            description="Clean and transform data",
            agent_name="data_transformer",
            dependencies=[1],
        ),
        WorkflowStep(
            step_number=3,
            name="Load",
            description="Load data to destination",
            agent_name="data_loader",
            dependencies=[2],
        ),
    ],
)

orchestrator = Orchestrator()
result = await orchestrator.execute_workflow(workflow)
```

## Architecture Overview

```
src/
├── agents/          # Agent implementations
├── reasoning/       # LLM and planning logic
├── tools/           # Tool integrations
├── memory/          # Memory and RAG system
├── orchestration/   # Multi-agent coordination
├── governance/      # Security and compliance
├── observability/   # Logging and monitoring
└── api/            # REST API
```

## Key Concepts

### Agents
Autonomous entities that can reason, plan, and execute tasks using tools.

### Tools
Callable functions that agents use to interact with systems (APIs, databases, email, etc.).

### Workflows
Multi-step processes that coordinate multiple agents to achieve complex goals.

### Memory
- **Short-term**: Current task context
- **Long-term**: RAG-based knowledge retrieval

### Orchestration
Manages multi-agent workflows, state, and inter-agent communication.

### Governance
- Authentication & Authorization
- Audit logging
- Human-in-the-Loop (HITL) approval gates

## Next Steps

1. **Explore Examples**: Check the `examples/` directory for use cases
2. **Read Documentation**: See `docs/` for detailed guides
3. **Create Custom Agents**: Extend `BaseAgent` for specialized behaviors
4. **Add Tools**: Implement `BaseTool` for custom integrations
5. **Deploy**: Use Docker/Kubernetes configs in `kubernetes/`

## Testing

```bash
# Run all tests
pytest tests/ -v

# Run with coverage
pytest tests/ --cov=src --cov-report=html

# Run specific test
pytest tests/test_agents.py -v
```

## Common Issues

### Import Errors
Make sure you're in the virtual environment and have installed all dependencies:
```bash
pip install -r requirements.txt
```

### API Key Issues
Verify your `.env` file has valid API keys:
```bash
cat .env | grep API_KEY
```

### Port Already in Use
Change the port in `.env`:
```bash
API_PORT=8001
```

## Support

For issues and questions:
- GitHub Issues: [Repository Issues](https://github.com/xantuus-ai/xantuus-ai/issues)
- Documentation: `docs/` directory
- Email: support@xantuus.ai

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) for development guidelines.
