from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field

NOT_FOUND_MESSAGE = "Information non trouvée dans les documents auxquels vous avez accès."


class Citation(BaseModel):
    chunk_id: str
    doc_id: str
    version: str
    page: int
    article: str | None = None
    extract: str = Field(max_length=600)
    niveau_acces: str


class RagAnswer(BaseModel):
    found: bool
    answer: str
    citations: list[Citation] = []
    status: Literal["ok", "not_found", "refused"] = "ok"
    prompt_version: str = "v1"


class AskRequest(BaseModel):
    question: str = Field(min_length=3, max_length=1000)
