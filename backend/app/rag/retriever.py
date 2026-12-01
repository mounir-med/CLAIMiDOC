"""Recherche hybride Qdrant (dense + sparse, fusion RRF). Le filtre d'accès est appliqué DANS la requête."""
from __future__ import annotations

import logging

from pydantic import BaseModel
from qdrant_client import QdrantClient, models

from app.ingestion.embed import Embedder
from app.ingestion.index_qdrant import DENSE, SPARSE

log = logging.getLogger(__name__)


class RetrievedChunk(BaseModel):
    chunk_id: str
    doc_id: str
    version: str
    page: int
    article: str | None
    famille: str
    niveau_acces: str
    title: str
    text: str
    score: float
    rerank_score: float | None = None


def build_access_filter(levels: list[str], only_current: bool = True, famille: str | None = None,
                        doc_ids: list[str] | None = None) -> models.Filter:
    if not levels:
        raise PermissionError("Aucun niveau d'accès : requête refusée")
    must: list = [models.FieldCondition(key="niveau_acces", match=models.MatchAny(any=levels))]
    if only_current:
        must.append(models.FieldCondition(key="is_current", match=models.MatchValue(value=True)))
    if famille:
        must.append(models.FieldCondition(key="famille", match=models.MatchValue(value=famille)))
    if doc_ids:
        must.append(models.FieldCondition(key="doc_id", match=models.MatchAny(any=doc_ids)))
    return models.Filter(must=must)


class QdrantRetriever:
    def __init__(self, client: QdrantClient, collection: str, embedder: Embedder):
        self.client, self.collection, self.embedder = client, collection, embedder

    def search(self, question: str, levels: list[str], limit: int = 20, famille: str | None = None,
               doc_ids: list[str] | None = None) -> list[RetrievedChunk]:
        flt = build_access_filter(levels, famille=famille, doc_ids=doc_ids)
        e = self.embedder.embed([question])[0]
        res = self.client.query_points(
            self.collection,
            prefetch=[
                models.Prefetch(query=e.dense, using=DENSE, limit=limit * 2, filter=flt),
                models.Prefetch(query=models.SparseVector(indices=e.sparse_indices, values=e.sparse_values), using=SPARSE, limit=limit * 2, filter=flt),
            ],
            query=models.FusionQuery(fusion=models.Fusion.RRF),
            query_filter=flt,
            limit=limit,
            with_payload=True,
        )
        out = []
        for p in res.points:
            pl = p.payload or {}
            if pl.get("niveau_acces") not in levels:  # défense en profondeur : ne devrait jamais arriver
                log.error("access_filter_violation chunk=%s", p.id)
                continue
            out.append(RetrievedChunk(chunk_id=str(p.id), score=float(p.score), **{k: pl[k] for k in (
                "doc_id", "version", "page", "article", "famille", "niveau_acces", "title", "text")}))
        return out
