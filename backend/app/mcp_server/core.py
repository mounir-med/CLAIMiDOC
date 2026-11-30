"""Logique métier des 3 outils MCP + AUTORISATION CÔTÉ SERVEUR (indépendante du transport)."""
from __future__ import annotations

from app.core.permissions import Action, can
from app.core.security import Identity
from app.mcp_server.claims_store import ClaimsStore, TokenAlreadyUsed
from app.workflow.approval import ApprovalError, idempotency_key, request_hash, verify_token

TOOL_ACTIONS = {
    "get_claim_history": Action.VIEW_CLAIMS,
    "get_open_claims": Action.VIEW_CLAIMS,
    "create_reimbursement_request": Action.APPROVE_REQUEST,
}


class McpAuthError(Exception):
    pass


def authorize(identity: Identity | None, tool: str) -> Identity:
    if identity is None:
        raise McpAuthError("Authentification requise")
    if not can(identity.role, TOOL_ACTIONS[tool]):
        raise McpAuthError(f"Rôle « {identity.role.value} » non autorisé pour {tool}")
    return identity


def get_claim_history(store: ClaimsStore, identity: Identity | None, policy_id: str) -> list[dict]:
    authorize(identity, "get_claim_history")
    return store.history(policy_id)


def get_open_claims(store: ClaimsStore, identity: Identity | None, policy_id: str) -> list[dict]:
    authorize(identity, "get_open_claims")
    return store.open_claims(policy_id)


def create_reimbursement_request(store: ClaimsStore, identity: Identity | None, approval_secret: str, policy_id: str, title: str,
                                 description: str, approval_token: str) -> dict:
    ident = authorize(identity, "create_reimbursement_request")
    content_hash = request_hash(policy_id, title, description)
    claims = verify_token(approval_secret, approval_token, content_hash, ident.user_id)  # signature, expiration, hash, approbateur
    try:
        req, duplicate = store.create_request(policy_id, title, description, content_hash, ident.user_id,
                                              idempotency_key(content_hash, policy_id), claims.jti)
    except TokenAlreadyUsed as exc:
        raise ApprovalError("token_used", "Jeton d'approbation déjà utilisé") from exc
    return {"request_id": req["request_id"], "duplicate": duplicate, "content_hash": content_hash}
