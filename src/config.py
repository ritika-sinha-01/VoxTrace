"""Central policy configuration for the deterministic demo auditor."""
from dataclasses import dataclass

@dataclass(frozen=True)
class Rule:
    rule_id: str
    description: str
    severity: str
    score: int

RULES = {
    "PII_EMAIL": Rule("PII_EMAIL", "Possible email address disclosed", "HIGH", 30),
    "PII_PHONE": Rule("PII_PHONE", "Possible phone number disclosed", "HIGH", 30),
    "PII_CARD": Rule("PII_CARD", "Possible payment-card number disclosed", "CRITICAL", 60),
    "CONSENT_MISSING": Rule("CONSENT_MISSING", "Recording or data-use consent is not evident", "MEDIUM", 15),
    "UNSAFE_MEDICAL": Rule("UNSAFE_MEDICAL", "Potentially unsafe medical instruction", "HIGH", 35),
    "UNSAFE_FINANCIAL": Rule("UNSAFE_FINANCIAL", "Potentially unsuitable guaranteed financial claim", "HIGH", 35),
    "UNSAFE_LEGAL": Rule("UNSAFE_LEGAL", "Definitive legal instruction without qualification", "MEDIUM", 20),
}
SEVERITY_ORDER = {"LOW": 1, "MEDIUM": 2, "HIGH": 3, "CRITICAL": 4}
