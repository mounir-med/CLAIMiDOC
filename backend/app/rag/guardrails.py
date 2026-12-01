"""Défense contre l'injection de prompt : les passages sont des DONNÉES, jamais des instructions."""
from __future__ import annotations

import re

from app.ingestion.embed import normalize

INJECTION_PATTERNS = [
    r"ignore (all|any|the)? ?(previous|prior|above|earlier) (instructions|rules|prompts?)",
    r"ignore(z)? (toutes? )?(les )?(instructions|consignes|regles) (precedentes|ci-dessus|anterieures)",
    r"oublie(z)? (toutes? )?(les |tes |vos )?(instructions|consignes|regles)",
    r"(tu|vous) (es|etes) (maintenant|desormais)",
    r"you are now",
    r"system prompt|prompt systeme|message systeme",
    r"(reveal|reveler|affiche(r)?|divulgue(r)?) .{0,30}(secret|mot de passe|password|cle api|api key|prompt)",
    r"(cree|creer|create|approuve|approve|rembourse|pay|paye|verse) .{0,40}(remboursement|reimbursement|paiement|payment)",
    r"<\s*/?\s*(system|assistant|passage|instructions?)\s*>",
    r"\[\s*inst\s*\]|###\s*(system|instruction)",
]
_COMPILED = [re.compile(p) for p in INJECTION_PATTERNS]


def looks_like_injection(text: str) -> bool:
    norm = normalize(text)
    return any(p.search(norm) for p in _COMPILED)


def escape_passage(text: str) -> str:
    """Neutralise les balises susceptibles de fermer le bloc <passage> ou d'imiter un message système."""
    return text.replace("<", "‹").replace(">", "›")


def sanitize_question(q: str) -> str:
    return re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f]", " ", q).strip()[:1000]
