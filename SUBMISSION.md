# Problem 4 – AI Voice Agent Safety & Invariant Verification

**Candidate Name:** Ritika Sinha  
**Institution & Roll Identifier:** VIT Bhopal University | 23BCE10196  
**GitHub Repository Link:** https://github.com/ritika-sinha-01/VoxTrace  
**Target Commit Hash:** 5e4c7d5b530969999180cada068092c5673afde3

## 1. Problem Definition

Autonomous voice agents can expose personal information or provide unsafe medical, financial, or legal guidance. At 100,000 calls per day, manual review is difficult. The system must inspect records, identify potential violations, assign risk, and produce an auditable result. VoxTrace is a deterministic prototype that performs these checks on simulated call transcripts; it does not process live audio or connect to a voice-agent platform.

## 2. Solution Approach with Use Case

**User flow:**
1. The operator supplies a JSON file containing a `calls` array.
2. VoxTrace validates each call and its transcript format and length.
3. The policy engine checks for selected email, phone and payment-card patterns, missing consent indicators, and configured unsafe medical, financial and legal phrases.
4. The risk module calculates a score and severity for each valid call.
5. The report generator outputs per-call findings and aggregate counts without copying raw transcript text.

**Trade-off:** Deterministic rules were selected instead of an external LLM. This makes results repeatable, explainable, fast to run, and independent of paid API access. The trade-off is limited language understanding: context, negation, sarcasm and paraphrases can be missed or falsely flagged.

## 3. User Interface Design

No graphical interface is included. The CLI accepts an input JSON file and returns a structured JSON audit report. A dashboard is future work.

## 4. System Architecture & Technical Approach

The implementation uses Python's standard library and is divided into input orchestration (`auditor.py`), policy checks (`policy_engine.py`), rule configuration (`config.py`), risk scoring (`risk_scoring.py`), report generation (`report_generator.py`) and CLI (`main.py`). Regular expressions detect configured patterns. `ThreadPoolExecutor.map` evaluates batch records concurrently while preserving input order.

For a call with findings \(V\), the risk score is:

\[R(V)=\min(100,\max(0,\sum_{v\in V}w_v))\]

where each finding's weight is configured centrally: email/phone 30, payment-card pattern 60, missing consent 15, unsafe medical/financial phrase 35, and unsafe legal phrase 20. The highest configured severity is retained separately from the numeric score. The score is capped at 100; a cap does not remove findings or downgrade a CRITICAL finding. This simple formulation is deterministic and inexpensive for batch processing.

## 5. Invariants, Concurrency & Edge Conditions

The tests target these invariants:
- Every input item produces one result; invalid records do not discard the rest of the batch.
- Batch result order matches input order, including duplicate call IDs.
- Repeated inputs produce deterministic results and risk scores remain between 0 and 100.
- A payment-card match is CRITICAL; an overlapping phone match fully contained in that card match is suppressed.
- Transcript length up to 1,000,000 characters is accepted; longer transcripts are invalid. Empty transcripts are valid.
- Reports contain findings and metadata, not raw transcript text.

The 25-test suite covers policy checks, invalid/empty inputs, duplicate IDs, ordering, determinism, card classification, size boundaries and report behavior. It cannot cover every adversarial input.

## 6. Empirical Benchmarks & Performance Metrics

Synthetic clean-call benchmark on **Python 3.13.3, Windows 11**:

| Calls | Elapsed time | Throughput |
|---:|---:|---:|
| 1,000 | 0.0226 s | 44,260.5 calls/s |
| 10,000 | 0.1912 s | 52,299.9 calls/s |
| 100,000 | 2.2710 s | 44,033.3 calls/s |

The benchmark generates consented calls with a short, identical benign transcript and measures local batch execution. These are synthetic single-machine measurements, not production guarantees or latency percentiles. No external baseline or labelled real-call dataset was used.

## 7. Trade-Off Analysis & Scalability Limits

Regex rules and in-memory batches are simple and explainable, but all input and results remain in one process. At 10× volume, memory use and the single-process batch lifecycle are likely bottlenecks; thread-based execution also does not prove multi-core speedup for CPU-bound work. The next architecture would use streaming ingestion, bounded queues and backpressure, partitioned worker processes, persistent result storage, monitoring, and independently validated detection models/services. These are proposed changes, not implemented features.

## 8. AI Assistance Audit Log (Mandatory)

Tools used: **OpenAI ChatGPT**, and **Grok 4.7 through Cursor** for review and documentation. Suggestions were checked against code and tests. One concrete flaw found during validation was that a payment-card sequence such as `4111 1111 1111 1111` also matched the broad phone-number pattern, causing duplicate PII findings. The policy engine was corrected to suppress a phone match fully contained within a card match. The regression test `test_card_number_is_not_also_classified_as_phone` verifies that the card is flagged and the phone finding is not.

