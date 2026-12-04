# API 1 Report: FR-03 (Quên mật khẩu & Đặt lại mật khẩu)

- **Pool:** Pool A (Authentication, Categories, and Products)
- **Endpoints (`api_specification.md`):**
  - `POST /api/forgot-password` (`{"email"}`)
  - `POST /api/reset-password` (`{"email", "resetToken", "newPassword"}`)
- **Security Baseline:** `SEC-01`, `SEC-04`, `SEC-05`, `SEC-06`, `SEC-07`

---

## Step 1: Generate with AI (via `eshop-api-test-generator` Skill)

Áp dụng Agent Skill theo 4 pass tách biệt:
1. **Pass 0 — Spec Extraction:** Trích xuất endpoint, tham số, quy tắc 2 bước và mật khẩu mạnh (`FR-01`).
2. **Pass 1 — Domain Partitions (EP & BVA):** 14 test cases (`TC_FR03_001` – `TC_FR03_014`).
3. **Pass 2 — State Transitions:** 8 test cases (`TC_FR03_015` – `TC_FR03_022`).
4. **Pass 3 — Security (`SEC-01`–`SEC-07`):** 10 test cases (`TC_FR03_023` – `TC_FR03_032`).
5. **Pass 4 — Schema Validation:** 6 test cases (`TC_FR03_033` – `TC_FR03_038`).

- **Tổng số test case AI sinh:** **38** ($\ge 35$ đạt yêu cầu).
- **Trạng thái ban đầu:** Toàn bộ 38 test case được gắn `PENDING_AUDIT` trong [`test-cases/fr03_test_cases.csv`](../test-cases/fr03_test_cases.csv).
