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
---

## Step 2: Human Audit & Corrections

Sau khi rà soát thủ công toàn bộ 38 test case AI sinh ra đối chiếu với `api_specification.md` (Mục 5.2, 6.4) và `README.md` (`FR-12`, `FR-17`):

| Nhãn Audit     | Số lượng | Tỷ lệ | Các TC_ID tiêu biểu & Lý do xử lý |
| :------------- | :------: | :---: | :---------------------------------- |
| **VALID**      |  **30**  | 78.9% | `TC_FR17_003–013`, `015–017`, `019–021`, `023–029`, `031`, `033–037` — đúng đặc tả, phủ phân hoạch biên 6 trường coupon, phân quyền Admin (`SEC-03`), và schema response. |
| **INCOMPLETE** |  **6**   | 15.8% | `001`, `002`, `014`, `030`, `032`, `038` — `001` & `002` giả định cứng HTTP `201` trong khi EShop trả `200 OK` (`{"message":"Coupon created","id":...}`); `014`, `030`, `032` thiếu bước hậu kiểm `GET /api/coupons` xác nhận DB không bị hỏng/ghi đè `id=999`; `038` thiếu kiểm tra `Content-Type` và rò rỉ `SQLITE_ERROR`/`node_modules`. Đã sửa bổ sung đầy đủ. |
| **INVALID**    |  **2**   | 5.3% | - `TC_FR17_018`: AI tự suy diễn endpoint `PUT /api/admin/coupons/:id` (cập nhật mã) theo mẫu CRUD thông thường, trong khi `api_specification.md` Mục 6.4 & `FR-17` chỉ có Thêm/Xem/Xóa (không có Sửa). Đã sửa thành test tạo lại đúng `code` sau khi `DELETE`.<br>- `TC_FR17_022`: AI gọi sang `POST /api/apply-coupon` (`FR-09`) với `user_id=2` cố định chưa cô lập ngữ cảnh. Đã sửa thành test khép kín vòng đời `POST -> GET -> DELETE -> GET` của `FR-17`. |
