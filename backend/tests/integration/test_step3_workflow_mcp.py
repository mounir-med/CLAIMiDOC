"""Validation Étape 3 : l'assistant consulte l'historique, propose une demande, ne la crée qu'après approbation explicite."""
import asyncio
from datetime import date
from decimal import Decimal

import pytest
from app.core.permissions import Role
from app.core.security import Identity
from app.mcp_client.client import InProcessGateway
from app.mcp_server import core
from app.mcp_server.claims_store import ClaimsStore
from app.mcp_server.server import build_server
from app.workflow.approval import ApprovalError, issue_token, request_hash
from app.workflow.graph import WorkflowDeps, WorkflowError, WorkflowService

APPROVAL = "test-approval-secret-0123456789ab"
GEST = Identity("u-gest", "gaspard", Role.GESTIONNAIRE, "j1")
SUP = Identity("u-sup", "sonia", Role.SUPERVISEUR, "j2")
ASSURE = Identity("u-as", "alice", Role.ASSURE, "j3")

INVOICE = {"number": "F-555", "date": "2026-05-02", "total_ttc": "556",
           "lines": [{"label": "Pare-chocs avant (remplacement)", "quantity": "1", "unit_price": "420", "total": "420"},
                     {"label": "Main d'oeuvre (heure)", "quantity": "2", "unit_price": "68", "total": "136"}]}


def inputs(**kw):
    base = {"policy_id": "P-1001", "claim_ref": "D-42", "claim_date": "2026-05-01", "damage_type": "bris_pare_chocs",
            "invoice": INVOICE, "photo_zones": ["pare-chocs avant"]}
    base.update(kw)
    return base


@pytest.fixture()
def store(settings):
    return ClaimsStore(":memory:", "../data/claims_history/claims.json")


@pytest.fixture()
def svc(container, store, settings):
    import json
    refs = json.load(open(settings.reference_prices))["parts"]
    deps = WorkflowDeps(gateway=InProcessGateway(store, APPROVAL), retriever=container.rag.retriever, ref_prices=refs,
                        policies={"P-1001": "CG-TR-CONFORT", "P-1004": "CG-AT-STANDARD"}, approval_secret=APPROVAL,
                        today=lambda: date(2026, 6, 1))
    return WorkflowService(deps)


def test_full_flow_creates_only_after_approval(svc, store):
    s = svc.start(GEST, "jwt", inputs())
    assert s["awaiting_approval"] and s["status"] == "draft_ready" and store.count_requests() == 0  # RIEN créé avant approbation
    b = s["draft"]["breakdown"]
    assert Decimal(b["franchise"]) == 250 and Decimal(b["plafond"]) == 6500 and Decimal(b["result"]) == 306
    assert s["draft"]["franchise_citations"][0]["doc_id"] == "CG-TR-CONFORT"
    out = svc.decide(s["thread_id"], GEST, "jwt", "approve", s["draft_hash"])
    assert out["status"] == "created" and out["result"]["request_id"].startswith("REQ-") and store.count_requests() == 1


def test_reject_and_cancel_create_nothing(svc, store):
    for dec, st in (("reject", "rejected"), ("cancel", "cancelled")):
        s = svc.start(GEST, "jwt", inputs())
        assert svc.decide(s["thread_id"], GEST, "jwt", dec)["status"] == st
    assert store.count_requests() == 0


def test_approve_with_stale_hash_refused(svc, store):
    s = svc.start(GEST, "jwt", inputs())
    with pytest.raises(WorkflowError) as e:
        svc.decide(s["thread_id"], GEST, "jwt", "approve", "0" * 64)
    assert e.value.status == 409 and store.count_requests() == 0


def test_edit_after_view_invalidates_old_hash(svc, store):
    s = svc.start(GEST, "jwt", inputs())
    old = s["draft_hash"]
    s2 = svc.edit_draft(s["thread_id"], GEST, "jwt", "Résumé modifié par le gestionnaire")
    assert s2["draft_hash"] != old
    with pytest.raises(WorkflowError):
        svc.decide(s["thread_id"], GEST, "jwt", "approve", old)
    assert svc.decide(s["thread_id"], GEST, "jwt", "approve", s2["draft_hash"])["status"] == "created"


def test_assure_cannot_start_or_approve(svc):
    with pytest.raises(WorkflowError) as e:
        svc.start(ASSURE, "jwt", inputs())
    assert e.value.status == 403


def test_other_user_cannot_see_or_decide(svc):
    s = svc.start(GEST, "jwt", inputs())
    other = Identity("u-other", "x", Role.GESTIONNAIRE, "j9")
    with pytest.raises(WorkflowError) as e:
        svc.get(s["thread_id"], other, "jwt")
    assert e.value.status == 404


def test_escalation_requires_superviseur(svc):
    big = dict(INVOICE, total_ttc="3000", lines=[{"label": "Pare-chocs avant", "quantity": "1", "unit_price": "420", "total": "3000"}])
    s = svc.start(SUP, "jwt", inputs(invoice=big))
    assert s["draft"]["escalation_required"]
    # un gestionnaire propriétaire ne peut pas approuver ; ici le superviseur le peut
    assert svc.decide(s["thread_id"], SUP, "jwt", "approve", s["draft_hash"])["status"] == "created"
    s2 = svc.start(GEST, "jwt", inputs(invoice=big, claim_ref="D-43"))
    with pytest.raises(WorkflowError) as e:
        svc.decide(s2["thread_id"], GEST, "jwt", "approve", s2["draft_hash"])
    assert e.value.status == 403


def test_au_tiers_has_no_bumper_cover_no_amount(svc):
    s = svc.start(GEST, "jwt", inputs(policy_id="P-1004"))
    assert s["draft"]["breakdown"] is None and "introuvables" in s["draft"]["uncertainty"]
    assert "Ne pas valider" in s["draft"]["recommendation"]


def test_duplicate_detected_from_history(svc):
    dup = dict(INVOICE, number="F-20260")
    s = svc.start(GEST, "jwt", inputs(invoice=dup))
    assert any(a["code"] == "duplicate" for a in s["draft"]["anomalies"])


def test_invalid_inputs_close_without_draft(svc):
    s = svc.start(GEST, "jwt", inputs(damage_type="inconnu", policy_id="P-0"))
    assert s["status"] == "invalid" and s["draft"] is None and not s["awaiting_approval"]


def test_secrets_not_in_checkpoint(svc):
    s = svc.start(GEST, "jwt-SECRET-VALUE", inputs())
    snap = svc.graph.get_state(svc._cfg(s["thread_id"], GEST, "x"))
    assert "jwt-SECRET-VALUE" not in str(snap.values) and "jwt-SECRET-VALUE" not in str(snap.metadata)


# --- Serveur MCP : approbation, rejeu, idempotence, autorisation
def make_request(store, ident=GEST, desc="desc", token=None, secret=APPROVAL):
    h = request_hash("P-1001", "titre", desc)
    token = issue_token(secret, h, ident.user_id, 300) if token is None else token
    return core.create_reimbursement_request(store, ident, secret, "P-1001", "titre", desc, token)


def test_mcp_has_exactly_three_tools(store):
    tools = asyncio.run(build_server(store, "x" * 32, APPROVAL).list_tools())
    assert sorted(t.name for t in tools) == ["create_reimbursement_request", "get_claim_history", "get_open_claims"]


def test_mcp_authorization_server_side(store):
    with pytest.raises(core.McpAuthError):
        core.get_claim_history(store, ASSURE, "P-1001")
    with pytest.raises(core.McpAuthError):
        core.get_claim_history(store, None, "P-1001")
    assert core.get_claim_history(store, GEST, "P-1001")
    with pytest.raises(core.McpAuthError):
        make_request(store, ident=ASSURE)


def test_mcp_replay_same_token_is_idempotent(store):
    h = request_hash("P-1001", "titre", "desc")
    tok = issue_token(APPROVAL, h, GEST.user_id, 300)
    a = make_request(store, token=tok)
    b = make_request(store, token=tok)  # rejeu
    assert a["request_id"] == b["request_id"] and not a["duplicate"] and b["duplicate"] and store.count_requests() == 1


def test_mcp_second_approval_same_content_no_duplicate(store):
    a = make_request(store)
    b = make_request(store)  # nouveau jeton, même contenu
    assert b["duplicate"] and a["request_id"] == b["request_id"] and store.count_requests() == 1


def test_mcp_token_single_use_across_contents(store):
    tok = issue_token(APPROVAL, request_hash("P-1001", "titre", "A"), GEST.user_id, 300)
    make_request(store, desc="A", token=tok)
    with pytest.raises(ApprovalError):  # même jeton, autre contenu : hash différent
        make_request(store, desc="B", token=tok)


def test_mcp_content_modified_after_approval_rejected(store):
    tok = issue_token(APPROVAL, request_hash("P-1001", "titre", "montant 100"), GEST.user_id, 300)
    with pytest.raises(ApprovalError) as e:
        make_request(store, desc="montant 9999", token=tok)
    assert e.value.code == "content_changed" and store.count_requests() == 0


def test_mcp_token_from_other_user_rejected(store):
    tok = issue_token(APPROVAL, request_hash("P-1001", "titre", "desc"), SUP.user_id, 300)
    with pytest.raises(ApprovalError) as e:
        make_request(store, ident=GEST, token=tok)
    assert e.value.code == "wrong_approver"


def test_mcp_forged_and_missing_tokens(store):
    for tok in ("", "forged.abc", issue_token("autre-secret-0123456789abcdef", request_hash("P-1001", "titre", "desc"), GEST.user_id, 300)):
        with pytest.raises(ApprovalError):
            make_request(store, token=tok)
    assert store.count_requests() == 0
