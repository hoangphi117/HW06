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

---

## Step 3: Manual Extension ($\ge 5$ Test Cases Missed by AI)

Đã bổ sung **6 test case thủ công** (`TC_FR07_039` – `TC_FR07_044`), nâng tổng số test case của `FR-07` lên **44 test cases**:

| TC_ID         | Kỹ thuật                   | Kịch bản bổ sung                                                                                                                       | Vì sao AI bỏ sót?                                                                                                                                                                      |
| :------------ | :------------------------- | :------------------------------------------------------------------------------------------------------------------------------------- | :------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `TC_FR07_039` | Security (`SEC-06`)        | Kiểm tra trạng thái lưu trữ qua `GET /api/cart` sau khi gửi `POST /api/cart` với `price: 1` (thay vì giá DB `30000000`).               | **Tư duy đơn request (Prompt/Model limitation):** AI thường chỉ kiểm tra response của `POST /api/cart`, không tự viết chuỗi xác minh dữ liệu thực sự lưu trong DB qua `GET /api/cart`. |
| `TC_FR07_040` | State Transition           | Xung đột trạng thái khi gộp sản phẩm trùng `id = 1`: lần 1 thêm với giá đúng `30000000`, lần 2 thêm tiếp `id = 1` với `price = 1`.     | **Đặc thù nghiệp vụ API:** AI không suy luận tình huống client gửi khác `price` trên cùng `id` trong quy tắc merge giỏ hàng (`FR-07`).                                                 |
| `TC_FR07_041` | Security / Cross-FR        | Kiểm tra tác động dây chuyền từ `FR-07` sang `FR-08`: đưa item giá giả `1` vào giỏ rồi gọi `POST /api/checkout` với `total_amount: 1`. | **Phạm vi cô lập theo FR:** AI chỉ tập trung vào endpoints của `FR-07` nên bỏ qua kịch bản liên thông khai thác giá sai tới bước thanh toán (`FR-08`).                                 |
| `TC_FR07_042` | Security (`SEC-02` / IDOR) | Thử truyền `?user_id=1` lên `GET /api/cart` bằng JWT của User thường để kiểm tra lỗi IDOR qua query string.                            | **Mẫu IDOR theo path:** AI hay test IDOR qua path param (`/orders/:id`) hoặc body (`user_id` trong `POST`), nhưng bỏ sót tham số query `?user_id=1` trên `GET`.                        |
| `TC_FR07_043` | Domain / Type Confusion    | Truyền kiểu boolean `quantity: true` để kiểm tra lỗi ép kiểu truthy trong JavaScript (`true > 0` $\rightarrow$ `true`).                | **Thiên lệch kiểu dữ liệu EP:** AI hay chọn kiểu sai kinh điển (`"two"`, `null`, `-1`) mà ít nghĩ tới bẫy ép kiểu `boolean -> number` đặc trưng của Node.js/Express.                   |
| `TC_FR07_044` | Security (`SEC-04`)        | Kiểm tra Stored XSS: gửi `<img src=x onerror=alert(1)>` vào `name` rồi đọc lại qua `GET /api/cart`.                                    | **Thiếu kiểm chứng vòng đời lưu trữ:** AI chỉ kiểm tra phản hồi ngay lúc `POST`, bỏ qua bước đọc lại dữ liệu đã lưu ở `GET` để phát hiện Stored XSS.                                   |

---

## Step 4: Execution (Postman + Newman)

- **Target Hostname:** `http://localhost:3000` (`eshop-sut` local backend)
- **Header Tracing:** Collection-level Pre-request Script tự động chèn `X-Student-Id: 23120320` vào toàn bộ request và ghi log console.
- **Artifacts:**
  - Collection: [`postman/EShop_HW06_Collection.json`](../postman/EShop_HW06_Collection.json)
  - Collection Builder: [`scripts/build_collection.py`](../scripts/build_collection.py)
  - Environment: [`postman/EShop_Local.postman_environment.json`](../postman/EShop_Local.postman_environment.json)
  - Data-driven CSV: [`postman/data_fr07.csv`](../postman/data_fr07.csv)
  - Newman HTML Report (Main): [`reports/newman/fr07_newman_report.html`](newman/fr07_newman_report.html)
  - Newman CLI Log (Main): [`reports/newman/fr07_newman_cli.txt`](newman/fr07_newman_cli.txt)
  - Newman HTML Report (Data-Driven): [`reports/newman/fr07_datadriven_report.html`](newman/fr07_datadriven_report.html)
  - Newman CLI Log (Data-Driven): [`reports/newman/fr07_datadriven_cli.txt`](newman/fr07_datadriven_cli.txt)

### Kết quả thực thi Newman

- **Main Suite (`FR-07 Shopping Cart`):**
  - Requests executed: **64** (44 test cases chính thức + các bước setup/verify cô lập dữ liệu cho User A, User B, User C và Admin)
  - Pre-request scripts executed: **65** (0 lỗi)
  - Assertions executed: **59** — **33 Passed**, **26 Failed** (phát hiện 5 nhóm lỗi thực tế nghiêm trọng trên SUT)
  - Average response time: **4ms**
- **Data-Driven Suite (`FR-07 Data-Driven Boundary Inputs` với `data_fr07.csv`):**
  - Iterations: **8** (`valid_min_qty`, `zero_qty`, `negative_qty`, `decimal_qty`, `zero_price`, `negative_price`, `empty_name`, `negative_id`)
  - Requests executed: **16** | Assertions executed: **8** — **1 Passed** (`valid_min_qty`), **7 Failed** (toàn bộ 7 input bất hợp lệ đều trả `200 OK` thay vì `400 Bad Request`)
