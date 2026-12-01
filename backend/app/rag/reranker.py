from __future__ import annotations

from typing import Protocol

from app.ingestion.embed import tokens
from app.rag.retriever import RetrievedChunk


class Reranker(Protocol):
    def rerank(self, query: str, chunks: list[RetrievedChunk], top_n: int) -> list[RetrievedChunk]: ...


class NoReranker:
    """Configuration 1 de l'étude comparative : aucun reranking (score = score de fusion normalisé)."""

    def rerank(self, query, chunks, top_n):
        top = chunks[:top_n]
        mx = max((c.score for c in top), default=1.0) or 1.0
        return [c.model_copy(update={"rerank_score": c.score / mx}) for c in top]


class LexicalReranker:
    """Score = part des termes significatifs de la requête présents dans le passage. Tests/CI uniquement."""

    def rerank(self, query, chunks, top_n):
        q = set(tokens(query))
        out = []
        for c in chunks:
            t = set(tokens(c.text + " " + c.title))
            out.append(c.model_copy(update={"rerank_score": len(q & t) / len(q) if q else 0.0}))
        return sorted(out, key=lambda c: c.rerank_score or 0.0, reverse=True)[:top_n]


class CrossEncoderReranker:
    """Reranker multilingue (BAAI/bge-reranker-v2-m3 ou modèle adapté local). Extra `ml` requis."""

    def __init__(self, model_name: str):
        from sentence_transformers import CrossEncoder

        self.model = CrossEncoder(model_name)

    def rerank(self, query, chunks, top_n):
        if not chunks:
            return []
        import math

        scores = self.model.predict([(query, c.text) for c in chunks])
        out = [c.model_copy(update={"rerank_score": 1 / (1 + math.exp(-float(s)))}) for c, s in zip(chunks, scores, strict=True)]
        return sorted(out, key=lambda c: c.rerank_score or 0.0, reverse=True)[:top_n]


def make_reranker(kind: str, model: str) -> Reranker:
    return {"none": NoReranker, "lexical": LexicalReranker}[kind]() if kind in ("none", "lexical") else CrossEncoderReranker(model)
