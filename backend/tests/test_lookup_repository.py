from datetime import UTC, datetime, timedelta
from pathlib import Path

from repositories.lookup_repository import LookupRepository


def test_saves_and_retrieves_fresh_cached_lookup(tmp_path: Path) -> None:
    repository = LookupRepository(tmp_path / "nested" / "whoami.db")
    repository.initialize()

    saved_at = datetime(2026, 12, 1, 10, 0, 0, tzinfo=UTC)
    saved = repository.save_lookup(
        user_input="  Marc-Anthony   Smith ",
        normalized_input="marc-anthony smith",
        llm_model="jev-1.16.0",
        request_payload={"state": "Marc-Anthony Smith"},
        result={"is_name": True, "display_name": "Marc-Anthony Smith"},
        input_tokens=1850,
        estimated_cost_usd=0.0000777,
        created_at=saved_at,
    )

    found = repository.find_fresh_lookup(
        normalized_input="marc-anthony smith",
        llm_model="jev-1.16.0",
        max_age_days=30,
        current_time=saved_at + timedelta(days=29, hours=23),
    )

    assert found is not None
    assert found.uuid == saved.uuid
    assert found.user_input == "  Marc-Anthony   Smith "
    assert found.normalized_input == "marc-anthony smith"
    assert found.llm_model == "jev-1.16.0"
    assert found.request_payload == {"state": "Marc-Anthony Smith"}
    assert found.result == {"is_name": True, "display_name": "Marc-Anthony Smith"}
    assert found.input_tokens == 1850
    assert found.estimated_cost_usd == 0.0000777
    repository.close()


def test_ignores_entries_older_than_30_days(tmp_path: Path) -> None:
    repository = LookupRepository(tmp_path / "whoami.db")
    repository.initialize()

    saved_at = datetime(2026, 11, 1, 10, 0, 0, tzinfo=UTC)
    repository.save_lookup(
        user_input="Dragoș Josan",
        normalized_input="dragoș josan",
        llm_model="gemini-decision-2",
        request_payload={"input": "Dragoș Josan"},
        result={"is_name": True},
        created_at=saved_at,
    )

    stale = repository.find_fresh_lookup(
        normalized_input="dragoș josan",
        llm_model="gemini-decision-2",
        max_age_days=30,
        current_time=saved_at + timedelta(days=30, seconds=1),
    )

    assert stale is None
    repository.close()


def test_model_switch_invalidates_previous_cache_and_creates_new_row(tmp_path: Path) -> None:
    repository = LookupRepository(tmp_path / "whoami.db")
    repository.initialize()

    now = datetime(2026, 12, 15, 12, 0, 0, tzinfo=UTC)
    first_row = repository.save_lookup(
        user_input="Kovács János",
        normalized_input="kovács jános",
        llm_model="jev-1.16.0",
        request_payload={"model": "jev-1.16.0"},
        result={"source": "jev"},
        created_at=now,
    )

    switched_lookup = repository.find_fresh_lookup(
        normalized_input="kovács jános",
        llm_model="gemini-decision-2",
        max_age_days=30,
        current_time=now + timedelta(minutes=5),
    )
    assert switched_lookup is None

    second_row = repository.save_lookup(
        user_input="Kovács János",
        normalized_input="kovács jános",
        llm_model="gemini-decision-2",
        request_payload={"model": "gemini-decision-2"},
        result={"source": "gemini"},
        created_at=now + timedelta(minutes=5),
    )

    assert second_row.uuid != first_row.uuid

    latest_gemini = repository.find_fresh_lookup(
        normalized_input="kovács jános",
        llm_model="gemini-decision-2",
        max_age_days=30,
        current_time=now + timedelta(minutes=10),
    )
    assert latest_gemini is not None
    assert latest_gemini.uuid == second_row.uuid
    assert latest_gemini.result == {"source": "gemini"}
    repository.close()
