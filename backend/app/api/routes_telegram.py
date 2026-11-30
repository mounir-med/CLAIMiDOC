"""Pont Telegram : le bot s'authentifie avec une clé de service ; l'API échange l'identifiant Telegram contre un JWT court
de l'utilisateur lié. Toutes les permissions sont ensuite vérifiées par les routes habituelles (côté serveur)."""
from __future__ import annotations

import hmac

from fastapi import APIRouter, Depends, Header, HTTPException
from pydantic import BaseModel

from app.api.deps import get_container, get_identity
from app.core.container import Container
from app.core.permissions import Role
from app.core.security import Identity, create_access_token
from app.core.users import write_audit

router = APIRouter(prefix="/telegram", tags=["telegram"])


def bot_auth(x_bot_key: str = Header(""), c: Container = Depends(get_container)) -> None:
    if not hmac.compare_digest(x_bot_key, c.settings.require("bot_api_key")):
        raise HTTPException(401, "Clé de service invalide")


class LinkIn(BaseModel):
    code: str
    telegram_id: str


class SessionIn(BaseModel):
    telegram_id: str


@router.post("/link-code")
def link_code(ident: Identity = Depends(get_identity), c: Container = Depends(get_container)):
    write_audit(c.session_factory, ident.user_id, "telegram_link_code")
    return {"code": c.users.new_link_code(ident.user_id), "expires_in": 600}


@router.post("/link", dependencies=[Depends(bot_auth)])
def link(body: LinkIn, c: Container = Depends(get_container)):
    if not c.users.consume_link_code(body.code, body.telegram_id):
        raise HTTPException(400, "Code invalide ou expiré")
    return {"linked": True}


@router.post("/session", dependencies=[Depends(bot_auth)])
def session(body: SessionIn, c: Container = Depends(get_container)):
    user = c.users.user_for_telegram(body.telegram_id)
    if not user or not user.active:
        raise HTTPException(403, "Compte Telegram non associé à une identité autorisée")
    token, jti, exp = create_access_token(c.settings, user.id, user.username, Role(user.role))
    c.users.open_session(jti, user.id, exp)
    write_audit(c.session_factory, user.id, "telegram_session")
    return {"access_token": token, "role": user.role}
