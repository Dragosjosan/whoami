from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from loguru import logger

from config import Settings, load_settings
from logging_config import configure_logging
from repositories.lookup_repository import LookupRepository
from routers.health_router import router as health_router
from routers.lookup_router import router as lookup_router
from services.lookup_service import LookupService
from services.providers.base import DecisionModelProvider
from services.providers.factory import create_decision_provider


def create_app(
    settings: Settings | None = None,
    repository: LookupRepository | None = None,
    provider: DecisionModelProvider | None = None,
) -> FastAPI:
    active_settings = settings or load_settings()
    configure_logging(active_settings.log_level)
    active_repository = repository or LookupRepository(active_settings.database_path)
    active_provider = provider or create_decision_provider(active_settings)
    lookup_service = LookupService(
        repository=active_repository,
        provider=active_provider,
        cache_ttl_days=active_settings.cache_ttl_days,
        min_name_probability=active_settings.min_name_probability,
    )

    @asynccontextmanager
    async def lifespan(_: FastAPI) -> AsyncGenerator[None]:
        active_repository.initialize()
        logger.info(
            "startup provider={} model={} database={} cache_ttl_days={}",
            active_settings.llm_provider,
            active_settings.llm_model,
            active_settings.database_path,
            active_settings.cache_ttl_days,
        )
        yield
        logger.info("shutdown closing database")
        active_repository.close()

    app = FastAPI(
        title="whoami API",
        version="0.1.0",
        lifespan=lifespan,
    )

    app.state.settings = active_settings
    app.state.repository = active_repository
    app.state.lookup_service = lookup_service

    app.add_middleware(
        CORSMiddleware,
        allow_origins=active_settings.cors_origins,
        allow_methods=["GET", "POST", "OPTIONS"],
        allow_headers=["*"],
    )

    app.include_router(health_router)
    app.include_router(lookup_router)

    return app


app = create_app()
