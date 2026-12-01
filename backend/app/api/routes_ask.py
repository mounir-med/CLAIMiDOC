from __future__ import annotations

import json

from fastapi import APIRouter, Depends
from fastapi.responses import StreamingResponse

from app.api.deps import get_container, rate_limited, require
from app.core.container import Container
from app.core.permissions import Action
from app.core.security import Identity
from app.core.users import write_audit
from app.schemas.rag import AskRequest, RagAnswer

router = APIRouter(tags=["rag"])


@router.post("/ask", response_model=RagAnswer)
def ask(body: AskRequest, ident: Identity = Depends(require(Action.ASK)), _: Identity = Depends(rate_limited),
        c: Container = Depends(get_container)):
    ans = c.rag.ask(body.question, ident.role.value)
    write_audit(c.session_factory, ident.user_id, "ask", outcome=ans.status)  # jamais la question ni la réponse
    return ans


@router.post("/ask/stream")
def ask_stream(body: AskRequest, ident: Identity = Depends(require(Action.ASK)), _: Identity = Depends(rate_limited),
               c: Container = Depends(get_container)):
    """SSE : event 'citations' puis 'token' (mot à mot) puis 'done'. La réponse est validée AVANT d'être diffusée."""
    ans = c.rag.ask(body.question, ident.role.value)
    write_audit(c.session_factory, ident.user_id, "ask_stream", outcome=ans.status)

    def gen():
        yield f"event: citations\ndata: {json.dumps([x.model_dump() for x in ans.citations])}\n\n"
        for w in ans.answer.split(" "):
            yield f"event: token\ndata: {json.dumps(w + ' ')}\n\n"
        yield f"event: done\ndata: {json.dumps({'found': ans.found, 'status': ans.status})}\n\n"

    return StreamingResponse(gen(), media_type="text/event-stream", headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"})
