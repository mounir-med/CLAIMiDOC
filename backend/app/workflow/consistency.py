"""Vérifications de cohérence DÉTERMINISTES : totaux, prix vs référentiel, photos vs facture, doublons, dates."""
from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import Literal

from pydantic import BaseModel

from app.ingestion.embed import normalize
from app.workflow.calculator import to_money

Status = Literal["ok", "warning", "anomaly"]


class InvoiceLine(BaseModel):
    label: str
    quantity: Decimal = Decimal("1")
    unit_price: Decimal
    total: Decimal


class Invoice(BaseModel):
    number: str
    date: date
    total_ttc: Decimal
    lines: list[InvoiceLine]


class Check(BaseModel):
    code: str
    status: Status
    message: str


class ConsistencyReport(BaseModel):
    checks: list[Check]
    risk_score: int  # 0-100, indicatif, déterministe

    @property
    def anomalies(self) -> list[Check]:
        return [c for c in self.checks if c.status == "anomaly"]


def _match_ref(label: str, refs: dict[str, int]) -> tuple[str, int] | None:
    nl = normalize(label)
    for part, price in refs.items():
        if normalize(part.split("(")[0].strip()) in nl:
            return part, price
    return None


def check_totals(inv: Invoice) -> list[Check]:
    out: list[Check] = []
    for ln in inv.lines:
        if abs(ln.quantity * ln.unit_price - ln.total) > Decimal("0.02"):
            out.append(Check(code="line_total", status="anomaly", message=f"Ligne « {ln.label} » : quantité × prix unitaire ≠ total de ligne"))
    s = sum((ln.total for ln in inv.lines), Decimal("0"))
    if abs(s - inv.total_ttc) > Decimal("0.02"):
        out.append(Check(code="invoice_total", status="anomaly", message=f"Somme des lignes ({s} EUR) ≠ total facture ({inv.total_ttc} EUR)"))
    return out or [Check(code="totals", status="ok", message="Totaux cohérents")]


def check_prices(inv: Invoice, refs: dict[str, int], tolerance_pct: int) -> list[Check]:
    out: list[Check] = []
    for ln in inv.lines:
        m = _match_ref(ln.label, refs)
        if not m:
            out.append(Check(code="price_unknown", status="warning", message=f"Pas de prix de référence pour « {ln.label} »"))
            continue
        part, ref = m
        dev = (ln.unit_price - Decimal(ref)) / Decimal(ref) * 100
        if dev > tolerance_pct:
            out.append(Check(code="price_high", status="anomaly", message=f"« {ln.label} » : {ln.unit_price} EUR vs référence {ref} EUR (+{dev:.0f} %)"))
    return out or [Check(code="prices", status="ok", message="Prix conformes au référentiel")]


def check_photos_vs_invoice(inv: Invoice, zones: list[str]) -> list[Check]:
    if not zones:
        return [Check(code="photos_missing", status="warning", message="Aucune zone endommagée identifiée sur les photos : rapprochement impossible")]
    nz = [normalize(z) for z in zones]
    out: list[Check] = []
    for ln in inv.lines:
        nl = normalize(ln.label)
        if "main d'oeuvre" in nl or "main d oeuvre" in nl or "peinture" in nl:
            continue
        if not any(z in nl or nl.split("(")[0].strip() in z for z in nz):
            out.append(Check(code="not_on_photos", status="anomaly", message=f"« {ln.label} » facturé mais aucun dommage visible correspondant sur les photos"))
    return out or [Check(code="photos", status="ok", message="Pièces facturées cohérentes avec les photos")]


def check_duplicates(inv: Invoice, history: list[dict]) -> list[Check]:
    for h in history:
        same_no = h.get("invoice_number") == inv.number
        same_amt = Decimal(str(h.get("amount", -1))) == inv.total_ttc and h.get("date") == inv.date.isoformat()
        if same_no or same_amt:
            return [Check(code="duplicate", status="anomaly", message=f"Doublon probable avec le sinistre {h.get('claim_id')} (même facture ou même montant/date)")]
    return [Check(code="duplicates", status="ok", message="Aucun doublon dans l'historique")]


def check_dates(inv: Invoice, claim_date: date, today: date) -> list[Check]:
    if inv.date < claim_date:
        return [Check(code="date_before_claim", status="anomaly", message="Facture antérieure à la date du sinistre")]
    if inv.date > today:
        return [Check(code="date_future", status="anomaly", message="Facture datée dans le futur")]
    return [Check(code="dates", status="ok", message="Dates cohérentes")]


def run_consistency(inv: Invoice, zones: list[str], history: list[dict], refs: dict[str, int], claim_date: date,
                    today: date | None = None, tolerance_pct: int = 20) -> ConsistencyReport:
    today = today or date.today()
    checks = (check_totals(inv) + check_prices(inv, refs, tolerance_pct) + check_photos_vs_invoice(inv, zones)
              + check_duplicates(inv, history) + check_dates(inv, claim_date, today))
    score = min(100, sum({"ok": 0, "warning": 10, "anomaly": 30}[c.status] for c in checks))
    return ConsistencyReport(checks=checks, risk_score=score)


def eligible_amount(inv: Invoice) -> Decimal:
    return to_money(inv.total_ttc)
