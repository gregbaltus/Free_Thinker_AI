from abc import ABC, abstractmethod


class BaseSender(ABC):
    @abstractmethod
    def send(self, text: str) -> None:
        """Send a single thought to the backend. session_id is held by the implementation."""
        pass

    def flush_queue(self) -> None:
        """Attempt to drain any pending messages from a previous failed send. No-op by default."""
        pass
