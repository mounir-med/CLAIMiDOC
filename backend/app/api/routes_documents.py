from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import Response

from app.api.deps import get_container, require
from app.core.container import Container
from app.core.permissions import Action, allowed_levels
from app.core.security import Identity
from app.core.users import write_audit

router = APIRouter(prefix="/documents", tags=["documents"])


@router.get("")
def list_documents(ident: Identity = Depends(require(Action.ASK)), c: Container = Depends(get_container)):
    levels = allowed_levels(ident.role)
    return [
        {k: e[k] for k in ("doc_id", "version", "title", "famille", "doc_type", "niveau_acces", "is_current")}
        for e in c.extras.get("manifest", {}).values() if e["niveau_acces"] in levels
    ]


@router.get("/{doc_id}/{version}/file")
def get_file(doc_id: str, version: str, ident: Identity = Depends(require(Action.ASK)), c: Container = Depends(get_container)):
    entry = c.extras.get("manifest", {}).get(f"{doc_id}@{version}")
    # 404 identique pour « inexistant » et « interdit » : on ne révèle pas l'existence d'un document restreint
    if not entry or entry["niveau_acces"] not in allowed_levels(ident.role):
        write_audit(c.session_factory, ident.user_id, "document_denied", outcome="not_found")
        raise HTTPException(404, "Document introuvable")
    write_audit(c.session_factory, ident.user_id, "document_view")
    return Response(c.storage.read(entry["file"]), media_type="application/pdf",
                    headers={"Content-Disposition": f'inline; filename="{doc_id}_v{version}.pdf"'})
