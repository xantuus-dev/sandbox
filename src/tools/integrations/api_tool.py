"""API tool for making HTTP requests."""

from typing import Any
import httpx

from src.tools.base import BaseTool, ToolParameter, ToolResult


class APITool(BaseTool):
    """Tool for making HTTP API calls."""

    def __init__(self) -> None:
        """Initialize API tool."""
        super().__init__()
        self._name = "call_api"
        self._description = "Make an HTTP API request"
        self._parameters = [
            ToolParameter(
                name="url",
                type="string",
                description="API endpoint URL",
                required=True,
            ),
            ToolParameter(
                name="method",
                type="string",
                description="HTTP method (GET, POST, PUT, DELETE)",
                required=True,
            ),
            ToolParameter(
                name="headers",
                type="object",
                description="Request headers",
                required=False,
            ),
            ToolParameter(
                name="body",
                type="object",
                description="Request body (for POST/PUT)",
                required=False,
            ),
        ]

    async def execute(self, **kwargs: Any) -> ToolResult:
        """Execute the API tool.

        Args:
            **kwargs: Tool parameters

        Returns:
            Tool execution result
        """
        url = kwargs.get("url", "")
        method = kwargs.get("method", "GET").upper()
        headers = kwargs.get("headers", {})
        body = kwargs.get("body", None)

        try:
            async with httpx.AsyncClient() as client:
                if method == "GET":
                    response = await client.get(url, headers=headers)
                elif method == "POST":
                    response = await client.post(url, headers=headers, json=body)
                elif method == "PUT":
                    response = await client.put(url, headers=headers, json=body)
                elif method == "DELETE":
                    response = await client.delete(url, headers=headers)
                else:
                    return ToolResult(
                        success=False,
                        error=f"Unsupported HTTP method: {method}",
                    )

                response.raise_for_status()

                return ToolResult(
                    success=True,
                    data={
                        "status_code": response.status_code,
                        "body": response.json() if response.text else None,
                        "headers": dict(response.headers),
                    },
                )

        except Exception as e:
            return ToolResult(
                success=False,
                error=f"API call failed: {str(e)}",
            )
