"""Tool management endpoints."""

from typing import Any, Dict
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from src.tools.registry import tool_registry

router = APIRouter()


class ToolExecuteRequest(BaseModel):
    """Request to execute a tool."""

    parameters: Dict[str, Any]


@router.get("/tools")
async def list_tools():
    """List all registered tools.

    Returns:
        List of tool names
    """
    tools = tool_registry.list_tools()
    return {
        "tools": tools,
        "count": len(tools),
    }


@router.get("/tools/schemas")
async def get_tool_schemas():
    """Get schemas for all tools.

    Returns:
        Tool schemas for LLM function calling
    """
    schemas = tool_registry.get_schemas()
    return {
        "schemas": schemas,
        "count": len(schemas),
    }


@router.get("/tools/{tool_name}")
async def get_tool(tool_name: str):
    """Get tool information.

    Args:
        tool_name: Tool name

    Returns:
        Tool information
    """
    info = tool_registry.get_tool_info(tool_name)
    if info is None:
        raise HTTPException(status_code=404, detail=f"Tool '{tool_name}' not found")

    return info


@router.post("/tools/{tool_name}/execute")
async def execute_tool(tool_name: str, request: ToolExecuteRequest):
    """Execute a tool.

    Args:
        tool_name: Tool name
        request: Execution request

    Returns:
        Tool execution result
    """
    result = await tool_registry.execute(tool_name, **request.parameters)

    if not result.success:
        raise HTTPException(status_code=400, detail=result.error)

    return result.dict()
