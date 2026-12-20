from typing import Literal

from pydantic import BaseModel, Field


class NameLookupRequest(BaseModel):
    name: str


class NamePartPrediction(BaseModel):
    role: Literal["Given name", "Family name"]
    value: str | None = None
    probability: int = Field(ge=0, le=100)


class CountryOriginPrediction(BaseModel):
    code: str
    name: str
    probability: int = Field(ge=0, le=100)
    lat: float
    lon: float


class SexPrediction(BaseModel):
    label: Literal["Male", "Female"]
    male: int | None = Field(default=None, ge=0, le=100)
    female: int | None = Field(default=None, ge=0, le=100)
    applicable: bool


class DecadePopularity(BaseModel):
    decade: str
    probability: int = Field(ge=0, le=100)


class NameLookupResponse(BaseModel):
    display_name: str
    is_name: bool
    single_token: bool
    parts: list[NamePartPrediction] = Field(default_factory=list)
    origins: list[CountryOriginPrediction] = Field(default_factory=list)
    sex: SexPrediction | None = None
    commonality: int | None = Field(default=None, ge=1, le=4)
    commonality_label: str | None = None
    decades: list[DecadePopularity] = Field(default_factory=list)
    reason: str | None = None
    cached: bool = False
    model_used: str
    disclaimer: str = "These predictions are statistical estimates and may be wrong."
