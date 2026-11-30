"""Service de sinistres SIMULÉ (SQLite). Historique synthétique, demandes, jetons consommés, idempotence."""
from __future__ import annotations

import json
import sqlite3
import time
import uuid
from pathlib import Path


class ClaimsStore:
    def __init__(self, db_path: str, seed_path: str | None = None):
        self.db = sqlite3.connect(db_path, check_same_thread=False, isolation_level=None)
        self.db.row_factory = sqlite3.Row
        self.db.executescript(
            """
            CREATE TABLE IF NOT EXISTS claims(claim_id TEXT PRIMARY KEY, policy_id TEXT, date TEXT, status TEXT,
                amount REAL, invoice_number TEXT, label TEXT);
            CREATE TABLE IF NOT EXISTS requests(request_id TEXT PRIMARY KEY, policy_id TEXT, title TEXT, description TEXT,
                content_hash TEXT, approver_id TEXT, created_at REAL, idem_key TEXT UNIQUE);
            CREATE TABLE IF NOT EXISTS used_tokens(jti TEXT PRIMARY KEY, used_at REAL);
            """
        )
        if seed_path and Path(seed_path).exists() and not self.db.execute("SELECT 1 FROM claims LIMIT 1").fetchone():
            for c in json.loads(Path(seed_path).read_text(encoding="utf-8"))["claims"]:
                self.db.execute("INSERT INTO claims VALUES (?,?,?,?,?,?,?)", (c["claim_id"], c["policy_id"], c["date"], c["status"],
                                c["amount"], c["invoice_number"], c["label"]))

    def history(self, policy_id: str) -> list[dict]:
        return [dict(r) for r in self.db.execute("SELECT * FROM claims WHERE policy_id=? ORDER BY date DESC", (policy_id,))]

    def open_claims(self, policy_id: str) -> list[dict]:
        return [dict(r) for r in self.db.execute("SELECT * FROM claims WHERE policy_id=? AND status='en_cours'", (policy_id,))]

    def create_request(self, policy_id: str, title: str, description: str, content_hash: str, approver_id: str,
                       idem_key: str, jti: str) -> tuple[dict, bool]:
        """Retourne (demande, duplicate). Transaction atomique : jeton à usage unique + idempotence."""
        self.db.execute("BEGIN IMMEDIATE")
        try:
            row = self.db.execute("SELECT * FROM requests WHERE idem_key=?", (idem_key,)).fetchone()
            if row:
                self.db.execute("COMMIT")
                return dict(row), True
            if self.db.execute("SELECT 1 FROM used_tokens WHERE jti=?", (jti,)).fetchone():
                self.db.execute("ROLLBACK")
                raise TokenAlreadyUsed()
            rid = f"REQ-{uuid.uuid4().hex[:10].upper()}"
            now = time.time()
            self.db.execute("INSERT INTO used_tokens VALUES (?,?)", (jti, now))
            self.db.execute("INSERT INTO requests VALUES (?,?,?,?,?,?,?,?)", (rid, policy_id, title, description, content_hash, approver_id, now, idem_key))
            self.db.execute("COMMIT")
            return {"request_id": rid, "policy_id": policy_id, "title": title, "content_hash": content_hash,
                    "approver_id": approver_id, "created_at": now}, False
        except TokenAlreadyUsed:
            raise
        except Exception:
            self.db.execute("ROLLBACK")
            raise

    def count_requests(self) -> int:
        return self.db.execute("SELECT COUNT(*) FROM requests").fetchone()[0]


class TokenAlreadyUsed(Exception):
    pass
