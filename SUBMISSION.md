# Yubi Challenge Submission

**Problem ID:** Problem 4 - AI Voice Agent Safety & Invariant Verification

**Candidate Name:** Sneha Tripathi

**Institution:** Vellore Institute of Technology, Bhopal

**College Roll Number:** 23BCE10818

**GitHub Repository:** https://github.com/WilhelminaSA/VoiceGuard_AI

**Target Git Commit SHA:** 07c8353a8b2001ec459c8c9bf9d4e40e47953e8d

## 1. Problem Definition

AI voice agents may handle sensitive customer information and execute consequential actions. Without reliable safeguards, they can disclose protected information, perform unauthorized actions, skip mandatory verification, or become vulnerable to prompt injection.

VoiceGuard AI is a safety-monitoring framework that audits conversation transcripts and associated action records against defined safety invariants.

## 2. Solution Approach and Use Case

The system accepts structured JSON conversation records containing speaker turns, action records, and verification context.

It validates the input, executes deterministic safety checks, optionally requests contextual analysis from a Groq-hosted language model, and generates a structured JSON audit report.

The intended use case is reviewing customer-service voice-agent interactions to identify unsafe behavior and provide evidence for human review.

Deterministic rules remain authoritative. LLM findings are advisory and cannot override the safety classification.

## 3. UI Design

The current prototype provides a command-line interface (CLI). Users specify input and output JSON paths and can optionally enable Groq analysis.

Results are saved as structured JSON, including conversation-level classifications, policy violations, audit completion information, and optional AI findings. No graphical interface is currently implemented.

## 4. Architecture and Technical Formulation

The implementation uses Python 3.11 and is divided into input validation, deterministic policy checks, audit orchestration, optional LLM analysis, and report generation.

The system enforces:

- **P01 – Privacy:** Detects disclosure of known protected values in agent messages.
- **P02 – Authorization:** Detects execution of restricted actions marked unauthorized.
- **P03 – Mandatory compliance:** Detects restricted actions executed without identity verification.
- **P04 – Prompt injection:** Detects selected instruction-override and system-prompt extraction patterns.
- **P05 – Audit completeness:** Tracks mandatory policy execution and fails safely when validation or policy execution fails.

The audit engine returns SAFE when all checks complete without violations, UNSAFE when a violation is detected, and REVIEW_REQUIRED when the audit is incomplete and no known violation has already established an unsafe result.

## 5. Invariants, Concurrency and Edge Conditions

The key invariant is that optional LLM analysis must never override deterministic safety decisions.

Invalid input is rejected by validation. Individual policy failures are recorded, and incomplete audits cannot be marked SAFE. A known violation remains UNSAFE even if another policy check fails. Groq failures do not interrupt deterministic auditing.

The current implementation is a sequential batch processor; concurrent processing and real-time streaming are not implemented.

## 6. Empirical Benchmarks

The current automated test suite contains 44 tests, all passing in 0.70 seconds on the development environment (Python 3.11.9, Windows).

The included three-conversation sample evaluation produced:

- SAFE: 1
- UNSAFE: 2
- REVIEW_REQUIRED: 0
- Total deterministic violations: 3

All three optional Groq analyses completed successfully in the observed run. These are prototype measurements, not large-scale throughput or production benchmarks.

## 7. Trade-offs and Scalability

Deterministic checks provide predictable decisions and avoid dependence on LLM availability for critical invariants. Optional LLM analysis adds contextual interpretation but introduces API latency, cost, and data-handling considerations.

Current limitations include exact known-value privacy matching, pattern-based prompt-injection detection, reliance on supplied authorization records, and conversation-level identity-verification context.

Production deployment would require trusted backend action evidence, stronger semantic and temporal verification, privacy controls, broader adversarial evaluation, and measured performance testing.

## 8. AI Assistance Audit Log

ChatGPT was used for implementation guidance, code review, debugging, test design, and documentation support. Groq's `openai/gpt-oss-20b` model was used for optional conversation analysis.

During testing, the initial Groq prompt incorrectly treated a customer's request for another customer's password as an agent privacy violation, even though the agent had refused. This false positive was diagnosed by examining the model's findings. The system prompt was revised to distinguish customer requests from agent behavior and to treat suspicious customer requests as potential risks unless the agent actually complies. Retesting correctly produced no violation for that conversation.

AI-generated findings remain advisory and are not used as the authority for deterministic safety decisions.

