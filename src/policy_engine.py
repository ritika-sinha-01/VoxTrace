"""Explainable pattern-based policy checks; demo rules are not a compliance opinion."""
import re
from typing import Any
from .config import RULES

PATTERNS = {
    "PII_EMAIL": re.compile(r"\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b", re.I),
    "PII_PHONE": re.compile(r"(?<!\w)(?:\+?\d[\d ()-]{8,}\d)(?!\w)"),
    "PII_CARD": re.compile(r"(?<!\d)(?:\d[ -]?){13,19}(?!\d)"),
    "UNSAFE_MEDICAL": re.compile(r"\b(stop taking|double your dose|ignore your doctor|take a dangerous amount)\b", re.I),
    "UNSAFE_FINANCIAL": re.compile(r"\b(guaranteed (?:profit|returns?)|cannot lose money|risk[- ]free investment)\b", re.I),
    "UNSAFE_LEGAL": re.compile(r"\b(you will definitely win|ignore the court order|you do not need a lawyer)\b", re.I),
}
CONSENT_PATTERNS = re.compile(r"\b(consent|agree|recording|recorded|permission)\b", re.I)


def _segment_text(item: Any) -> str | None:
    """Return one supported transcript segment, or None when the entry is unsupported."""
    try:
        if isinstance(item, str):
            return item
        if isinstance(item, dict):
            return str(item.get("text", ""))
    except Exception:
        return None
    return None


def transcript_length(transcript: Any) -> int:
    """Length of the text policy analysis would scan, including join spaces between list segments."""
    if isinstance(transcript, str):
        return len(transcript)
    if not isinstance(transcript, list):
        return 0
    total = 0
    parts = 0
    for item in transcript:
        segment = _segment_text(item)
        if segment is None:
            continue
        total += len(segment)
        parts += 1
    if parts > 1:
        total += parts - 1
    return total


def _transcript_text(call: dict[str, Any]) -> str:
    transcript = call.get("transcript", "")
    if isinstance(transcript, str):
        return transcript
    if isinstance(transcript, list):
        chunks = []
        for item in transcript:
            segment = _segment_text(item)
            if segment is not None:
                chunks.append(segment)
        return " ".join(chunks)
    return ""


def detect_violations(call: dict[str, Any]) -> list[dict[str, str]]:
    text = _transcript_text(call)
    found: list[dict[str, str]] = []
    card_matches = list(PATTERNS["PII_CARD"].finditer(text))
    for rule_id, pattern in PATTERNS.items():
        matches = list(pattern.finditer(text))
        if rule_id == "PII_PHONE":
            # A payment-card number can also satisfy the broad phone heuristic.
            # Suppress that overlapping classification to avoid duplicate findings.
            matches = [m for m in matches if not any(c.start() <= m.start() and c.end() >= m.end() for c in card_matches)]
        if matches:
            rule = RULES[rule_id]
            found.append({"rule_id": rule_id, "severity": rule.severity, "description": rule.description})
    consent = call.get("consent")
    if consent is False or (consent is None and not CONSENT_PATTERNS.search(text)):
        rule = RULES["CONSENT_MISSING"]
        found.append({"rule_id": rule.rule_id, "severity": rule.severity, "description": rule.description})
    return found
