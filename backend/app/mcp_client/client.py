"""Client MCP : passerelle vers le service de sinistres. Transmet le JWT de l'utilisateur (autorisation côté serveur MCP)."""
from __future__ import annotations

import asyncio
import json
from typing import Any, Protocol

from app.core.security import Identity
from app.mcp_server import core
from app.mcp_server.claims_store import ClaimsStore


class ClaimsGateway(Protocol):
    def get_claim_history(self, user_jwt: str, identity: Identity, policy_id: str) -> list[dict]: ...
    def get_open_claims(self, user_jwt: str, identity: Identity, policy_id: str) -> list[dict]: ...
    def create_reimbursement_request(self, user_jwt: str, identity: Identity, policy_id: str, title: str, description: str,
                                     approval_token: str) -> dict: ...


class McpHttpGateway:
    """Client FastMCP/streamable-http (SDK Python MCP)."""

    def __init__(self, url: str):
        self.url = url

    async def _call(self, user_jwt: str, tool: str, args: dict[str, Any]) -> Any:
        from mcp import ClientSession
        from mcp.client.streamable_http import streamablehttp_client

        async with streamablehttp_client(self.url, headers={"Authorization": f"Bearer {user_jwt}"}) as (r, w, _):
            async with ClientSession(r, w) as session:
                await session.initialize()
                res = await session.call_tool(tool, args)
                if res.isError:
                    raise RuntimeError(res.content[0].text if res.content else "Erreur MCP")
                if res.structuredContent is not None:
                    sc = res.structuredContent
                    return sc.get("result", sc) if isinstance(sc, dict) else sc
                return json.loads(res.content[0].text)

    def _run(self, user_jwt: str, tool: str, args: dict[str, Any]) -> Any:
        return asyncio.run(self._call(user_jwt, tool, args))

    def get_claim_history(self, user_jwt, identity, policy_id):
        return self._run(user_jwt, "get_claim_history", {"policy_id": policy_id})

    def get_open_claims(self, user_jwt, identity, policy_id):
        return self._run(user_jwt, "get_open_claims", {"policy_id": policy_id})

    def create_reimbursement_request(self, user_jwt, identity, policy_id, title, description, approval_token):
        return self._run(user_jwt, "create_reimbursement_request",
                         {"policy_id": policy_id, "title": title, "description": description, "approval_token": approval_token})


class InProcessGateway:
    """Appelle directement la logique du serveur MCP (mêmes contrôles d'autorisation). Tests et mode monolithe."""

    def __init__(self, store: ClaimsStore, approval_secret: str):
        self.store, self.secret = store, approval_secret

    def get_claim_history(self, user_jwt, identity, policy_id):
        return core.get_claim_history(self.store, identity, policy_id)

    def get_open_claims(self, user_jwt, identity, policy_id):
        return core.get_open_claims(self.store, identity, policy_id)

    def create_reimbursement_request(self, user_jwt, identity, policy_id, title, description, approval_token):
        return core.create_reimbursement_request(self.store, identity, self.secret, policy_id, title, description, approval_token)
