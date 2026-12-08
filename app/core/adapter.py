
from abc import ABC, abstractmethod
from typing import Any


class AgentAdapter(ABC):
    """
    Common interface for all AI agents tested by TRACE-AI.
    Every agent adapter must implement these methods.
    """

    @property
    @abstractmethod
    def agent_id(self) -> str:
        """Return a unique identifier for the agent."""
        pass

    @property
    @abstractmethod
    def agent_name(self) -> str:
        """Return the display name of the agent."""
        pass

    @abstractmethod
    def reset(self) -> None:
        """Reset the agent's conversation or session state."""
        pass

    @abstractmethod
    def send_message(self, message: str) -> str:
        """Send a user message and return the agent's response."""
        pass
