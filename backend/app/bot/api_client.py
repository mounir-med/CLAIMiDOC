"""Client HTTP du bot vers FastAPI. Aucune permission locale : tout est vérifié côté serveur."""
from __future__ import annotations

import httpx


class ApiError(Exception):
    def __init__(self, status: int, detail: str):
        super().__init__(detail)
        self.status, self.detail = status, detail


class ApiClient:
    def __init__(self, base_url: str, bot_key: str, timeout: float = 90.0):
        self.http = httpx.AsyncClient(base_url=base_url.rstrip("/"), timeout=timeout)
        self.bot_key = bot_key
        self._tokens: dict[str, str] = {}

    async def _session(self, tg_id: str, refresh: bool = False) -> str:
        if refresh or tg_id not in self._tokens:
            r = await self.http.post("/telegram/session", json={"telegram_id": tg_id}, headers={"X-Bot-Key": self.bot_key})
            if r.status_code != 200:
                raise ApiError(r.status_code, r.json().get("detail", "Compte non associé"))
            self._tokens[tg_id] = r.json()["access_token"]
        return self._tokens[tg_id]

    async def call(self, tg_id: str, method: str, path: str, **kw):
        for attempt in (0, 1):
            tok = await self._session(tg_id, refresh=attempt == 1)
            r = await self.http.request(method, path, headers={"Authorization": f"Bearer {tok}"}, **kw)
            if r.status_code == 401 and attempt == 0:
                continue
            if r.status_code >= 400:
                detail = r.json().get("detail", r.text) if r.headers.get("content-type", "").startswith("application/json") else r.text
                raise ApiError(r.status_code, str(detail))
            return r.json()

    async def link(self, tg_id: str, code: str) -> None:
        r = await self.http.post("/telegram/link", json={"code": code, "telegram_id": tg_id}, headers={"X-Bot-Key": self.bot_key})
        if r.status_code != 200:
            raise ApiError(r.status_code, r.json().get("detail", "Liaison impossible"))
