from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from app.api.deps import get_container, get_identity
from app.core.container import Container
from app.core.security import Identity, create_access_token
from app.core.users import write_audit

router = APIRouter(prefix="/auth", tags=["auth"])


class LoginIn(BaseModel):
    username: str
    password: str


@router.post("/login")
def login(body: LoginIn, c: Container = Depends(get_container)):
    user = c.users.authenticate(body.username, body.password)
    if not user:
        raise HTTPException(401, "Identifiants incorrects")
    from app.core.permissions import Role

    token, jti, exp = create_access_token(c.settings, user.id, user.username, Role(user.role))
    c.users.open_session(jti, user.id, exp)
    write_audit(c.session_factory, user.id, "login")
    return {"access_token": token, "token_type": "bearer", "role": user.role, "username": user.username}


@router.get("/me")
def me(ident: Identity = Depends(get_identity)):
    return {"user_id": ident.user_id, "username": ident.username, "role": ident.role.value}
