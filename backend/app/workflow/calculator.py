"""Calcul DÉTERMINISTE du remboursement. Jamais délégué à un LLM.

remboursement = min(montant_éligible - franchise, plafond), borné à 0 (un montant négatif n'a pas de sens métier : H17).
"""
from __future__ import annotations

from decimal import ROUND_HALF_UP, Decimal, InvalidOperation

from pydantic import BaseModel

CENT = Decimal("0.01")


def to_money(value: object) -> Decimal:
    if isinstance(value, float):
        raise TypeError("Les montants flottants sont interdits : utiliser Decimal ou str")
    try:
        d = Decimal(str(value))
    except InvalidOperation as exc:
        raise ValueError(f"Montant invalide : {value!r}") from exc
    if d.is_nan() or d.is_infinite() or d < 0:
        raise ValueError(f"Montant invalide : {value!r}")
    return d.quantize(CENT, rounding=ROUND_HALF_UP)


class Breakdown(BaseModel):
    eligible: Decimal
    franchise: Decimal
    plafond: Decimal
    after_franchise: Decimal
    result: Decimal
    capped: bool


def compute_reimbursement(eligible: object, franchise: object, plafond: object) -> Breakdown:
    e, f, p = to_money(eligible), to_money(franchise), to_money(plafond)
    after = e - f
    result = max(Decimal("0.00"), min(after, p))
    return Breakdown(eligible=e, franchise=f, plafond=p, after_franchise=after, result=result.quantize(CENT), capped=after > p)
