# API 3 Report: FR-17 (Quản lý Mã Giảm Giá — Coupon Management)

- **Pool:** Pool C (Coupons, Orders Management, and Admin)
- **Endpoints (`api_specification.md`):**
  - `GET /api/coupons` _(Header: `Authorization: Bearer <admin_token>`)_
  - `POST /api/admin/coupons` _(Header: `Authorization: Bearer <admin_token>`, Body: `{"code", "type", "discount_value", "min_order_amount", "expired_at", "max_uses_per_user"}`)_
  - `DELETE /api/admin/coupons/:id` _(Header: `Authorization: Bearer <admin_token>`)_
- **Security Baseline:** `SEC-02`, `SEC-03`, `SEC-04`, `SEC-05`, `SEC-06` (`FR-12`)

---

## Step 1: Generate with AI (via `eshop-api-test-generator` Skill)

Áp dụng Agent Skill theo 4 pass tách biệt:

1. **Pass 0 — Spec Extraction:** Trích xuất 3 endpoint quản trị (`GET /api/coupons`, `POST /api/admin/coupons`, `DELETE /api/admin/coupons/:id`), 6 tham số body (`code`, `type`, `discount_value`, `min_order_amount`, `expired_at`, `max_uses_per_user`), quy tắc phân quyền Admin (`FR-12` / `SEC-03`) và vòng đời CRUD mã giảm giá.
2. **Pass 1 — Domain Partitions (EP & BVA):** 14 test cases (`TC_FR17_001` – `TC_FR17_014`).
3. **Pass 2 — State Transitions:** 8 test cases (`TC_FR17_015` – `TC_FR17_022`).
4. **Pass 3 — Security (`SEC-01`–`SEC-07`):** 10 test cases (`TC_FR17_023` – `TC_FR17_032`).
5. **Pass 4 — Schema Validation:** 6 test cases (`TC_FR17_033` – `TC_FR17_038`).

- **Tổng số test case AI sinh:** **38** ($\ge 35$ đạt yêu cầu).
- **Dữ liệu chi tiết:** [`test-cases/fr17_test_cases.csv`](../test-cases/fr17_test_cases.csv).
