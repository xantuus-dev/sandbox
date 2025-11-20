"""Tests for agent functionality."""

import pytest
from src.agents.base import BaseAgent, AgentConfig, AgentState
from src.agents.registry import AgentRegistry


def test_agent_config_creation():
    """Test creating agent configuration."""
    config = AgentConfig(
        name="test_agent",
        description="Test agent",
        llm_model="gpt-4",
        tools=["tool1", "tool2"],
    )

    assert config.name == "test_agent"
    assert config.description == "Test agent"
    assert len(config.tools) == 2


def test_agent_creation():
    """Test creating an agent instance."""
    config = AgentConfig(
        name="test_agent",
        description="Test agent",
    )

    agent = BaseAgent(config)

    assert agent.config.name == "test_agent"
    assert agent.context.state == AgentState.IDLE


@pytest.mark.asyncio
async def test_agent_execution():
    """Test basic agent execution."""
    config = AgentConfig(
        name="test_agent",
        description="Test agent",
    )

    agent = BaseAgent(config)
    result = await agent.execute(goal="Test goal")

    assert result["status"] == "success"
    assert "agent_id" in result


def test_agent_registry():
    """Test agent registry functionality."""
    registry = AgentRegistry()

    config = AgentConfig(
        name="test_agent",
        description="Test agent",
    )

    registry.register("test_agent", BaseAgent, config)

    assert "test_agent" in registry.list_agents()

    agent = registry.create("test_agent")
    assert agent is not None
    assert agent.config.name == "test_agent"


def test_agent_registry_duplicate():
    """Test registering duplicate agent."""
    registry = AgentRegistry()

    config = AgentConfig(
        name="test_agent",
        description="Test agent",
    )

    registry.register("test_agent", BaseAgent, config)

    with pytest.raises(ValueError):
        registry.register("test_agent", BaseAgent, config)
