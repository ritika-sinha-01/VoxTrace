# Problem 4 – AI Voice Agent Safety & Invariant Verification

**Candidate Name:** Ritika Sinha  
**Institution & Roll Identifier:** VIT Bhopal University | 23BCE10196  
**GitHub Repository Link:** https://github.com/ritika-sinha-01/YubiSafe  
**Target Commit Hash:** PENDING until the final commit is created

## 1. Problem Definition

The challenge is to establish a framework that continuously audits autonomous voice-agent calls for policy violations and safety breaches at a stated scale of 100,000 daily calls. This submission implements a prototype auditor over simulated call transcripts.

## 2. Solution Approach with Use Case

A call record enters through a JSON batch interface. The validator checks its structure, the policy engine evaluates configured indicators, the scoring module calculates a bounded risk score, and the report generator returns per-call findings and aggregate counts. The prototype detects selected PII patterns, missing consent indicators, and selected unsafe medical, financial and legal phrases. Deterministic rules were chosen over an external LLM to keep execution reproducible, explainable and independent of paid API access.

## 3. User Interface

The prototype uses a command-line interface and JSON input/output. A dashboard is a possible future extension.

## 4. System Architecture & Technical Approach

The code is separated into input orchestration, policy detection, risk scoring, reporting and CLI modules. Python regular expressions implement transparent demonstration rules. A thread pool supports concurrent batch evaluation while ordered mapping preserves input order. Risk is the sum of configured rule weights, capped between 0 and 100. Reports contain rule IDs, severity, explanations and aggregate counts, but omit raw transcript text.

## 5. Invariants, Concurrency & Edge Conditions

Tests cover one result per input, stable ordering, deterministic repeated results, bounded risk scores, critical payment-card pattern escalation, duplicate IDs without dropped records, invalid records, empty transcripts, oversized transcripts and report omission of transcript content. Invalid individual records produce an explicit invalid result rather than terminating the batch.

## 6. Empirical Benchmarks & Performance Metrics

Environment: Python 3.13.3, Windows 11. The synthetic clean-call benchmark measured 1,000 calls in 0.0226 seconds (44,260.5 calls/second), 10,000 calls in 0.1912 seconds (52,299.9 calls/second), and 100,000 calls in 2.2710 seconds (44,033.3 calls/second). These are synthetic local benchmarks and not production performance guarantees.

## 7. Trade-Off Analysis & Scalability Limits

Deterministic patterns improve reproducibility and explainability but do not understand context, sarcasm or paraphrases and may produce false positives. Thread-based processing is a simple demonstration; CPU-bound scaling and sustained ingestion require profiling. At 10× scale, a streaming queue, partitioned workers, backpressure, persistent metrics, horizontal deployment and validated detection services should be evaluated.

## 8. AI Assistance Audit Log

OpenAI ChatGPT was used to scaffold and review early implementation. Cursor Agent was used for local development and review. Grok 4.7, through Cursor, was used for the engineering audit, the oversized-transcript validation fix, and this write-up. During validation, a payment-card sequence such as 4111 1111 1111 1111 also matched the broad phone-number pattern, so the same disclosure was classified as both PII_CARD and PII_PHONE. The policy engine was corrected to suppress a phone match fully contained inside a card-number match. The regression test `test_card_number_is_not_also_classified_as_phone` requires PII_CARD and rejects PII_PHONE for that input. The final Git commit SHA will identify the exact frozen artifact submitted for evaluation.
