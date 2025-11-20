"""Tool registry for managing available tools."""

from typing import Dict, List, Optional

from src.tools.base import BaseTool, ToolResult


class ToolRegistry:
    """Registry for managing and discovering available tools.

    The registry maintains a catalog of all available tools that agents
    can use to perform actions and interact with systems.
    """

    def __init__(self) -> None:
        """Initialize the tool registry."""
        self._tools: Dict[str, BaseTool] = {}

    def register(self, tool: BaseTool) -> None:
        """Register a new tool.

        Args:
            tool: The tool to register
        """
        if tool.name in self._tools:
            raise ValueError(f"Tool '{tool.name}' is already registered")

        self._tools[tool.name] = tool

    def unregister(self, name: str) -> None:
        """Unregister a tool.

        Args:
            name: Name of the tool to unregister
        """
        if name not in self._tools:
            raise ValueError(f"Tool '{name}' is not registered")

        del self._tools[name]

    def get(self, name: str) -> Optional[BaseTool]:
        """Get a tool by name.

        Args:
            name: Name of the tool

        Returns:
            Tool instance or None if not found
        """
        return self._tools.get(name)

    async def execute(self, name: str, **kwargs) -> ToolResult:
        """Execute a tool by name.

        Args:
            name: Name of the tool to execute
            **kwargs: Tool parameters

        Returns:
            Tool execution result
        """
        tool = self.get(name)
        if tool is None:
            return ToolResult(
                success=False,
                error=f"Tool '{name}' not found",
            )

        if not tool.validate_parameters(kwargs):
            return ToolResult(
                success=False,
                error=f"Invalid parameters for tool '{name}'",
            )

        try:
            return await tool.execute(**kwargs)
        except Exception as e:
            return ToolResult(
                success=False,
                error=f"Tool execution failed: {str(e)}",
            )

    def list_tools(self) -> List[str]:
        """List all registered tools.

        Returns:
            List of tool names
        """
        return list(self._tools.keys())

    def get_schemas(self) -> List[Dict]:
        """Get schemas for all tools (for LLM function calling).

        Returns:
            List of tool schemas
        """
        return [tool.get_schema() for tool in self._tools.values()]

    def get_tool_info(self, name: str) -> Optional[Dict[str, str]]:
        """Get information about a tool.

        Args:
            name: Name of the tool

        Returns:
            Dictionary with tool information or None if not found
        """
        tool = self.get(name)
        if tool is None:
            return None

        return {
            "name": tool.name,
            "description": tool.description,
            "parameters": str(len(tool.parameters)),
        }


# Global registry instance
tool_registry = ToolRegistry()
