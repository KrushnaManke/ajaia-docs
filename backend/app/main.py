from __future__ import annotations

import os
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from sqlalchemy import select

from .auth import password_digest
from .database import Base, build_engine, make_session_factory
from .models import User
from .routes import documents, sharing, uploads, users


def _seed_users(session_factory) -> None:
    with session_factory() as session:
        seeded = (
            ("Krishna", "krishna@example.com"),
            ("Rahul", "rahul@example.com"),
            ("Priya", "priya@example.com"),
        )
        for name, email in seeded:
            if session.scalar(select(User).where(User.email == email)) is None:
                session.add(User(name=name, email=email, password_hash=password_digest("password")))
        session.commit()


def create_app(database_url: str | None = None) -> FastAPI:
    engine = build_engine(database_url)
    session_factory = make_session_factory(engine)

    @asynccontextmanager
    async def lifespan(_app: FastAPI):
        Base.metadata.create_all(bind=engine)
        _seed_users(session_factory)
        yield
        engine.dispose()

    app = FastAPI(title="Ajaia Collaborative Editor API", version="1.0.0", lifespan=lifespan)
    app.state.engine = engine
    app.state.session_factory = session_factory

    configured_origins = os.getenv(
        "ALLOWED_ORIGINS",
        os.getenv("CORS_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173"),
    )
    origins = [origin.strip() for origin in configured_origins.split(",") if origin.strip()]
    app.add_middleware(
        CORSMiddleware,
        allow_origins=origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    app.include_router(users.router)
    app.include_router(documents.router)
    app.include_router(sharing.router)
    app.include_router(uploads.router)
    app.include_router(users.router, prefix="/api")
    app.include_router(documents.router, prefix="/api")
    app.include_router(sharing.router, prefix="/api")
    app.include_router(uploads.router, prefix="/api")

    @app.get("/health", tags=["health"])
    def health():
        return {"status": "ok"}

    frontend_dist = Path(__file__).resolve().parents[2] / "frontend" / "dist"
    if frontend_dist.is_dir():
        app.mount("/assets", StaticFiles(directory=frontend_dist / "assets"), name="assets")

        @app.get("/{full_path:path}", include_in_schema=False)
        def serve_frontend(full_path: str):
            requested = frontend_dist / full_path
            if full_path and requested.is_file():
                return FileResponse(requested)
            return FileResponse(frontend_dist / "index.html")

    return app


app = create_app()
