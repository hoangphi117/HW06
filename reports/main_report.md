# HW06 – API Testing Main Report (EShop SUT)

- **Course / Assignment:** Software Testing (`HW06 – API Testing`)
- **Student ID:** `23120320`
- **Public GitHub Repository:** <https://github.com/hoangphi117/HW06>
- **Agent Skill Demo Video (YouTube):** <https://youtu.be/QLDdLB2AS-4>
- **SUT Tested:** EShop (`https://github.com/ttbhanh/eshop-sut`) running locally on **`http://localhost:3000`**
- **Request Tracing Header:** `X-Student-Id: 23120320` (injected automatically on every request via Postman Collection-level Pre-request Script)

---

## 1. Selected APIs & Test Scope (1 per Pool A/B/C)

| Pool       | FR ID     | Feature Name                     | Endpoints (`api_specification.md`)                                                 | Focus Areas                                                                                                                                                                                                     |
| :--------- | :-------- | :------------------------------- | :--------------------------------------------------------------------------------- | :-------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **Pool A** | **FR-03** | Forgot Password & Reset Password | `POST /api/forgot-password`<br>`POST /api/reset-password`                          | Domain partitions (`email`, `resetToken`, `newPassword`), 2-step OTP lifecycle, OTP leak / brute-force / plaintext password (`SEC-01`, `SEC-07`)                                                                |
| **Pool B** | **FR-07** | Shopping Cart                    | `GET /api/cart`<br>`POST /api/cart`                                                | Domain partitions (`id`, `name`, `price`, `quantity`), quantity merge & post-checkout reset, client-side price tampering (`SEC-06`), Stored XSS (`SEC-04`), JWT isolation (`SEC-02`)                            |
| **Pool C** | **FR-17** | Coupon Management                | `GET /api/coupons`<br>`POST /api/admin/coupons`<br>`DELETE /api/admin/coupons/:id` | Domain partitions across 6 coupon fields (`code`, `type`, `discount_value`, `min_order_amount`, `expired_at`, `max_uses_per_user`), Admin RBAC escalation (`SEC-03`), CRUD cleanup state, Stored XSS (`SEC-04`) |

---

## 2. AI Agent Skill Architecture (`eshop-api-test-generator`)

Để tránh sinh test case hời hợt bằng 1-shot prompt, bài làm thiết kế trước bộ **Reusable Agent Skill** tại [`agent-skill/eshop-api-test-generator/SKILL.md`](../agent-skill/eshop-api-test-generator/SKILL.md) cùng với:

- **Sơ đồ kiến trúc tự vẽ (Anti-AI-Cheat):** [`agent-skill/diagram.png`](../agent-skill/diagram.png)
- **Mã giả & cài đặt tham chiếu:** [`agent-skill/pseudocode.md`](../agent-skill/pseudocode.md), [`agent-skill/pseudocode.py`](../agent-skill/pseudocode.py)
- **Video Demo Agent Skill (YouTube):** <https://youtu.be/QLDdLB2AS-4>

### Luồng xử lý 5-Pass có kiểm soát ngưỡng

1. **Pass 0 — Spec Extraction:** Trích xuất endpoint, method, auth requirement, schema đầu vào/ra và quy tắc nghiệp vụ từ `api_specification.md` (không sinh test case ở bước này).
2. **Pass 1 — Domain Partitions (EP & BVA):** $\ge 12$ test cases cho từng tham số (valid, invalid format, biên `<= 0`, biên độ dài/ngày tháng, `null`, thiếu trường, sai kiểu).
3. **Pass 2 — State Transitions:** $\ge 7$ test cases cho vòng đời trạng thái hợp lệ, nhảy cóc bước, lặp lại thao tác xóa/OTP, và cô lập trạng thái.
4. **Pass 3 — Security (`SEC-01`–`SEC-07`):** $\ge 10$ test cases cho Auth bypass, Role Escalation, IDOR, Price Tampering, SQLi, Stored XSS, Mass Assignment, và OTP abuse.
5. **Pass 4 — Schema Validation + Quality Gate:** $\ge 6$ test cases cho `Content-Type`, kiểu trường JSON và kiểm tra không lộ stack trace. Nếu tổng AI test cases $< 35$, Skill tự động quay vòng bổ sung trước khi xuất bảng ở trạng thái `PENDING_AUDIT` (phần nhập prompt từng bước và ghi **AI Audit Log** được thực hiện thủ công để đảm bảo kiểm soát).

![Agent Skill Architecture Diagram](../agent-skill/diagram.png)

---

## 3. Consolidated Test Design, Human Audit & Execution Summary

Toàn bộ dữ liệu chi tiết từng test case được tổng hợp tại file Excel [`test-cases/EShop_HW06_Test_Cases.xlsx`](../test-cases/EShop_HW06_Test_Cases.xlsx) (4 sheets: `Test_Summary`, `FR-03`, `FR-07`, `FR-17`).

| API       | AI Generated | Audit `VALID` | Audit `INCOMPLETE` (Fixed) | Audit `INVALID` (Fixed) | Manual Added | Total TCs Executed | TCs Passed | TCs Failed | Main Newman Assertions (Pass / Fail) | Data-Driven CSV Iterations (Pass / Fail) | Real Bugs Reported  |
| :-------- | :----------: | :-----------: | :------------------------: | :---------------------: | :----------: | :----------------: | :--------: | :--------: | :----------------------------------: | :--------------------------------------: | :-----------------: |
| **FR-03** |      38      |      27       |             8              |            3            |      6       |       **44**       |     27     |     17     |         61 (**44** / **17**)         |            6 (**0** / **6**)             |  **7** (`#1`–`#7`)  |
| **FR-07** |      38      |      30       |             6              |            2            |      6       |       **44**       |     19     |     25     |         59 (**33** / **26**)         |            8 (**1** / **7**)             | **5** (`#8`–`#12`)  |
| **FR-17** |      38      |      30       |             6              |            2            |      6       |       **44**       |     19     |     25     |         53 (**28** / **25**)         |            8 (**1** / **7**)             | **5** (`#13`–`#17`) |
| **TOTAL** |   **114**    |    **87**     |           **20**           |          **7**          |    **18**    |      **132**       |   **65**   |   **67**   |          **173 (105 / 68)**          |             **22 (2 / 20)**              |    **17 Issues**    |

- **Báo cáo chi tiết từng API:**
  - API 1 (`FR-03`): [`reports/fr03_report.md`](fr03_report.md) | [`fr03_newman_report.html`](newman/fr03_newman_report.html) | [`fr03_datadriven_report.html`](newman/fr03_datadriven_report.html)
  - API 2 (`FR-07`): [`reports/fr07_report.md`](fr07_report.md) | [`fr07_newman_report.html`](newman/fr07_newman_report.html) | [`fr07_datadriven_report.html`](newman/fr07_datadriven_report.html)
  - API 3 (`FR-17`): [`reports/fr17_report.md`](fr17_report.md) | [`fr17_newman_report.html`](newman/fr17_newman_report.html) | [`fr17_datadriven_report.html`](newman/fr17_datadriven_report.html)

---

## 4. Postman Features Used & Anti-AI-Cheat Evidence

- **Postman Collection & Environment:**
  - [`postman/EShop_HW06_Collection.json`](../postman/EShop_HW06_Collection.json) (3 folders chính theo FR, 215 requests toàn suite)
  - [`postman/EShop_CI_Smoke_Collection.json`](../postman/EShop_CI_Smoke_Collection.json) (13 smoke/regression assertions cho CI Gate)
  - [`postman/EShop_Local.postman_environment.json`](../postman/EShop_Local.postman_environment.json) (`baseUrl = http://localhost:3000`, `studentId = 23120320`, tổng 31 biến)
- **Các tính năng Postman đã khai thác (chi tiết tại [`reports/cicd_report.md`](cicd_report.md)):**
  1. Nested Folder Organization theo FR + Setup/Verify/Cleanup ordering.
  2. Environments & 31 Runtime Variables (`fr03Otp`, `fr07UserAToken`, `fr07OrderId`, `fr17AdminToken`, `fr17CouponId`, ...).
  3. **Collection-level Pre-request Script** chèn header `X-Student-Id: 23120320` bằng `pm.request.headers.upsert(...)` và xuất `console.log` trên 100% request.
  4. Request-level Dynamic Data Generation (`Date.now()`, email & mã coupon duy nhất).
  5. Test Scripts & Chai Assertions (`pm.test`, `pm.expect`) cho HTTP status, schema JSON, bảo mật (`SEC-01`–`SEC-07`) và chống lộ stack trace.
  6. `pm.sendRequest()` Async Teardown (`[Cleanup] Restore seed coupon state` xóa các coupon test `id > 4`, giữ nguyên 4 seed coupons ban đầu).
  7. **Data-Driven Runner** với 3 CSV files (`data_fr03.csv`, `data_fr07.csv`, `data_fr17.csv` — tổng 22 iterations).
  8. **Postman Console** & **Newman CLI + `newman-reporter-htmlextra`** xác minh target `http://localhost:3000` và header `X-Student-Id: 23120320`.

![Postman Console — X-Student-Id: 23120320 on http://localhost:3000](screenshots/call_api.png)

---

## 5. CI/CD Pipeline Summary (GitHub Actions)

- **Workflow Configuration:** [`.github/workflows/api-tests.yml`](../.github/workflows/api-tests.yml) — clone mới EShop SUT, khởi chạy backend nền tại `http://localhost:3000`, chờ healthcheck `/api/products`, chạy **Strict CI Regression Gate**, chạy Full Audit Suite (`--suppress-exit-code`), và upload HTML artifacts (`newman-api-test-reports`).
- **2 Sample Commits theo đúng yêu cầu (chi tiết xem [`reports/cicd_report.md`](cicd_report.md)):**
  1. **Sample Commit 1 (All-Passing ✅):** Commit [`4ca2988`](https://github.com/hoangphi117/HW06/commit/4ca2988e7eb206af82205df66dbd299ecf699d5f) | Actions [Run #47360357646](https://github.com/hoangphi117/HW06/actions/runs/47360357646) — **13/13 assertions PASSED (0 failed)**, pipeline **SUCCESS**.
  2. **Sample Commit 2 (1 Failing Test Case ❌):** Commit [`e142a53`](https://github.com/hoangphi117/HW06/commit/e142a536db689ff84b29a3ef37b15d1809928d47) | Actions [Run #47360510413](https://github.com/hoangphi117/HW06/actions/runs/47360510413) — **12 passed / 1 failed** (`AssertionError: [CI-GATE FAIL DEMO] OTP must be 6 digits (SEC-07): expected '4232' to match /^\d{6}$/`), pipeline **FAILED (exit code 1)** đúng thiết kế.
- **Khôi phục Green CI:** Commit [`bfffbf0`](https://github.com/hoangphi117/HW06/commit/bfffbf0f3c861c94ca24cb8c0425e4c5c5541054) | Actions [Run #47360811234](https://github.com/hoangphi117/HW06/actions/runs/47360811234) — **SUCCESS ✅**.

![GitHub Actions CI/CD Pipeline Runs (Pass #1, 1-Fail #2, Restored #3/#4)](screenshots/ci_cd.png)

---

## 6. Consolidated Bug Report Summary (17 Real Bugs on GitHub Issues)

Mỗi lỗi đều có mô tả tái hiện, bằng chứng request/response và issue công khai tại [`hoangphi117/HW06/issues`](https://github.com/hoangphi117/HW06/issues) (chi tiết tại [`reports/bug_report.md`](bug_report.md)):

| Bug ID          |  API  | Severity | Summary                                                                                        | Discovery Source               |                     GitHub Issue                     |
| :-------------- | :---: | :------: | :--------------------------------------------------------------------------------------------- | :----------------------------- | :--------------------------------------------------: |
| **BUG-FR03-01** | FR-03 | Critical | `POST /api/forgot-password` trả thẳng `resetToken` công khai (kể cả `admin@eshop.com`)         | AI + Manual                    |  [#1](https://github.com/hoangphi117/HW06/issues/1)  |
| **BUG-FR03-02** | FR-03 | Critical | `GET /api/users/me` trả về plaintext password sau reset                                        | **Manual (`TC_FR03_044`)**     |  [#2](https://github.com/hoangphi117/HW06/issues/2)  |
| **BUG-FR03-03** | FR-03 |   High   | OTP chỉ có 4 chữ số thay vì 6 chữ số                                                           | AI-Generated                   |  [#3](https://github.com/hoangphi117/HW06/issues/3)  |
| **BUG-FR03-04** | FR-03 |   High   | Thiếu rate-limit / khóa OTP khi brute-force sai liên tiếp                                      | AI (Audited)                   |  [#4](https://github.com/hoangphi117/HW06/issues/4)  |
| **BUG-FR03-05** | FR-03 |  Medium  | Chấp nhận mật khẩu yếu 7 ký tự (`200 OK`)                                                      | AI-Generated                   |  [#5](https://github.com/hoangphi117/HW06/issues/5)  |
| **BUG-FR03-06** | FR-03 |  Medium  | Lộ Express HTML stack trace (`SyntaxError` / `node_modules`) khi JSON lỗi                      | AI (Audited)                   |  [#6](https://github.com/hoangphi117/HW06/issues/6)  |
| **BUG-FR03-07** | FR-03 |  Medium  | Thiếu input validation (`""`, `null`, `{}`) trả `404` & lộ Email Enumeration                   | AI + Manual                    |  [#7](https://github.com/hoangphi117/HW06/issues/7)  |
| **BUG-FR07-01** | FR-07 | Critical | Tin tưởng `price: 1` từ client & cho `POST /api/checkout` ghi `total_amount: 1`                | **Manual (`TC_FR07_039–041`)** |  [#8](https://github.com/hoangphi117/HW06/issues/8)  |
| **BUG-FR07-02** | FR-07 |   High   | Stored XSS `<img src=x onerror=alert(1)>` trong `name` (`POST -> GET /api/cart`)               | **Manual (`TC_FR07_044`)**     |  [#9](https://github.com/hoangphi117/HW06/issues/9)  |
| **BUG-FR07-03** | FR-07 |   High   | Thêm trùng product `id` tạo nhiều dòng trùng thay vì gộp `quantity`                            | AI (Audited)                   | [#10](https://github.com/hoangphi117/HW06/issues/10) |
| **BUG-FR07-04** | FR-07 |   High   | Giỏ hàng không được làm rỗng sau `POST /api/checkout` thành công                               | AI (Audited)                   | [#11](https://github.com/hoangphi117/HW06/issues/11) |
| **BUG-FR07-05** | FR-07 |  Medium  | Thiếu validation `POST /api/cart` (`quantity=0/-3/1.5/true/null`, `price=-10000`, `id=999999`) | AI + Manual                    | [#12](https://github.com/hoangphi117/HW06/issues/12) |
| **BUG-FR17-01** | FR-17 | Critical | Broken Access Control: user thường gọi được cả `GET/POST/DELETE` coupon (`200 OK`)             | AI + Manual                    | [#13](https://github.com/hoangphi117/HW06/issues/13) |
| **BUG-FR17-02** | FR-17 |   High   | Trùng `code` gây crash `500`; `"save10 "` (hoa/thường + space) vượt check trùng (`200 OK`)     | AI + Manual                    | [#14](https://github.com/hoangphi117/HW06/issues/14) |
| **BUG-FR17-03** | FR-17 |   High   | Stored XSS `<img src=x onerror=alert(1)>` trong `code` trả về qua `GET /api/coupons`           | **Manual (`TC_FR17_043`)**     | [#15](https://github.com/hoangphi117/HW06/issues/15) |
| **BUG-FR17-04** | FR-17 |  Medium  | `DELETE /api/admin/coupons/:id` trả `200 OK` cho ID không tồn tại / đã xóa / chuỗi `/abc`      | AI (Audited)                   | [#16](https://github.com/hoangphi117/HW06/issues/16) |
| **BUG-FR17-05** | FR-17 |  Medium  | Thiếu validation 6 trường coupon (`150%`, `min=-1`, `2020-01-01`, `2025-02-30`, `{}`)          | AI + Manual                    | [#17](https://github.com/hoangphi117/HW06/issues/17) |

---

## 7. AI Critique & AI Audit Summary

- **AI Critique (243 words):** [`reports/ai_critique.md`](ai_critique.md) & [`reports/ai_critique.pdf`](ai_critique.pdf)
- **AI Audit Report (Interaction Log):** [`reports/ai_audit_report.md`](ai_audit_report.md) & [`reports/ai_audit_report.pdf`](ai_audit_report.pdf)
- **Tuyên bố sử dụng AI bắt buộc (Section 9):** _"I use AI tools for the following tasks,"_ (thiết kế cấu trúc Skill/pseudocode, trích xuất spec & sinh test case 4 pass cho 3 API, hỗ trợ scaffolding Postman/CI YAML — toàn bộ được kiểm duyệt, sửa lỗi, mở rộng thủ công và chạy kiểm chứng local trên `http://localhost:3000`).
- **Tóm tắt Critique (243 từ):** AI rất mạnh về tốc độ phủ rộng (114 test cases across 3 APIs), nhưng mắc **7 lỗi sai nghiêm trọng (6.1% `INVALID`)** do ảo giác endpoint/field (`confirmPassword`, `DELETE /api/cart/1`, `PUT /api/admin/coupons/:id`, `POST /api/apply-coupon` không auth) và **20 ca thiếu xác minh (17.5% `INCOMPLETE`)**. Ngoài ra, nhiều lỗi nghiêm trọng nhất (`BUG-FR03-01`, `BUG-FR03-02`, `BUG-FR07-01`, `BUG-FR07-02`, `BUG-FR17-03`) chỉ được phát hiện nhờ **18 test cases mở rộng thủ công** chuỗi nhiều endpoint và kiểm tra bảo mật thực chiến.
