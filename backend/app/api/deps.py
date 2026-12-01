from __future__ import annotations

from fastapi import Depends, HTTPException, Request
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from app.core.container import Container
from app.core.permissions import Action, can
from app.core.security import Identity, decode_access_token
from app.core.users import write_audit

bearer = HTTPBearer(auto_error=False)


def get_container(request: Request) -> Container:
    return request.app.state.container


def get_identity(cred: HTTPAuthorizationCredentials | None = Depends(bearer), c: Container = Depends(get_container)) -> Identity:
    if cred is None:
        raise HTTPException(401, "Authentification requise")
    try:
        ident = decode_access_token(c.settings.require("jwt_secret"), cred.credentials)
    except Exception as exc:  # noqa: BLE001
        raise HTTPException(401, "Jeton invalide ou expiré") from exc
    if not c.users.is_session_valid(ident.jti):
        raise HTTPException(401, "Session révoquée ou expirée")
    user = c.users.get(ident.user_id)
    if not user or not user.active:
        raise HTTPException(401, "Compte inactif")
    # le rôle est relu en base : un changement de rôle s'applique immédiatement
    from app.core.permissions import Role

    return Identity(user_id=user.id, username=user.username, role=Role(user.role), jti=ident.jti)


def require(action: Action):
    def dep(ident: Identity = Depends(get_identity), c: Container = Depends(get_container)) -> Identity:
        if not can(ident.role, action):
            write_audit(c.session_factory, ident.user_id, f"denied:{action.value}", outcome="forbidden")
            raise HTTPException(403, f"Action non autorisée pour le rôle « {ident.role.value} »")
        return ident

    return dep


def rate_limited(ident: Identity = Depends(get_identity), c: Container = Depends(get_container)) -> Identity:
    if not c.limiter.allow(ident.user_id):
        raise HTTPException(429, "Trop de requêtes : réessayez dans une minute")
    return ident
