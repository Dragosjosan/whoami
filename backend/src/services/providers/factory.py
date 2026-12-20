from config import Settings
from services.providers.base import DecisionModelProvider
from services.providers.gemini_provider import GeminiDecisionProvider
from services.providers.jev_provider import JevDecisionProvider
from services.providers.mock_provider import MockDecisionProvider


def create_decision_provider(settings: Settings) -> DecisionModelProvider:
    if settings.llm_provider == "mock":
        return MockDecisionProvider(model=settings.llm_model)

    if settings.llm_provider == "jev":
        if not settings.typesafe_api_key:
            raise ValueError("WHOAREYOU_TYPESAFE_API_KEY is required when llm_provider is 'jev'.")
        return JevDecisionProvider(
            model=settings.llm_model,
            api_key=settings.typesafe_api_key,
            base_url=settings.typesafe_base_url,
        )

    if settings.llm_provider == "gemini":
        if not settings.gemini_api_key:
            raise ValueError("WHOAREYOU_GEMINI_API_KEY is required when llm_provider is 'gemini'.")
        return GeminiDecisionProvider(
            model=settings.llm_model,
            api_key=settings.gemini_api_key,
        )

    raise ValueError(f"Unsupported llm_provider: {settings.llm_provider}")
