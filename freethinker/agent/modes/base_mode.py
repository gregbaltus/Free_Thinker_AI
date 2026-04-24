from abc import ABC, abstractmethod

from langchain_core.language_models import BaseChatModel

from ..context import AgentContext
from ..prompt_builder import PromptBuilder


class BaseMode(ABC):
    def __init__(self, model: BaseChatModel, prompt_builder: PromptBuilder):
        self.model = model
        self.prompt_builder = prompt_builder

    @abstractmethod
    def execute(self, context: AgentContext, **kwargs) -> str:
        pass
