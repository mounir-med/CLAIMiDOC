from __future__ import annotations

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile

from app.api.deps import bearer, get_container, rate_limited, require
from app.core.container import Container
from app.core.permissions import Action
from app.core.security import Identity
from app.core.users import write_audit
from app.schemas.vlm import DamageResult, InvoiceExtraction
from app.vlm.damage import analyze_damage
from app.vlm.invoice import extract_invoice

router = APIRouter(tags=["claims"])
MAX_UPLOAD = 8 * 1024 * 1024
ALLOWED = {"image/jpeg", "image/png", "image/webp"}


async def _read(file: UploadFile) -> bytes:
    if file.content_type not in ALLOWED:
        raise HTTPException(415, "Format d'image non pris en charge (JPEG, PNG, WebP)")
    data = await file.read(MAX_UPLOAD + 1)
    if len(data) > MAX_UPLOAD:
        raise HTTPException(413, "Image trop volumineuse (8 Mo max)")
    return data


@router.post("/claims/{claim_ref}/photos", response_model=DamageResult)
async def upload_photo(claim_ref: str, file: UploadFile = File(...), ident: Identity = Depends(require(Action.ANALYZE)),
                       _: Identity = Depends(rate_limited), c: Container = Depends(get_container)):
    """Analyse une photo (VLM) et mémorise les zones côté serveur : le workflow ne fait pas confiance aux zones envoyées par le client."""
    res = analyze_damage(c.vlm, await _read(file))
    store = c.extras.setdefault("photo_results", {})
    entry = store.setdefault((ident.user_id, claim_ref), {"zones": set(), "n": 0})
    if not res.clarification:
        entry["zones"].update(res.zones)
    entry["n"] += 1
    write_audit(c.session_factory, ident.user_id, "photo_analyzed", claim_id=claim_ref, outcome="clarification" if res.clarification else "ok")
    return res


@router.post("/claims/{claim_ref}/invoice", response_model=InvoiceExtraction)
async def upload_invoice(claim_ref: str, file: UploadFile = File(...), ident: Identity = Depends(require(Action.ANALYZE)),
                         _: Identity = Depends(rate_limited), c: Container = Depends(get_container)):
    res = extract_invoice(c.vlm, await _read(file))
    write_audit(c.session_factory, ident.user_id, "invoice_extracted", claim_id=claim_ref)
    return res


def _jwt(cred) -> str:
    return cred.credentials


@router.get("/policies/{policy_id}/history")
def history(policy_id: str, ident: Identity = Depends(require(Action.VIEW_CLAIMS)), cred=Depends(bearer), c: Container = Depends(get_container)):
    write_audit(c.session_factory, ident.user_id, "view_history", claim_id=policy_id)
    return c.mcp.get_claim_history(_jwt(cred), ident, policy_id)


@router.get("/policies/{policy_id}/open-claims")
def open_claims(policy_id: str, ident: Identity = Depends(require(Action.VIEW_CLAIMS)), cred=Depends(bearer), c: Container = Depends(get_container)):
    write_audit(c.session_factory, ident.user_id, "view_open_claims", claim_id=policy_id)
    return c.mcp.get_open_claims(_jwt(cred), ident, policy_id)
