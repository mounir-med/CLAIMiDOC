from __future__ import annotations

from typing import Any

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from app.api.deps import bearer, get_container, rate_limited, require
from app.core.container import Container
from app.core.permissions import Action
from app.core.security import Identity
from app.core.users import write_audit
from app.workflow.graph import WorkflowError

router = APIRouter(prefix="/workflow", tags=["workflow"])


class StartIn(BaseModel):
    policy_id: str
    claim_ref: str
    claim_date: str
    damage_type: str
    invoice: dict[str, Any]


class DecisionIn(BaseModel):
    decision: str  # approve | reject | cancel
    draft_hash: str | None = None
    confirm: bool = False


class EditIn(BaseModel):
    summary: str


def _run(fn, *a):
    try:
        return fn(*a)
    except WorkflowError as exc:
        raise HTTPException(exc.status, exc.message) from exc


@router.post("/start")
def start(body: StartIn, ident: Identity = Depends(require(Action.PREPARE_REQUEST)), _: Identity = Depends(rate_limited),
          cred=Depends(bearer), c: Container = Depends(get_container)):
    inputs = body.model_dump()
    zones = sorted(c.extras.get("photo_results", {}).get((ident.user_id, body.claim_ref), {}).get("zones", []))
    inputs["photo_zones"] = zones  # zones issues de l'analyse serveur, jamais du client
    out = _run(c.workflow.start, ident, cred.credentials, inputs)
    write_audit(c.session_factory, ident.user_id, "workflow_start", claim_id=body.claim_ref, outcome=out["status"])
    return out


@router.get("/{thread_id}")
def get(thread_id: str, ident: Identity = Depends(require(Action.PREPARE_REQUEST)), cred=Depends(bearer), c: Container = Depends(get_container)):
    return _run(c.workflow.get, thread_id, ident, cred.credentials)


@router.patch("/{thread_id}/draft")
def edit(thread_id: str, body: EditIn, ident: Identity = Depends(require(Action.PREPARE_REQUEST)), cred=Depends(bearer), c: Container = Depends(get_container)):
    write_audit(c.session_factory, ident.user_id, "draft_edited", claim_id=thread_id)
    return _run(c.workflow.edit_draft, thread_id, ident, cred.credentials, body.summary)


@router.post("/{thread_id}/decision")
def decide(thread_id: str, body: DecisionIn, ident: Identity = Depends(require(Action.PREPARE_REQUEST)), cred=Depends(bearer),
           c: Container = Depends(get_container)):
    if body.decision == "approve":
        if not body.confirm:  # confirmation explicite obligatoire
            raise HTTPException(422, "Confirmation explicite requise (confirm=true)")
        require(Action.APPROVE_REQUEST)(ident, c)  # vérifie le droit d'approuver (403 sinon)
    out = _run(c.workflow.decide, thread_id, ident, cred.credentials, body.decision, body.draft_hash)
    write_audit(c.session_factory, ident.user_id, f"workflow_{body.decision}", claim_id=thread_id, outcome=out["status"])
    return out
