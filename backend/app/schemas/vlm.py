from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field


class DamageResult(BaseModel):
    zones: list[str] = []
    damage_type: str = "indéterminé"
    severity: Literal["faible", "modérée", "élevée", "indéterminée"] = "indéterminée"
    photo_quality: Literal["bonne", "moyenne", "insuffisante"] = "moyenne"
    confidence: float = Field(0.0, ge=0, le=1)
    uncertainty: Literal["faible", "moyenne", "élevée"] = "élevée"
    clarification: str | None = None  # renseigné si photo insuffisante ou confiance faible
    disclaimer: str = "Aide à la décision : ce résultat n'est pas un diagnostic et ne garantit aucun montant."


class InvoiceLineOut(BaseModel):
    label: str
    quantity: str = "1"
    unit_price: str
    total: str


class InvoiceExtraction(BaseModel):
    number: str | None = None
    date: str | None = None
    total_ttc: str | None = None
    lines: list[InvoiceLineOut] = []
    confidence: float = Field(0.0, ge=0, le=1)
    clarification: str | None = None
