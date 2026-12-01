"""Dépôt en lecture seule pour l'historique des sinistres (espace assuré)."""
from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path


@dataclass
class ClaimSummary:
    """Résumé non sensible d'un sinistre pour l'espace assuré."""

    claim_id: str
    policy_id: str
    date: str
    status: str
    amount: float
    label: str


class ClaimsReadonlyStore:
    """Lecture de l'historique synthétique des sinistres (data/claims_history/claims.json)."""

    def __init__(self, path: str | Path):
        self.path = Path(path)
        self._data: dict | None = None

    def _load(self) -> dict:
        if self._data is None:
            if not self.path.exists():
                self._data = {"claims": []}
            else:
                self._data = json.loads(self.path.read_text(encoding="utf-8"))
        return self._data

    def claims_for_policy(self, policy_id: str) -> list[ClaimSummary]:
        """Renvoie les sinistres d'un contrat (champs non sensibles uniquement)."""
        data = self._load()
        return [
            ClaimSummary(
                claim_id=c["claim_id"],
                policy_id=c["policy_id"],
                date=c["date"],
                status=c["status"],
                amount=c["amount"],
                label=c["label"],
            )
            for c in data.get("claims", [])
            if c["policy_id"] == policy_id
        ]
