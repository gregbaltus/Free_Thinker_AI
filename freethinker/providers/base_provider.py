from abc import ABC, abstractmethod

from langchain_core.language_models import BaseChatModel


class BaseProvider(ABC):
    def __init__(self, config: dict):
        self.config = config

    @abstractmethod
    def get_model(self) -> BaseChatModel:
        pass
