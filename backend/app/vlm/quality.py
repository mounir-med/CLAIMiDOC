"""Évaluation DÉTERMINISTE de la qualité d'une photo (résolution, netteté, luminosité) avant tout appel VLM."""
from __future__ import annotations

import io

import numpy as np
from PIL import Image

MIN_SIDE = 480
BLUR_THRESHOLD = 60.0  # variance du laplacien ; seuil empirique à recalibrer sur vos photos


def laplacian_variance(gray: np.ndarray) -> float:
    k = gray[1:-1, 1:-1] * -4 + gray[:-2, 1:-1] + gray[2:, 1:-1] + gray[1:-1, :-2] + gray[1:-1, 2:]
    return float(k.var())


def assess(image_bytes: bytes) -> tuple[str, list[str]]:
    """Retourne (qualité, problèmes)."""
    try:
        img = Image.open(io.BytesIO(image_bytes)).convert("L")
    except Exception:  # noqa: BLE001
        return "insuffisante", ["fichier image illisible"]
    issues = []
    if min(img.size) < MIN_SIDE:
        issues.append(f"résolution trop faible ({img.size[0]}x{img.size[1]})")
    arr = np.asarray(img.resize((min(img.size[0], 800), min(img.size[1], 800))), dtype=np.float64)
    if arr.shape[0] > 2 and arr.shape[1] > 2 and laplacian_variance(arr) < BLUR_THRESHOLD:
        issues.append("photo floue")
    mean = float(arr.mean())
    if mean < 40:
        issues.append("photo trop sombre")
    elif mean > 225:
        issues.append("photo surexposée")
    return ("insuffisante" if len(issues) >= 2 or "fichier image illisible" in issues else "moyenne" if issues else "bonne"), issues
