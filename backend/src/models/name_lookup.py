from datetime import datetime
from typing import Any

from sqlalchemy import JSON, DateTime, Float, Index, Integer, String
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    pass


class NameLookupRecord(Base):
    __tablename__ = "name_lookups"
    __table_args__ = (
        Index(
            "idx_name_lookups_cache_key",
            "normalized_input",
            "llm_model",
            "created_at",
        ),
    )

    uuid: Mapped[str] = mapped_column(String(36), primary_key=True)
    user_input: Mapped[str] = mapped_column(String(200), nullable=False)
    normalized_input: Mapped[str] = mapped_column(String(200), nullable=False)
    llm_model: Mapped[str] = mapped_column(String(100), nullable=False)
    request_payload: Mapped[dict[str, Any]] = mapped_column(JSON, nullable=False)
    result: Mapped[dict[str, Any]] = mapped_column(JSON, nullable=False)
    input_tokens: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    estimated_cost_usd: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
