"""Démonstration de bout en bout (API déjà lancée, comptes seedés). Usage : python scripts/demo_e2e.py http://localhost:8000"""
import os
import sys

import httpx

base = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:8000"
pw = os.environ["DEMO_USERS_PASSWORD"]
http = httpx.Client(base_url=base, timeout=120)


def login(u):
    return {"Authorization": "Bearer " + http.post("/auth/login", json={"username": u, "password": pw}).json()["access_token"]}


g = login("gaspard.gestionnaire")
print("1) Question :", http.post("/ask", json={"question": "Quelle est la franchise en cas de bris de pare-chocs ?"}, headers=g).json())
print("2) Hors corpus :", http.post("/ask", json={"question": "Capitale de l'Australie ?"}, headers=g).json()["answer"])
print("3) Historique :", http.get("/policies/P-1001/history", headers=g).json()[:2])
inv = {"number": "F-DEMO", "date": "2026-05-02", "total_ttc": "556", "lines": [
    {"label": "Pare-chocs avant", "quantity": "1", "unit_price": "420", "total": "420"}, {"label": "Main d'oeuvre (heure)", "quantity": "2", "unit_price": "68", "total": "136"}]}
s = http.post("/workflow/start", json={"policy_id": "P-1001", "claim_ref": "DEMO-1", "claim_date": "2026-05-01", "damage_type": "bris_pare_chocs", "invoice": inv}, headers=g).json()
print("4) Brouillon :", s["draft"]["breakdown"], "| hash", s["draft_hash"][:12])
r = http.post(f"/workflow/{s['thread_id']}/decision", json={"decision": "approve", "draft_hash": s["draft_hash"], "confirm": True}, headers=g).json()
print("5) Après approbation explicite :", r["status"], r.get("result"))
