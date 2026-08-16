"""Application exceptions and global error handlers."""
from __future__ import annotations

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.core.logging import get_logger, request_id_var

logger = get_logger(__name__)


class AppError(Exception):
    def __init__(self, message: str, status_code: int = 400, detail: str | None = None) -> None:
        self.message = message
        self.status_code = status_code
        self.detail = detail
        super().__init__(message)


class ModelUnavailableError(AppError):
    def __init__(self, detail: str | None = None) -> None:
        super().__init__("Model is currently unavailable", status_code=503, detail=detail)


class InvalidFeatureError(AppError):
    def __init__(self, detail: str | None = None) -> None:
        super().__init__("Invalid feature values", status_code=422, detail=detail)


class NotFoundError(AppError):
    def __init__(self, message: str = "Resource not found") -> None:
        super().__init__(message, status_code=404)


class UnauthorizedError(AppError):
    def __init__(self, message: str = "Authentication required") -> None:
        super().__init__(message, status_code=401)


class ForbiddenError(AppError):
    def __init__(self, message: str = "Not authorized to access this resource") -> None:
        super().__init__(message, status_code=403)


def _error_body(error: str, detail: str | None = None) -> dict:
    return {
        "error": error,
        "detail": detail,
        "request_id": request_id_var.get(""),
    }


def register_exception_handlers(app: FastAPI) -> None:
    @app.exception_handler(AppError)
    async def app_error_handler(_request: Request, exc: AppError) -> JSONResponse:
        logger.warning("application_error", error=exc.message, status=exc.status_code)
        return JSONResponse(status_code=exc.status_code, content=_error_body(exc.message, exc.detail))

    @app.exception_handler(RequestValidationError)
    async def validation_handler(_request: Request, exc: RequestValidationError) -> JSONResponse:
        errors = []
        for err in exc.errors():
            loc = ".".join(str(p) for p in err.get("loc", []) if p != "body")
            errors.append(f"{loc}: {err.get('msg')}")
        logger.info("validation_error", errors=errors)
        return JSONResponse(
            status_code=422,
            content=_error_body("Invalid request", "; ".join(errors)),
        )

    @app.exception_handler(StarletteHTTPException)
    async def http_handler(_request: Request, exc: StarletteHTTPException) -> JSONResponse:
        return JSONResponse(
            status_code=exc.status_code,
            content=_error_body(str(exc.detail)),
        )

    @app.exception_handler(Exception)
    async def unhandled_handler(_request: Request, exc: Exception) -> JSONResponse:
        logger.error("unhandled_error", error=type(exc).__name__)
        return JSONResponse(
            status_code=500,
            content=_error_body("An unexpected error occurred. Please try again later."),
        )
