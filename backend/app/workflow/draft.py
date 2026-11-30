from __future__ import annotations

from decimal import Decimal

from pydantic import BaseModel

from app.schemas.rag import Citation
from app.workflow.approval import request_hash
from app.workflow.calculator import Breakdown
from app.workflow.consistency import Check


class Draft(BaseModel):
    policy_id: str
    claim_ref: str
    summary: str
    breakdown: Breakdown | None
    franchise_citations: list[Citation] = []
    exclusion_citations: list[Citation] = []
    anomalies: list[Check] = []
    risk_score: int = 0
    uncertainty: str = ""
    recommendation: str = ""
    escalation_required: bool = False

    def title(self) -> str:
        amt = f"{self.breakdown.result} EUR" if self.breakdown else "montant à déterminer"
        return f"Demande de remboursement {self.claim_ref} - {amt}"

    def description(self) -> str:
        """Texte EXACT approuvé par l'humain : tout changement modifie le hash et invalide l'approbation."""
        L = [f"Contrat : {self.policy_id}", f"Dossier : {self.claim_ref}", "", "Résumé", self.summary, ""]
        if self.breakdown:
            b = self.breakdown
            L += ["Calcul (déterministe)", f"- Montant éligible : {b.eligible} EUR", f"- Franchise : {b.franchise} EUR",
                  f"- Plafond : {b.plafond} EUR", f"- Remboursement proposé : {b.result} EUR", ""]
        else:
            L += ["Calcul impossible : règles de franchise/plafond non trouvées.", ""]
        L.append("Sources")
        for c in self.franchise_citations + self.exclusion_citations:
            L.append(f"- {c.doc_id} v{c.version}, page {c.page}, article {c.article or 'n/a'}")
        L += ["", "Anomalies"] + ([f"- [{a.status}] {a.message}" for a in self.anomalies] or ["- aucune"])
        L += ["", f"Score de risque indicatif : {self.risk_score}/100", f"Incertitude : {self.uncertainty or 'non précisée'}",
              f"Recommandation (aide à la décision) : {self.recommendation}"]
        return "\n".join(L)

    def content_hash(self) -> str:
        return request_hash(self.policy_id, self.title(), self.description())


def recommend(risk: int, anomalies: list[Check], escalation: bool, missing_rules: bool) -> str:
    if missing_rules:
        return "Ne pas valider : règles contractuelles introuvables, instruction manuelle requise."
    if escalation:
        return "Escalade vers un superviseur requise (seuil interne dépassé)."
    if risk >= 60 or any(a.code == "duplicate" for a in anomalies):
        return "Ne pas valider en l'état : anomalies bloquantes à lever."
    if anomalies:
        return "Vérifier les anomalies avant approbation."
    return "Approbation possible après vérification humaine."


def money(d: Decimal | None) -> str:
    return "n/a" if d is None else f"{d:.2f}"
