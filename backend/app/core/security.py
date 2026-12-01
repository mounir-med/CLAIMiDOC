from __future__ import annotations

import hashlib
import hmac
import secrets
import uuid
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta

import jwt

from app.core.config import Settings
from app.core.permissions import Role

_N, _R, _P = 2**14, 8, 1


def hash_password(password: str) -> str:
    salt = secrets.token_bytes(16)
    digest = hashlib.scrypt(password.encode(), salt=salt, n=_N, r=_R, p=_P)
    return f"scrypt${salt.hex()}${digest.hex()}"


def verify_password(password: str, stored: str) -> bool:
    try:
        _, salt_hex, digest_hex = stored.split("$")
        digest = hashlib.scrypt(password.encode(), salt=bytes.fromhex(salt_hex), n=_N, r=_R, p=_P)
    except (ValueError, TypeError):
        return False
    return hmac.compare_digest(digest.hex(), digest_hex)


@dataclass(frozen=True)
class Identity:
    user_id: str
    username: str
    role: Role
    jti: str


def create_access_token(settings: Settings, user_id: str, username: str, role: Role) -> tuple[str, str, datetime]:
    jti = str(uuid.uuid4())
    exp = datetime.now(UTC) + timedelta(minutes=settings.jwt_ttl_minutes)
    payload = {"sub": user_id, "usr": username, "role": role.value, "jti": jti, "exp": exp}
    return jwt.encode(payload, settings.require("jwt_secret"), algorithm="HS256"), jti, exp


def decode_access_token(secret: str, token: str) -> Identity:
    data = jwt.decode(token, secret, algorithms=["HS256"])
    return Identity(user_id=data["sub"], username=data["usr"], role=Role(data["role"]), jti=data["jti"])
