import uuid
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any

from sqlalchemy import create_engine, select
from sqlalchemy.orm import sessionmaker

from models.name_lookup import Base, NameLookupRecord
from schemas.lookup_record import StoredLookup


def to_utc_naive(value: datetime) -> datetime:
    return value.astimezone(UTC).replace(tzinfo=None)


def to_utc_aware(value: datetime) -> datetime:
    if value.tzinfo is None:
        return value.replace(tzinfo=UTC)
    return value.astimezone(UTC)


class LookupRepository:
    def __init__(self, database_path: Path) -> None:
        self.database_path = database_path
        self.database_path.parent.mkdir(parents=True, exist_ok=True)
        self.engine = create_engine(
            f"sqlite:///{self.database_path}",
            connect_args={"timeout": 5.0},
        )
        self.session_factory = sessionmaker(bind=self.engine, expire_on_commit=False)

    def initialize(self) -> None:
        self.database_path.parent.mkdir(parents=True, exist_ok=True)
        Base.metadata.create_all(self.engine)

    def close(self) -> None:
        self.engine.dispose()

    def find_fresh_lookup(
        self,
        normalized_input: str,
        llm_model: str,
        max_age_days: int,
        current_time: datetime | None = None,
    ) -> StoredLookup | None:
        now = current_time or datetime.now(UTC)
        cutoff = to_utc_naive(now - timedelta(days=max_age_days))

        query = (
            select(NameLookupRecord)
            .where(
                NameLookupRecord.normalized_input == normalized_input,
                NameLookupRecord.llm_model == llm_model,
                NameLookupRecord.created_at >= cutoff,
            )
            .order_by(NameLookupRecord.created_at.desc())
            .limit(1)
        )

        with self.session_factory() as session:
            record = session.scalar(query)

        if record is None:
            return None

        return StoredLookup(
            uuid=record.uuid,
            user_input=record.user_input,
            normalized_input=record.normalized_input,
            llm_model=record.llm_model,
            request_payload=record.request_payload,
            result=record.result,
            input_tokens=record.input_tokens,
            estimated_cost_usd=record.estimated_cost_usd,
            created_at=to_utc_aware(record.created_at),
        )

    def save_lookup(
        self,
        user_input: str,
        normalized_input: str,
        llm_model: str,
        request_payload: dict[str, Any],
        result: dict[str, Any],
        input_tokens: int = 0,
        estimated_cost_usd: float = 0.0,
        created_at: datetime | None = None,
    ) -> StoredLookup:
        timestamp = created_at or datetime.now(UTC)
        record = NameLookupRecord(
            uuid=str(uuid.uuid4()),
            user_input=user_input,
            normalized_input=normalized_input,
            llm_model=llm_model,
            request_payload=request_payload,
            result=result,
            input_tokens=input_tokens,
            estimated_cost_usd=estimated_cost_usd,
            created_at=to_utc_naive(timestamp),
        )

        with self.session_factory() as session:
            session.add(record)
            session.commit()

        return StoredLookup(
            uuid=record.uuid,
            user_input=record.user_input,
            normalized_input=record.normalized_input,
            llm_model=record.llm_model,
            request_payload=record.request_payload,
            result=record.result,
            input_tokens=record.input_tokens,
            estimated_cost_usd=record.estimated_cost_usd,
            created_at=to_utc_aware(timestamp),
        )
