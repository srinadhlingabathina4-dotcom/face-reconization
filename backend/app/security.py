"""Password hashing, JWT creation, and authenticated-user dependency."""

from __future__ import annotations

import os
from datetime import datetime, timedelta, timezone

import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pwdlib import PasswordHash
from sqlalchemy.orm import Session

from backend.app.database import get_db_session
from backend.app.models import User


_password_hasher = PasswordHash.recommended()
_bearer_scheme = HTTPBearer(auto_error=False)


def hash_password(password: str) -> str:
    """Hash a plaintext password using the recommended Argon2 configuration."""
    return _password_hasher.hash(password)


def verify_password(password: str, password_hash: str) -> bool:
    """Verify a password without returning or logging the hash."""
    return _password_hasher.verify(password, password_hash)


def _jwt_configuration() -> tuple[str, str, int]:
    secret_key = os.environ.get("JWT_SECRET_KEY", "").strip()
    if len(secret_key) < 32 or secret_key.startswith("replace-with-"):
        raise RuntimeError(
            "JWT_SECRET_KEY must be configured with a random value of at least 32 characters."
        )
    algorithm = os.environ.get("JWT_ALGORITHM", "HS256").strip()
    if algorithm != "HS256":
        raise RuntimeError("Only the HS256 JWT algorithm is supported.")
    try:
        expires_minutes = int(os.environ.get("ACCESS_TOKEN_EXPIRE_MINUTES", "60"))
    except ValueError as error:
        raise RuntimeError("ACCESS_TOKEN_EXPIRE_MINUTES must be a positive integer.") from error
    if expires_minutes < 1:
        raise RuntimeError("ACCESS_TOKEN_EXPIRE_MINUTES must be a positive integer.")
    return secret_key, algorithm, expires_minutes


def create_access_token(user_id: int) -> tuple[str, int]:
    """Create a signed, expiring JWT for an authenticated user."""
    secret_key, algorithm, expires_minutes = _jwt_configuration()
    expires_at = datetime.now(timezone.utc) + timedelta(minutes=expires_minutes)
    token = jwt.encode(
        {"sub": str(user_id), "exp": expires_at},
        secret_key,
        algorithm=algorithm,
    )
    return token, expires_minutes * 60


def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(_bearer_scheme),
    session: Session = Depends(get_db_session),
) -> User:
    """Resolve the current user from a verified bearer token."""
    unauthorized = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Authentication is required.",
        headers={"WWW-Authenticate": "Bearer"},
    )
    if credentials is None or credentials.scheme.lower() != "bearer":
        raise unauthorized
    try:
        secret_key, algorithm, _ = _jwt_configuration()
        payload = jwt.decode(credentials.credentials, secret_key, algorithms=[algorithm])
        subject = payload.get("sub")
        if not isinstance(subject, str) or not subject.isdecimal():
            raise unauthorized
    except jwt.InvalidTokenError:
        raise unauthorized from None
    except RuntimeError as error:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Authentication is not configured on this server.",
        ) from error
    user = session.get(User, int(subject))
    if user is None:
        raise unauthorized
    return user
