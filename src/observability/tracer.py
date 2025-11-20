"""Distributed tracing for agent operations."""

from functools import wraps
from typing import Any, Callable
import time


def trace_agent_execution(func: Callable) -> Callable:
    """Decorator to trace agent execution.

    Args:
        func: Function to trace

    Returns:
        Wrapped function
    """
    @wraps(func)
    async def wrapper(*args: Any, **kwargs: Any) -> Any:
        start_time = time.time()

        # TODO: Implement actual OpenTelemetry tracing
        # For now, just timing
        try:
            result = await func(*args, **kwargs)
            duration = time.time() - start_time

            print(f"[TRACE] {func.__name__} completed in {duration:.2f}s")

            return result

        except Exception as e:
            duration = time.time() - start_time
            print(f"[TRACE] {func.__name__} failed after {duration:.2f}s: {e}")
            raise

    return wrapper


def trace_tool_execution(func: Callable) -> Callable:
    """Decorator to trace tool execution.

    Args:
        func: Function to trace

    Returns:
        Wrapped function
    """
    @wraps(func)
    async def wrapper(*args: Any, **kwargs: Any) -> Any:
        start_time = time.time()

        # TODO: Implement actual OpenTelemetry tracing
        try:
            result = await func(*args, **kwargs)
            duration = time.time() - start_time

            print(f"[TRACE] Tool {func.__name__} completed in {duration:.2f}s")

            return result

        except Exception as e:
            duration = time.time() - start_time
            print(f"[TRACE] Tool {func.__name__} failed after {duration:.2f}s: {e}")
            raise

    return wrapper
