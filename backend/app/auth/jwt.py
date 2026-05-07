from datetime import datetime, timedelta, timezone
from typing import Literal
import jwt
from app.config import get_settings

_settings = get_settings()

TokenKind = Literal["access", "refresh"]


def create_token(user_id: str, kind: TokenKind) -> str:
    if kind == "access":
        expire = datetime.now(timezone.utc) + timedelta(minutes=_settings.access_token_expire_minutes)
    else:
        expire = datetime.now(timezone.utc) + timedelta(days=_settings.refresh_token_expire_days)

    payload = {"sub": user_id, "kind": kind, "exp": expire}
    return jwt.encode(payload, _settings.jwt_secret, algorithm=_settings.jwt_algorithm)


def decode_token(token: str) -> dict:
    return jwt.decode(token, _settings.jwt_secret, algorithms=[_settings.jwt_algorithm])
