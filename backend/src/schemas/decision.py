from enum import StrEnum
from typing import Literal

from pydantic import BaseModel, Field


class PrimitivesTypes(StrEnum):
    NOUL = "noul"
    CHOICE = "choice"
    SCORE = "score"


class NoulCriteria(BaseModel):
    true_description: str
    false_description: str


class NoulQuestion(BaseModel):
    type: Literal[PrimitivesTypes.NOUL] = PrimitivesTypes.NOUL
    instructions: str
    criteria: NoulCriteria | None = None


class ChoiceQuestion(BaseModel):
    type: Literal[PrimitivesTypes.CHOICE] = PrimitivesTypes.CHOICE
    instructions: str
    criteria: dict[str, str]


class ScoreQuestion(BaseModel):
    type: Literal[PrimitivesTypes.SCORE] = PrimitivesTypes.SCORE
    instructions: str
    criteria: list[str]


DecisionQuestion = NoulQuestion | ChoiceQuestion | ScoreQuestion


class DecisionRequest(BaseModel):
    input_text: str
    questions: dict[str, DecisionQuestion]


class NoulAnswer(BaseModel):
    probability: float = Field(ge=0.0, le=1.0)


class ChoiceAnswer(BaseModel):
    choice: str
    probabilities: dict[str, float]


class ScoreAnswer(BaseModel):
    score: float
    probabilities: dict[int, float] = Field(default_factory=dict)


class DecisionResponse(BaseModel):
    nouls: dict[str, NoulAnswer] = Field(default_factory=dict)
    choices: dict[str, ChoiceAnswer] = Field(default_factory=dict)
    scores: dict[str, ScoreAnswer] = Field(default_factory=dict)
    input_tokens: int = Field(default=0, ge=0)
