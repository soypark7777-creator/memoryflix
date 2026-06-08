import asyncio

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.config import settings
from app.exceptions import register_exception_handlers
from app.routers import auth, families, feedbacks, grok, home, likes, media, members, movies, tags, views
from app.services.grok_worker_runtime import run_configured_grok_worker
from app.services.storage_service import UPLOAD_ROOT


def create_app() -> FastAPI:
    app = FastAPI(title="MemoryFlix API", version="1.0")

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.CORS_ORIGINS,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    register_exception_handlers(app)
    UPLOAD_ROOT.mkdir(parents=True, exist_ok=True)
    app.mount("/uploads", StaticFiles(directory=UPLOAD_ROOT), name="uploads")

    app.include_router(families.router)
    app.include_router(auth.router)
    app.include_router(members.router)
    app.include_router(movies.router)
    app.include_router(media.router)
    app.include_router(feedbacks.router)
    app.include_router(grok.router)
    app.include_router(home.router)
    app.include_router(likes.router)
    app.include_router(views.router)
    app.include_router(tags.router)

    @app.get("/api/health")
    def health() -> dict[str, str]:
        return {"status": "ok", "version": "1.0"}

    @app.on_event("startup")
    async def start_mock_grok_worker() -> None:
        if settings.MOCK_GROK_WORKER_ENABLED:
            app.state.mock_grok_worker_task = asyncio.create_task(run_configured_grok_worker())

    @app.on_event("shutdown")
    async def stop_mock_grok_worker() -> None:
        task = getattr(app.state, "mock_grok_worker_task", None)
        if task is not None:
            task.cancel()
            try:
                await task
            except asyncio.CancelledError:
                pass

    return app


app = create_app()
