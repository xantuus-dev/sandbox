"""Base tool interface for agent actions."""

from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field


class ToolParameter(BaseModel):
    """Definition of a tool parameter."""

    name: str = Field(..., description="Parameter name")
    type: str = Field(..., description="Parameter type (string, int, bool, etc.)")
    description: str = Field(..., description="Parameter description")
    required: bool = Field(default=True, description="Whether parameter is required")
    default: Optional[Any] = Field(default=None, description="Default value")


class ToolResult(BaseModel):
    """Result from tool execution."""

    success: bool = Field(..., description="Whether execution succeeded")
    data: Any = Field(default=None, description="Result data")
    error: Optional[str] = Field(default=None, description="Error message if failed")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Additional metadata")


class BaseTool(ABC):
    """Base class for all tools/skills that agents can use.

    Tools are callable functions that agents can use to interact with
    external systems, process data, or perform actions.
    """

    def __init__(self) -> None:
        """Initialize the tool."""
        self._name: str = self.__class__.__name__
        self._description: str = ""
        self._parameters: List[ToolParameter] = []

    @property
    def name(self) -> str:
        """Get the tool name."""
        return self._name

    @property
    def description(self) -> str:
        """Get the tool description."""
        return self._description

    @property
    def parameters(self) -> List[ToolParameter]:
        """Get the tool parameters."""
        return self._parameters

    @abstractmethod
    async def execute(self, **kwargs: Any) -> ToolResult:
        """Execute the tool.

        Args:
            **kwargs: Tool parameters

        Returns:
            Tool execution result
        """
        pass

    def validate_parameters(self, params: Dict[str, Any]) -> bool:
        """Validate that all required parameters are provided.

        Args:
            params: Parameters to validate

        Returns:
            True if valid, False otherwise
        """
        for param in self._parameters:
            if param.required and param.name not in params:
                return False
        return True

    def get_schema(self) -> Dict[str, Any]:
        """Get the tool schema for LLM function calling.

        Returns:
            Tool schema dictionary
        """
        return {
            "name": self.name,
            "description": self.description,
            "parameters": {
                "type": "object",
                "properties": {
                    param.name: {
                        "type": param.type,
                        "description": param.description,
                    }
                    for param in self._parameters
                },
                "required": [p.name for p in self._parameters if p.required],
            },
        }
