from .base_sender import BaseSender


class NullSender(BaseSender):
    """No-op sender used when --sendServer is not passed."""

    def send(self, text: str) -> None:
        pass
