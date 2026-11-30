"""Test des endpoints /me et /me/claims. Usage : python scripts/test_me_endpoints.py"""
import requests

BASE = "http://localhost:8000"


def login(username: str, password: str) -> str:
    """Authentifie et retourne le token."""
    r = requests.post(f"{BASE}/auth/login", json={"username": username, "password": password})
    r.raise_for_status()
    return r.json()["access_token"]


def test_user(username: str, password: str, expected_policy: str | None):
    """Test /me et /me/claims pour un utilisateur."""
    print(f"\n=== Test {username} ===")
    token = login(username, password)
    headers = {"Authorization": f"Bearer {token}"}

    # /me
    r = requests.get(f"{BASE}/me", headers=headers)
    print(f"GET /me: {r.status_code}")
    if r.ok:
        data = r.json()
        print(f"  username: {data['username']}")
        print(f"  role: {data['role']}")
        print(f"  policy_id: {data['policy_id']}")
        assert data["policy_id"] == expected_policy, f"Expected {expected_policy}, got {data['policy_id']}"

    # /me/claims
    r = requests.get(f"{BASE}/me/claims", headers=headers)
    print(f"GET /me/claims: {r.status_code}")
    if r.ok:
        claims = r.json()
        print(f"  Nombre de sinistres: {len(claims)}")
        if claims:
            print(f"  Premier: {claims[0]}")


test_user("alice.assure", "MotDePasseDemo2026", "P-1001")
test_user("gaspard.gestionnaire", "MotDePasseDemo2026", None)
test_user("sonia.superviseur", "MotDePasseDemo2026", None)

print("\n✓ Tous les tests passent")
