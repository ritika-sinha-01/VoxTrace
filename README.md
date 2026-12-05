# VoxTrace — AI Voice Agent Safety & Invariant Verification

[![Tests](https://github.com/ritika-sinha-01/VoxTrace/actions/workflows/tests.yml/badge.svg)](https://github.com/ritika-sinha-01/VoxTrace/actions/workflows/tests.yml)

**Intelligent auditing for safer AI voice interactions.**

Detect. Analyze. Verify. Protect.

**Repository:** https://github.com/ritika-sinha-01/VoxTrace

**Selected challenge:** Problem 4 – AI Voice Agent Safety & Invariant Verification.

VoxTrace is a deterministic Python prototype that audits simulated voice-agent transcripts. It checks each call for selected privacy and safety patterns, assigns a bounded risk score, and writes a report that does not copy the raw transcript. It is not a certified compliance product or a production detector.

The status badge reflects the latest GitHub Actions run. It does not show a result until that workflow has run on GitHub.

## Problem statement

Autonomous voice agents can disclose personal data or give unsafe medical, financial, or legal guidance. The challenge is to audit those calls for policy violations at a stated scale of 100,000 calls per day. VoxTrace demonstrates that audit on simulated transcripts: every input receives a result, scores stay within bounds, and critical card-pattern findings stay flagged.

## Project objectives

- Check each simulated call for the configured privacy and safety indicators.
- Keep risk scores between 0 and 100.
- Return one result per input, including invalid records, without dropping duplicates.
- Keep raw transcript text out of the audit report.
- Provide repeatable tests and a synthetic throughput measurement.

## Key features

- Email, phone, and payment-card pattern checks. A phone match fully inside a card match is not also reported as a phone number.
- Consent check: an explicit `false` is flagged, and a missing consent field is flagged unless the transcript contains a configured consent word.
- Selected unsafe medical, financial, and legal phrases.
- Risk score equal to the sum of rule weights, capped at 100. The highest severity is kept.
- Batch processing with a thread pool. Results stay in input order.
- Rejection of transcripts whose analyzed text is longer than 1,000,000 characters, whether the transcript is a string or a list.
- JSON command-line interface and an aggregate report.

The exact rules, weights, and limits are documented in [docs/SAFETY_EVALUATION.md](docs/SAFETY_EVALUATION.md).

## Technical architecture

1. **Validation** (`src/auditor.py`) checks that each call is an object and that the transcript is a string or a list. It measures transcript length before any policy rule runs.
2. **Policy engine** (`src/policy_engine.py`) applies the regular-expression rules in `src/config.py`.
3. **Risk scoring** (`src/risk_scoring.py`) sums the configured weights and selects the highest severity.
4. **Reporting** (`src/report_generator.py`) counts passes, flags, invalid records, and rule hits.
5. **Command line** (`src/main.py`) reads a JSON file with a top-level `calls` array and writes `audit_report.json`.

## Technologies and programming languages

- Python 3.11 or newer. The application itself uses the Python standard library.
- pytest 8.3.5 and pytest-cov 7.1.0 for tests and coverage.
- GitHub Actions tests Python 3.11, 3.12, and 3.13.
- Docker image `python:3.11.11-slim`, defined in `Dockerfile`. This repository does not record a local Docker run.

## Project folder structure

```text
VoxTrace/
├── .github/workflows/tests.yml   # test workflow
├── benchmarks/benchmark.py       # synthetic throughput measurement
├── data/sample_calls.json        # sample input
├── docs/SAFETY_EVALUATION.md     # rules, invariants, coverage, limits
├── src/                          # auditor, policy, scoring, report, CLI
├── tests/                        # policy, invariant, and edge-case tests
├── Dockerfile
├── Makefile
├── requirements.txt
├── requirements-lock.txt
├── README.md
└── SUBMISSION.md
```

## Installation

From the repository root, the directory that contains `src/` and `README.md`:

```bash
python -m pip install -r requirements.txt
```

Python 3.11 or newer is required. The audit command does not need third-party packages. The requirements file installs the test tools.

## How to run the project

```bash
python -m src.main --input data/sample_calls.json
```

The summary is printed and the full report is written to `audit_report.json`. Optional arguments are `--output path.json` and `--workers 4`.

The same command is available as `make run`.

Container build, from the same directory:

```bash
docker build -t voxtrace .
docker run --rm voxtrace
```

## How to run tests

```bash
python -m pytest -v
```

`make test` runs the same suite more quietly. To measure coverage of `src/`:

```bash
python -m pytest -v --cov=src --cov-report=term-missing
```

A previous local measurement on Python 3.13.3 reported 78% coverage of `src/` (131 statements, 29 missed). `src/main.py` is not called by the automated tests. Details are in [docs/SAFETY_EVALUATION.md](docs/SAFETY_EVALUATION.md).

Syntax check used by the workflow:

```bash
python -m compileall -q src tests benchmarks
```

## Sample input and output

`data/sample_calls.json` contains five calls: a clean consented greeting, a guaranteed-return claim, an email address with consent set to false, an unsafe medical instruction with no consent field, and a consented call that mentions recording and permission.

Running the command above prints:

```json
{
  "total_calls": 5,
  "passed_calls": 2,
  "flagged_calls": 3,
  "invalid_calls": 0,
  "severity_distribution": {
    "HIGH": 3,
    "LOW": 2
  },
  "violations_by_rule": {
    "CONSENT_MISSING": 2,
    "PII_EMAIL": 1,
    "UNSAFE_FINANCIAL": 1,
    "UNSAFE_MEDICAL": 1
  }
}
```

## Benchmark results

These figures are the recorded Windows measurement. They are synthetic local benchmarks, not production performance guarantees. Re-running `python -m benchmarks.benchmark` measures the current machine instead of reprinting these numbers.

Environment: Python 3.13.3, Windows 11.

| Calls | Elapsed time | Throughput |
|---:|---:|---:|
| 1,000 | 0.0226 seconds | 44,260.5 calls/second |
| 10,000 | 0.1912 seconds | 52,299.9 calls/second |
| 100,000 | 2.2710 seconds | 44,033.3 calls/second |

`make benchmark` runs the same script.

## Limitations and future improvements

Pattern rules can miss paraphrases and can flag a benign sentence that happens to contain a listed phrase. Phone and card patterns are heuristics, not validated payment or telecom checks. Consent detection looks for a boolean or a few keywords. It does not know who spoke.

Before production use, add jurisdiction-specific policies, speaker and turn attribution, validated personal-data detection, encrypted transport and storage, access controls, retention limits, human review, monitoring, load tests, and an independent security and compliance review.

## GitHub repository

https://github.com/ritika-sinha-01/VoxTrace
