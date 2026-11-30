"""Associe alice.assure au contrat P-1001. Usage : python scripts/update_alice_policy.py"""
from app.core.config import get_settings
from app.core.container import build_container

s = get_settings()
c = build_container(s)

alice = c.users.get_by_username("alice.assure")
if alice:
    with c.users.factory() as session:
        alice.policy_id = "P-1001"
        session.add(alice)
        session.commit()
    print(f"✓ alice.assure associée au contrat P-1001")
else:
    print("❌ alice.assure non trouvée")
