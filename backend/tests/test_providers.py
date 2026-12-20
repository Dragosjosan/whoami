import pytest

from config import Settings
from services.providers.factory import create_decision_provider
from services.providers.mock_provider import MockDecisionProvider


def test_factory_selects_configured_provider_and_validates_keys() -> None:
    mock_provider = create_decision_provider(Settings(llm_provider="mock", llm_model="mock-1"))
    assert isinstance(mock_provider, MockDecisionProvider)

    with pytest.raises(ValueError, match="WHOAREYOU_TYPESAFE_API_KEY"):
        create_decision_provider(
            Settings(llm_provider="jev", llm_model="jev-1.16.0", typesafe_api_key="")
        )

    with pytest.raises(ValueError, match="WHOAREYOU_GEMINI_API_KEY"):
        create_decision_provider(
            Settings(llm_provider="gemini", llm_model="gemini-decision-2", gemini_api_key="")
        )
