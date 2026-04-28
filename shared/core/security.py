"""
shared/core/security.py

Shared JWT utilities used by services that need to validate tokens
issued by the Auth Service (e.g., Messaging, Media, Call Signaling).
"""

from datetime import datetime, timezone
from typing import Any

from jose import JWTError, jwt

from shared.core.config import get_settings
from shared.core.exceptions import UnauthorizedError

settings = get_settings()


def decode_access_token(token: str) -> dict[str, Any]:
    """
    Decode and validate a JWT access token.
    Raises UnauthorizedError if token is invalid or expired.
    """
    try:
        payload = jwt.decode(
            token,
            settings.jwt_secret_key,
            algorithms=[settings.jwt_algorithm],
        )
    except JWTError as exc:
        raise UnauthorizedError("Token is invalid or expired.") from exc

    # Ensure required claims are present
    if payload.get("sub") is None:
        raise UnauthorizedError("Token missing subject claim.")

    return payload


def extract_user_id(token: str) -> str:
    """Convenience wrapper that returns only the user_id (sub claim)."""
    payload = decode_access_token(token)
    return str(payload["sub"])
