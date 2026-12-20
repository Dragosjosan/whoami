from fastapi import APIRouter, Request
from pydantic import BaseModel

from config import Settings

router = APIRouter(prefix="/api", tags=["health"])


class HealthResponse(BaseModel):
    status: str
    provider: str
    model: str


@router.get("/health", response_model=HealthResponse)
def read_health(request: Request) -> HealthResponse:
    settings: Settings = request.app.state.settings
    return HealthResponse(
        status="ok",
        provider=settings.llm_provider,
        model=settings.llm_model,
    )
