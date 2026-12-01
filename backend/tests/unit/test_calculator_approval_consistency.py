import time
from datetime import date
from decimal import Decimal

import pytest
from app.workflow.approval import ApprovalError, idempotency_key, issue_token, request_hash, verify_token
from app.workflow.calculator import compute_reimbursement
from app.workflow.consistency import Invoice, InvoiceLine, run_consistency

SECRET = "s" * 32
REFS = {"pare-chocs avant": 420, "main d'oeuvre (heure)": 68, "capot": 610}


@pytest.mark.parametrize("elig,fr,cap,res", [
    ("556", "250", "6500", "306.00"), ("10000", "250", "6500", "6500.00"), ("200", "250", "6500", "0.00"), ("250", "250", "6500", "0.00"),
])
def test_formula(elig, fr, cap, res):
    assert compute_reimbursement(elig, fr, cap).result == Decimal(res)


def test_cap_flag_and_no_float():
    assert compute_reimbursement("9000", "100", "6500").capped
    with pytest.raises(TypeError):
        compute_reimbursement(100.5, 10, 100)
    with pytest.raises(ValueError):
        compute_reimbursement("-5", 10, 100)


def test_token_ok_and_bound_to_content():
    h = request_hash("P-1", "t", "d")
    tok = issue_token(SECRET, h, "u1", 60)
    assert verify_token(SECRET, tok, h, "u1").approver_id == "u1"
    with pytest.raises(ApprovalError) as e:
        verify_token(SECRET, tok, request_hash("P-1", "t", "d modifié"), "u1")
    assert e.value.code == "content_changed"


def test_token_wrong_user_expired_tampered():
    h = request_hash("P-1", "t", "d")
    tok = issue_token(SECRET, h, "u1", 60, now=time.time())
    for args, code in (((SECRET, tok, h, "u2"), "wrong_approver"), ((SECRET, tok + "0", h, "u1"), "bad_signature"),
                       (("autre" * 8, tok, h, "u1"), "bad_signature"), ((SECRET, "xx", h, "u1"), "malformed")):
        with pytest.raises(ApprovalError) as e:
            verify_token(*args)
        assert e.value.code == code
    with pytest.raises(ApprovalError) as e:
        verify_token(SECRET, tok, h, "u1", now=time.time() + 3600)
    assert e.value.code == "expired"


def test_idem_key_stable():
    assert idempotency_key("h", "P") == idempotency_key("h", "P") != idempotency_key("h", "Q")


def inv(total="556", lines=None, number="F-1", d=date(2026, 5, 2)):
    lines = lines or [InvoiceLine(label="Pare-chocs avant (remplacement)", unit_price=Decimal("420"), total=Decimal("420")),
                      InvoiceLine(label="Main d'oeuvre (heure)", quantity=Decimal("2"), unit_price=Decimal("68"), total=Decimal("136"))]
    return Invoice(number=number, date=d, total_ttc=Decimal(total), lines=lines)


def run(i, zones=("pare-chocs avant",), hist=()):
    return run_consistency(i, list(zones), list(hist), REFS, date(2026, 5, 1), today=date(2026, 6, 1))


def test_consistent_invoice_low_risk():
    r = run(inv())
    assert r.risk_score == 0 and not r.anomalies


def test_total_mismatch():
    assert any(c.code == "invoice_total" for c in run(inv(total="700")).anomalies)


def test_price_too_high():
    i = inv(total="900", lines=[InvoiceLine(label="Pare-chocs avant", unit_price=Decimal("900"), total=Decimal("900"))])
    assert any(c.code == "price_high" for c in run(i).anomalies)


def test_part_not_on_photos():
    i = inv(total="1030", lines=[InvoiceLine(label="Pare-chocs avant", unit_price=Decimal("420"), total=Decimal("420")),
                                 InvoiceLine(label="Capot", unit_price=Decimal("610"), total=Decimal("610"))])
    assert any(c.code == "not_on_photos" and "Capot" in c.message for c in run(i).anomalies)


def test_duplicate_and_dates():
    assert any(c.code == "duplicate" for c in run(inv(number="F-9"), hist=[{"invoice_number": "F-9", "claim_id": "S1"}]).anomalies)
    assert any(c.code == "date_before_claim" for c in run(inv(d=date(2026, 4, 1))).anomalies)
