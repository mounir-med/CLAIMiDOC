"""Jeton d'approbation : HMAC lié au hash EXACT du contenu, à l'approbateur, à durée limitée.

L'usage unique est imposé côté serveur MCP (table `used_tokens`) ; ici : signature, expiration, hash, approbateur.
"""
from __future__ import annotations

import base64
import hashlib
import hmac
import json
import time
import uuid
from dataclasses import dataclass


class ApprovalError(Exception):
    def __init__(self, code: str, message: str):
        super().__init__(message)
        self.code = code


def canonical(obj: object) -> bytes:
    return json.dumps(obj, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode()


def request_hash(policy_id: str, title: str, description: str) -> str:
    """Hash du contenu exact de la demande (ce que le serveur MCP reçoit et ce que l'humain approuve)."""
    return hashlib.sha256(canonical({"policy_id": policy_id, "title": title, "description": description})).hexdigest()


def idempotency_key(content_hash: str, policy_id: str) -> str:
    return hashlib.sha256(f"{content_hash}|{policy_id}".encode()).hexdigest()


def _b64(b: bytes) -> str:
    return base64.urlsafe_b64encode(b).decode().rstrip("=")


def _unb64(s: str) -> bytes:
    return base64.urlsafe_b64decode(s + "=" * (-len(s) % 4))


def _sign(secret: str, body: str) -> str:
    return hmac.new(secret.encode(), body.encode(), hashlib.sha256).hexdigest()


@dataclass(frozen=True)
class ApprovalClaims:
    content_hash: str
    approver_id: str
    jti: str
    exp: float


def issue_token(secret: str, content_hash: str, approver_id: str, ttl_seconds: int, now: float | None = None) -> str:
    now = time.time() if now is None else now
    body = _b64(canonical({"h": content_hash, "u": approver_id, "jti": str(uuid.uuid4()), "exp": now + ttl_seconds}))
    return f"{body}.{_sign(secret, body)}"


def verify_token(secret: str, token: str, expected_hash: str, caller_id: str, now: float | None = None) -> ApprovalClaims:
    now = time.time() if now is None else now
    try:
        body, sig = token.split(".")
    except ValueError as exc:
        raise ApprovalError("malformed", "Jeton d'approbation mal formé") from exc
    if not hmac.compare_digest(_sign(secret, body), sig):
        raise ApprovalError("bad_signature", "Signature du jeton invalide")
    try:
        data = json.loads(_unb64(body))
        claims = ApprovalClaims(data["h"], data["u"], data["jti"], float(data["exp"]))
    except (ValueError, KeyError) as exc:
        raise ApprovalError("malformed", "Jeton d'approbation mal formé") from exc
    if claims.exp < now:
        raise ApprovalError("expired", "Jeton d'approbation expiré")
    if not hmac.compare_digest(claims.content_hash, expected_hash):
        raise ApprovalError("content_changed", "Le contenu a changé depuis l'approbation : jeton invalide")
    if claims.approver_id != caller_id:
        raise ApprovalError("wrong_approver", "Le jeton n'a pas été émis pour cet utilisateur")
    return claims
