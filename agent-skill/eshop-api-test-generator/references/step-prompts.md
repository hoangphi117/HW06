# Step-by-Step Prompt Templates (EShop API Test Generator)

Use these 4 sequential prompts for each chosen FR (`FR-03`, `FR-07`, `FR-17`). Do **not** merge them into a single generic prompt. Replace `{PLACEHOLDERS}` with the exact excerpt from `api_specification.md` and `README.md`.

---

## Pass 0: Spec Extraction

```text
Role: Senior QA Engineer.
Task: Extract a structured API contract for {FR_ID} ({FR_NAME}) from the following EShop specification excerpt. Do NOT generate test cases yet.

Specification excerpt:
{SPEC_EXCERPT}

Output a structured summary containing:
1. Endpoints (Method, Path, Auth/Role requirement)
2. Input Parameters (Location, Name, Type, Required?, Domain Rules)
3. State & Business Rules
4. Expected Response Shapes (Success & Error)
```

---

## Pass 1: Domain Partitions (Equivalence Partitioning & Boundary Value Analysis)

```text
Using the extracted contract for {FR_ID} ({ENDPOINTS}), design API test cases strictly using **Equivalence Partitioning (EP)** and **Boundary Value Analysis (BVA)** for EVERY input parameter.

Include:
- Valid representative partitions
- Invalid formats, wrong data types, null, empty strings, missing required fields
- Numeric/length boundaries (min-1, min, min+1, max-1, max, max+1, <= 0, decimals where integers expected)
- Target: at least 12 distinct test cases.

Output columns:
TC_ID | FR_ID | Endpoint | Technique (Domain Partition) | Title | Preconditions | Input_Payload | Expected_Status | Expected_Behavior | Audit_Status (PENDING_AUDIT)
```

---

## Pass 2: State Transitions

```text
Now focus ONLY on **State Transitions and Lifecycle Rules** for {FR_ID} ({ENDPOINTS}).

Analyze all states and sequences involved (e.g., 2-step token lifecycle, cart item accumulation/emptiness, CRUD resource lifecycle: non-existent -> created -> active -> deleted).
Design test cases covering:
- Valid sequential transitions
- Out-of-order / skipped transitions (e.g., step 2 before step 1)
- Repeating an action on an already transitioned or terminal/deleted resource
- Concurrent or stale-state requests
- Target: at least 7 distinct test cases.

Use the exact same output columns with Technique = "State Transition" and Audit_Status = "PENDING_AUDIT".
```

---

## Pass 3: Security Testing (`SEC-01`–`SEC-07`)

```text
Now focus ONLY on **API Security Testing** for {FR_ID} ({ENDPOINTS}), mapped to EShop security requirements SEC-01 through SEC-07:
- SEC-01: No plaintext password exposure
- SEC-02: Valid JWT required on protected endpoints
- SEC-03: Admin role check (role = 'admin'), not just token presence
- SEC-04: XSS / HTML injection sanitization
- SEC-05: SQL Injection resistance
- SEC-06: Prevent mass assignment / client-side privilege or field tampering
- SEC-07: OTP / reset token entropy, expiration, single-use, and user binding

Design at least 10 security test cases (including missing/malformed/expired JWT, horizontal IDOR, vertical role escalation, SQLi payloads, XSS payloads, and business logic tampering).
Use the exact same output columns with Technique = "Security (SEC-XX)" and Audit_Status = "PENDING_AUDIT".
```

---

## Pass 4: Schema Validation

```text
Now focus ONLY on **Response Schema & Contract Validation** for {FR_ID} ({ENDPOINTS}).

Design at least 6 test cases verifying:
- Exact JSON key names and data types on 2xx responses
- Presence of required fields and absence of sensitive/unexpected fields
- Consistent JSON error schema on 4xx responses (400, 401, 403, 404, 409)
- Content-Type header (`application/json`) and Postman `tv4` / JSON Schema assertion rules.

Use the exact same output columns with Technique = "Schema Validation" and Audit_Status = "PENDING_AUDIT".
```
