# API 2 Report: FR-07 (Giỏ hàng — Shopping Cart)

- **Pool:** Pool B (Shopping Cart and Checkout)
- **Endpoints (`api_specification.md`):**
  - `GET /api/cart` _(Header: `Authorization: Bearer <token>`)_
  - `POST /api/cart` _(Header: `Authorization: Bearer <token>`, Body: `{"id", "name", "price", "quantity"}`)_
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

---

## Step 2: Human Audit & Corrections

Sau khi rà soát thủ công toàn bộ 38 test case AI sinh ra đối chiếu với `api_specification.md` và `README.md`:

| Nhãn Audit     | Số lượng | Tỷ lệ | Các TC_ID tiêu biểu & Lý do xử lý                                                                                                                                                                                                                                                                                                                                                                                     |
| :------------- | :------: | :---: | :-------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **VALID**      |  **30**  | 78.9% | `TC_FR07_001–013`, `015–018`, `021–026`, `029`, `031–033`, `035–036`, `038` — đúng đặc tả, phủ đầy đủ phân hoạch biên và bảo mật JWT.                                                                                                                                                                                                                                                                                 |
| **INCOMPLETE** |  **6**   | 15.8% | `014`, `027`, `028`, `030`, `034`, `037` — `027` & `028` chỉ kiểm tra status `200 OK` của `POST /api/cart` mà thiếu bước `GET /api/cart` xác nhận giá DB không bị ghi đè hoặc giỏ hàng User khác không bị ảnh hưởng; `030` thiếu bước xác nhận bảng cart vẫn hoạt động sau payload `DROP TABLE`; `014`, `034`, `037` thiếu ràng buộc schema/stack-trace rõ ràng. Đã bổ sung đầy đủ.                                   |
| **INVALID**    |  **2**   | 5.3%  | - `TC_FR07_019`: AI tự bịa endpoint `DELETE /api/cart/1` từ nút xóa sản phẩm ở UI `README.md`, trong khi `api_specification.md` Mục 4 chỉ có `GET` và `POST /api/cart`. Đã sửa thành test cộng dồn số lượng lần 3 qua `POST /api/cart`.<br>- `TC_FR07_020`: AI gọi điều kiện `POST /api/checkout` nhưng thiếu body bắt buộc (`total_amount`, `shipping_address`) theo spec 4.3. Đã sửa lại precondition/setup đầy đủ. |
