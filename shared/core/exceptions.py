"""
shared/core/exceptions.py

Domain exceptions that map cleanly to HTTP status codes.
Each service raises these; FastAPI exception handlers convert them to responses.
"""

from fastapi import HTTPException, status


class ConvoSphereError(Exception):
    """Base error for all domain errors."""

    def __init__(self, message: str, status_code: int = status.HTTP_500_INTERNAL_SERVER_ERROR):
        self.message = message
        self.status_code = status_code
        super().__init__(message)


class NotFoundError(ConvoSphereError):
    def __init__(self, resource: str, identifier: str | int):
        super().__init__(
            message=f"{resource} '{identifier}' not found.",
            status_code=status.HTTP_404_NOT_FOUND,
        )


class UnauthorizedError(ConvoSphereError):
    def __init__(self, detail: str = "Not authenticated."):
        super().__init__(message=detail, status_code=status.HTTP_401_UNAUTHORIZED)


class ForbiddenError(ConvoSphereError):
    def __init__(self, detail: str = "Insufficient permissions."):
        super().__init__(message=detail, status_code=status.HTTP_403_FORBIDDEN)


class ConflictError(ConvoSphereError):
    def __init__(self, detail: str):
        super().__init__(message=detail, status_code=status.HTTP_409_CONFLICT)


class ValidationError(ConvoSphereError):
    def __init__(self, detail: str):
        super().__init__(message=detail, status_code=status.HTTP_422_UNPROCESSABLE_ENTITY)


class ServiceUnavailableError(ConvoSphereError):
    def __init__(self, service: str):
        super().__init__(
            message=f"Upstream service '{service}' is unavailable.",
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
        )


def to_http_exception(err: ConvoSphereError) -> HTTPException:
    """Convert a domain error to an HTTPException for FastAPI."""
    return HTTPException(status_code=err.status_code, detail=err.message)
