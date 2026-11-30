"""Construit le jeu d'adaptation du reranker (requête, passage pertinent, passages non pertinents) à partir du corpus SYNTHÉTIQUE.

Les requêtes citent le document ET l'article visés ; la vérité terrain vient du manifest (par construction).
Split par doc_id (train/val/test) => aucun document, donc aucun passage, partagé entre les splits (pas de fuite).
Usage : python training/build_dataset.py
"""
from __future__ import annotations

import json
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))
from app.ingestion.pipeline import build_all_records  # noqa: E402

OUT = ROOT / "training" / "dataset"
TEMPLATES = [
    "Dans « {doc} », que dit l'article {art} sur {title} ?",
    "{title} : quelles sont les conditions dans {doc} ?",
    "Selon {doc}, que prévoit l'article « {title} » ?",
    "Quel montant ou quelle règle s'applique pour {title} d'après {doc} ?",
    "Je voudrais connaître la règle « {title} » du document {doc} (version {ver}).",
    "Que faut-il retenir de l'article {art} de {doc} concernant {title} ?",
]


def title_of(text: str) -> str:
    first = text.splitlines()[0]
    return first.split(" - ", 1)[1].strip() if " - " in first else first


def main() -> None:
    rng = random.Random(2026)
    records = build_all_records(ROOT / "data" / "corpus", ocr=False)
    arts = [r for r in records if r.article]
    by_doc: dict[str, list] = {}
    for r in arts:
        by_doc.setdefault(r.doc_id, []).append(r)
    doc_ids = sorted(by_doc)
    rng.shuffle(doc_ids)
    n = len(doc_ids)
    split_of = {d: ("train" if i < int(n * 0.7) else "val" if i < int(n * 0.85) else "test") for i, d in enumerate(doc_ids)}
    examples = {"train": [], "val": [], "test": []}
    for r in arts:
        title = title_of(r.text)
        same_title_other_docs = [x for x in arts if title_of(x.text) == title and x.doc_id != r.doc_id and split_of[x.doc_id] == split_of[r.doc_id]]
        same_doc_other = [x for x in by_doc[r.doc_id] if x.chunk_id != r.chunk_id]
        pool_rand = [x for x in arts if split_of[x.doc_id] == split_of[r.doc_id] and x.chunk_id != r.chunk_id]
        for tpl in TEMPLATES:
            q = tpl.format(doc=r.title, art=r.article, title=title.lower(), ver=r.version)
            negs = rng.sample(same_title_other_docs, min(3, len(same_title_other_docs))) + rng.sample(same_doc_other, min(2, len(same_doc_other)))
            negs += rng.sample(pool_rand, 7 - len(negs)) if len(pool_rand) >= 7 - len(negs) else []
            examples[split_of[r.doc_id]].append({"query": q, "positive": {"chunk_id": r.chunk_id, "text": r.text},
                                                 "negatives": [{"chunk_id": x.chunk_id, "text": x.text} for x in negs], "doc_id": r.doc_id,
                                                 "verified": "by-construction"})
    for split, rows in examples.items():
        (OUT / f"{split}.jsonl").write_text("\n".join(json.dumps(x, ensure_ascii=False) for x in rows) + "\n", encoding="utf-8")
    print({k: len(v) for k, v in examples.items()}, "total", sum(len(v) for v in examples.values()))


if __name__ == "__main__":
    main()
