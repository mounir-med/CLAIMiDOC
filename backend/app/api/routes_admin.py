from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from app.api.deps import get_container, require
from app.core.container import Container
from app.core.permissions import Action, Role
from app.core.security import Identity
from app.core.users import write_audit

router = APIRouter(prefix="/admin", tags=["admin"])


class RoleIn(BaseModel):
    role: Role


@router.get("/users")
def users(_: Identity = Depends(require(Action.ADMIN)), c: Container = Depends(get_container)):
    return [{"id": u.id, "username": u.username, "role": u.role, "active": u.active} for u in c.users.list_users()]


@router.post("/users/{user_id}/role")
def set_role(user_id: str, body: RoleIn, ident: Identity = Depends(require(Action.ADMIN)), c: Container = Depends(get_container)):
    if not c.users.set_role(user_id, body.role):
        raise HTTPException(404, "Utilisateur introuvable")
    write_audit(c.session_factory, ident.user_id, "admin_set_role")
    return {"ok": True}


@router.get("/sessions")
def sessions(_: Identity = Depends(require(Action.ADMIN)), c: Container = Depends(get_container)):
    return [{"jti": s.jti, "user_id": s.user_id, "created_at": s.created_at.isoformat(), "revoked": s.revoked} for s in c.users.list_sessions()]


@router.post("/sessions/{jti}/revoke")
def revoke(jti: str, ident: Identity = Depends(require(Action.ADMIN)), c: Container = Depends(get_container)):
    if not c.users.revoke_session(jti):
        raise HTTPException(404, "Session introuvable")
    write_audit(c.session_factory, ident.user_id, "admin_revoke_session")
    return {"ok": True}


@router.get("/sessions")
def sessions(_: Identity = Depends(require(Action.ADMIN)), c: Container = Depends(get_container)):
    rows = c.users.list_sessions()
    return [{"jti": s.jti, "user_id": s.user_id, "created_at": s.created_at.isoformat(), "expires_at": s.expires_at.isoformat(), "revoked": s.revoked} for s in rows]


class AuditOut(BaseModel):
    id: int
    ts: str
    user_id: str
    action: str
    claim_id: str | None
    outcome: str


@router.get("/audit", response_model=list[AuditOut])
def audit(limit: int = 50, _: Identity = Depends(require(Action.ADMIN)), c: Container = Depends(get_container)):
    """Historique d'audit (jamais de contenu sensible, seulement métadonnées)."""
    from sqlalchemy import select

    from app.models.tables import AuditEvent

    with c.session_factory() as s:
        rows = list(s.scalars(select(AuditEvent).order_by(AuditEvent.ts.desc()).limit(limit)))
    return [AuditOut(id=r.id, ts=r.ts.isoformat(), user_id=r.user_id, action=r.action, claim_id=r.claim_id, outcome=r.outcome) for r in rows]
