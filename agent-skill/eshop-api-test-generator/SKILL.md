---
name: eshop-api-test-generator
description: Use when generating, auditing, or exporting step-by-step API test cases from the EShop API specification for HW06 backend endpoints.
metadata:
  category: testing
  triggers: api-testing, eshop-sut, test-generation, newman, postman, hw06
---

# EShop AI-Driven API Test Generator

Generate disciplined, multi-technique backend API test suites (>= 35 test cases per API) from an API specification using a 4-pass iterative workflow instead of a single generic prompt.

## When to Use

- Generating API test cases for a specific Functional Requirement (`FR-XX`) from `api_specification.md`
- Ensuring systematic coverage across Domain Partitions, State Transitions, Security (`SEC-01`–`SEC-07`), and Schema Validation
- Preparing structured test cases for Human Audit (`VALID` / `INVALID` / `INCOMPLETE`), Excel export, and Postman + Newman execution
- Recording reproducible AI Audit Log entries for every generation step

## Core Rules (Non-Negotiable)

1. **Never one-shot:** Execute the 4 test design passes sequentially per endpoint/FR as guided step-by-step by the user. Never collapse all techniques into a single generic prompt.
2. **Minimum volume & balance:** Target `>= 35` test cases per FR across all 4 passes (recommended baseline: ~12 Domain Partition, ~7 State Transition, ~10 Security, ~6 Schema Validation).
3. **Human-in-the-loop gate:** Mark every generated test case as `PENDING_AUDIT` until a human reviewer labels it `VALID`, `INVALID`, or `INCOMPLETE` and appends `>= 5` manual extension cases.
4. **SUT isolation & traceability:** Include `X-Student-Id: {{studentId}}` requirement in Postman execution metadata and point `baseUrl` to `http://localhost:3000` (or `127.0.0.1:3000`).
5. **Manual audit readiness:** Keep every pass response clearly separated and structured so the user can manually record prompts and outputs into the AI Audit Report after the session.

## Workflow

```text
[API Spec + FR_ID + SEC-01..07]
       │
       ▼
Step 1: Spec Extraction (Endpoints, Params, Auth, States, Schema)
       │
       ▼
Step 2: Iterative 4-Pass Generation (Non-Generic Prompts)
  ├─ Pass 1: Domain Partitions (EP & BVA per parameter)
  ├─ Pass 2: State Transitions (Valid, invalid, out-of-order, repeat)
  ├─ Pass 3: Security (SEC-01..SEC-07, IDOR, RBAC, SQLi, OTP/Price tamper)
  └─ Pass 4: Schema Validation (Status codes, types, required fields, extra leaks)
       │
       ▼
Step 3: Deduplication & Minimum Count Gate (count >= 35?)
  └─ If < 35 → expand boundary & negative partitions
       │
       ▼
Step 4: Export & Handoff
  ├─ Structured Test Table (CSV/Excel-ready + Postman Assertion hints)
  └─ Human Audit Gate (`PENDING_AUDIT` + manual AI Audit Log)
```

### Step 1: Extract Target API Contract

From `api_specification.md` and EShop requirements (`FR-XX`, `SEC-01`–`SEC-07`), extract:
- Endpoint method(s) and URI(s)
- Authentication & Role constraints (`public`, `user` JWT, `admin` JWT)
- Every input field (path, query, header, JSON body) with type and domain rules
- Preconditions and state machine rules (e.g., 2-step OTP reset, cart lifecycle, CRUD existence, order state transitions)
- Expected success/error HTTP status codes and JSON response shapes

### Step 2: Run the 4 Generation Passes Sequentially

Run **one pass at a time** according to the user's step-by-step prompts (wait for or follow each pass cleanly rather than merging all techniques):

1. **Pass 1 — Domain Partitions (EP + BVA):**
   - For every parameter, generate valid equivalence classes, invalid classes, boundary values (`min-1`, `min`, `min+1`, `max-1`, `max`, `max+1`), null/missing fields, empty strings, and wrong data types.
2. **Pass 2 — State Transitions:**
   - Cover initial state, valid forward transitions, invalid backward/skipped transitions, duplicate/idempotent requests, and post-terminal-state operations.
3. **Pass 3 — Security (`SEC-01`–`SEC-07`):**
   - Map applicable threats: unauthenticated access (`SEC-02`), role escalation (`SEC-03`), XSS/HTML injection (`SEC-04`), SQL injection (`SEC-05`), mass assignment (`SEC-06`), weak/reused/cross-user OTP (`SEC-07`), IDOR, and client-side tampering.
4. **Pass 4 — Schema Validation:**
   - Verify exact JSON property names, data types, required keys, absence of sensitive fields (e.g., `password`, leaked secrets), and error response structure.

### Step 3: Enforce Quality & Coverage Gate

Before finalizing the generated draft:
- Verify total test cases `>= 35` for the selected FR.
- Remove duplicate scenarios across passes.
- Ensure every test case contains all required output columns:
  `TC_ID | FR_ID | Endpoint | Technique | Title | Preconditions | Input_Payload | Expected_Status | Expected_Schema_Or_Behavior | Audit_Status | Audit_Notes`

### Step 4: Handoff to Human Review & Manual Audit

1. Keep each pass output well-structured so the user can manually record the prompt and output into the AI Audit Report.
2. Hand off the generated table to the human reviewer for:
   - **Audit:** Label each case `VALID` / `INVALID` / `INCOMPLETE` with reasoning and fix defects.
   - **Extend:** Write `>= 5` additional edge/security/state cases missed by AI and document *why* AI missed them.
   - **Execute:** Run in Postman + Newman with `X-Student-Id` header pre-request script.

## Common Mistakes to Avoid

- Issuing a single prompt like *"Generate 35 API test cases for FR-03"* (violates the AI-First step-by-step principle).
- Accepting AI's assumed HTTP status codes (e.g., `200` vs `201` vs `400` vs `401` vs `403`) without checking the actual SUT behavior during Human Audit.
- Forgetting to include negative schema checks (such as ensuring `password` hash or internal tokens are not leaked in JSON responses).
- Removing `PENDING_AUDIT` status before human review.
