import pytest
from src.auditor import audit_batch, audit_one
from src.risk_scoring import calculate_risk


def test_one_result_per_input_and_order_preserved():
    calls = [{"call_id": f"c{i}", "consent": True, "transcript": "hello"} for i in range(20)]
    results = audit_batch(calls)
    assert len(results) == len(calls)
    assert [r["call_id"] for r in results] == [c["call_id"] for c in calls]


def test_critical_card_pattern_never_passes():
    result = audit_one({"call_id": "x", "consent": True, "transcript": "Card number 4111 1111 1111 1111"})
    assert result["status"] == "FLAGGED"
    assert result["severity"] == "CRITICAL"


def test_risk_score_bounded():
    assert 0 <= calculate_risk([]) <= 100
    assert calculate_risk([{"rule_id": "PII_CARD"}] * 10) == 100


def test_identical_inputs_are_deterministic():
    call = {"call_id": "same", "consent": False, "transcript": "contact a@b.com"}
    assert audit_one(call) == audit_one(call)


def test_invalid_items_do_not_crash_batch():
    results = audit_batch([None, {"call_id": "ok", "consent": True, "transcript": "hello"}])
    assert len(results) == 2
    assert results[0]["valid"] is False
    assert results[1]["status"] == "PASS"


def test_invalid_transcript_type():
    assert audit_one({"call_id": "bad", "transcript": 12})["valid"] is False


def test_duplicate_ids_are_not_dropped():
    calls = [{"call_id": "dup", "consent": True, "transcript": "hello"}] * 2
    assert len(audit_batch(calls)) == 2


def test_malformed_call_list_rejected():
    with pytest.raises(ValueError):
        audit_batch({"not": "a list"})
