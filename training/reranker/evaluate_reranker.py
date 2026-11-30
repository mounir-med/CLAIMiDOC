"""Compare 3 configurations sur le split TEST : sans reranker / reranker initial / reranker adapté.
Pipeline réel : recherche hybride Qdrant (top-20, tous niveaux d'accès : l'évaluation est hors-ligne) puis reranking.
Métriques : nDCG@5 et MRR@10 (pertinence binaire : le passage visé par la requête). Résultats OBSERVÉS, jamais des garanties.

Usage :
  python training/reranker/evaluate_reranker.py --embedder hash --configs none lexical          # hors-ligne, sans modèle
  python training/reranker/evaluate_reranker.py --embedder bge-m3 --initial BAAI/bge-reranker-v2-m3 --adapted training/reranker/artifacts/<version>
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "backend"))
from app.ingestion.embed import make_embedder  # noqa: E402
from app.ingestion.index_qdrant import ensure_collection, upsert_chunks  # noqa: E402
from app.ingestion.pipeline import build_all_records  # noqa: E402
from app.rag.metrics import mrr_at_k, ndcg_at_k  # noqa: E402
from app.rag.reranker import CrossEncoderReranker, LexicalReranker, NoReranker  # noqa: E402
from app.rag.retriever import QdrantRetriever  # noqa: E402
from qdrant_client import QdrantClient  # noqa: E402


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--embedder", default="hash")
    ap.add_argument("--configs", nargs="+", default=["none", "initial", "adapted"])
    ap.add_argument("--initial", default="BAAI/bge-reranker-v2-m3")
    ap.add_argument("--adapted", default="")
    ap.add_argument("--split", default="test")
    ap.add_argument("--out", default=str(ROOT / "docs" / "rapports" / "L2_5_reranker_comparatif.json"))
    a = ap.parse_args()
    emb = make_embedder(a.embedder)
    client = QdrantClient(":memory:")
    ensure_collection(client, "eval", emb.dim)
    upsert_chunks(client, "eval", build_all_records(ROOT / "data" / "corpus", ocr=False), emb)
    retr = QdrantRetriever(client, "eval", emb)
    rows = [json.loads(x) for x in (ROOT / "training" / "dataset" / f"{a.split}.jsonl").read_text(encoding="utf-8").splitlines() if x]
    rerankers = {"none": NoReranker(), "lexical": LexicalReranker()}
    if "initial" in a.configs:
        rerankers["initial"] = CrossEncoderReranker(a.initial)
    if "adapted" in a.configs:
        rerankers["adapted"] = CrossEncoderReranker(a.adapted)
    results = {}
    cands = [(r, retr.search(r["query"], ["public", "interne", "restreint"], limit=20)) for r in rows]
    for name in a.configs:
        nd, mr = [], []
        for r, pool in cands:
            ranked = [c.chunk_id for c in rerankers[name].rerank(r["query"], pool, 10)]
            rel = {r["positive"]["chunk_id"]}
            nd.append(ndcg_at_k(ranked, rel, 5))
            mr.append(mrr_at_k(ranked, rel, 10))
        results[name] = {"nDCG@5": round(sum(nd) / len(nd), 4), "MRR@10": round(sum(mr) / len(mr), 4), "n_queries": len(nd)}
    report = {"split": a.split, "embedder": a.embedder, "note": "Résultats observés sur un jeu synthétique ; non généralisables.", "results": results}
    Path(a.out).write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
