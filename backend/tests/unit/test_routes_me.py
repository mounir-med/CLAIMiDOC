"""Tests unitaires des endpoints /me et /me/claims."""
from fastapi.testclient import TestClient

from app.core.config import Settings
from app.core.container import build_container
from app.core.permissions import Role
from app.main import create_app


def test_me_requires_auth():
    """GET /me nécessite une authentification."""
    s = Settings(app_env="test", jwt_secret="test_secret_1234567890", demo_users_password="test")
    c = build_container(s)
    client = TestClient(create_app(c))
    r = client.get("/me")
    assert r.status_code == 401


def test_me_returns_user_info():
    """GET /me renvoie les infos de l'utilisateur connecté."""
    s = Settings(app_env="test", jwt_secret="test_secret_1234567890", demo_users_password="test")
    c = build_container(s)
    client = TestClient(create_app(c))

    # Créer un utilisateur assuré avec policy_id
    c.users.create_user("alice", "password12345678", Role.ASSURE, policy_id="P-1001")
    r = client.post("/auth/login", json={"username": "alice", "password": "password12345678"})
    assert r.status_code == 200
    token = r.json()["access_token"]

    # GET /me
    r = client.get("/me", headers={"Authorization": f"Bearer {token}"})
    assert r.status_code == 200
    data = r.json()
    assert data["username"] == "alice"
    assert data["role"] == "assure"
    assert data["policy_id"] == "P-1001"


def test_me_claims_assure_with_policy():
    """GET /me/claims renvoie les sinistres du contrat de l'assuré."""
    s = Settings(app_env="test", jwt_secret="test_secret_1234567890", demo_users_password="test",
                 mcp_claims_seed="../data/claims_history/claims.json")
    c = build_container(s)
    client = TestClient(create_app(c))

    # Assuré avec policy_id P-1001
    c.users.create_user("alice", "password12345678", Role.ASSURE, policy_id="P-1001")
    r = client.post("/auth/login", json={"username": "alice", "password": "password12345678"})
    token = r.json()["access_token"]

    r = client.get("/me/claims", headers={"Authorization": f"Bearer {token}"})
    assert r.status_code == 200
    claims = r.json()
    # P-1001 a plusieurs sinistres dans claims.json
    assert len(claims) > 0
    assert all(c["claim_id"].startswith("S-1001-") for c in claims)


def test_me_claims_gestionnaire_no_policy():
    """GET /me/claims renvoie liste vide pour gestionnaire sans policy_id."""
    s = Settings(app_env="test", jwt_secret="test_secret_1234567890", demo_users_password="test")
    c = build_container(s)
    client = TestClient(create_app(c))

    c.users.create_user("gaspard", "password12345678", Role.GESTIONNAIRE, policy_id=None)
    r = client.post("/auth/login", json={"username": "gaspard", "password": "password12345678"})
    token = r.json()["access_token"]

    r = client.get("/me/claims", headers={"Authorization": f"Bearer {token}"})
    assert r.status_code == 200
    assert r.json() == []
