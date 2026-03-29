from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.api.achievements import router as achievements_router
from app.api.analytics import router as analytics_router
from app.api.auth import router as auth_router
from app.api.metadata import router as metadata_router
from app.api.members import router as members_router
from app.api.teams import router as teams_router
from app.services.config import Settings, load_settings
from app.services.container import ServiceContainer, build_container
from app.services.errors import AppError


@asynccontextmanager
async def lifespan(app: FastAPI):
    container: ServiceContainer = await build_container(app.state.settings)
    app.state.container = container
    try:
        yield
    finally:
        await container.database.close()


def create_app(settings: Settings | None = None) -> FastAPI:
    resolved_settings = settings or load_settings()
    app = FastAPI(title=resolved_settings.app_name, lifespan=lifespan)
    app.state.settings = resolved_settings
    app.add_middleware(
        CORSMiddleware,
        allow_origins=resolved_settings.cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    @app.exception_handler(AppError)
    async def app_error_handler(_: Request, exc: AppError) -> JSONResponse:
        return JSONResponse(status_code=exc.status_code, content={"detail": exc.detail})

    @app.get("/health", tags=["health"])
    async def health() -> dict[str, str]:
        return {"status": "ok"}

    app.include_router(auth_router)
    app.include_router(teams_router)
    app.include_router(members_router)
    app.include_router(achievements_router)
    app.include_router(metadata_router)
    app.include_router(analytics_router)
    return app


app = create_app()
