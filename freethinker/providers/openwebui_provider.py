from langchain_core.language_models import BaseChatModel
from langchain_openai import ChatOpenAI

from .base_provider import BaseProvider


class OpenWebUIProvider(BaseProvider):
    def get_model(self) -> BaseChatModel:
        # OpenWebUI exposes an OpenAI-compatible endpoint.
        # base_url should point to the /api root (e.g. https://host/api).
        # ChatOpenAI will append /chat/completions automatically.
        return ChatOpenAI(
            base_url=self.config["base_url"],
            api_key=self.config["api_key"],
            model=self.config["model"],
        )
