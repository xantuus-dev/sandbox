"""Structured logging for the platform."""

import logging
import sys
from typing import Any, Dict

import structlog

from src.config import settings


def configure_logging() -> None:
    """Configure structured logging for the application."""
    logging.basicConfig(
        format="%(message)s",
        stream=sys.stdout,
        level=getattr(logging, settings.log_level.upper()),
    )

    structlog.configure(
        processors=[
            structlog.stdlib.filter_by_level,
            structlog.stdlib.add_logger_name,
            structlog.stdlib.add_log_level,
            structlog.stdlib.PositionalArgumentsFormatter(),
            structlog.processors.TimeStamper(fmt="iso"),
            structlog.processors.StackInfoRenderer(),
            structlog.processors.format_exc_info,
            structlog.processors.UnicodeDecoder(),
            structlog.processors.JSONRenderer(),
        ],
        context_class=dict,
        logger_factory=structlog.stdlib.LoggerFactory(),
        cache_logger_on_first_use=True,
    )


def get_logger(name: str) -> Any:
    """Get a structured logger instance.

    Args:
        name: Logger name

    Returns:
        Structured logger
    """
    return structlog.get_logger(name)


class AgentLogger:
    """Specialized logger for agent operations."""

    def __init__(self, agent_name: str) -> None:
        """Initialize agent logger.

        Args:
            agent_name: Name of the agent
        """
        self.logger = get_logger("agent")
        self.agent_name = agent_name

    def log_execution_start(self, goal: str, context: Dict[str, Any]) -> None:
        """Log agent execution start.

        Args:
            goal: Agent goal
            context: Execution context
        """
        self.logger.info(
            "agent_execution_start",
            agent=self.agent_name,
            goal=goal,
            context=context,
        )

    def log_execution_end(
        self,
        status: str,
        duration: float,
        result: Any,
    ) -> None:
        """Log agent execution end.

        Args:
            status: Execution status
            duration: Duration in seconds
            result: Execution result
        """
        self.logger.info(
            "agent_execution_end",
            agent=self.agent_name,
            status=status,
            duration=duration,
            result=result,
        )

    def log_planning(self, plan: list[str]) -> None:
        """Log agent planning.

        Args:
            plan: Generated plan
        """
        self.logger.info(
            "agent_planning",
            agent=self.agent_name,
            plan=plan,
        )

    def log_action(self, action: str, parameters: Dict[str, Any]) -> None:
        """Log agent action.

        Args:
            action: Action taken
            parameters: Action parameters
        """
        self.logger.info(
            "agent_action",
            agent=self.agent_name,
            action=action,
            parameters=parameters,
        )

    def log_observation(self, observation: str) -> None:
        """Log agent observation.

        Args:
            observation: Observation text
        """
        self.logger.info(
            "agent_observation",
            agent=self.agent_name,
            observation=observation,
        )

    def log_error(self, error: str, exception: Exception) -> None:
        """Log agent error.

        Args:
            error: Error description
            exception: Exception object
        """
        self.logger.error(
            "agent_error",
            agent=self.agent_name,
            error=error,
            exception=str(exception),
        )
