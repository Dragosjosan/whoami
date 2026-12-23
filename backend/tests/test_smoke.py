from pathlib import Path

from fastapi.testclient import TestClient

from config import Settings
from main import create_app
from schemas.decision import DecisionRequest, DecisionResponse
from services.providers.base import DecisionModelProvider, DecisionProviderError


class FailingProvider(DecisionModelProvider):
    @property
    def model_name(self) -> str:
        return "failing-model"

    def evaluate_questions(self, request: DecisionRequest) -> DecisionResponse:
        raise DecisionProviderError("upstream timeout")


def test_health_endpoint(tmp_path: Path) -> None:
    settings = Settings(
        llm_provider="mock",
        llm_model="mock-decision-1",
        database_path=tmp_path / "whoami.db",
    )
    with TestClient(create_app(settings=settings)) as client:
        response = client.get("/api/health")
        assert response.status_code == 200
        assert response.json()["status"] == "ok"


def test_lookup_valid_name_and_cache(tmp_path: Path) -> None:
    settings = Settings(
        llm_provider="mock",
        llm_model="mock-decision-1",
        database_path=tmp_path / "whoami.db",
    )
    with TestClient(create_app(settings=settings)) as client:
        first = client.post("/api/lookup", json={"name": "Dragoș Josan"})
        assert first.status_code == 200
        body = first.json()
        assert body["is_name"] is True
        assert body["cached"] is False
        assert body["display_name"] == "Dragoș Josan"
        assert body["parts"]
        assert body["origins"]
        assert body["sex"] is not None
        assert body["decades"]

        cached = client.post("/api/lookup", json={"name": "  Dragoș   Josan "})
        assert cached.status_code == 200
        assert cached.json()["cached"] is True

        different_case = client.post("/api/lookup", json={"name": "dragoș josan"})
        assert different_case.status_code == 200
        assert different_case.json()["cached"] is False
        assert different_case.json()["display_name"] == "dragoș josan"


def test_lookup_rejects_non_name_and_invalid_input(tmp_path: Path) -> None:
    settings = Settings(
        llm_provider="mock",
        llm_model="mock-decision-1",
        database_path=tmp_path / "whoami.db",
    )
    with TestClient(create_app(settings=settings)) as client:
        non_name = client.post("/api/lookup", json={"name": "laptop"})
        assert non_name.status_code == 200
        assert non_name.json()["is_name"] is False

        invalid = client.post("/api/lookup", json={"name": "John123"})
        assert invalid.status_code == 422


def test_lookup_returns_502_on_provider_error(tmp_path: Path) -> None:
    settings = Settings(
        llm_provider="mock",
        llm_model="failing-model",
        database_path=tmp_path / "whoami.db",
    )
    with TestClient(create_app(settings=settings, provider=FailingProvider())) as client:
        response = client.post("/api/lookup", json={"name": "Dragoș Josan"})
        assert response.status_code == 502
