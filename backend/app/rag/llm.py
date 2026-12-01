from __future__ import annotations

import json
import re
from typing import Protocol

import httpx


class LLM(Protocol):
    def generate_json(self, system: str, user: str) -> dict: ...


class StubLLM:
    """Déterministe, extractif : retourne la phrase la plus pertinente du meilleur passage. Pour tests/démos hors-ligne."""

    def generate_json(self, system: str, user: str) -> dict:
        q = re.search(r"<question>(.*?)</question>", user, re.S)
        question = q.group(1) if q else ""
        passages = re.findall(r'<passage id="([^"]+)"[^>]*>(.*?)</passage>', user, re.S)
        if not passages:
            return {"answer": "", "used": []}
        from app.ingestion.embed import tokens

        qt = set(tokens(question))
        best_id, best_sent, best = "", "", -1
        for pid, body in passages[:3]:
            for sent in re.split(r"(?<=[.;])\s+", body.replace("\n", " ")):
                sc = len(qt & set(tokens(sent)))
                if sc > best:
                    best, best_id, best_sent = sc, pid, sent.strip()
        if best <= 0:
            return {"answer": "", "used": []}
        return {"answer": best_sent, "used": [best_id]}


class OpenAICompatLLM:
    """Tout serveur compatible OpenAI (Ollama, vLLM, API distante). Les secrets viennent de l'environnement."""

    def __init__(self, base_url: str, api_key: str, model: str, timeout: float = 60.0):
        self.base_url, self.model = base_url.rstrip("/"), model
        self.headers = {"Authorization": f"Bearer {api_key}"} if api_key else {}
        self.timeout = timeout

    def generate_json(self, system: str, user: str) -> dict:
        r = httpx.post(
            f"{self.base_url}/chat/completions", headers=self.headers, timeout=self.timeout,
            json={"model": self.model, "temperature": 0, "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}]},
        )
        r.raise_for_status()
        content = r.json()["choices"][0]["message"]["content"]
        content = re.sub(r"^```(?:json)?|```$", "", content.strip(), flags=re.M).strip()
        try:
            return json.loads(content)
        except json.JSONDecodeError:
            return {"answer": "", "used": []}
