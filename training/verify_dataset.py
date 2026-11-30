"""Vérifications automatiques du jeu d'adaptation : taille, absence de fuite, cohérence positif/négatifs."""
import json
import sys
from pathlib import Path

D = Path(__file__).resolve().parent / "dataset"
rows = {s: [json.loads(x) for x in (D / f"{s}.jsonl").read_text(encoding="utf-8").splitlines() if x] for s in ("train", "val", "test")}
total = sum(len(v) for v in rows.values())
errors = []
if not 800 <= total <= 1500:
    errors.append(f"taille hors plage 800-1500 : {total}")
docs = {s: {r["doc_id"] for r in v} for s, v in rows.items()}
chunks = {s: {r["positive"]["chunk_id"] for r in v} for s, v in rows.items()}
for a, b in (("train", "val"), ("train", "test"), ("val", "test")):
    if docs[a] & docs[b]:
        errors.append(f"fuite de documents {a}/{b}")
    if chunks[a] & chunks[b]:
        errors.append(f"fuite de passages {a}/{b}")
for s, v in rows.items():
    seen = set()
    for r in v:
        key = (r["query"], r["positive"]["chunk_id"])
        if key in seen:
            errors.append(f"doublon {s}")
        seen.add(key)
        if r["positive"]["chunk_id"] in {n["chunk_id"] for n in r["negatives"]}:
            errors.append(f"positif dans les négatifs ({s})")
        if not r["negatives"]:
            errors.append(f"aucun négatif ({s})")
print({s: len(v) for s, v in rows.items()}, "total", total)
print("OK" if not errors else errors[:10])
sys.exit(1 if errors else 0)
