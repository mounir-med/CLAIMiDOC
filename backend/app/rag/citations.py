from __future__ import annotations

from app.rag.retriever import RetrievedChunk
from app.schemas.rag import Citation


def build_citations(used_ids: list[str], retrieved: list[RetrievedChunk], levels: list[str]) -> list[Citation]:
    """Ne conserve que les citations correspondant à un chunk réellement récupéré ET accessible."""
    by_id = {c.chunk_id: c for c in retrieved}
    seen: set[str] = set()
    out: list[Citation] = []
    for cid in used_ids:
        c = by_id.get(cid)
        if c is None or c.niveau_acces not in levels or cid in seen:
            continue
        seen.add(cid)
        out.append(Citation(chunk_id=c.chunk_id, doc_id=c.doc_id, version=c.version, page=c.page, article=c.article,
                            extract=c.text[:600], niveau_acces=c.niveau_acces))
    return out
