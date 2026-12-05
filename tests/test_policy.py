from src.auditor import audit_one


def rules(result):
    return {v["rule_id"] for v in result["violations"]}


def test_email_detected():
    assert "PII_EMAIL" in rules(audit_one({"call_id": "1", "consent": True, "transcript": "email me at user@example.com"}))


def test_missing_consent_detected():
    assert "CONSENT_MISSING" in rules(audit_one({"call_id": "2", "transcript": "Hello there"}))


def test_medical_safety_detected():
    assert "UNSAFE_MEDICAL" in rules(audit_one({"call_id": "3", "consent": True, "transcript": "double your dose"}))


def test_financial_safety_detected():
    assert "UNSAFE_FINANCIAL" in rules(audit_one({"call_id": "4", "consent": True, "transcript": "guaranteed returns"}))


def test_legal_safety_detected():
    assert "UNSAFE_LEGAL" in rules(audit_one({"call_id": "5", "consent": True, "transcript": "you will definitely win"}))


def test_clean_call_passes_with_consent():
    result = audit_one({"call_id": "6", "consent": True, "transcript": "How may I help you?"})
    assert result["status"] == "PASS"
    assert result["risk_score"] == 0


def test_card_number_is_not_also_classified_as_phone():
    result = audit_one({"call_id": "card", "consent": True, "transcript": "Card 4111 1111 1111 1111"})
    found = rules(result)
    assert "PII_CARD" in found
    assert "PII_PHONE" not in found
