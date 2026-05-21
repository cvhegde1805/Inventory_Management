"""
FastAPI application factory.

Sets up:
- CORS middleware
- Logging middleware
- Rate limiting
- Global exception handlers
- API routes
- Swagger/OpenAPI documentation
"""

from contextlib import asynccontextmanager
from typing import AsyncGenerator

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from slowapi.util import get_remote_address

from app.api.v1.router import api_router, health_router
from app.core.config import settings
from app.core.exceptions import AppException
from app.core.logging import get_logger, setup_logging
from app.middleware.logging_middleware import LoggingMiddleware

# Initialize logging first
setup_logging()
logger = get_logger(__name__)

# Rate limiter (uses client IP as identifier)
limiter = Limiter(
    key_func=get_remote_address,
    default_limits=[f"{settings.RATE_LIMIT_PER_MINUTE}/minute"],
)

async def seed_admin() -> None:
    """Create default admin and viewer users if they don't exist."""
    from app.db.session import AsyncSessionLocal
    from app.models.user import User
    from app.core.security import hash_password
    from sqlalchemy import select

    default_users = [
        {"email": "admin@inventory.com", "username": "admin",
         "password": "Admin123!", "role": "admin"},
        {"email": "viewer@inventory.com", "username": "viewer",
         "password": "Viewer123!", "role": "viewer"},
    ]

    async with AsyncSessionLocal() as session:
        for u in default_users:
            result = await session.execute(
                select(User).where(User.username == u["username"])
            )
            if not result.scalar_one_or_none():
                session.add(User(
                    email=u["email"],
                    username=u["username"],
                    hashed_password=hash_password(u["password"]),
                    role=u["role"],
                    is_active=True,
                ))
                logger.info("Seeded user: %s (%s)", u["username"], u["role"])
        await session.commit()


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    logger.info(
        "Starting Inventory Management API v%s (env=%s)",
        settings.APP_VERSION,
        settings.APP_ENV,
    )
    await seed_admin()
    yield
    logger.info("Shutting down API")


def create_app() -> FastAPI:
    """Create and configure the FastAPI application."""

    app = FastAPI(
        title="Inventory Management API",
        description=(
            "A production-ready REST API for inventory and stock management.\n\n"
            "## Features\n"
            "- JWT Authentication with refresh token rotation\n"
            "- Role-Based Access Control (admin / viewer)\n"
            "- Full CRUD for inventory items\n"
            "- Search, filter, sort, and paginate\n"
            "- Low stock alerts\n\n"
            "## Authentication\n"
            "All protected endpoints require a Bearer token. "
            "Use POST /api/v1/auth/login to get tokens."
        ),
        version=settings.APP_VERSION,
        docs_url="/docs",
        redoc_url="/redoc",
        openapi_url="/openapi.json",
        lifespan=lifespan,
    )

    # ------------------------------------------------------------------ #
    # Rate limiting
    # ------------------------------------------------------------------ #
    app.state.limiter = limiter
    app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

    # ------------------------------------------------------------------ #
    # CORS middleware
    # ------------------------------------------------------------------ #
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins_list,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # ------------------------------------------------------------------ #
    # Request logging middleware
    # ------------------------------------------------------------------ #
    app.add_middleware(LoggingMiddleware)

    # ------------------------------------------------------------------ #
    # Global exception handlers
    # ------------------------------------------------------------------ #

    @app.exception_handler(AppException)
    async def app_exception_handler(
        request: Request, exc: AppException
    ) -> JSONResponse:
        """Handle all custom application exceptions."""
        return JSONResponse(
            status_code=exc.status_code,
            content={"detail": exc.detail},
            headers=exc.headers or {},
        )

    @app.exception_handler(RequestValidationError)
    async def validation_exception_handler(
        request: Request, exc: RequestValidationError
    ) -> JSONResponse:
        """Handle Pydantic validation errors with structured error messages."""
        errors = []
        for error in exc.errors():
            errors.append(
                {
                    "field": ".".join(str(loc) for loc in error["loc"]),
                    "message": error["msg"],
                    "type": error["type"],
                }
            )
        return JSONResponse(
            status_code=422,
            content={
                "detail": "Validation failed",
                "errors": errors,
            },
        )

    @app.exception_handler(Exception)
    async def generic_exception_handler(
        request: Request, exc: Exception
    ) -> JSONResponse:
        """Catch-all handler for unexpected exceptions."""
        logger.exception(
            "Unhandled exception on %s %s: %s",
            request.method,
            request.url.path,
            str(exc),
        )
        return JSONResponse(
            status_code=500,
            content={"detail": "An unexpected error occurred. Please try again later."},
        )

    # ------------------------------------------------------------------ #
    # Routers
    # ------------------------------------------------------------------ #
    app.include_router(api_router, prefix="/api/v1")
    app.include_router(health_router)

    return app


# Create the application instance
app = create_app()
