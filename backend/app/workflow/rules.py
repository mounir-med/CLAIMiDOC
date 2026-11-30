"""Extraction DÉTERMINISTE (regex) de la franchise et du plafond depuis les passages cités. Aucun LLM."""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from decimal import Decimal

from app.core.permissions import allowed_levels
from app.rag.retriever import QdrantRetriever, RetrievedChunk
from app.schemas.rag import Citation

_NUM = r"(\d[\d \u00a0\u202f]*)"
FRANCHISE_RE = re.compile(r"franchise\s+(?:est\s+)?(?:de\s+)?" + _NUM + r"\s*EUR", re.I)
PLAFOND_RE = re.compile(r"plafond\s+de\s+" + _NUM + r"\s*EUR", re.I)

DAMAGE_KEYWORDS = {"bris_pare_chocs": "pare-chocs", "collision": "collision", "bris_glace": "bris de glace"}
DAMAGE_QUERIES = {
    "bris_pare_chocs": "franchise bris de pare-chocs plafond éléments de carrosserie",
    "collision": "franchise dommages par collision",
    "bris_glace": "franchise bris de glace",
}


def parse_amount(s: str) -> Decimal:
    return Decimal(re.sub(r"[^\d]", "", s))


@dataclass
class Rules:
    franchise: Decimal | None = None
    plafond: Decimal | None = None
    citations: list[Citation] = field(default_factory=list)
    exclusions: list[Citation] = field(default_factory=list)
    missing: list[str] = field(default_factory=list)


def _cit(c: RetrievedChunk) -> Citation:
    return Citation(chunk_id=c.chunk_id, doc_id=c.doc_id, version=c.version, page=c.page, article=c.article,
                    extract=c.text[:600], niveau_acces=c.niveau_acces)


def fetch_rules(retriever: QdrantRetriever, role: str, contract_doc_id: str, damage_type: str, default_plafond: Decimal | None = None) -> Rules:
    levels = allowed_levels(role)
    rules = Rules()
    q = DAMAGE_QUERIES.get(damage_type, DAMAGE_QUERIES["collision"])
    for c in retriever.search(q, levels, limit=6, doc_ids=[contract_doc_id]):
        fm = FRANCHISE_RE.search(c.text)
        kw = DAMAGE_KEYWORDS.get(damage_type, "collision")
        if fm and rules.franchise is None and kw in " ".join(c.text.lower().split()):
            rules.franchise = parse_amount(fm.group(1))
            rules.citations.append(_cit(c))
        pm = PLAFOND_RE.search(c.text)
        if pm and rules.plafond is None:
            rules.plafond = parse_amount(pm.group(1))
            if all(x.chunk_id != c.chunk_id for x in rules.citations):
                rules.citations.append(_cit(c))
    if rules.plafond is None and default_plafond is not None:
        rules.plafond = default_plafond
    for c in retriever.search("exclusions générales dommages exclus", levels, limit=3, doc_ids=[contract_doc_id]):
        if "exclu" in c.text.lower():
            rules.exclusions.append(_cit(c))
            break
    if rules.franchise is None:
        rules.missing.append("franchise")
    if rules.plafond is None:
        rules.missing.append("plafond")
    return rules
