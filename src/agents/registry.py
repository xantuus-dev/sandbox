"""Agent Registry for managing available agents."""

from typing import Dict, List, Optional, Type

from src.agents.base import BaseAgent, AgentConfig


class AgentRegistry:
    """Registry for managing and discovering available agents.

    The registry maintains a catalog of all available agent types and their
    configurations, allowing for dynamic agent instantiation and management.
    """

    def __init__(self) -> None:
        """Initialize the agent registry."""
        self._agents: Dict[str, Type[BaseAgent]] = {}
        self._configs: Dict[str, AgentConfig] = {}

    def register(
        self,
        name: str,
        agent_class: Type[BaseAgent],
        config: AgentConfig,
    ) -> None:
        """Register a new agent type.

        Args:
            name: Unique name for the agent type
            agent_class: The agent class
            config: Default configuration for this agent type
        """
        if name in self._agents:
            raise ValueError(f"Agent '{name}' is already registered")

        self._agents[name] = agent_class
        self._configs[name] = config

    def unregister(self, name: str) -> None:
        """Unregister an agent type.

        Args:
            name: Name of the agent to unregister
        """
        if name not in self._agents:
            raise ValueError(f"Agent '{name}' is not registered")

        del self._agents[name]
        del self._configs[name]

    def get(self, name: str) -> Optional[Type[BaseAgent]]:
        """Get an agent class by name.

        Args:
            name: Name of the agent

        Returns:
            Agent class or None if not found
        """
        return self._agents.get(name)

    def get_config(self, name: str) -> Optional[AgentConfig]:
        """Get the configuration for an agent type.

        Args:
            name: Name of the agent

        Returns:
            Agent configuration or None if not found
        """
        return self._configs.get(name)

    def create(
        self,
        name: str,
        config_override: Optional[AgentConfig] = None,
    ) -> BaseAgent:
        """Create a new agent instance.

        Args:
            name: Name of the agent type to create
            config_override: Optional configuration to override defaults

        Returns:
            New agent instance

        Raises:
            ValueError: If agent type is not registered
        """
        agent_class = self.get(name)
        if agent_class is None:
            raise ValueError(f"Agent '{name}' is not registered")

        config = config_override or self._configs[name]
        return agent_class(config)

    def list_agents(self) -> List[str]:
        """List all registered agent types.

        Returns:
            List of agent names
        """
        return list(self._agents.keys())

    def get_agent_info(self, name: str) -> Optional[Dict[str, str]]:
        """Get information about a registered agent.

        Args:
            name: Name of the agent

        Returns:
            Dictionary with agent information or None if not found
        """
        config = self.get_config(name)
        if config is None:
            return None

        return {
            "name": config.name,
            "description": config.description,
            "llm_model": config.llm_model,
            "tools": ", ".join(config.tools),
        }


# Global registry instance
agent_registry = AgentRegistry()
