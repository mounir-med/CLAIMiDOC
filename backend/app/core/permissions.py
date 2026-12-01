"""Matrice rôle -> niveaux d'accès documentaires et actions. Appliquée UNIQUEMENT côté serveur."""
from __future__ import annotations

from enum import StrEnum


class Role(StrEnum):
    ASSURE = "assure"
    GESTIONNAIRE = "gestionnaire"
    SUPERVISEUR = "superviseur"


class Action(StrEnum):
    ASK = "ask"
    ANALYZE = "analyze"
    VIEW_CLAIMS = "view_claims"
    VIEW_OWN_CLAIMS = "view_own_claims"
    PREPARE_REQUEST = "prepare_request"
    APPROVE_REQUEST = "approve_request"
    ADMIN = "admin"
    EVAL_VIEW = "eval_view"


LEVELS: dict[Role, tuple[str, ...]] = {
    Role.ASSURE: ("public",),
    Role.GESTIONNAIRE: ("public", "interne"),
    Role.SUPERVISEUR: ("public", "interne", "restreint"),
}

ACTIONS: dict[Role, frozenset[Action]] = {
    Role.ASSURE: frozenset({Action.ASK, Action.VIEW_OWN_CLAIMS}),
    Role.GESTIONNAIRE: frozenset(
        {Action.ASK, Action.ANALYZE, Action.VIEW_CLAIMS, Action.VIEW_OWN_CLAIMS, Action.PREPARE_REQUEST, Action.APPROVE_REQUEST, Action.EVAL_VIEW}
    ),
    Role.SUPERVISEUR: frozenset(Action),
}


def allowed_levels(role: Role | str) -> list[str]:
    return list(LEVELS[Role(role)])


def can(role: Role | str, action: Action) -> bool:
    return action in ACTIONS[Role(role)]
