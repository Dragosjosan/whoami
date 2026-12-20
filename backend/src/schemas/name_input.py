from pydantic import BaseModel


class ValidatedName(BaseModel):
    user_input: str
    display_name: str
    normalized_input: str
    tokens: tuple[str, ...]
