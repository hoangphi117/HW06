# API 2 Report: FR-07 (Giỏ hàng — Shopping Cart)

- **Pool:** Pool B (Shopping Cart and Checkout)
- **Endpoints (`api_specification.md`):**
  - `GET /api/cart` *(Header: `Authorization: Bearer <token>`)*
  - `POST /api/cart` *(Header: `Authorization: Bearer <token>`, Body: `{"id", "name", "price", "quantity"}`)*
- **Security Baseline:** `SEC-02`, `SEC-04`, `SEC-05`, `SEC-06`

---

## Step 1: Generate with AI (via `eshop-api-test-generator` Skill)

Áp dụng Agent Skill theo 4 pass tách biệt:
1. **Pass 0 — Spec Extraction:** Trích xuất 2 endpoint được xác thực (`GET /api/cart`, `POST /api/cart`), 4 tham số body (`id`, `name`, `price`, `quantity`), quy tắc gộp số lượng khi thêm trùng sản phẩm và điều kiện bảo mật.
2. **Pass 1 — Domain Partitions (EP & BVA):** 14 test cases (`TC_FR07_001` – `TC_FR07_014`).
3. **Pass 2 — State Transitions:** 8 test cases (`TC_FR07_015` – `TC_FR07_022`).
4. **Pass 3 — Security (`SEC-01`–`SEC-07`):** 10 test cases (`TC_FR07_023` – `TC_FR07_032`).
5. **Pass 4 — Schema Validation:** 6 test cases (`TC_FR07_033` – `TC_FR07_038`).

- **Tổng số test case AI sinh:** **38** ($\ge 35$ đạt yêu cầu).
- **Dữ liệu chi tiết:** [`test-cases/fr07_test_cases.csv`](../test-cases/fr07_test_cases.csv).
