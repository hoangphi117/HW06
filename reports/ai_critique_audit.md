# AI Critique & AI Audit Report (HW06 – API Testing)

> **Mandatory Declaration (Section 9):**
> _"I use AI tools for the following tasks,"_
>
> - Designing and structuring the reusable Agent Skill (`eshop-api-test-generator`) and pseudocode.
> - Multi-step specification extraction and test case generation (`Pass 0`–`Pass 4`) for `FR-03`, `FR-07`, and `FR-17`.
> - Assisting with Postman Collection JSON / Newman script scaffolding and CI/CD YAML drafting.
>   _(All AI outputs were strictly audited, corrected, extended with manual security/state cases, and executed locally against `http://localhost:3000` by student `23120320`.)_

---

## Part 1: AI Critique (200–300 words, Mandatory)

Applying our custom four-pass `eshop-api-test-generator` Agent Skill significantly accelerated baseline API test design, systematically producing 114 structured test cases across `FR-03`, `FR-07`, and `FR-17` (38 per feature) covering Equivalence Partitioning, Boundary Value Analysis, State Transitions, `SEC-01`–`SEC-07`, and JSON schemas. However, strict human auditing revealed critical weaknesses showing that AI outputs cannot be trusted blindly without verification against exact backend specifications.

First, AI suffered from specification hallucinations and REST convention assumptions. Across the 114 AI-generated cases, human review flagged 7 INVALID (6.1%) and 20 INCOMPLETE (17.5%) cases. Notable hallucinations included inventing a UI-implied `confirmPassword` field (`TC_FR03_014`), a nonexistent `DELETE /api/cart/1` route (`TC_FR07_019`), and a fabricated `PUT /api/admin/coupons/:id` endpoint (`TC_FR17_018`). AI also misclassified `POST /api/reset-password` as requiring JWT auth (`TC_FR03_031`), assumed strict HTTP `201` on coupon creation instead of `200`, and referenced cross-feature endpoints without setup preconditions (`TC_FR07_020`, `TC_FR17_022`). Furthermore, 20 incomplete cases lacked post-action state verification (`GET /api/cart` or `GET /api/coupons`) or stack-trace leak assertions.

Second, AI exhibited blind spots on chained security flaws and non-trivial domain boundaries, necessitating 18 manual test cases (6 per API). AI missed exploiting public `resetToken` exposure on `admin@eshop.com` (`BUG-FR03-01`), chained plaintext password verification via `GET /api/users/me` (`BUG-FR03-02`), cross-FR cart price tampering persisting `total_amount: 1` into `GET /api/orders/:id` (`BUG-FR07-01`), Stored XSS across `POST -> GET` (`BUG-FR07-02`, `BUG-FR17-03`), JavaScript truthy coercion (`quantity: true`), impossible calendar dates (`2025-02-30`), and combined JWT-plus-body role escalation (`TC_FR17_044`). Overall, AI excels at breadth, while human auditing remains essential for contract accuracy and adversarial security depth.

---

## Part 2: AI Audit Report (Interaction Log)

### Interaction #1 — Stage 1: Agent Skill Design & Pseudocode

- **AI Tool:** Antigravity AI Assistant
- **Date & Time:** 2026-12-04 15:25 (+07:00)
- **Task / Pass:** Design `eshop-api-test-generator` SKILL.md, step prompt templates, and Python/Markdown pseudocode
- **Prompt:**
  > Bắt đầu ngay giai đoạn 1 đi (Thiết kế Agent Skill theo `PLAN.md` để áp dụng cho `FR-03`, `FR-07`, `FR-17`).
- **AI Output:**
  > Generated `agent-skill/eshop-api-test-generator/SKILL.md`, `references/step-prompts.md`, `references/ai-audit-template.md`, `pseudocode.md`, `pseudocode.py`, and diagram guidelines in `agent-skill/README.md`.
- **Human Review Action:** Verified `pseudocode.py` syntax via `py_compile`, self-drew `agent-skill/diagram.png` on Draw.io based on Mermaid layout reference, and committed Stage 1 (`b6b3089`).

---

### Interaction #2 — FR-03 Pass 0: Spec Extraction

- **AI Tool:** Antigravity AI Assistant (executing `eshop-api-test-generator`)
- **Date & Time:** 2026-12-04 16:35 (+07:00)
- **Task / Pass:** FR-03 Pass 0 — Spec Extraction
- **Prompt:**
  > Role: Senior QA Engineer. Task: Extract a structured API contract for FR-03 (Quên mật khẩu & Đặt lại mật khẩu) from the EShop `api_specification.md` and `README.md` excerpt. Do NOT generate test cases yet. Output: Endpoints, Input Parameters, State & Business Rules, Expected Response Shapes.
- **AI Output:**
  > Extracted 2 public endpoints (`POST /api/forgot-password`, `POST /api/reset-password`), parameters (`email`, `resetToken`, `newPassword`, plus UI-mentioned `confirmPassword`), 2-step OTP rules (6-digit numeric OTP, email binding, password strength from FR-01), and security constraints (`SEC-01`, `SEC-04`, `SEC-05`, `SEC-07`).
- **Human Review Action:** Confirmed extracted endpoints match `api_specification.md`; noted potential discrepancy between UI `confirmPassword` in `README.md` and backend JSON schema in `api_specification.md` for Step 2 Audit.

---

### Interaction #3 — FR-03 Pass 1: Domain Partitions (EP & BVA)

- **AI Tool:** Antigravity AI Assistant (executing `eshop-api-test-generator`)
- **Date & Time:** 2026-12-04 16:36 (+07:00)
- **Task / Pass:** FR-03 Pass 1 — Domain Partitions (`>= 12` TCs)
- **Prompt:**
  > Using the extracted contract for FR-03 (`POST /api/forgot-password`, `POST /api/reset-password`), design API test cases strictly using Equivalence Partitioning (EP) and Boundary Value Analysis (BVA) for EVERY input parameter (`email`, `resetToken`, `newPassword`, `confirmPassword`). Include valid partitions, invalid formats, wrong types, null/empty/missing fields, and length/character boundaries. Target: at least 12 distinct test cases.
- **AI Output:**
  > Generated 14 test cases (`TC_FR03_001` – `TC_FR03_014`) covering `email` format/null/missing/whitespace, `resetToken` 5/6/7 digits & non-numeric, and `newPassword` length (7/8 chars) and complexity (missing uppercase/digit/special char) plus `confirmPassword` mismatch.
- **Human Review Action:** Saved with `Audit_Status = PENDING_AUDIT` in `test-cases/fr03_test_cases.csv` for Step 2 Audit.

---

### Interaction #4 — FR-03 Pass 2: State Transitions

- **AI Tool:** Antigravity AI Assistant (executing `eshop-api-test-generator`)
- **Date & Time:** 2026-12-04 16:37 (+07:00)
- **Task / Pass:** FR-03 Pass 2 — State Transitions (`>= 7` TCs)
- **Prompt:**
  > Now focus ONLY on State Transitions and Lifecycle Rules for FR-03 (`POST /api/forgot-password` -> `POST /api/reset-password`). Cover valid sequential 2-step reset, out-of-order reset without requesting OTP, reusing an already-consumed OTP, using an expired OTP, and multiple consecutive forgot-password requests. Target: at least 7 distinct test cases.
- **AI Output:**
  > Generated 8 test cases (`TC_FR03_015` – `TC_FR03_022`) covering happy-path 2-step flow, step-2-before-step-1, single-use OTP replay, expired OTP, stale OTP after second request, and post-reset login state verification.
- **Human Review Action:** Saved with `Audit_Status = PENDING_AUDIT` for Step 2 Audit.

---

### Interaction #5 — FR-03 Pass 3: Security Testing (`SEC-01`–`SEC-07`)

- **AI Tool:** Antigravity AI Assistant (executing `eshop-api-test-generator`)
- **Date & Time:** 2026-12-04 16:38 (+07:00)
- **Task / Pass:** FR-03 Pass 3 — Security Testing (`>= 10` TCs)
- **Prompt:**
  > Now focus ONLY on API Security Testing for FR-03 mapped to EShop security requirements SEC-01..SEC-07 (plaintext password leak, auth/JWT check, XSS/HTML injection, SQL injection, mass assignment, OTP entropy/expiration/user-binding). Design at least 10 security test cases.
- **AI Output:**
  > Generated 10 test cases (`TC_FR03_023` – `TC_FR03_032`) covering SQL injection in `email` and `resetToken`, XSS payloads, mass assignment (`role: "admin"` in reset body), plaintext password check via login/profile, cross-email OTP usage, email enumeration, and OTP brute-force/predictability.
- **Human Review Action:** Saved with `Audit_Status = PENDING_AUDIT` for Step 2 Audit.

---

### Interaction #6 — FR-03 Pass 4: Schema Validation

- **AI Tool:** Antigravity AI Assistant (executing `eshop-api-test-generator`)
- **Date & Time:** 2026-12-04 16:39 (+07:00)
- **Task / Pass:** FR-03 Pass 4 — Schema Validation (`>= 6` TCs)
- **Prompt:**
  > Now focus ONLY on Response Schema & Contract Validation for FR-03. Design at least 6 test cases verifying exact JSON key names, types (`message`, `resetToken`), Content-Type `application/json`, absence of leaked password hashes, and 4xx error JSON consistency.
- **AI Output:**
  > Generated 6 test cases (`TC_FR03_033` – `TC_FR03_038`) bringing the AI-generated draft total to 38 test cases (`>= 35` threshold met).
- **Human Review Action:** Saved with `Audit_Status = PENDING_AUDIT` for Step 2 Audit.

---

### Interaction #7 — FR-07 Pass 0: Spec Extraction

- **AI Tool:** Antigravity AI Assistant (executing `eshop-api-test-generator`)
- **Date & Time:** 2026-12-04 20:59 (+07:00)
- **Task / Pass:** FR-07 Pass 0 — Spec Extraction
- **Prompt:**
  > Role: Senior QA Engineer. Task: Extract a structured API contract for FR-07 (Shopping Cart) from the EShop `api_specification.md` (Section 4.1–4.2) and `README.md` excerpt. Do NOT generate test cases yet. Output: Endpoints, Input Parameters, State & Business Rules, Expected Response Shapes.
- **AI Output:**
  > Extracted authenticated endpoints `GET /api/cart` and `POST /api/cart` (`Authorization: Bearer <token>`), JSON body parameters (`id`, `name`, `price`, `quantity`), cart accumulation rules (same product merges quantity), positive integer `quantity >= 1`, and security rules (`SEC-02`, `SEC-04`, `SEC-05`, `SEC-06`).
- **Human Review Action:** Confirmed `GET /api/cart` and `POST /api/cart` in `api_specification.md`; flagged potential hallucination risk where UI `README.md` mentions deleting cart items while `api_specification.md` defines no `DELETE /api/cart/:id` route.

---

### Interaction #8 — FR-07 Pass 1: Domain Partitions (EP & BVA)

- **AI Tool:** Antigravity AI Assistant (executing `eshop-api-test-generator`)
- **Date & Time:** 2026-12-04 21:00 (+07:00)
- **Task / Pass:** FR-07 Pass 1 — Domain Partitions (`>= 12` TCs)
- **Prompt:**
  > Using the extracted contract for FR-07 (`GET /api/cart`, `POST /api/cart`), design API test cases strictly using Equivalence Partitioning (EP) and Boundary Value Analysis (BVA) for EVERY parameter (`id`, `name`, `price`, `quantity`). Include valid partitions, <= 0 boundaries, decimal quantities, missing/null/empty fields, and wrong types. Target: at least 12 distinct test cases.
- **AI Output:**
  > Generated 14 test cases (`TC_FR07_001` – `TC_FR07_014`) covering valid add-to-cart, `quantity = 1` (min), `quantity = 0` (min-1), `quantity = -1`, `quantity = 1.5` (float), `price = 0`, `price = -10000`, non-existent product `id`, missing fields, `null` values, and wrong types.
- **Human Review Action:** Saved with `Audit_Status = PENDING_AUDIT` in `test-cases/fr07_test_cases.csv` for Step 2 Audit.

---

### Interaction #9 — FR-07 Pass 2: State Transitions

- **AI Tool:** Antigravity AI Assistant (executing `eshop-api-test-generator`)
- **Date & Time:** 2026-12-04 21:01 (+07:00)
- **Task / Pass:** FR-07 Pass 2 — State Transitions (`>= 7` TCs)
- **Prompt:**
  > Now focus ONLY on State Transitions and Lifecycle Rules for FR-07 (`GET /api/cart`, `POST /api/cart`). Cover initial empty cart, empty -> populated, adding duplicate product IDs (quantity merge), adding distinct product IDs, removing item, and post-checkout cart clearance. Target: at least 7 distinct test cases.
- **AI Output:**
  > Generated 8 test cases (`TC_FR07_015` – `TC_FR07_022`) covering empty cart state, first add, duplicate product quantity merge, multiple items, item removal, and post-checkout empty state.
- **Human Review Action:** Saved with `Audit_Status = PENDING_AUDIT` for Step 2 Audit.

---

### Interaction #10 — FR-07 Pass 3: Security Testing (`SEC-01`–`SEC-07`)

- **AI Tool:** Antigravity AI Assistant (executing `eshop-api-test-generator`)
- **Date & Time:** 2026-12-04 21:02 (+07:00)
- **Task / Pass:** FR-07 Pass 3 — Security Testing (`>= 10` TCs)
- **Prompt:**
  > Now focus ONLY on API Security Testing for FR-07 mapped to EShop security requirements SEC-01..SEC-07 (missing/invalid/expired JWT, cross-user cart isolation/IDOR, client-side price tampering, SQLi in id/name, XSS in name, mass assignment of user_id). Design at least 10 security test cases.
- **AI Output:**
  > Generated 10 test cases (`TC_FR07_023` – `TC_FR07_032`) covering missing/malformed/expired JWT on GET and POST, cross-user cart isolation, price tampering (`price: 1` or `price: -50000`), `user_id` injection, SQLi, and XSS payload in product name.
- **Human Review Action:** Saved with `Audit_Status = PENDING_AUDIT` for Step 2 Audit.

---

### Interaction #11 — FR-07 Pass 4: Schema Validation

- **AI Tool:** Antigravity AI Assistant (executing `eshop-api-test-generator`)
- **Date & Time:** 2026-12-04 21:03 (+07:00)
- **Task / Pass:** FR-07 Pass 4 — Schema Validation (`>= 6` TCs)
- **Prompt:**
  > Now focus ONLY on Response Schema & Contract Validation for FR-07 (`GET /api/cart`, `POST /api/cart`). Design at least 6 test cases verifying `Content-Type: application/json`, array/item property types (`id`, `name`, `price`, `quantity`), error response shapes on 400/401, and absence of sensitive fields.
- **AI Output:**
  > Generated 6 test cases (`TC_FR07_033` – `TC_FR07_038`), reaching 38 AI-generated test cases (`>= 35` threshold met).
- **Human Review Action:** Saved with `Audit_Status = PENDING_AUDIT` for Step 2 Audit.

---

### Interaction #12 — FR-17 Pass 0: Spec Extraction

- **AI Tool:** Antigravity AI Assistant (executing `eshop-api-test-generator`)
- **Date & Time:** 2026-12-04 21:36 (+07:00)
- **Task / Pass:** FR-17 Pass 0 — Spec Extraction
- **Prompt:**
  > Role: Senior QA Engineer. Task: Extract a structured API contract for FR-17 (Coupon Management) from EShop `api_specification.md` (Sections 5.2 & 6.4) and `README.md` (`FR-12`, `FR-17`). Do NOT generate test cases yet. Output: Endpoints, Input Parameters, State & Business Rules, Expected Response Shapes.
- **AI Output:**
  > Extracted 3 Admin endpoints (`GET /api/coupons`, `POST /api/admin/coupons`, `DELETE /api/admin/coupons/:id`), 6 required fields (`code` unique string, `type` percent/fixed, `discount_value > 0`, `min_order_amount >= 0`, `expired_at` date, `max_uses_per_user >= 1`), Admin RBAC constraint (`FR-12` / `SEC-03`), and CRUD lifecycle states.
- **Human Review Action:** Confirmed 3 endpoints match `api_specification.md`; noted `GET /api/coupons` has no `/admin/` prefix so RBAC enforcement (`SEC-03`) must be strictly audited.

---

### Interaction #13 — FR-17 Pass 1: Domain Partitions (EP & BVA)

- **AI Tool:** Antigravity AI Assistant (executing `eshop-api-test-generator`)
- **Date & Time:** 2026-12-04 21:36 (+07:00)
- **Task / Pass:** FR-17 Pass 1 — Domain Partitions (`>= 12` TCs)
- **Prompt:**
  > Using the extracted contract for FR-17 (`GET /api/coupons`, `POST /api/admin/coupons`, `DELETE /api/admin/coupons/:id`), design API test cases strictly using Equivalence Partitioning (EP) and Boundary Value Analysis (BVA) for EVERY parameter (`code`, `type`, `discount_value`, `min_order_amount`, `expired_at`, `max_uses_per_user`, path `:id`). Target: at least 12 distinct test cases.
- **AI Output:**
  > Generated 14 test cases (`TC_FR17_001` – `TC_FR17_014`) covering valid `percent`/`fixed` boundaries, empty `code`, invalid `type`, `discount_value <= 0`, string `discount_value`, negative `min_order_amount`, `max_uses_per_user = 0` and `1.5`, malformed `expired_at`, empty `{}` body, `null` fields, and non-numeric DELETE `:id`.
- **Human Review Action:** Saved with `Audit_Status = PENDING_AUDIT` in `test-cases/fr17_test_cases.csv` for Step 2 Audit.

---

### Interaction #14 — FR-17 Pass 2: State Transitions

- **AI Tool:** Antigravity AI Assistant (executing `eshop-api-test-generator`)
- **Date & Time:** 2026-12-04 21:36 (+07:00)
- **Task / Pass:** FR-17 Pass 2 — State Transitions (`>= 7` TCs)
- **Prompt:**
  > Now focus ONLY on State Transitions and Lifecycle Rules for FR-17 (`GET /api/coupons`, `POST /api/admin/coupons`, `DELETE /api/admin/coupons/:id`). Cover initial list, create -> list, duplicate `code`, delete -> absent from list, double-delete, deleting non-existent ID, and coupon usability before deletion. Target: at least 7 distinct test cases.
- **AI Output:**
  > Generated 8 test cases (`TC_FR17_015` – `TC_FR17_022`) covering initial list, create-to-list transition, duplicate code conflict, update transition, delete-to-absent transition, double-delete (`404`), non-existent delete (`404`), and apply-coupon verification.
- **Human Review Action:** Saved with `Audit_Status = PENDING_AUDIT`; flagged `TC_FR17_018` (`PUT /api/admin/coupons/:id`) for Step 2 verification against `api_specification.md`.

---

### Interaction #15 — FR-17 Pass 3: Security Testing (`SEC-01`–`SEC-07`)

- **AI Tool:** Antigravity AI Assistant (executing `eshop-api-test-generator`)
- **Date & Time:** 2026-12-04 21:36 (+07:00)
- **Task / Pass:** FR-17 Pass 3 — Security Testing (`>= 10` TCs)
- **Prompt:**
  > Now focus ONLY on API Security Testing for FR-17 mapped to EShop security requirements SEC-01..SEC-07 (missing/forged JWT, vertical role escalation with normal user JWT across all 3 endpoints, SQLi in `code`, XSS in `code`, mass assignment of `id`). Design at least 10 security test cases.
- **AI Output:**
  > Generated 10 test cases (`TC_FR17_023` – `TC_FR17_032`) covering unauthenticated `401` on all 3 endpoints, role escalation `403` with normal user JWT on all 3 endpoints, forged admin JWT, SQLi, XSS, and mass assignment of `id`.
- **Human Review Action:** Saved with `Audit_Status = PENDING_AUDIT` for Step 2 Audit.

---

### Interaction #16 — FR-17 Pass 4: Schema Validation

- **AI Tool:** Antigravity AI Assistant (executing `eshop-api-test-generator`)
- **Date & Time:** 2026-12-04 21:36 (+07:00)
- **Task / Pass:** FR-17 Pass 4 — Schema Validation (`>= 6` TCs)
- **Prompt:**
  > Now focus ONLY on Response Schema & Contract Validation for FR-17. Design at least 6 test cases verifying `Content-Type: application/json`, array/object schema fields and data types, 2xx CRUD confirmation JSON shapes, 401/403 JSON errors, and absence of stack traces on 400 errors.
- **AI Output:**
  > Generated 6 test cases (`TC_FR17_033` – `TC_FR17_038`), bringing the AI-generated draft total to 38 test cases (`>= 35` threshold met).
- **Human Review Action:** Saved with `Audit_Status = PENDING_AUDIT` for Step 2 Audit.
