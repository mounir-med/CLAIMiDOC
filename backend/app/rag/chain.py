"""Chaîne RAG LangChain (Runnables) : retrieve -> filtre injection -> rerank -> seuil -> generate -> valider citations."""
from __future__ import annotations

import logging
from pathlib import Path

from langchain_core.runnables import RunnableLambda

from app.core.permissions import allowed_levels
from app.rag.citations import build_citations
from app.rag.guardrails import escape_passage, looks_like_injection, sanitize_question
from app.rag.llm import LLM
from app.rag.reranker import Reranker
from app.rag.retriever import QdrantRetriever
from app.schemas.rag import NOT_FOUND_MESSAGE, RagAnswer

log = logging.getLogger(__name__)
PROMPT_VERSION = "v1"
SYSTEM_PROMPT = (Path(__file__).parent / "prompts" / PROMPT_VERSION / "rag_system.txt").read_text(encoding="utf-8")


def not_found(status: str = "not_found") -> RagAnswer:
    return RagAnswer(found=False, answer=NOT_FOUND_MESSAGE, citations=[], status=status, prompt_version=PROMPT_VERSION)  # type: ignore[arg-type]


class RagService:
    def __init__(self, retriever: QdrantRetriever, reranker: Reranker, llm: LLM, min_score: float = 0.0, top_k: int = 20, top_n: int = 5):
        self.retriever, self.reranker, self.llm = retriever, reranker, llm
        self.min_score, self.top_k, self.top_n = min_score, top_k, top_n
        self.chain = (
            RunnableLambda(self._retrieve) | RunnableLambda(self._quarantine) | RunnableLambda(self._rerank)
            | RunnableLambda(self._generate) | RunnableLambda(self._validate)
        )

    # --- étapes
    def _retrieve(self, s: dict) -> dict:
        s["retrieved"] = self.retriever.search(s["question"], s["levels"], limit=self.top_k)
        return s

    def _quarantine(self, s: dict) -> dict:
        safe = []
        for c in s["retrieved"]:
            if looks_like_injection(c.text):
                log.warning("passage_quarantined chunk=%s doc=%s", c.chunk_id, c.doc_id)
                s["quarantined"] = s.get("quarantined", 0) + 1
            else:
                safe.append(c)
        s["retrieved"] = safe
        return s

    def _rerank(self, s: dict) -> dict:
        ranked = self.reranker.rerank(s["question"], s["retrieved"], self.top_n)
        s["ranked"] = [c for c in ranked if (c.rerank_score or 0.0) >= self.min_score]
        return s

    def _generate(self, s: dict) -> dict:
        if not s["ranked"]:
            s["llm"] = {"answer": "", "used": []}
            return s
        ctx = "\n".join(
            f'<passage id="{c.chunk_id}" doc="{c.doc_id}" page="{c.page}" article="{c.article or ""}">\n{escape_passage(c.text)}\n</passage>'
            for c in s["ranked"]
        )
        user = f"{ctx}\n\n<question>{escape_passage(s['question'])}</question>"
        s["llm"] = self.llm.generate_json(SYSTEM_PROMPT, user)
        return s

    def _validate(self, s: dict) -> RagAnswer:
        out = s["llm"]
        cits = build_citations([str(u) for u in out.get("used", [])], s["ranked"], s["levels"])
        if not out.get("answer") or not cits:
            return not_found()
        return RagAnswer(found=True, answer=str(out["answer"]), citations=cits, status="ok", prompt_version=PROMPT_VERSION)

    # --- API publique
    def ask(self, question: str, role: str) -> RagAnswer:
        q = sanitize_question(question)
        if len(q) < 3:
            return not_found("refused")
        return self.chain.invoke({"question": q, "levels": allowed_levels(role)})
