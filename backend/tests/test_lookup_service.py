from pathlib import Path

from repositories.lookup_repository import LookupRepository
from schemas.decision import DecisionRequest, DecisionResponse
from services.lookup_service import LookupService
from services.providers.base import DecisionModelProvider
from services.providers.mock_provider import MockDecisionProvider


class CountingProvider(DecisionModelProvider):
    def __init__(self, wrapped: DecisionModelProvider) -> None:
        self.wrapped = wrapped
        self.call_count = 0

    @property
    def model_name(self) -> str:
        return self.wrapped.model_name

    def evaluate_questions(self, request: DecisionRequest) -> DecisionResponse:
        self.call_count += 1
        return self.wrapped.evaluate_questions(request)


def test_caches_normalized_lookups_and_invalidates_on_model_switch(tmp_path: Path) -> None:
    repository = LookupRepository(tmp_path / "whoami.db")
    repository.initialize()

    first_provider = CountingProvider(MockDecisionProvider(model="jev-1.16.0"))
    first_service = LookupService(repository=repository, provider=first_provider)

    first_result = first_service.lookup_name("  Kovács   János ")
    second_result = first_service.lookup_name("kovács jános")

    assert first_provider.call_count == 1
    assert first_result.cached is False
    assert second_result.cached is True
    assert first_result.is_name is True
    assert first_result.parts[0].role == "Given name"
    assert first_result.parts[0].value == "János"
    assert first_result.parts[1].role == "Family name"
    assert first_result.parts[1].value == "Kovács"
    assert first_result.origins[0].code == "HU"
    assert first_result.model_used == "jev-1.16.0"

    second_provider = CountingProvider(MockDecisionProvider(model="gemini-decision-2"))
    second_service = LookupService(repository=repository, provider=second_provider)
    switched_result = second_service.lookup_name("Kovács János")

    assert second_provider.call_count == 1
    assert switched_result.cached is False
    assert switched_result.model_used == "gemini-decision-2"
    repository.close()


def test_rejects_and_caches_non_personal_names(tmp_path: Path) -> None:
    repository = LookupRepository(tmp_path / "whoami.db")
    repository.initialize()

    provider = CountingProvider(MockDecisionProvider())
    service = LookupService(repository=repository, provider=provider)

    first_result = service.lookup_name("laptop")
    second_result = service.lookup_name("  LAPTOP ")

    assert provider.call_count == 1
    assert first_result.is_name is False
    assert first_result.reason is not None
    assert second_result.is_name is False
    assert second_result.cached is True
    repository.close()


def test_handles_single_token_surname_and_unisex_names(tmp_path: Path) -> None:
    repository = LookupRepository(tmp_path / "whoami.db")
    repository.initialize()
    service = LookupService(repository=repository, provider=MockDecisionProvider())

    surname_result = service.lookup_name("Kowalski")
    assert surname_result.single_token is True
    assert surname_result.parts[0].role == "Family name"
    assert surname_result.parts[0].probability == 97
    assert surname_result.sex is None
    assert surname_result.decades == []

    unisex_result = service.lookup_name("Alex Taylor")
    assert unisex_result.sex is not None
    assert unisex_result.sex.applicable is True
    assert unisex_result.sex.label == "Male"
    assert unisex_result.sex.male == 53
    assert unisex_result.sex.female == 47
    assert len(unisex_result.decades) == 8

    reversed_result = service.lookup_name("Iacob Diana")
    assert reversed_result.parts[0].role == "Given name"
    assert reversed_result.parts[0].value == "Diana"
    assert reversed_result.parts[1].role == "Family name"
    assert reversed_result.parts[1].value == "Iacob"
    assert reversed_result.sex is not None
    assert reversed_result.sex.label == "Female"
    repository.close()
