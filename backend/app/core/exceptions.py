"""
Custom exception classes for the application.
All inherit from AppException for consistent error handling.
"""

from typing import Any, Optional


class AppException(Exception):
    """Base application exception with HTTP status code and detail."""

    def __init__(
        self,
        status_code: int,
        detail: str,
        headers: Optional[dict] = None,
    ) -> None:
        self.status_code = status_code
        self.detail = detail
        self.headers = headers
        super().__init__(detail)


class NotFoundError(AppException):
    """Resource not found (404)."""

    def __init__(self, detail: str = "Resource not found") -> None:
        super().__init__(status_code=404, detail=detail)


class ConflictError(AppException):
    """Resource conflict, e.g. duplicate unique field (409)."""

    def __init__(self, detail: str = "Resource already exists") -> None:
        super().__init__(status_code=409, detail=detail)


class UnauthorizedError(AppException):
    """Missing or invalid authentication (401)."""

    def __init__(self, detail: str = "Not authenticated") -> None:
        super().__init__(
            status_code=401,
            detail=detail,
            headers={"WWW-Authenticate": "Bearer"},
        )


class ForbiddenError(AppException):
    """Authenticated but insufficient permissions (403)."""

    def __init__(self, detail: str = "Insufficient permissions") -> None:
        super().__init__(status_code=403, detail=detail)


class ValidationError(AppException):
    """Business-level validation error (400)."""

    def __init__(self, detail: str = "Validation error") -> None:
        super().__init__(status_code=400, detail=detail)


class ServiceUnavailableError(AppException):
    """Upstream service or database unavailable (503)."""

    def __init__(self, detail: str = "Service temporarily unavailable") -> None:
        super().__init__(status_code=503, detail=detail)
