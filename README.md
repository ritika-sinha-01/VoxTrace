# YubiSafe – Voice Agent Safety & Invariant Verification

[![Tests](https://github.com/ritika-sinha-01/YubiSafe/actions/workflows/tests.yml/badge.svg)](https://github.com/ritika-sinha-01/YubiSafe/actions/workflows/tests.yml)

**Selected challenge:** Problem 4 – AI Voice Agent Safety & Invariant Verification.

YubiSafe is a deterministic, explainable prototype that audits simulated voice-agent transcripts for selected safety and privacy indicators. It demonstrates batch processing, bounded risk scoring, result reporting, invariant tests, and synthetic throughput measurement. It is **not** a certified compliance product or a production detector.

## Architecture

1. **Input/validation (`src/auditor.py`)** – validates call records, rejects unsupported or oversized transcripts, and returns one result per input item.
2. **Policy engine (`src/policy_engine.py`)** – applies explainable rules for possible email, phone and payment-card disclosure; missing consent; and selected unsafe medical, financial and legal phrases.
3. **Risk scoring (`src/risk_scoring.py`)** – sums configured rule weights and clamps the score to 0–100. Critical findings remain flagged.
4. **Reporting (`src/report_generator.py`)** – aggregates outcomes without copying raw transcript text into the report.
5. **CLI (`src/main.py`)** – reads JSON and writes a machine-readable audit report.

## Requirements

- Python 3.11 or newer
- Install test dependency: `python -m pip install -r requirements.txt`

## One-command execution

From the repository root:

```bash
python -m src.main --input data/sample_calls.json
```

Output is written to `audit_report.json`. Optional arguments: `--output path.json` and `--workers 4`.

## Tests and benchmark

```bash
python -m pytest -q
python -m benchmarks.benchmark
```

The benchmark generates synthetic clean calls at 1,000, 10,000 and 100,000 records. It prints actual elapsed time and throughput for the machine where it runs. Do not treat synthetic throughput as proof of 100,000 real daily production calls.

## Docker

```bash
docker build -t yubisafe .
docker run --rm yubisafe
```

## Safety evaluation

Policy behavior, invariants, the measured coverage report, and production gaps are documented in [docs/SAFETY_EVALUATION.md](docs/SAFETY_EVALUATION.md).

## Limitations and next steps

Pattern rules can miss paraphrases and can flag benign mentions. Phone/card patterns are heuristic and require validation against representative, privacy-safe datasets. Consent detection is a simplified demonstration. Before production use, add jurisdiction-specific policies, speaker/turn attribution, validated PII detectors, encrypted transport/storage, access controls, retention policies, human review, monitoring, load tests and independent security/compliance review.
