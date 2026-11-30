"""Crée les comptes de démonstration (mot de passe : variable DEMO_USERS_PASSWORD). Usage : python scripts/seed_users.py"""
from app.core.config import get_settings
from app.core.container import build_container
from app.core.permissions import Role

s = get_settings()
pw = s.require("demo_users_password")
c = build_container(s)
for name, role, policy in (
    ("alice.assure", Role.ASSURE, "P-1001"),
    ("gaspard.gestionnaire", Role.GESTIONNAIRE, None),
    ("sonia.superviseur", Role.SUPERVISEUR, None),
):
    if not c.users.get_by_username(name):
        c.users.create_user(name, pw, role, policy)
        print("créé :", name, role.value, f"(contrat: {policy})" if policy else "")
