import asyncio
from types import SimpleNamespace

import app.bot.main as bot
from app.bot.api_client import ApiError
from app.bot.formatting import fmt_answer, fmt_draft


class Msg:
    def __init__(self, uid=1, args=None):
        self.from_user, self.out = SimpleNamespace(id=uid), []
        self.args = args

    async def answer(self, t):
        self.out.append(t)


class FakeApi:
    def __init__(self):
        self.calls = []

    async def call(self, tg, method, path, **kw):
        self.calls.append((method, path, kw.get("json")))
        if path.endswith("/decision"):
            if kw["json"]["decision"] == "approve":
                return {"status": "created", "result": {"request_id": "REQ-1"}}
            return {"status": "cancelled"}
        raise ApiError(403, "non autorisé")


def test_fmt():
    assert "📄 CG v2.0 — p.2, art. 5" in fmt_answer({"found": True, "answer": "250 EUR", "citations": [{"doc_id": "CG", "version": "2.0", "page": 2, "article": "5"}]})
    assert "non trouvée" in fmt_answer({"found": False, "answer": "Information non trouvée", "citations": []})
    assert "Dossier invalide" in fmt_draft({"draft": None, "errors": ["x"]})


def test_approve_requires_exact_hash_confirmation():
    bot.api = FakeApi()
    bot.PENDING["1"] = {"thread_id": "t", "hash": "abcdef1234567890"}
    m = Msg()
    asyncio.run(bot.approve(m, SimpleNamespace(args=None)))
    asyncio.run(bot.approve(m, SimpleNamespace(args="deadbeef")))
    assert bot.api.calls == [] and "Confirmation requise" in m.out[0]
    asyncio.run(bot.approve(m, SimpleNamespace(args="abcdef12")))
    assert bot.api.calls[0][2]["confirm"] is True and "REQ-1" in m.out[-1]


def test_unauthorized_action_is_reported_not_executed():
    bot.api = FakeApi()
    m = Msg()
    asyncio.run(bot.history(m, SimpleNamespace(args="P-1001")))
    assert "non autorisée" in m.out[0]
