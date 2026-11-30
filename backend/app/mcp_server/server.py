"""Serveur MCP (FastMCP) simulant le service de sinistres : EXACTEMENT 3 outils.

Transport streamable-http : l'identité est le JWT de l'utilisateur (en-tête Authorization), vérifié ICI.
Transport stdio : jeton fourni par la variable MCP_SERVICE_TOKEN.
Limite connue : la révocation de session (table `sessions` de l'API) n'est pas consultée ici ; le JWT est à durée courte.
"""
from __future__ import annotations

import os

from mcp.server.fastmcp import Context, FastMCP

from app.core.config import get_settings
from app.core.security import Identity, decode_access_token
from app.mcp_server import core
from app.mcp_server.claims_store import ClaimsStore


def build_server(store: ClaimsStore, jwt_secret: str, approval_secret: str, host: str = "0.0.0.0", port: int = 8765) -> FastMCP:  # noqa: S104
    mcp = FastMCP("claimidoc-claims", host=host, port=port)

    def identity(ctx: Context) -> Identity | None:
        token = None
        try:
            req = ctx.request_context.request
            auth = req.headers.get("authorization", "") if req is not None else ""
            if auth.lower().startswith("bearer "):
                token = auth[7:]
        except Exception:  # noqa: BLE001, S110
            pass
        token = token or os.environ.get("MCP_SERVICE_TOKEN")
        if not token:
            return None
        try:
            return decode_access_token(jwt_secret, token)
        except Exception:  # noqa: BLE001
            return None

    @mcp.tool()
    def get_claim_history(policy_id: str, ctx: Context) -> list[dict]:
        """Historique des sinistres d'un contrat (données synthétiques)."""
        return core.get_claim_history(store, identity(ctx), policy_id)

    @mcp.tool()
    def get_open_claims(policy_id: str, ctx: Context) -> list[dict]:
        """Sinistres en cours d'un contrat."""
        return core.get_open_claims(store, identity(ctx), policy_id)

    @mcp.tool()
    def create_reimbursement_request(policy_id: str, title: str, description: str, approval_token: str, ctx: Context) -> dict:
        """Crée une demande de remboursement. Exige un approval_token valide (humain, lié au contenu, usage unique)."""
        return core.create_reimbursement_request(store, identity(ctx), approval_secret, policy_id, title, description, approval_token)

    return mcp


def main() -> None:
    s = get_settings()
    store = ClaimsStore(s.mcp_db_path, s.mcp_claims_seed)
    server = build_server(store, s.require("jwt_secret"), s.require("approval_secret"))
    server.run(transport=os.environ.get("MCP_TRANSPORT", "streamable-http"))


if __name__ == "__main__":
    main()
