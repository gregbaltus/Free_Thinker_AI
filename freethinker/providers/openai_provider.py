from langchain_core.language_models import BaseChatModel
from langchain_openai import ChatOpenAI

from .base_provider import BaseProvider


class OpenAIProvider(BaseProvider):
    def get_model(self) -> BaseChatModel:
        return ChatOpenAI(
            api_key=self.config["api_key"],
            model=self.config["model"],
        )
