"""Aggregate audit results without retaining raw transcript text."""
from collections import Counter
from typing import Any


def build_report(results: list[dict[str, Any]]) -> dict[str, Any]:
    severity = Counter(item["severity"] for item in results)
    rule_counts = Counter(v["rule_id"] for item in results for v in item["violations"])
    flagged = sum(item["status"] == "FLAGGED" for item in results)
    invalid = sum(not item["valid"] for item in results)
    return {
        "summary": {"total_calls": len(results), "passed_calls": sum(x["status"] == "PASS" for x in results),
                    "flagged_calls": flagged, "invalid_calls": invalid,
                    "severity_distribution": dict(sorted(severity.items())),
                    "violations_by_rule": dict(sorted(rule_counts.items()))},
        "results": results,
        "privacy_note": "Raw transcript text is not included in this report."
    }
