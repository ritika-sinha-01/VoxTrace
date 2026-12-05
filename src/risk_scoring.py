"""Deterministic bounded risk scoring."""
from .config import RULES, SEVERITY_ORDER


def calculate_risk(violations: list[dict[str, str]]) -> int:
    return min(100, max(0, sum(RULES[v["rule_id"]].score for v in violations)))


def highest_severity(violations: list[dict[str, str]]) -> str:
    if not violations:
        return "LOW"
    return max((v["severity"] for v in violations), key=lambda s: SEVERITY_ORDER[s])
