"""Graphe LangGraph : réception -> validation -> analyse -> cohérence -> brouillon -> INTERRUPTION humaine -> création -> clôture.

Sécurité : le JWT de l'utilisateur n'est JAMAIS dans l'état (il serait écrit dans les checkpoints) ; il voyage dans un objet
`RunContext` passé via la configuration (objet non primitif : non copié dans les métadonnées de checkpoint).
"""
from __future__ import annotations

import operator
import uuid
from collections.abc import Callable
from dataclasses import dataclass, field
from datetime import date
from decimal import Decimal
from typing import Annotated, Any, TypedDict

from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import END, START, StateGraph
from langgraph.types import Command, interrupt
from pydantic import ValidationError

from app.core.permissions import Action, Role, can
from app.core.security import Identity
from app.mcp_client.client import ClaimsGateway
from app.rag.retriever import QdrantRetriever
from app.workflow.approval import ApprovalError, issue_token
from app.workflow.calculator import compute_reimbursement
from app.workflow.consistency import Invoice, run_consistency
from app.workflow.draft import Draft, recommend
from app.workflow.rules import fetch_rules

DAMAGE_TYPES = {"bris_pare_chocs", "collision", "bris_glace"}


class State(TypedDict, total=False):
    thread_id: str
    user_id: str
    inputs: dict
    status: str
    errors: list[str]
    history: list[dict]
    open_claims: list[dict]
    rules: dict
    report: dict
    draft: dict
    draft_hash: str
    decision: dict
    result: dict
    timeline: Annotated[list[dict], operator.add]


@dataclass
class RunContext:
    identity: Identity
    jwt: str


@dataclass
class WorkflowDeps:
    gateway: ClaimsGateway
    retriever: QdrantRetriever
    ref_prices: dict[str, int]
    policies: dict[str, str]  # policy_id -> doc_id du contrat
    approval_secret: str
    approval_ttl: int = 900
    tolerance_pct: int = 20
    escalation_threshold: Decimal = Decimal("2500")
    today: Callable[[], date] = field(default=date.today)


def _t(step: str, status: str = "done", note: str = "") -> list[dict]:
    return [{"step": step, "status": status, "note": note}]


def build_graph(deps: WorkflowDeps, checkpointer=None):
    def ctx(config) -> RunContext:
        return config["configurable"]["ctx"]

    def receive(state: State):
        return {"status": "received", "timeline": _t("received")}

    def validate(state: State):
        inp, errors = state["inputs"], []
        for k in ("policy_id", "claim_ref", "claim_date", "damage_type", "invoice"):
            if not inp.get(k):
                errors.append(f"Champ obligatoire manquant : {k}")
        if inp.get("damage_type") and inp["damage_type"] not in DAMAGE_TYPES:
            errors.append(f"Type de dommage inconnu : {inp['damage_type']}")
        if inp.get("policy_id") and inp["policy_id"] not in deps.policies:
            errors.append("Contrat inconnu")
        if inp.get("invoice"):
            try:
                Invoice(**inp["invoice"])
            except (ValidationError, TypeError) as exc:
                errors.append(f"Facture invalide : {exc.__class__.__name__}")
        if errors:
            return {"status": "invalid", "errors": errors, "timeline": _t("validation", "failed", "; ".join(errors))}
        return {"status": "validated", "timeline": _t("validation")}

    def analyze(state: State, config):
        c, inp = ctx(config), state["inputs"]
        try:
            hist = deps.gateway.get_claim_history(c.jwt, c.identity, inp["policy_id"])
            open_c = deps.gateway.get_open_claims(c.jwt, c.identity, inp["policy_id"])
        except Exception as exc:  # noqa: BLE001 - refus d'autorisation MCP, indisponibilité...
            return {"status": "error", "errors": [f"Service sinistres : {exc}"], "timeline": _t("analysis", "failed", str(exc))}
        rules = fetch_rules(deps.retriever, c.identity.role.value, deps.policies[inp["policy_id"]], inp["damage_type"])
        return {"status": "analyzed", "history": hist, "open_claims": open_c,
                "rules": {"franchise": str(rules.franchise) if rules.franchise is not None else None,
                          "plafond": str(rules.plafond) if rules.plafond is not None else None,
                          "citations": [x.model_dump() for x in rules.citations],
                          "exclusions": [x.model_dump() for x in rules.exclusions], "missing": rules.missing},
                "timeline": _t("analysis")}

    def consistency(state: State):
        inp = state["inputs"]
        rep = run_consistency(Invoice(**inp["invoice"]), inp.get("photo_zones", []), state["history"], deps.ref_prices,
                              date.fromisoformat(inp["claim_date"]), deps.today(), deps.tolerance_pct)
        return {"status": "checked", "report": rep.model_dump(mode="json"), "timeline": _t("consistency", "done", f"risque {rep.risk_score}/100")}

    def prepare_draft(state: State):
        from app.schemas.rag import Citation
        from app.workflow.consistency import Check

        inp, r = state["inputs"], state["rules"]
        inv = Invoice(**inp["invoice"])
        breakdown = None
        if not r["missing"]:
            breakdown = compute_reimbursement(inv.total_ttc, r["franchise"], r["plafond"])
        anomalies = [Check(**c) for c in state["report"]["checks"] if c["status"] != "ok"]
        escalate = breakdown is not None and breakdown.eligible > deps.escalation_threshold
        unc = []
        if not inp.get("photo_zones"):
            unc.append("aucune analyse photo disponible")
        if r["missing"]:
            unc.append("règles introuvables : " + ", ".join(r["missing"]))
        draft = Draft(
            policy_id=inp["policy_id"], claim_ref=inp["claim_ref"],
            summary=f"Sinistre {inp['damage_type'].replace('_', ' ')} du {inp['claim_date']}, facture {inv.number} de {inv.total_ttc} EUR TTC.",
            breakdown=breakdown, franchise_citations=[Citation(**c) for c in r["citations"]],
            exclusion_citations=[Citation(**c) for c in r["exclusions"]], anomalies=anomalies,
            risk_score=state["report"]["risk_score"], uncertainty="; ".join(unc) or "faible (données complètes)",
            recommendation=recommend(state["report"]["risk_score"], anomalies, escalate, bool(r["missing"])), escalation_required=escalate)
        return {"status": "draft_ready", "draft": draft.model_dump(mode="json"), "draft_hash": draft.content_hash(),
                "timeline": _t("draft")}

    def await_approval(state: State):
        decision = interrupt({"draft_hash": state["draft_hash"], "draft": state["draft"], "waiting_for": "human_approval"})
        return {"decision": decision, "timeline": _t("approval", "done", str(decision.get("decision")))}

    def route_decision(state: State) -> str:
        return {"approve": "create_request", "reject": "close_rejected"}.get(state["decision"].get("decision"), "close_cancelled")

    def create_request(state: State, config):
        c, d = ctx(config), state["decision"]
        draft = Draft(**state["draft"])
        # le hash approuvé DOIT être celui du brouillon courant (une modification invalide l'approbation)
        if d.get("draft_hash") != state["draft_hash"] or draft.content_hash() != state["draft_hash"]:
            return {"status": "approval_invalid", "timeline": _t("creation", "failed", "brouillon modifié depuis l'approbation")}
        try:
            res = deps.gateway.create_reimbursement_request(c.jwt, c.identity, draft.policy_id, draft.title(), draft.description(), d["token"])
        except ApprovalError as exc:
            return {"status": "creation_failed", "errors": [exc.code], "timeline": _t("creation", "failed", exc.code)}
        except Exception as exc:  # noqa: BLE001
            return {"status": "creation_failed", "errors": [str(exc)[:200]], "timeline": _t("creation", "failed", "erreur service")}
        return {"status": "created", "result": res, "timeline": _t("creation")}

    def closer(status: str):
        def _close(state: State):
            final = state.get("status") if state.get("status") in ("created", "creation_failed", "approval_invalid", "invalid", "error") else status
            return {"status": final, "timeline": _t("closed", "done", final)}
        return _close

    g = StateGraph(State)
    for name, fn in (("receive", receive), ("validate", validate), ("analyze", analyze), ("consistency", consistency),
                     ("prepare_draft", prepare_draft), ("await_approval", await_approval), ("create_request", create_request),
                     ("close", closer("closed")), ("close_rejected", closer("rejected")), ("close_cancelled", closer("cancelled"))):
        g.add_node(name, fn)
    g.add_edge(START, "receive")
    g.add_edge("receive", "validate")
    g.add_conditional_edges("validate", lambda s: "analyze" if s["status"] == "validated" else "close", ["analyze", "close"])
    g.add_conditional_edges("analyze", lambda s: "consistency" if s["status"] == "analyzed" else "close", ["consistency", "close"])
    g.add_edge("consistency", "prepare_draft")
    g.add_edge("prepare_draft", "await_approval")
    g.add_conditional_edges("await_approval", route_decision, ["create_request", "close_rejected", "close_cancelled"])
    g.add_edge("create_request", "close")
    for n in ("close", "close_rejected", "close_cancelled"):
        g.add_edge(n, END)
    return g.compile(checkpointer=checkpointer or MemorySaver())


class WorkflowError(Exception):
    def __init__(self, status: int, message: str):
        super().__init__(message)
        self.status, self.message = status, message


class WorkflowService:
    def __init__(self, deps: WorkflowDeps, checkpointer=None):
        self.deps = deps
        self.graph = build_graph(deps, checkpointer)

    def _cfg(self, thread_id: str, ident: Identity, jwt: str) -> dict:
        return {"configurable": {"thread_id": thread_id, "ctx": RunContext(ident, jwt)}}

    def _view(self, thread_id: str, ident: Identity, jwt: str) -> dict:
        snap = self.graph.get_state(self._cfg(thread_id, ident, jwt))
        v = snap.values
        if not v:
            raise WorkflowError(404, "Workflow introuvable")
        if v.get("user_id") != ident.user_id and ident.role != Role.SUPERVISEUR:
            raise WorkflowError(404, "Workflow introuvable")  # pas de fuite d'existence
        return {"thread_id": thread_id, "status": v.get("status"), "awaiting_approval": "await_approval" in snap.next,
                "timeline": v.get("timeline", []), "errors": v.get("errors", []), "draft": v.get("draft"),
                "draft_hash": v.get("draft_hash"), "report": v.get("report"), "result": v.get("result"), "history": v.get("history")}

    def start(self, ident: Identity, jwt: str, inputs: dict) -> dict:
        if not can(ident.role, Action.PREPARE_REQUEST):
            raise WorkflowError(403, "Action non autorisée")
        tid = str(uuid.uuid4())
        self.graph.invoke({"thread_id": tid, "user_id": ident.user_id, "inputs": inputs, "timeline": []}, self._cfg(tid, ident, jwt))
        return self._view(tid, ident, jwt)

    def get(self, thread_id: str, ident: Identity, jwt: str) -> dict:
        return self._view(thread_id, ident, jwt)

    def edit_draft(self, thread_id: str, ident: Identity, jwt: str, summary: str) -> dict:
        """Modification humaine du résumé : recalcule le hash ; toute approbation antérieure devient inutilisable."""
        cur = self._view(thread_id, ident, jwt)
        if not cur["awaiting_approval"]:
            raise WorkflowError(409, "Le brouillon n'est plus modifiable")
        draft = Draft(**cur["draft"])
        draft.summary = summary[:2000]
        self.graph.update_state(self._cfg(thread_id, ident, jwt), {"draft": draft.model_dump(mode="json"), "draft_hash": draft.content_hash()})
        return self._view(thread_id, ident, jwt)

    def decide(self, thread_id: str, ident: Identity, jwt: str, decision: str, draft_hash: str | None = None) -> dict:
        cur = self._view(thread_id, ident, jwt)
        if not cur["awaiting_approval"]:
            raise WorkflowError(409, "Aucune approbation en attente pour ce dossier")
        resume: dict[str, Any] = {"decision": decision, "by": ident.user_id}
        if decision == "approve":
            if not can(ident.role, Action.APPROVE_REQUEST):
                raise WorkflowError(403, "Action non autorisée")
            if draft_hash != cur["draft_hash"]:
                raise WorkflowError(409, "Le brouillon a changé : relisez-le avant d'approuver")
            if Draft(**cur["draft"]).escalation_required and ident.role != Role.SUPERVISEUR:
                raise WorkflowError(403, "Seuil d'escalade dépassé : approbation réservée à un superviseur")
            resume.update(draft_hash=draft_hash, token=issue_token(self.deps.approval_secret, draft_hash, ident.user_id, self.deps.approval_ttl))
        elif decision not in ("reject", "cancel"):
            raise WorkflowError(422, "Décision inconnue")
        self.graph.invoke(Command(resume=resume), self._cfg(thread_id, ident, jwt))
        return self._view(thread_id, ident, jwt)


def make_checkpointer(database_url: str):
    """PostgresSaver en production (checkpoints en base), MemorySaver sinon."""
    if database_url.startswith("postgresql"):
        import psycopg
        from langgraph.checkpoint.postgres import PostgresSaver
        from psycopg.rows import dict_row

        conn = psycopg.connect(database_url.replace("+psycopg", ""), autocommit=True, row_factory=dict_row)
        saver = PostgresSaver(conn)
        saver.setup()
        return saver
    return MemorySaver()
