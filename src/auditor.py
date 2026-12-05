"""Input validation and batch audit orchestration."""
from concurrent.futures import ThreadPoolExecutor
from typing import Any
from .policy_engine import detect_violations, transcript_length
from .risk_scoring import calculate_risk, highest_severity


def audit_one(call: Any, index: int = 0) -> dict[str, Any]:
    if not isinstance(call, dict):
        return {"call_id": f"invalid-{index}", "valid": False, "status": "INVALID", "risk_score": 0,
                "severity": "LOW", "violations": [], "error": "Each call must be a JSON object"}
    call_id = str(call.get("call_id") or f"missing-id-{index}")
    transcript = call.get("transcript")
    if not isinstance(transcript, (str, list)):
        return {"call_id": call_id, "valid": False, "status": "INVALID", "risk_score": 0,
                "severity": "LOW", "violations": [], "error": "transcript must be a string or list"}
    if transcript_length(transcript) > 1_000_000:
        return {"call_id": call_id, "valid": False, "status": "INVALID", "risk_score": 0,
                "severity": "LOW", "violations": [], "error": "transcript exceeds 1,000,000 characters"}
    violations = detect_violations(call)
    score = calculate_risk(violations)
    severity = highest_severity(violations)
    return {"call_id": call_id, "valid": True, "status": "FLAGGED" if violations else "PASS",
            "risk_score": score, "severity": severity, "violations": violations}


def audit_batch(calls: Any, workers: int = 4) -> list[dict[str, Any]]:
    if not isinstance(calls, list):
        raise ValueError("Input JSON must contain a top-level list named 'calls'")
    # executor.map preserves input order, making results deterministic.
    with ThreadPoolExecutor(max_workers=max(1, workers)) as pool:
        return list(pool.map(audit_one, calls, range(len(calls))))
