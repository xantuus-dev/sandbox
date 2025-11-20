"""Agent management endpoints."""

from typing import Any, Dict, Optional
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from src.agents.base import AgentConfig
from src.agents.registry import agent_registry

router = APIRouter()


class AgentExecuteRequest(BaseModel):
    """Request to execute an agent."""

    goal: str
    context: Optional[Dict[str, Any]] = None


class AgentCreateRequest(BaseModel):
    """Request to create an agent."""

    config: AgentConfig


@router.get("/agents")
async def list_agents():
    """List all registered agents.

    Returns:
        List of agent names
    """
    agents = agent_registry.list_agents()
    return {
        "agents": agents,
        "count": len(agents),
    }


@router.get("/agents/{agent_name}")
async def get_agent(agent_name: str):
    """Get agent information.

    Args:
        agent_name: Agent name

    Returns:
        Agent information
    """
    info = agent_registry.get_agent_info(agent_name)
    if info is None:
        raise HTTPException(status_code=404, detail=f"Agent '{agent_name}' not found")

    return info


@router.post("/agents/{agent_name}/execute")
async def execute_agent(agent_name: str, request: AgentExecuteRequest):
    """Execute an agent.

    Args:
        agent_name: Agent name
        request: Execution request

    Returns:
        Execution result
    """
    try:
        agent = agent_registry.create(agent_name)
        result = await agent.execute(
            goal=request.goal,
            context=request.context,
        )
        return result

    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Execution failed: {str(e)}")


@router.post("/agents")
async def create_agent(request: AgentCreateRequest):
    """Register a new agent.

    Args:
        request: Agent creation request

    Returns:
        Success message
    """
    try:
        from src.agents.base import BaseAgent

        agent_registry.register(
            name=request.config.name,
            agent_class=BaseAgent,
            config=request.config,
        )

        return {
            "message": f"Agent '{request.config.name}' created successfully",
            "name": request.config.name,
        }

    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to create agent: {str(e)}")
