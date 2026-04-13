"""FastAPI application factory for WikiBase."""

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from wikibase.config import WikiBaseConfig
from wikibase.db.session import init_db


@asynccontextmanager
async def _lifespan(app: FastAPI):
    """Initialize database and storage on startup."""
    config: WikiBaseConfig = app.state.config
    init_db(config)
    yield


def create_app(config: WikiBaseConfig | None = None) -> FastAPI:
    """Build and return the FastAPI application.

    Args:
        config: WikiBase configuration.  Falls back to env / .env defaults.
    """
    if config is None:
        config = WikiBaseConfig()

    app = FastAPI(
        title="WikiBase API",
        description="LLM-powered knowledge base that builds persistent wikis from documents",
        version="0.1.0",
        lifespan=_lifespan,
    )

    # Store config so lifespan and dependencies can access it.
    app.state.config = config

    # --- Middleware -----------------------------------------------------------
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # --- Routes --------------------------------------------------------------
    from wikibase.api.routes.tenants import router as tenants_router
    from wikibase.api.routes.documents import router as documents_router
    from wikibase.api.routes.pages import router as pages_router
    from wikibase.api.routes.query import router as query_router
    from wikibase.api.routes.search import router as search_router
    from wikibase.api.routes.lint import router as lint_router
    from wikibase.api.routes.jobs import router as jobs_router
    from wikibase.api.routes.costs import router as costs_router
    from wikibase.api.routes.graph import router as graph_router

    app.include_router(tenants_router)
    app.include_router(documents_router)
    app.include_router(pages_router)
    app.include_router(query_router)
    app.include_router(search_router)
    app.include_router(lint_router)
    app.include_router(jobs_router)
    app.include_router(costs_router)
    app.include_router(graph_router)

    # --- Health check --------------------------------------------------------
    @app.get("/health", tags=["meta"])
    def health_check():
        return {"status": "ok"}

    return app
