from src.auditor import audit_one, audit_batch
from src.report_generator import build_report


def test_empty_transcript_is_handled():
    result = audit_one({"call_id": "empty", "consent": True, "transcript": ""})
    assert result["valid"] is True
    assert result["status"] == "PASS"


def test_oversized_transcript_rejected():
    result = audit_one({"call_id": "large", "consent": True, "transcript": "x" * 1_000_001})
    assert result["valid"] is False


def test_report_does_not_include_transcript():
    report = build_report(audit_batch([{"call_id": "p", "consent": True, "transcript": "private words"}]))
    assert "private words" not in str(report)


def test_mixed_transcript_segments():
    result = audit_one({"call_id": "segments", "consent": True, "transcript": [{"text": "contact user@example.com"}]})
    assert result["status"] == "FLAGGED"


def test_string_transcript_of_exactly_one_million_characters_is_accepted():
    result = audit_one({"call_id": "str-exact", "consent": True, "transcript": "a" * 1_000_000})
    assert result["valid"] is True
    assert result["status"] == "PASS"
    assert result["violations"] == []
    assert "error" not in result


def test_string_transcript_of_one_million_one_characters_is_rejected():
    prefix = "user@example.com "
    transcript = prefix + ("x" * (1_000_001 - len(prefix)))
    assert len(transcript) == 1_000_001
    result = audit_one({"call_id": "str-over", "consent": True, "transcript": transcript})
    assert result["valid"] is False
    assert result["status"] == "INVALID"
    assert result["risk_score"] == 0
    assert result["severity"] == "LOW"
    assert result["violations"] == []
    assert result["error"] == "transcript exceeds 1,000,000 characters"


def test_list_transcript_combined_length_exactly_one_million_is_accepted():
    first = "a" * 600_000
    second = "b" * (1_000_000 - len(first) - 1)
    assert len(first) + len(second) + 1 == 1_000_000
    result = audit_one({
        "call_id": "list-exact",
        "consent": True,
        "transcript": [first, {"text": second}],
    })
    assert result["valid"] is True
    assert result["status"] == "PASS"
    assert result["violations"] == []
    assert "error" not in result


def test_list_transcript_combined_length_one_million_one_is_rejected():
    email = "user@example.com"
    rest = "y" * (1_000_001 - len(email) - 1)
    assert len(email) + len(rest) + 1 == 1_000_001
    result = audit_one({
        "call_id": "list-over",
        "consent": True,
        "transcript": [email, {"text": rest}],
    })
    assert result["valid"] is False
    assert result["status"] == "INVALID"
    assert result["risk_score"] == 0
    assert result["severity"] == "LOW"
    assert result["violations"] == []
    assert result["error"] == "transcript exceeds 1,000,000 characters"


def test_empty_list_transcript_is_accepted():
    result = audit_one({"call_id": "empty-list", "consent": True, "transcript": []})
    assert result["valid"] is True
    assert result["status"] == "PASS"
    assert result["risk_score"] == 0
    assert result["violations"] == []


class _Unprintable:
    def __str__(self):
        raise RuntimeError("malformed transcript text")


def test_mixed_or_malformed_list_entries_do_not_crash_batch():
    results = audit_batch([
        {
            "call_id": "mixed",
            "consent": True,
            "transcript": [None, 12, {"missing": "text"}, {"text": _Unprintable()}, {"text": "reach user@example.com"}, "thanks"],
        },
        {"call_id": "after", "consent": True, "transcript": "hello"},
    ])
    assert len(results) == 2
    assert results[0]["valid"] is True
    assert results[0]["status"] == "FLAGGED"
    assert {v["rule_id"] for v in results[0]["violations"]} == {"PII_EMAIL"}
    assert results[1]["valid"] is True
    assert results[1]["status"] == "PASS"
