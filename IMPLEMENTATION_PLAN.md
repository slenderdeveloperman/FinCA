# FinCA implementation sequence

This sequence turns the current scaffold into one safe, testable vertical slice.

## 1. Routing foundation (current branch)

- Keep routing dependency-free and deterministic.
- Return evidence and an ambiguity flag.
- Cover specialist terms, punctuation, false substring matches, empty input, and cross-domain queries.

## 2. API contract (current branch)

- Add typed request/response models and a `POST /query` endpoint. **Complete.**
- Expose routing evidence and require clarification for ambiguous requests. **Complete.**
- Add readiness checks distinct from the liveness endpoint.
- Test with mocked agents only; no network calls. **Contract tests complete.**

## 3. Tax vertical slice

- Add assessment-year and taxpayer-context schemas.
- Build deterministic calculations for supported cases.
- Add source-versioned retrieval with citations and explicit unsupported-case handling.
- Add golden tests for calculations, retrieval evidence, and refusal/escalation behavior.

## 4. Persistence and security

- Add authentication, tenant isolation, encrypted sensitive fields, audit events, and retention/deletion controls.
- Add PostgreSQL models and migrations only after the API contract is stable.

## 5. GST and document workflows

- Add invoice schemas, validation, reconciliation, and document ingestion.
- Keep filing actions behind explicit user confirmation and a reviewable audit trail.

## 6. Audit, compliance, and advisory

- Add each as a separately tested capability with defined data contracts and evidence requirements.
- Do not expose production financial recommendations until domain evaluation and safety review pass.

## 7. Release engineering

- Add packaging, dependency lock/hashes, CI, lint/type checks, integration tests, and deployment configuration.
- Update README claims to match shipped functionality.
