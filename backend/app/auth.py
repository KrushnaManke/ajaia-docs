from __future__ import annotations

import hashlib
import hmac
import os

from fastapi import HTTPException, Request, status
from itsdangerous import BadSignature, SignatureExpired, URLSafeTimedSerializer
from sqlalchemy import select
from sqlalchemy.orm import Session

from .models import User

COOKIE_NAME = "ajaia_session"
SESSION_MAX_AGE = 60 * 60 * 24 * 7


def password_digest(password: str) -> str:
    return hashlib.sha256(password.encode("utf-8")).hexdigest()


def _serializer() -> URLSafeTimedSerializer:
    secret = os.getenv("SESSION_SECRET", "local-ajaia-demo-secret-change-me")
    return URLSafeTimedSerializer(secret, salt="ajaia-session")


def create_session_token(user_id: int) -> str:
    return _serializer().dumps({"user_id": user_id})


def resolve_session(token: str) -> int | None:
    try:
        payload = _serializer().loads(token, max_age=SESSION_MAX_AGE)
        user_id = payload.get("user_id")
        return user_id if isinstance(user_id, int) else None
    except (BadSignature, SignatureExpired, AttributeError):
        return None


def get_current_user(request: Request, db: Session) -> User:
    token = request.cookies.get(COOKIE_NAME)
    if not token:
        authorization = request.headers.get("Authorization", "")
        if authorization.lower().startswith("bearer "):
            token = authorization.split(" ", 1)[1].strip()
    user_id = resolve_session(token) if token else None
    user = db.scalar(select(User).where(User.id == user_id)) if user_id else None
    if user is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Authentication required")
    return user


def verify_password(password: str, stored_hash: str) -> bool:
    return hmac.compare_digest(password_digest(password), stored_hash)
