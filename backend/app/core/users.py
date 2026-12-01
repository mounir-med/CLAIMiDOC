from __future__ import annotations

import secrets
import time
import uuid
from datetime import UTC, datetime

from sqlalchemy import select
from sqlalchemy.orm import Session, sessionmaker

from app.core.permissions import Role
from app.core.security import hash_password, verify_password
from app.models.tables import AuditEvent, SessionRow, TelegramLink, User


class UserStore:
    def __init__(self, factory: sessionmaker[Session]):
        self.factory = factory
        self._link_codes: dict[str, tuple[str, float]] = {}

    def create_user(self, username: str, password: str, role: Role, policy_id: str | None = None) -> User:
        with self.factory() as s:
            user = User(id=str(uuid.uuid4()), username=username, password_hash=hash_password(password), role=role.value, active=True, policy_id=policy_id)
            s.add(user)
            s.commit()
            return user

    def get_by_username(self, username: str) -> User | None:
        with self.factory() as s:
            return s.scalar(select(User).where(User.username == username))

    def authenticate(self, username: str, password: str) -> User | None:
        user = self.get_by_username(username)
        if user and user.active and verify_password(password, user.password_hash):
            return user
        return None

    def get(self, user_id: str) -> User | None:
        with self.factory() as s:
            return s.get(User, user_id)

    def list_users(self) -> list[User]:
        with self.factory() as s:
            return list(s.scalars(select(User)))

    def set_role(self, user_id: str, role: Role) -> bool:
        with self.factory() as s:
            user = s.get(User, user_id)
            if not user:
                return False
            user.role = role.value
            s.commit()
            return True

    def open_session(self, jti: str, user_id: str, expires_at: datetime) -> None:
        with self.factory() as s:
            s.add(SessionRow(jti=jti, user_id=user_id, expires_at=expires_at))
            s.commit()

    def is_session_valid(self, jti: str) -> bool:
        with self.factory() as s:
            row = s.get(SessionRow, jti)
            if not row or row.revoked:
                return False
            exp = row.expires_at if row.expires_at.tzinfo else row.expires_at.replace(tzinfo=UTC)
            return exp > datetime.now(UTC)

    def revoke_session(self, jti: str) -> bool:
        with self.factory() as s:
            row = s.get(SessionRow, jti)
            if not row:
                return False
            row.revoked = True
            s.commit()
            return True

    def list_sessions(self) -> list[SessionRow]:
        with self.factory() as s:
            return list(s.scalars(select(SessionRow).order_by(SessionRow.created_at.desc()).limit(200)))

    def new_link_code(self, user_id: str, ttl: int = 600) -> str:
        code = secrets.token_urlsafe(8)
        self._link_codes[code] = (user_id, time.time() + ttl)
        return code

    def consume_link_code(self, code: str, telegram_id: str) -> bool:
        entry = self._link_codes.pop(code, None)
        if not entry or entry[1] < time.time():
            return False
        with self.factory() as s:
            s.merge(TelegramLink(telegram_id=telegram_id, user_id=entry[0]))
            s.commit()
        return True

    def user_for_telegram(self, telegram_id: str) -> User | None:
        with self.factory() as s:
            link = s.get(TelegramLink, telegram_id)
            return s.get(User, link.user_id) if link else None


def write_audit(factory: sessionmaker[Session], user_id: str, action: str, claim_id: str | None = None, outcome: str = "ok") -> None:
    with factory() as s:
        s.add(AuditEvent(user_id=user_id, action=action, claim_id=claim_id, outcome=outcome))
        s.commit()
