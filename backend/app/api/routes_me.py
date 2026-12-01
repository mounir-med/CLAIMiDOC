"""Endpoints /me : informations de l'utilisateur connecté et ses sinistres en lecture seule."""
from __future__ import annotations

from fastapi import APIRouter, Depends
from pydantic import BaseModel

from app.api.deps import get_container, require
from app.core.container import Container
from app.core.permissions import Action
from app.core.security import Identity
from app.core.users import write_audit

router = APIRouter(prefix="/me", tags=["me"])


class MeOut(BaseModel):
    user_id: str
    username: str
    role: str
    policy_id: str | None


class ClaimOut(BaseModel):
    claim_id: str
    date: str
    status: str
    amount: float
    label: str


@router.get("", response_model=MeOut)
def get_me(ident: Identity = Depends(require(Action.VIEW_OWN_CLAIMS)), c: Container = Depends(get_container)):
    """Informations de l'utilisateur connecté."""
    user = c.users.get(ident.user_id)
    if not user:
        # Ne devrait jamais arriver (l'authentification a déjà vérifié)
        from fastapi import HTTPException

        raise HTTPException(404, "Utilisateur non trouvé")
    return MeOut(user_id=user.id, username=user.username, role=user.role, policy_id=user.policy_id)


@router.get("/claims", response_model=list[ClaimOut])
def get_my_claims(ident: Identity = Depends(require(Action.VIEW_OWN_CLAIMS)), c: Container = Depends(get_container)):
    """Sinistres de l'utilisateur connecté (lecture seule, champs non sensibles)."""
    user = c.users.get(ident.user_id)
    if not user or not user.policy_id:
        return []

    # Lecture depuis le dépôt readonly (ne passe pas par le serveur MCP)
    from app.core.claims_readonly import ClaimsReadonlyStore

    store = ClaimsReadonlyStore(c.settings.mcp_claims_seed)
    claims = store.claims_for_policy(user.policy_id)

    # Audit sans contenu sensible
    write_audit(c.session_factory, ident.user_id, "view_own_claims", outcome="ok")

    return [ClaimOut(claim_id=cl.claim_id, date=cl.date, status=cl.status, amount=cl.amount, label=cl.label) for cl in claims]
