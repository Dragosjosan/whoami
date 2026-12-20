from datetime import datetime
from typing import Any

from pydantic import BaseModel


class StoredLookup(BaseModel):
    uuid: str
    user_input: str
    normalized_input: str
    llm_model: str
    request_payload: dict[str, Any]
    result: dict[str, Any]
    created_at: datetime
