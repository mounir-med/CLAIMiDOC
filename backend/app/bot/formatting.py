from __future__ import annotations


def fmt_answer(a: dict) -> str:
    if not a["found"]:
        return a["answer"]
    lines = [a["answer"], ""]
    for c in a["citations"]:
        lines.append(f"📄 {c['doc_id']} v{c['version']} — p.{c['page']}" + (f", art. {c['article']}" if c.get("article") else ""))
    return "\n".join(lines)


def fmt_damage(d: dict) -> str:
    if d.get("clarification"):
        return "⚠️ " + d["clarification"]
    return (f"Zones : {', '.join(d['zones']) or '—'}\nGravité apparente : {d['severity']}\nConfiance : {round(d['confidence'] * 100)} % "
            f"(incertitude {d['uncertainty']})\n\n{d['disclaimer']}")


def fmt_draft(s: dict) -> str:
    d = s["draft"]
    if d is None:
        return "Dossier invalide : " + "; ".join(s.get("errors", []))
    b = d.get("breakdown")
    calc = (f"Éligible {b['eligible']} − franchise {b['franchise']} (plafond {b['plafond']}) = {b['result']} EUR" if b else "Calcul impossible (règles non trouvées)")
    anom = "\n".join(f"• [{a['status']}] {a['message']}" for a in d["anomalies"]) or "• aucune"
    return f"{d['summary']}\n\n{calc}\n\nAnomalies :\n{anom}\n\nRisque {d['risk_score']}/100 — {d['recommendation']}\n\nHash : {s['draft_hash'][:8]}…"


def fmt_history(rows: list[dict]) -> str:
    return "\n".join(f"{r['claim_id']} · {r['date']} · {r['label']} · {r['amount']} EUR · {r['status']}" for r in rows) or "Aucun sinistre."
