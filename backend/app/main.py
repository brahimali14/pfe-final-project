import subprocess
import sys
import logging
import time
import os
from pathlib import Path

from sqlalchemy.exc import SQLAlchemyError
from app.config.database import test_connection
from fastapi import Depends, FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException
from app.dependencies.auth import get_current_user
from app.routers import api_router, ref_router, public_api_router
from app.routers import auth_router
from app.core.config import settings
from app.core.logging import setup_logging

# Dashboard (AgriDash — Group 9) read-only analytics
from app.dashboard.routers import (
    overview as dash_overview,
    cultures as dash_cultures,
    cheptel as dash_cheptel,
    irrigation as dash_irrigation,
    infrastructure as dash_infrastructure,
    exploitants as dash_exploitants,
    recensement as dash_recensement,
    metadata as dash_metadata,
)



setup_logging()
logger = logging.getLogger(__name__)

app = FastAPI(
    title=settings.PROJECT_NAME
)

# L-2: Reject requests whose Content-Length exceeds 10 MB before reading the body.
_MAX_REQUEST_BODY_BYTES = 10 * 1024 * 1024  # 10 MB

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=settings.cors_allow_credentials,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.middleware("http")
async def max_body_size_middleware(request: Request, call_next):
    if request.method in ("POST", "PUT", "PATCH"):
        content_length = request.headers.get("content-length")
        if content_length and int(content_length) > _MAX_REQUEST_BODY_BYTES:
            return JSONResponse(
                status_code=413,
                content={
                    "error": "RequestTooLarge",
                    "message": f"Request body exceeds the {_MAX_REQUEST_BODY_BYTES // (1024*1024)} MB limit",
                    "detail": None,
                },
            )
    return await call_next(request)

@app.middleware("http")
async def log_requests(request: Request, call_next):
    start_time = time.perf_counter()
    response = await call_next(request)
    process_time = (time.perf_counter() - start_time) * 1000
    logger.info(
        f"{request.method} {request.url.path} -> {response.status_code} "
        f"({process_time:.1f}ms)"
    )
    return response


@app.middleware("http")
async def security_headers_middleware(request: Request, call_next):
    response = await call_next(request)

    if not settings.SECURITY_HEADERS_ENABLED:
        return response

    response.headers["X-Frame-Options"] = "DENY"
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    response.headers["Content-Security-Policy"] = settings.SECURITY_CSP

    if settings.is_production:
        response.headers["Strict-Transport-Security"] = (
            f"max-age={settings.SECURITY_HSTS_MAX_AGE}; includeSubDomains"
        )

    return response


app.include_router(auth_router.router, prefix=settings.API_PREFIX)
# Reference/lookup tables: GET = public, POST/PUT/DELETE = admin/supervisor (enforced in __init__)
app.include_router(ref_router, prefix=settings.API_PREFIX)
app.include_router(public_api_router, prefix=settings.API_PREFIX)
app.include_router(
    api_router,
    prefix=settings.API_PREFIX,
    dependencies=[Depends(get_current_user)],
)

# Dashboard (AgriDash — Group 9) read-only analytics at /api/v1/dashboard/*
_DASH_PREFIX = "/api/v1/dashboard"
app.include_router(dash_overview.router, prefix=_DASH_PREFIX)
app.include_router(dash_cultures.router, prefix=_DASH_PREFIX)
app.include_router(dash_cheptel.router, prefix=_DASH_PREFIX)
app.include_router(dash_irrigation.router, prefix=_DASH_PREFIX)
app.include_router(dash_infrastructure.router, prefix=_DASH_PREFIX)
app.include_router(dash_exploitants.router, prefix=_DASH_PREFIX)
app.include_router(dash_recensement.router, prefix=_DASH_PREFIX)
app.include_router(dash_metadata.router, prefix=_DASH_PREFIX)


# ---------------------------------------------------------------------------
# Global exception handlers — uniform JSON error envelope
# ---------------------------------------------------------------------------

def run_migrations():
    try:
        logger.info("Running database migrations...")

        backend_dir = Path(__file__).resolve().parents[1]
        alembic_ini = backend_dir / "alembic.ini"

        subprocess.run(
            [
                sys.executable,
                "-m",
                "alembic",
                "-c",
                str(alembic_ini),
                "upgrade",
                "head",
            ],
            cwd=str(backend_dir),
            check=True,
        )

        logger.info("Migrations completed")

    except Exception as e:
        logger.error(f"Alembic migration failed: {e}")
        raise

def _status_to_code(status_code: int) -> str:
    _map = {
        400: "BadRequest",
        401: "Unauthorized",
        403: "Forbidden",
        404: "NotFound",
        405: "MethodNotAllowed",
        409: "Conflict",
        422: "ValidationError",
        429: "TooManyRequests",
        500: "InternalServerError",
        503: "ServiceUnavailable",
    }
    return _map.get(status_code, f"HttpError{status_code}")


def _normalize_http_detail(detail, status_code: int) -> tuple[str, object]:
    """Return (message, detail) from an HTTPException detail value.

    Handles three shapes:
      - str  → message=str,        detail=None
      - dict → message=dict["message"] or code, detail=dict["errors"|"detail"] or None
      - list → message=status code, detail=list
      - else → message=status code, detail=None
    """
    if isinstance(detail, str):
        return detail, None
    if isinstance(detail, dict):
        message = detail.get("message") or _status_to_code(status_code)
        inner = detail.get("errors") or detail.get("detail") or None
        return message, inner
    if isinstance(detail, list):
        return _status_to_code(status_code), detail
    return _status_to_code(status_code), None


@app.exception_handler(StarletteHTTPException)
async def http_exception_handler(request: Request, exc: StarletteHTTPException):
    message, detail = _normalize_http_detail(exc.detail, exc.status_code)
    return JSONResponse(
        status_code=exc.status_code,
        content={"error": _status_to_code(exc.status_code), "message": message, "detail": detail},
    )


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    # Strip pydantic v2 internal `url` fields from each error entry
    errors = [{k: v for k, v in err.items() if k != "url"} for err in exc.errors()]
    return JSONResponse(
        status_code=422,
        content={
            "error": "ValidationError",
            "message": "Request body or parameters are invalid",
            "detail": errors,
        },
    )


@app.exception_handler(Exception)
async def unhandled_exception_handler(request: Request, exc: Exception):
    logger.error(f"Unhandled exception on {request.method} {request.url.path}: {exc}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={
            "error": "InternalServerError",
            "message": "An unexpected error occurred",
            "detail": None,
        },
    )


@app.get("/", tags=["root"])
def read_root():
    try:
        return {"message": "Hello FastAPI"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.on_event("startup")
def on_startup():
    logger.info("Application startup")

    try:
        settings.validate_required_settings()
    except Exception as exc:
        logger.error(f"Settings validation failed: {exc}", exc_info=True)

    try:
        logger.info("Testing database connection...")
        test_connection()
        logger.info("Database connection established")

        # Run migrations
        run_migrations()

        # Seed data
        if settings.RUN_SEED_ON_STARTUP:

            backend_dir = Path(__file__).resolve().parents[1]
            seed_file = backend_dir / "seed_data.py"

            logger.info(f"Running seed script: {seed_file}")

            subprocess.run(
                [sys.executable, str(seed_file)],
                cwd=str(backend_dir),
                check=True,
            )

            logger.info("Seed completed")

    except Exception as exc:
        logger.warning(
            "Database unavailable during startup. "
            "Application will continue running. "
            f"Error: {exc}"
        )
        

@app.get("/health", tags=["system"])
def health():
    try:
        test_connection()
        return {"status": "ok"}
    except Exception:
        logger.warning("Health check failed: database connection unavailable")
        raise HTTPException(status_code=503, detail="DB connection failed")
