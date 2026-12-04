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
---

## Step 3: Manual Extension ($\ge 5$ Test Cases Missed by AI)

Đã bổ sung **6 test case thủ công** (`TC_FR17_039` – `TC_FR17_044`), nâng tổng số test case của `FR-17` lên **44 test cases**:

| TC_ID | Kỹ thuật | Kịch bản bổ sung | Vì sao AI bỏ sót? |
| :--- | :--- | :--- | :--- |
| `TC_FR17_039` | Domain Partition (`BVA`) | Tạo coupon `type: "percent"` với `discount_value: 150` (`> 100%`). | **Giới hạn ngữ nghĩa đặc tả:** Đặc tả chỉ ghi `discount_value` dương (`> 0`), AI chỉ test biên dưới (`0`, `-10`) mà không suy luận biên trên `<= 100` theo ngữ cảnh phần trăm. |
| `TC_FR17_040` | Domain Partition (`EP`) | Tạo coupon với `expired_at: "2020-01-01"` (ngày trong quá khứ). | **Thiên lệch kiểm tra định dạng:** AI chỉ kiểm tra chuỗi sai định dạng (`"not-a-date"`), bỏ qua chuỗi đúng định dạng `YYYY-MM-DD` nhưng vi phạm thời gian hiệu lực. |
| `TC_FR17_041` | Domain Partition (`BVA`) | Tạo coupon với ngày lịch bất hợp lệ `expired_at: "2025-02-30"`. | **Bẫy regex ngày tháng:** AI mặc định chuỗi khớp `YYYY-MM-DD` là hợp lệ, bỏ qua kiểm chứng ngày lịch thực tế (tháng 2 không có ngày 30). |
| `TC_FR17_042` | State / Normalization | Tạo mã `"save10 "` (chữ thường + khoảng trắng cuối) khi `"SAVE10"` đã tồn tại. | **Trùng lặp tuyệt đối:** AI chỉ test trùng chuỗi giống hệt (`STATE_NEW`), bỏ qua lỗi chuẩn hóa `trim()`/`toUpperCase()` của trường `code`. |
| `TC_FR17_043` | Security (`SEC-04`) | Gửi `<img src=x onerror=alert(1)>` vào `code` rồi đọc lại qua `GET /api/coupons` kiểm tra Stored XSS. | **Tư duy đơn request:** AI chỉ assert ngay response của `POST`, bỏ qua bước đọc lại danh sách `GET /api/coupons` để phát hiện XSS lưu trữ. |
| `TC_FR17_044` | Security (`SEC-03` + `SEC-06`) | Dùng JWT của User thường gọi `POST /api/admin/coupons` kèm body `"role": "admin"`. | **Tách rời quy tắc bảo mật:** AI tách riêng test `SEC-03` và `SEC-06` mà không kết hợp kiểm tra trường hợp middleware lấy nhầm `req.body.role`. |
---

## Step 4: Execution (Postman + Newman)

- **Target Hostname:** `http://localhost:3000` (`eshop-sut` local backend)
- **Header Tracing:** Collection-level Pre-request Script tự động chèn `X-Student-Id: 23120320` vào toàn bộ request và ghi log console.
- **Artifacts:**
  - Collection: [`postman/EShop_HW06_Collection.json`](../postman/EShop_HW06_Collection.json)
  - Collection Builders: [`scripts/build_collection.py`](../scripts/build_collection.py), [`scripts/build_fr17_postman.py`](../scripts/build_fr17_postman.py)
  - Environment: [`postman/EShop_Local.postman_environment.json`](../postman/EShop_Local.postman_environment.json)
  - Data-driven CSV: [`postman/data_fr17.csv`](../postman/data_fr17.csv)
  - Newman HTML Report (Main): [`reports/newman/fr17_newman_report.html`](newman/fr17_newman_report.html)
  - Newman CLI Log (Main): [`reports/newman/fr17_newman_cli.txt`](newman/fr17_newman_cli.txt)
  - Newman HTML Report (Data-Driven): [`reports/newman/fr17_datadriven_report.html`](newman/fr17_datadriven_report.html)
  - Newman CLI Log (Data-Driven): [`reports/newman/fr17_datadriven_cli.txt`](newman/fr17_datadriven_cli.txt)

### Kết quả thực thi Newman

- **Main Suite (`FR-17 Coupon Management`):**
  - Requests executed: **79** (55 requests trong folder cho 44 test cases chính thức + setup/verify + 24 sub-requests tự động dọn coupon tạm để giữ DB sạch `4` coupon mẫu ban đầu)
  - Pre-request scripts executed: **56** (0 lỗi)
  - Assertions executed: **53** — **28 Passed**, **25 Failed** (phát hiện 5 nhóm lỗi thực tế nghiêm trọng trên SUT)
- **Data-Driven Suite (`FR-17 Data-Driven Boundary Inputs` với `data_fr17.csv`):**
  - Iterations: **8** (`valid_percent_min`, `invalid_type`, `zero_discount`, `negative_discount`, `over_100_percent`, `negative_min_order`, `zero_max_uses`, `past_expired_date`)
  - Requests executed: **24** | Assertions executed: **8** — **1 Passed** (`valid_percent_min`), **7 Failed** (toàn bộ 7 input bất hợp lệ đều trả `200 OK` thay vì `400 Bad Request`)
---

## Step 5: Bug Reporting

Tổng hợp **5 lỗi thật** phát hiện từ kết quả chạy Newman trên `FR-17` (bao gồm các lỗi nghiêm trọng do Manual Extension phát hiện như **BUG-FR17-02** case/whitespace bypass, **BUG-FR17-03** Stored XSS, **BUG-FR17-04** `>100%` / `Feb 30` validation):

1. **BUG-FR17-01 (Critical — `SEC-03` / `FR-12`):** Broken Access Control trên cả 3 endpoint (`GET /api/coupons`, `POST /api/admin/coupons`, `DELETE /api/admin/coupons/:id`) — user thường (`role=user`) vẫn thực thi thành công (`200 OK`) -> [Issue #13](https://github.com/hoangphi117/HW06/issues/13)
2. **BUG-FR17-02 (High — `FR-17` / Error Handling):** Tạo trùng `code` gây **`500 Internal Server Error`** thay vì `409`/`400`, trong khi `"save10 "` (thường + khoảng trắng) lại vượt kiểm tra trùng và trả `200 OK` -> [Issue #14](https://github.com/hoangphi117/HW06/issues/14)
3. **BUG-FR17-03 (High — `SEC-04`):** Stored XSS khi `POST /api/admin/coupons` lưu `<img src=x onerror=alert(1)>` vào `code` và `GET /api/coupons` trả ra không escape -> [Issue #15](https://github.com/hoangphi117/HW06/issues/15)
4. **BUG-FR17-04 (Medium — `FR-17`):** `DELETE /api/admin/coupons/:id` trả `200 OK` cho ID không tồn tại (`999999`), ID đã xóa, và ID dạng chữ (`/abc`) thay vì `404`/`400` -> [Issue #16](https://github.com/hoangphi117/HW06/issues/16)
5. **BUG-FR17-05 (Medium — `FR-17`):** `POST /api/admin/coupons` thiếu hoàn toàn validation đầu vào (`discount_value <= 0` hoặc `150%`, `min_order_amount = -1`, `max_uses_per_user = 0 / 1.5`, `expired_at = "2020-01-01" / "2025-02-30"`, `null`, `{}`) -> [Issue #17](https://github.com/hoangphi117/HW06/issues/17)

Chi tiết xem tại [`reports/bug_report.md`](bug_report.md).
