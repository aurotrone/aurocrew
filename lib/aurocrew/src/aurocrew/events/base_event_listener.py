"""Base event listener for Aurocrew event system."""

from abc import ABC, abstractmethod

from aurocrew.events.event_bus import AurocrewEventsBus, aurocrew_event_bus


class BaseEventListener(ABC):
    """Abstract base class for event listeners."""

    verbose: bool = False

    def __init__(self) -> None:
        """Initialize the event listener and register handlers."""
        super().__init__()
        self.setup_listeners(aurocrew_event_bus)
        aurocrew_event_bus.validate_dependencies()

    @abstractmethod
    def setup_listeners(self, aurocrew_event_bus: AurocrewEventsBus) -> None:
        """Setup event listeners on the event bus.

        Args:
            aurocrew_event_bus: The event bus to register listeners on.
        """
