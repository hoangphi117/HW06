# AI Critique & AI Audit Report (HW06 – API Testing)

> **Mandatory Declaration (Section 9):**
> *"I use AI tools for the following tasks,"*
> - Designing and structuring the reusable Agent Skill (`eshop-api-test-generator`) and pseudocode.
> - Multi-step specification extraction and test case generation (`Pass 0`–`Pass 4`) for `FR-03`, `FR-07`, and `FR-17`.
> - Assisting with Postman Collection JSON / Newman script scaffolding and CI/CD YAML drafting.
> *(All AI outputs were strictly audited, corrected, extended with manual security/state cases, and executed locally against `http://localhost:3000` by student `23120320`.)*

---

## Part 1: AI Critique (200–300 words, Mandatory)

> *[Sẽ được hoàn thiện ở Giai đoạn 6 sau khi hoàn tất cả 3 API để phản ánh đầy đủ kết quả kiểm thử thực tế, đảm bảo đúng giới hạn 200–300 từ.]*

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
- **AI Tool:** Antigravity AI Assistant (executing eshop-api-test-generator)
- **Date & Time:** 2026-12-04 20:59 (+07:00)
- **Task / Pass:** FR-07 Pass 0 — Spec Extraction
- **Prompt:**
  > Role: Senior QA Engineer. Task: Extract a structured API contract for FR-07 (Shopping Cart) from the EShop pi_specification.md (Section 4.1–4.2) and README.md excerpt. Do NOT generate test cases yet. Output: Endpoints, Input Parameters, State & Business Rules, Expected Response Shapes.
- **AI Output:**
  > Extracted authenticated endpoints GET /api/cart and POST /api/cart (Authorization: Bearer <token>), JSON body parameters (id, 
ame, price, quantity), cart accumulation rules (same product merges quantity), positive integer quantity (>= 1), and security rules (SEC-02, SEC-04, SEC-05, SEC-06).
- **Human Review Action:** Confirmed GET /api/cart and POST /api/cart in pi_specification.md; flagged potential hallucination risk where UI README mentions deleting cart items while pi_specification.md defines no DELETE /api/cart/:id route.

---

### Interaction #8 — FR-07 Pass 1: Domain Partitions (EP & BVA)
- **AI Tool:** Antigravity AI Assistant (executing eshop-api-test-generator)
- **Date & Time:** 2026-12-04 21:00 (+07:00)
- **Task / Pass:** FR-07 Pass 1 — Domain Partitions (>= 12 TCs)
- **Prompt:**
  > Using the extracted contract for FR-07 (GET /api/cart, POST /api/cart), design API test cases strictly using Equivalence Partitioning (EP) and Boundary Value Analysis (BVA) for EVERY parameter (id, 
ame, price, quantity). Include valid partitions, <= 0 boundaries, decimal quantities, missing/null/empty fields, and wrong types. Target: at least 12 distinct test cases.
- **AI Output:**
  > Generated 14 test cases (TC_FR07_001 – TC_FR07_014) covering valid add-to-cart, quantity = 1 (min), quantity = 0 (min-1), quantity = -1, quantity = 1.5 (float), price = 0, price = -10000, non-existent product id, missing fields, null values, and wrong types.
- **Human Review Action:** Saved with Audit_Status = PENDING_AUDIT in 	est-cases/fr07_test_cases.csv for Step 2 Audit.

---

### Interaction #9 — FR-07 Pass 2: State Transitions
- **AI Tool:** Antigravity AI Assistant (executing eshop-api-test-generator)
- **Date & Time:** 2026-12-04 21:01 (+07:00)
- **Task / Pass:** FR-07 Pass 2 — State Transitions (>= 7 TCs)
- **Prompt:**
  > Now focus ONLY on State Transitions and Lifecycle Rules for FR-07 (GET /api/cart, POST /api/cart). Cover initial empty cart, empty -> populated, adding duplicate product IDs (quantity merge), adding distinct product IDs, removing item, and post-checkout cart clearance. Target: at least 7 distinct test cases.
- **AI Output:**
  > Generated 8 test cases (TC_FR07_015 – TC_FR07_022) covering empty cart state, first add, duplicate product quantity merge, multiple items, item removal, and post-checkout empty state.
- **Human Review Action:** Saved with Audit_Status = PENDING_AUDIT for Step 2 Audit.

---

### Interaction #10 — FR-07 Pass 3: Security Testing (SEC-01–SEC-07)
- **AI Tool:** Antigravity AI Assistant (executing eshop-api-test-generator)
- **Date & Time:** 2026-12-04 21:02 (+07:00)
- **Task / Pass:** FR-07 Pass 3 — Security Testing (>= 10 TCs)
- **Prompt:**
  > Now focus ONLY on API Security Testing for FR-07 mapped to EShop security requirements SEC-01..SEC-07 (missing/invalid/expired JWT, cross-user cart isolation/IDOR, client-side price tampering, SQLi in id/name, XSS in name, mass assignment of user_id). Design at least 10 security test cases.
- **AI Output:**
  > Generated 10 test cases (TC_FR07_023 – TC_FR07_032) covering missing/malformed/expired JWT on GET and POST, cross-user cart isolation, price tampering (price: 1 or price: -50000), user_id injection, SQLi, and XSS payload in product 
ame.
- **Human Review Action:** Saved with Audit_Status = PENDING_AUDIT for Step 2 Audit.

---

### Interaction #11 — FR-07 Pass 4: Schema Validation
- **AI Tool:** Antigravity AI Assistant (executing eshop-api-test-generator)
- **Date & Time:** 2026-12-04 21:03 (+07:00)
- **Task / Pass:** FR-07 Pass 4 — Schema Validation (>= 6 TCs)
- **Prompt:**
  > Now focus ONLY on Response Schema & Contract Validation for FR-07 (GET /api/cart, POST /api/cart). Design at least 6 test cases verifying Content-Type pplication/json, array/item property types (id, 
ame, price, quantity), error response shapes on 400/401, and absence of sensitive fields.
- **AI Output:**
  > Generated 6 test cases (TC_FR07_033 – TC_FR07_038), reaching 38 AI-generated test cases (>= 35 threshold met).
- **Human Review Action:** Saved with Audit_Status = PENDING_AUDIT for Step 2 Audit.
