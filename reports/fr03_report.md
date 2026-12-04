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
- **Dữ liệu chi tiết:** [`test-cases/fr03_test_cases.csv`](../test-cases/fr03_test_cases.csv).

---

## Step 2: Human Audit & Corrections

Sau khi rà soát thủ công toàn bộ 38 test case AI sinh ra đối chiếu với `api_specification.md` và `README.md`:

| Nhãn Audit     | Số lượng | Tỷ lệ | Các TC_ID tiêu biểu & Lý do xử lý                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                 |
| :------------- | :------: | :---: | :-------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **VALID**      |  **27**  | 71.1% | `TC_FR03_001`, `003–013`, `015–017`, `019`, `021–025`, `027–028`, `030`, `033–034`, `038` — đúng đặc tả, rõ điều kiện biên/trạng thái.                                                                                                                                                                                                                                                                                                                                                                                            |
| **INCOMPLETE** |  **8**   | 21.1% | `002`, `018`, `026`, `029`, `032`, `035`, `036`, `037` — thiếu bước xác minh tiếp theo (như `026` chỉ kiểm tra `200 OK` mà không login kiểm tra `role`), thiếu kiểm tra không rò rỉ `resetToken` khi lỗi (`002`, `035`), hoặc thiếu cơ chế lặp 5 lần cho brute-force (`032`). Đã bổ sung đầy đủ.                                                                                                                                                                                                                                  |
| **INVALID**    |  **3**   | 7.9%  | - `TC_FR03_014`: AI lấy nhầm field `confirmPassword` từ mô tả UI trong `README.md`, trong khi backend spec 1.4 chỉ nhận `{email, resetToken, newPassword}`. Đã sửa thành kiểm tra thiếu `newPassword`.<br>- `TC_FR03_020`: AI ghi nhầm endpoint `POST /api/reset-password` cho payload đăng nhập bằng mật khẩu cũ. Đã sửa thành `POST /api/login`.<br>- `TC_FR03_031`: AI hiểu nhầm `SEC-02` (JWT) cho endpoint công khai `reset-password`. Đã sửa thành test kiểm tra gửi JWT thay cho `resetToken` vẫn phải bị từ chối (`400`). |

---

## Step 3: Manual Extension ($\ge 5$ Test Cases Missed by AI)

Đã bổ sung **6 test case thủ công** (`TC_FR03_039` – `TC_FR03_044`), nâng tổng số test case của `FR-03` lên **44 test cases**:

| TC_ID         | Kỹ thuật                      | Kịch bản bổ sung                                                                                                                                                                      | Vì sao AI bỏ sót?                                                                                                                                                                                                                                                 |
| :------------ | :---------------------------- | :------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ | :---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `TC_FR03_039` | Security (`SEC-07`)           | Gọi `POST /api/forgot-password` cho `admin@eshop.com` để kiểm tra lỗi nghiêm trọng: API công khai trả thẳng `resetToken` của Admin cho bất kỳ ai.                                     | **Giới hạn suy luận theo ngữ cảnh (Model limitation & API characteristic):** AI coi `"resetToken": "123456"` trong `api_specification.md` là hành vi bình thường theo tài liệu mẫu mà không xâu chuỗi với rủi ro chiếm quyền tài khoản Admin (`admin@eshop.com`). |
| `TC_FR03_040` | State Transition              | Tương tác chéo `FR-02` + `FR-03`: Làm tài khoản bị khóa tạm 30s do sai mật khẩu 3 lần, sau đó dùng `forgot-password` $\rightarrow$ `reset-password` và kiểm tra trạng thái đăng nhập. | **Phạm vi prompt (Prompt scope):** Prompt tập trung vào hợp đồng của `FR-03`, nên AI xử lý `FR-03` cô lập mà không liên kết với bộ đếm khóa tài khoản ở `FR-02`.                                                                                                  |
| `TC_FR03_041` | Security / Domain             | Kiểm tra chuẩn hóa chuỗi (chữ hoa/thường & khoảng trắng) trên `email` giữa Bước 1 (`" Test@Eshop.Com "`) và Bước 2 (`"test@eshop.com"`).                                              | **Thiên lệch EP cơ bản:** AI chỉ sinh các ca lỗi cú pháp thô (thiếu `@`, rỗng) mà bỏ qua lỗi bất nhất chuẩn hóa dữ liệu giữa hai bước có trạng thái.                                                                                                              |
| `TC_FR03_042` | Security (`SEC-05`)           | Type confusion bằng JSON Object/Array (`"resetToken": {"$ne": ""}`) trong `POST /api/reset-password`.                                                                                 | **Mẫu bảo mật khuôn mẫu:** Khi hỏi về Injection/Security, AI ưu tiên sinh SQLi dạng chuỗi (`' OR 1=1`) mà quên Express `body-parser` cho phép truyền object lồng nhau gây lỗi `500` hoặc so sánh sai kiểu.                                                        |
| `TC_FR03_043` | Security (`SEC-07`)           | So sánh chênh lệch phản hồi (Email Enumeration) giữa email đã đăng ký và email chưa tồn tại.                                                                                          | **Mâu thuẫn đặc tả vs bảo mật:** AI mặc định coi `404` cho email không tồn tại là đúng chức năng, bỏ qua góc độ bảo mật chống dò quét tài khoản.                                                                                                                  |
| `TC_FR03_044` | Security (`SEC-01`, `SEC-06`) | Kiểm tra trạng thái lưu trữ sau `reset-password` (gửi kèm `name`, `id`, `role` giả) bằng cách gọi tiếp `POST /api/login` và `GET /api/users/me`.                                      | **Tư duy đơn request:** AI thường chỉ assert trên response trả về của chính request `reset-password`, ít tự viết chuỗi kiểm chứng hậu kiểm qua `login` + `users/me`.                                                                                              |

---

## Step 4: Execution (Postman + Newman)

- **Target Hostname:** `http://localhost:3000` (`eshop-sut` local backend)
- **Header Tracing:** Collection-level Pre-request Script tự động chèn `X-Student-Id: 23120320` vào toàn bộ request và ghi log console.
- **Artifacts:**
  - Collection: [`postman/EShop_HW06_Collection.json`](../postman/EShop_HW06_Collection.json)
  - Environment: [`postman/EShop_Local.postman_environment.json`](../postman/EShop_Local.postman_environment.json)
  - Data-driven CSV: [`postman/data_fr03.csv`](../postman/data_fr03.csv)
  - Newman HTML Report (Main): [`reports/newman/fr03_newman_report.html`](newman/fr03_newman_report.html)
  - Newman HTML Report (Data-Driven): [`reports/newman/fr03_datadriven_report.html`](newman/fr03_datadriven_report.html)
  - Newman CLI Log: [`reports/newman/fr03_newman_cli.txt`](newman/fr03_newman_cli.txt)

### Kết quả thực thi Newman

- **Main Suite (`FR-03 Forgot & Reset Password`):**
  - Requests executed: **66** (bao gồm 44 test cases chính thức và các bước setup/verify cô lập dữ liệu)
  - Pre-request scripts executed: **67** (0 lỗi)
  - Assertions executed: **61** — **44 Passed**, **17 Failed** (phát hiện 7 nhóm lỗi thực tế trên SUT)
  - Average response time: **8ms**
- **Data-Driven Suite (`FR-03 Data-Driven Invalid Emails` với `data_fr03.csv`):**
  - Iterations: **6** (`invalid_no_at`, `empty_email`, `missing_domain`, `whitespace_only`, `sql_injection`, `xss_payload`)
  - Assertions executed: **6** — **0 Passed**, **6 Failed** (tất cả đều trả về `404` thay vì `400 Bad Request`)

---

## Step 5: Bug Reporting

Tổng hợp **7 lỗi thật** phát hiện từ kết quả chạy Newman (bao gồm cả lỗi nghiêm trọng **BUG-FR03-02** do test case thủ công `TC_FR03_044` phát hiện mà AI bỏ sót):

1. **BUG-FR03-01 (Critical — `SEC-07`):** `POST /api/forgot-password` trả thẳng `resetToken` trong response công khai (kể cả `admin@eshop.com`) $\rightarrow$ [Issue #1](https://github.com/hoangphi117/HW06/issues/1)
2. **BUG-FR03-02 (Critical — `SEC-01`):** `GET /api/users/me` trả về mật khẩu dạng plaintext sau khi reset password $\rightarrow$ [Issue #2](https://github.com/hoangphi117/HW06/issues/2)
3. **BUG-FR03-03 (High — `FR-03`/`SEC-07`):** OTP chỉ có 4 chữ số thay vì 6 chữ số $\rightarrow$ [Issue #3](https://github.com/hoangphi117/HW06/issues/3)
4. **BUG-FR03-04 (High — `SEC-07`):** Không có rate-limit/khóa khi brute-force OTP sai liên tiếp $\rightarrow$ [Issue #4](https://github.com/hoangphi117/HW06/issues/4)
5. **BUG-FR03-05 (Medium — `FR-01`/`FR-03`):** Chấp nhận mật khẩu yếu 7 ký tự (`200 OK`) $\rightarrow$ [Issue #5](https://github.com/hoangphi117/HW06/issues/5)
6. **BUG-FR03-06 (Medium):** `POST /api/forgot-password` thiếu validate input (`404` thay vì `400`) & lộ Email Enumeration $\rightarrow$ [Issue #7](https://github.com/hoangphi117/HW06/issues/7)
7. **BUG-FR03-07 (Medium):** JSON sai cú pháp làm lộ Express HTML stack trace (`SyntaxError` / `node_modules`) $\rightarrow$ [Issue #6](https://github.com/hoangphi117/HW06/issues/6)

Chi tiết xem tại [`reports/bug_report.md`](bug_report.md).
