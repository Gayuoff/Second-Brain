from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from app import __version__
from app.api import architect, onboarding, system
from app.core.config import get_settings


def create_app() -> FastAPI:
    settings = get_settings()
    app = FastAPI(title="Second Brain API", version=__version__)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    app.include_router(system.router)
    app.include_router(onboarding.router)
    app.include_router(architect.router)
    if settings.static_dir:
        _serve_frontend(app, Path(settings.static_dir).resolve())
    return app


def _serve_frontend(app: FastAPI, static_dir: Path) -> None:
    """In production one service serves both: the API, and the built app for every other path."""
    app.mount("/assets", StaticFiles(directory=static_dir / "assets"), name="assets")
    index = static_dir / "index.html"

    @app.get("/{path:path}", include_in_schema=False)
    def frontend(path: str) -> FileResponse:
        file = (static_dir / path).resolve()
        if path and file.is_file() and static_dir in file.parents:
            return FileResponse(file)
        return FileResponse(index)


app = create_app()
