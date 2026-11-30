from __future__ import annotations

from app.schemas.vlm import DamageResult
from app.vlm.client import DAMAGE_PROMPT, VLM
from app.vlm.quality import assess

CONF_MIN = 0.5
KNOWN_ZONES = ("pare-chocs avant", "pare-chocs arrière", "aile avant", "aile arrière", "capot", "coffre", "rétroviseur", "phare avant",
               "feu arrière", "portière avant", "portière arrière", "pare-brise", "jante", "calandre", "toit")


def analyze_damage(vlm: VLM, image: bytes) -> DamageResult:
    quality, issues = assess(image)
    if quality == "insuffisante":  # inutile (et risqué) d'interroger le VLM
        return DamageResult(photo_quality="insuffisante", confidence=0.0, uncertainty="élevée",
                            clarification="Photo insuffisante (" + ", ".join(issues) + "). Merci d'envoyer une photo nette, de jour, montrant toute la zone endommagée.")
    raw = vlm.describe(image, DAMAGE_PROMPT) or {}
    zones = [z for z in raw.get("zones", []) if isinstance(z, str) and z.strip().lower() in KNOWN_ZONES]  # liste fermée : filtre toute sortie libre
    try:
        conf = max(0.0, min(1.0, float(raw.get("confidence", 0.0))))
    except (TypeError, ValueError):
        conf = 0.0
    sev = raw.get("severity") if raw.get("severity") in ("faible", "modérée", "élevée") else "indéterminée"
    if quality == "moyenne":
        conf = min(conf, 0.6)
    unc = "faible" if conf >= 0.8 else "moyenne" if conf >= CONF_MIN else "élevée"
    clar = None
    if not zones or conf < CONF_MIN:
        clar = "Analyse peu fiable : " + ("; ".join(issues) if issues else "zone endommagée non identifiée avec certitude") + ". Pouvez-vous envoyer une photo plus proche ou sous un autre angle ?"
    return DamageResult(zones=[z.lower() for z in zones], damage_type=str(raw.get("damage_type", "indéterminé"))[:60], severity=sev,
                        photo_quality=quality, confidence=conf, uncertainty=unc, clarification=clar)
