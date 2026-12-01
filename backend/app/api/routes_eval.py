"""Endpoint /eval/summary : résultats d'évaluation observés (protégé)."""
from __future__ import annotations

import json
from pathlib import Path

from fastapi import APIRouter, Depends

from app.api.deps import get_container, require
from app.core.container import Container
from app.core.permissions import Action
from app.core.security import Identity

router = APIRouter(prefix="/eval", tags=["eval"])


@router.get("/summary")
def eval_summary(_: Identity = Depends(require(Action.EVAL_VIEW)), c: Container = Depends(get_container)):
    """Résumé des résultats d'évaluation (si le fichier existe)."""
    path = Path(c.settings.eval_summary_path)
    if not path.exists():
        return {
            "note": "Fichier de résultats d'évaluation non trouvé. Les données de démonstration sont disponibles dans le frontend.",
            "metrics": {},
        }
    return json.loads(path.read_text(encoding="utf-8"))
