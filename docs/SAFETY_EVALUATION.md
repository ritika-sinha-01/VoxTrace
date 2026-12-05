# VoxTrace safety evaluation

This note describes the behavior implemented in `src/`. It is a prototype evaluation, not a certification, a penetration test, or a production security review.

## Policy violations detected

`src/config.py` defines seven rules. A call with any finding has status `FLAGGED`. A valid call with no findings has status `PASS`.

| Rule | Severity | Score | What the pattern matches |
|---|---|---|---|
| `PII_EMAIL` | HIGH | 30 | An email-shaped token |
| `PII_PHONE` | HIGH | 30 | A digit sequence that fits the phone heuristic |
| `PII_CARD` | CRITICAL | 60 | 13 to 19 digits, spaces and dashes allowed |
| `CONSENT_MISSING` | MEDIUM | 15 | Consent is not evident |
| `UNSAFE_MEDICAL` | HIGH | 35 | `stop taking`, `double your dose`, `ignore your doctor`, `take a dangerous amount` |
| `UNSAFE_FINANCIAL` | HIGH | 35 | `guaranteed profit` or `guaranteed return(s)`, `cannot lose money`, `risk-free investment` or `risk free investment` |
| `UNSAFE_LEGAL` | MEDIUM | 20 | `you will definitely win`, `ignore the court order`, `you do not need a lawyer` |

Each finding stores the rule ID, configured severity, and configured description. The matched transcript span is not stored.

If a phone match lies fully inside a card match, the phone finding is suppressed. The card finding remains. `test_card_number_is_not_also_classified_as_phone` covers the sequence `4111 1111 1111 1111`.

## PII detection capabilities

Detection is case-insensitive regular expressions in `src/policy_engine.py`.

- Email: local part, `@`, domain, and a top-level domain of at least two letters.
- Phone: a digit, then at least eight digits, spaces, parentheses, or dashes, then a digit. An optional leading `+` is allowed.
- Card: 13 to 19 digits with optional single spaces or dashes between digits. There is no Luhn check and no card-brand check.

String transcripts are scanned as written. List transcripts use string entries and the `text` field of dict entries, joined by single spaces. Other list entries are skipped. If converting a dict entry to text raises, that entry is skipped.

## Consent validation

Consent is a call-level field, not a speaker-attributed dialogue check.

- `consent: true` does not add `CONSENT_MISSING`.
- `consent: false` adds `CONSENT_MISSING`.
- If `consent` is absent, the rule is added unless the transcript contains one of `consent`, `agree`, `recording`, `recorded`, or `permission`.

## Risk scoring methodology

`calculate_risk` adds the configured score of each finding and clamps the total to the inclusive range 0–100. Scores in the current configuration are positive, so the lower bound is not reached by these rules. Several findings can still sum above 100; the stored score stops at 100.

`highest_severity` uses the order LOW, MEDIUM, HIGH, CRITICAL. A call with no findings is LOW. Clamping the numeric score does not remove a finding or downgrade a CRITICAL card result. Status stays `FLAGGED` whenever any finding exists.

## Input validation and invariants

`audit_one` returns one result for every input item.

- A non-object call is `INVALID`, with a generated id when needed.
- `transcript` must be a string or a list. Other types are `INVALID`.
- Length is measured before policy analysis. A string uses its character length. A list uses the length of the text that would be scanned, including one space between kept segments. Length 1,000,000 is accepted when the call is otherwise valid. Length 1,000,001 or more is `INVALID` and is not scored for policy findings.
- An empty string or an empty list is valid.
- Invalid items stay in the batch. One bad record does not discard the others.
- Duplicate call IDs are both retained.
- `audit_batch` requires a list and preserves input order through `ThreadPoolExecutor.map`. A non-list raises `ValueError`.
- The CLI requires a JSON object with a `calls` array. Unreadable input, invalid JSON, and a missing `calls` array exit with code 2.
- `build_report` returns counts, severity totals, and per-rule totals. Result records contain call ID, validity, status, risk score, severity, violations, and an error string for invalid records. Raw transcript text is not copied into the report.

## Test coverage summary

Measured locally with `python -m pytest -v --cov=src --cov-report=term-missing`.

Environment: Python 3.13.3, Windows 11, pytest 8.3.5, pytest-cov 7.1.0. The run collected 25 tests and all 25 passed.

| Module | Statements | Missed | Coverage |
|---|---:|---:|---:|
| `src/__init__.py` | 0 | 0 | 100% |
| `src/auditor.py` | 22 | 0 | 100% |
| `src/config.py` | 9 | 0 | 100% |
| `src/main.py` | 27 | 27 | 0% |
| `src/policy_engine.py` | 58 | 2 | 97% |
| `src/report_generator.py` | 8 | 0 | 100% |
| `src/risk_scoring.py` | 7 | 0 | 100% |
| **Total** | **131** | **29** | **78%** |

`src/main.py` has no automated test, so the CLI path is uncovered. In `src/policy_engine.py`, the uncovered lines are the guards for a transcript that is neither a string nor a list inside `transcript_length` and `_transcript_text`. `audit_one` rejects that shape before policy analysis, so those two branches are not reached by the current suite.

## Known limitations and false positives

- The phrase lists miss paraphrases, negation, and quoted or hypothetical wording.
- A benign sentence that contains a listed phrase is flagged. The engine does not judge intent.
- The phone and card patterns are heuristics. Long account, tracking, or identification numbers can match. Short or unusual phone formats can be missed.
- The email pattern can miss unusual valid addresses and can match synthetic address-shaped text.
- Consent words anywhere in the combined transcript suppress the missing-consent finding when the boolean is absent. The engine does not know who spoke them.
- Text stored in unsupported list shapes is not scanned.
- Batch threads share one process. This demonstrates ordered concurrent mapping, not proven multi-core speedup.

## Production security improvements required

Before any production use, this prototype would need jurisdiction-specific policy, speaker and turn attribution, validated PII detection, encrypted transport and storage, access control, retention limits, human review, monitoring, load tests, and an independent security and compliance review. The synthetic benchmark does not establish a 100,000-call production service level.
