from __future__ import annotations

from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.api import (
    routes_admin,
    routes_ask,
    routes_auth,
    routes_claims,
    routes_documents,
    routes_eval,
    routes_me,
    routes_telegram,
    routes_workflow,
)
from app.core.config import get_settings
from app.core.container import Container, build_container


def create_app(container: Container | None = None) -> FastAPI:
    @asynccontextmanager
    async def lifespan(app: FastAPI):
        app.state.container = container or build_container(get_settings())
        yield

    app = FastAPI(title="CLAIMiDOC API", version="0.1.0", lifespan=lifespan)
    if container is not None:  # tests : TestClient sans lifespan
        app.state.container = container
    for r in (routes_auth.router, routes_me.router, routes_ask.router, routes_documents.router, routes_admin.router, routes_claims.router,
              routes_workflow.router, routes_telegram.router, routes_eval.router):
        app.include_router(r)

    @app.get("/health")
    def health():
        return {"status": "ok"}

    return app


app = create_app()
