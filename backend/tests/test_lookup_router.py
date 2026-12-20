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


def test_health_and_lookup_endpoints(tmp_path: Path) -> None:
    settings = Settings(
        llm_provider="mock",
        llm_model="mock-decision-1",
        database_path=tmp_path / "whoareyou.db",
    )
    app = create_app(settings=settings)

    with TestClient(app) as client:
        health = client.get("/api/health")
        assert health.status_code == 200
        assert health.json() == {
            "status": "ok",
            "provider": "mock",
            "model": "mock-decision-1",
        }

        first_lookup = client.post("/api/lookup", json={"name": "Dragoș Josan"})
        assert first_lookup.status_code == 200
        first_body = first_lookup.json()
        assert first_body["is_name"] is True
        assert first_body["cached"] is False
        assert first_body["origins"][0]["code"] == "RO"
        assert first_body["commonality"] == 2
        assert first_body["commonality_label"] == "Uncommon"
        assert "may be wrong" in first_body["disclaimer"]

        second_lookup = client.post("/api/lookup", json={"name": "  dragoș   josan "})
        assert second_lookup.status_code == 200
        assert second_lookup.json()["cached"] is True

        non_name = client.post("/api/lookup", json={"name": "laptop"})
        assert non_name.status_code == 200
        assert non_name.json()["is_name"] is False

        invalid = client.post("/api/lookup", json={"name": "John123"})
        assert invalid.status_code == 422
        assert "detail" in invalid.json()


def test_lookup_returns_502_when_provider_fails(tmp_path: Path) -> None:
    settings = Settings(
        llm_provider="mock",
        llm_model="failing-model",
        database_path=tmp_path / "whoareyou.db",
    )
    app = create_app(settings=settings, provider=FailingProvider())

    with TestClient(app) as client:
        response = client.post("/api/lookup", json={"name": "Dragoș Josan"})
        assert response.status_code == 502
        assert "detail" in response.json()
