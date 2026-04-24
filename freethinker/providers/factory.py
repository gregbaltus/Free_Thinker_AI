from langchain_core.language_models import BaseChatModel

from .base_provider import BaseProvider
from .openai_provider import OpenAIProvider
from .openwebui_provider import OpenWebUIProvider

_REGISTRY: dict[str, type[BaseProvider]] = {
    "openai": OpenAIProvider,
    "openwebui": OpenWebUIProvider,
}


class ProviderFactory:
    @staticmethod
    def create(config: dict) -> BaseChatModel:
        name = config["provider"]
        if name not in _REGISTRY:
            raise ValueError(f"Unknown provider '{name}'. Available: {list(_REGISTRY.keys())}")
        provider_config = config.get(name, {})
        return _REGISTRY[name](provider_config).get_model()

    @staticmethod
    def register(name: str, provider_class: type[BaseProvider]) -> None:
        """Register a new provider. Call this before ProviderFactory.create()."""
        _REGISTRY[name] = provider_class
