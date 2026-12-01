from app.core.permissions import Action, Role, allowed_levels, can
from app.core.rate_limit import RateLimiter
from app.core.security import hash_password, verify_password


def test_levels():
    assert allowed_levels(Role.ASSURE) == ["public"]
    assert "restreint" not in allowed_levels(Role.GESTIONNAIRE)
    assert "restreint" in allowed_levels(Role.SUPERVISEUR)


def test_actions():
    assert not can(Role.ASSURE, Action.APPROVE_REQUEST)
    assert can(Role.GESTIONNAIRE, Action.APPROVE_REQUEST)
    assert not can(Role.GESTIONNAIRE, Action.ADMIN)
    assert can(Role.SUPERVISEUR, Action.ADMIN)


def test_rate_limiter():
    rl = RateLimiter(2)
    assert rl.allow("u", 0) and rl.allow("u", 1) and not rl.allow("u", 2) and rl.allow("u", 61.5)


def test_password_hash():
    h = hash_password("secret-pass")
    assert verify_password("secret-pass", h) and not verify_password("autre", h)
