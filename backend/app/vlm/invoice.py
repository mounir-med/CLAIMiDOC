from __future__ import annotations

from decimal import Decimal, InvalidOperation

from app.schemas.vlm import InvoiceExtraction, InvoiceLineOut
from app.vlm.client import INVOICE_PROMPT, VLM


def _dec(v) -> str | None:
    try:
        return str(Decimal(str(v).replace(",", ".").replace(" ", "")))
    except (InvalidOperation, TypeError):
        return None


def extract_invoice(vlm: VLM, image: bytes) -> InvoiceExtraction:
    raw = vlm.describe(image, INVOICE_PROMPT) or {}
    lines = []
    for ln in raw.get("lines", []) or []:
        up, tot = _dec(ln.get("unit_price")), _dec(ln.get("total"))
        if up and tot and ln.get("label"):
            lines.append(InvoiceLineOut(label=str(ln["label"])[:120], quantity=_dec(ln.get("quantity", 1)) or "1", unit_price=up, total=tot))
    conf = max(0.0, min(1.0, float(raw.get("confidence", 0) or 0)))
    out = InvoiceExtraction(number=raw.get("number"), date=raw.get("date"), total_ttc=_dec(raw.get("total_ttc")), lines=lines, confidence=conf)
    if conf < 0.5 or not lines or out.total_ttc is None:
        out.clarification = "Lecture de la facture peu fiable : vérifiez ou ressaisissez les montants avant de poursuivre."
    return out
