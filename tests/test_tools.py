"""Tests for tool functionality."""

import pytest
from src.tools.base import BaseTool, ToolParameter, ToolResult
from src.tools.registry import ToolRegistry


class MockTool(BaseTool):
    """Mock tool for testing."""

    def __init__(self):
        super().__init__()
        self._name = "mock_tool"
        self._description = "Mock tool for testing"
        self._parameters = [
            ToolParameter(
                name="param1",
                type="string",
                description="Test parameter",
                required=True,
            )
        ]

    async def execute(self, **kwargs):
        return ToolResult(
            success=True,
            data={"result": kwargs.get("param1")},
        )


@pytest.mark.asyncio
async def test_tool_execution():
    """Test basic tool execution."""
    tool = MockTool()
    result = await tool.execute(param1="test_value")

    assert result.success is True
    assert result.data["result"] == "test_value"


def test_tool_schema():
    """Test tool schema generation."""
    tool = MockTool()
    schema = tool.get_schema()

    assert schema["name"] == "mock_tool"
    assert "parameters" in schema
    assert "param1" in schema["parameters"]["properties"]


def test_tool_registry():
    """Test tool registry functionality."""
    registry = ToolRegistry()
    tool = MockTool()

    registry.register(tool)

    assert "mock_tool" in registry.list_tools()

    retrieved_tool = registry.get("mock_tool")
    assert retrieved_tool is not None
    assert retrieved_tool.name == "mock_tool"


@pytest.mark.asyncio
async def test_tool_registry_execution():
    """Test tool execution through registry."""
    registry = ToolRegistry()
    tool = MockTool()
    registry.register(tool)

    result = await registry.execute("mock_tool", param1="test")

    assert result.success is True
    assert result.data["result"] == "test"
