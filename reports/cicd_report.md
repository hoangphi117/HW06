# Báo cáo Tích hợp CI/CD & Tính năng Postman — HW06 (EShop SUT)

Tài liệu này tổng hợp cấu hình **CI/CD Pipeline trên GitHub Actions** chạy tự động Postman/Newman đối với EShop SUT, bằng chứng **2 Sample Commits** (1 commit toàn bộ PASS và 1 commit đúng 1 test case FAIL để chứng minh cơ chế fail gate), và danh sách toàn bộ **tính năng Postman** đã sử dụng trong bài tập `HW06`.

---

## 1. Kiến trúc & Cấu hình CI/CD Pipeline (GitHub Actions)

- **Workflow file:** [`.github/workflows/api-tests.yml`](../.github/workflows/api-tests.yml)
- **Trigger:** Tự động chạy trên mỗi lần `push` hoặc `pull_request` vào nhánh `main`, và hỗ trợ chạy thủ công qua `workflow_dispatch`.
- **Chiến lược chạy 2 tầng trong cùng pipeline:**
  1. **Dựng EShop SUT cô lập ngay trong runner (`ubuntu-latest`, Node.js 20):**
     - Clone mới `https://github.com/ttbhanh/eshop-sut.git` vào `../eshop-sut`.
     - Cài dependencies (`npm install` trong `../eshop-sut/backend`) và khởi chạy server nền `nohup node server.js > /tmp/eshop-sut.log 2>&1 &`.
     - Polling healthcheck `http://localhost:3000/api/products` tối đa 30 giây trước khi chạy test.
  2. **Stage A — Strict CI Regression Gate ([`postman/EShop_CI_Smoke_Collection.json`](../postman/EShop_CI_Smoke_Collection.json)):**
     - Gồm **13 requests / 13 assertions** bao phủ cả 3 API (`FR-03`, `FR-07`, `FR-17`), luôn tự động gắn header `X-Student-Id: 23120320` qua collection-level Pre-request Script.
     - Không sử dụng `--suppress-exit-code`: chỉ cần **1 assertion thất bại**, Newman trả về exit code `1` và pipeline dừng ở trạng thái **Failed (❌)** nhằm chặn code lỗi merge vào `main`.
  3. **Stage B — Full EShop Bug Audit Suite (`if: always()`, [`postman/EShop_HW06_Collection.json`](../postman/EShop_HW06_Collection.json)):**
     - Chạy toàn bộ **132 test cases** (215 HTTP requests, 175 assertions) để phát hiện lại 17 bug đã báo cáo (`#1`–`#17`) với `--suppress-exit-code`, xuất báo cáo HTML chi tiết qua `newman-reporter-htmlextra`.
  4. **Upload Artifacts (`actions/upload-artifact@v4`, `if: always()`):**
     - Lưu trữ `reports/newman/ci_smoke_report.html` và `reports/newman/ci_full_audit_report.html` dưới artifact tên `newman-api-test-reports`.

```yaml
# Trích đoạn bước chạy Newman CI Gate trong .github/workflows/api-tests.yml
- name: Run CI Regression Gate (Strict Pass/Fail Gate)
  run: |
    mkdir -p reports/newman
    newman run postman/EShop_CI_Smoke_Collection.json \
      -e postman/EShop_Local.postman_environment.json \
      -r "cli,htmlextra" \
      --reporter-htmlextra-export reports/newman/ci_smoke_report.html
```

---

## 2. Bằng chứng 2 Sample Commits (Pass vs. 1-Fail Gate)

| Tiêu chí                | Sample Commit 1 — All-Passing (Green CI)                                                         | Sample Commit 2 — 1 Failing Test Case (Red Gate)                                                        |
| :---------------------- | :----------------------------------------------------------------------------------------------- | :------------------------------------------------------------------------------------------------------ |
| **Git Commit SHA**      | [`4ca2988`](https://github.com/hoangphi117/HW06/commit/4ca2988e7eb206af82205df66dbd299ecf699d5f) | [`e142a53`](https://github.com/hoangphi117/HW06/commit/e142a536db689ff84b29a3ef37b15d1809928d47)        |
| **Commit Message**      | `ci: add GitHub Actions Newman pipeline (sample commit 1 - all passing)`                         | `ci: trigger 1 failing test case to verify CI failure gate (sample commit 2)`                           |
| **GitHub Actions Run**  | [Run #47360357646](https://github.com/hoangphi117/HW06/actions/runs/47360357646)                 | [Run #47360510413](https://github.com/hoangphi117/HW06/actions/runs/47360510413)                        |
| **Trạng thái Pipeline** | **SUCCESS (✅ Exit code 0)**                                                                     | **FAILURE (❌ Exit code 1)**                                                                            |
| **CI Smoke Gate Stats** | 13 requests / **13 passed / 0 failed** (`388ms`, avg `7ms`)                                      | 13 requests / **12 passed / 1 failed** (`344ms`, avg `9ms`)                                             |
| **Full Audit Suite**    | 215 requests / 175 assertions (105 passed / 70 bug-discovery failed)                             | Không chạy do gate `Run CI Regression Gate` đã chặn đúng quy trình (`if: always()` vẫn upload artifact) |

### 2.1. Chi tiết Sample Commit 1 (Toàn bộ CI Regression Gate PASS)

- **Commit URL:** <https://github.com/hoangphi117/HW06/commit/4ca2988e7eb206af82205df66dbd299ecf699d5f>
- **Actions Run URL:** <https://github.com/hoangphi117/HW06/actions/runs/47360357646>
- **Kết quả trích từ GitHub Actions Log:**
  - `Run CI Regression Gate`: `iterations: 1`, `requests: 13 (0 failed)`, `prerequest-scripts: 15 (0 failed)`, `test-scripts: 13 (0 failed)`, `assertions: 13 (0 failed)`.
  - Toàn bộ 13 kiểm thử hồi quy qua 3 FR (`FR-03` 2-step reset & single-use OTP, `FR-07` auth/cart isolation/no password leak, `FR-17` admin create -> delete coupon lifecycle) đều đạt **100% PASS**.
  - Artifact [`newman-api-test-reports`](https://github.com/hoangphi117/HW06/actions/runs/47360357646) đã được upload thành công.

### 2.2. Chi tiết Sample Commit 2 (Cố ý kích hoạt đúng 1 Test Case FAIL)

- **Commit URL:** <https://github.com/hoangphi117/HW06/commit/e142a536db689ff84b29a3ef37b15d1809928d47>
- **Actions Run URL:** <https://github.com/hoangphi117/HW06/actions/runs/47360510413>
- **Cách kích hoạt (qua [`scripts/build_ci_collection.py`](../scripts/build_ci_collection.py) `--fail1`):**
  Bật assertion kiểm tra đặc tả `SEC-07` (`resetToken` phải có đủ **6 chữ số** `/^\d{6}$/`) trên request `[FR-03] Forgot password issues resetToken`, trong khi EShop SUT thực tế chỉ sinh OTP 4 chữ số (`BUG-FR03-03` / [Issue #3](https://github.com/hoangphi117/HW06/issues/3)).
- **Log lỗi chính xác trên GitHub Actions Run #47360510413:**

```text
┌─────────────────────────┬──────────────────┬─────────────────┐
│                         │         executed │          failed │
├─────────────────────────┼──────────────────┼─────────────────┤
│              iterations │                1 │               0 │
│                requests │               13 │               0 │
│            test-scripts │               13 │               0 │
│      prerequest-scripts │               15 │               0 │
│              assertions │               13 │               1 │
└─────────────────────────┴──────────────────┴─────────────────┘

  #  failure         detail
 1.  AssertionError  [CI-GATE FAIL DEMO] OTP must be 6 digits (SEC-07)
                     expected '4232' to match /^\d{6}$/
                     at assertion:0 in test-script
                     inside "[FR-03] Forgot password issues resetToken"
##[error]Process completed with exit code 1.
```

> **Khôi phục trạng thái xanh (Green CI):** Ngay sau khi ghi nhận bằng chứng thất bại của Commit 2, pipeline được khôi phục về trạng thái PASS bằng lệnh `python scripts/build_ci_collection.py` và commit báo cáo CI/CD để nhánh `main` duy trì trạng thái **All-Passing ✅**.

![GitHub Actions CI/CD Runs (Pass #1, 1-Fail #2, Restored #3/#4)](screenshots/ci_cd.png)

---

## 3. Danh sách Tính năng Postman & Newman đã sử dụng (Checklist Mục 5.1)

|  #  | Tính năng Postman / Newman                                      | Cách áp dụng cụ thể trong dự án `HW06`                                                                                                                                                                                                                                                          | File tham chiếu                                                                                                                                      |
| :-: | :-------------------------------------------------------------- | :---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | :--------------------------------------------------------------------------------------------------------------------------------------------------- |
|  1  | **Collections & Nested Folders**                                | Tổ chức 1 Collection tổng hợp chia thành 3 nhóm folder theo chức năng (`FR-03 Forgot & Reset Password`, `FR-07 Shopping Cart`, `FR-17 Coupon Management`), mỗi folder chứa chuỗi Setup/Verify/Cleanup có thứ tự thực thi tường minh, cộng thêm 1 CI Smoke Collection gọn nhẹ.                   | [`EShop_HW06_Collection.json`](../postman/EShop_HW06_Collection.json), [`EShop_CI_Smoke_Collection.json`](../postman/EShop_CI_Smoke_Collection.json) |
|  2  | **Environments & Dynamic Variables (31 biến)**                  | Cấu hình `baseUrl` (`http://localhost:3000`), `studentId` (`23120320`), thông tin đăng nhập mẫu (`adminEmail`, `adminPassword`), và các biến động sinh trong runtime (`fr03Email`, `fr03Otp`, `fr07UserAToken`, `fr07OrderId`, `fr17AdminToken`, `fr17CouponId`, ...).                          | [`EShop_Local.postman_environment.json`](../postman/EShop_Local.postman_environment.json)                                                            |
|  3  | **Collection-level Pre-request Script**                         | Tự động chèn header `X-Student-Id: 23120320` bằng `pm.request.headers.upsert(...)` vào **100% request** và xuất log ra Console (`console.log('X-Student-Id:', sid, ...)`) phục vụ xác minh chống gian lận.                                                                                      | [`EShop_HW06_Collection.json`](../postman/EShop_HW06_Collection.json)                                                                                |
|  4  | **Request-level Pre-request Scripts**                           | Sinh email, mã coupon, timestamp duy nhất (`Date.now() + Math.random()`) cho mỗi lần chạy để tránh đụng độ dữ liệu cũ giữa các test runs.                                                                                                                                                       | [`scripts/build_collection.py`](../scripts/build_collection.py), [`scripts/build_fr17_postman.py`](../scripts/build_fr17_postman.py)                 |
|  5  | **Test Scripts & Chai Assertions (`pm.test`, `pm.expect`)**     | Viết assertion kiểm tra HTTP status code, thời gian phản hồi, schema JSON (kiểu dữ liệu & khóa bắt buộc), thông điệp lỗi, kiểm tra rò rỉ plaintext password (`SEC-01`), giá trị tiền bị thao túng (`SEC-06`), XSS unescaped (`SEC-04`), và rò rỉ stack trace (`node_modules` / `SQLITE_ERROR`). | [`scripts/build_collection.py`](../scripts/build_collection.py), [`scripts/build_fr17_postman.py`](../scripts/build_fr17_postman.py)                 |
|  6  | **Asynchronous Sub-requests (`pm.sendRequest`) & Cleanup Hook** | Dùng `pm.sendRequest()` trong script hậu xử lý `[Cleanup] Restore seed coupon state` ở cuối folder `FR-17` để tự động xóa toàn bộ coupon test (`id > 4`), giữ nguyên đúng 4 coupon gốc trong SQLite DB sau mỗi lần chạy.                                                                        | [`scripts/build_fr17_postman.py`](../scripts/build_fr17_postman.py)                                                                                  |
|  7  | **Data-Driven Testing (Collection Runner + CSV)**               | Chạy lặp tham số hóa bằng 3 file CSV riêng biệt cho **22 test iterations** (`6` bộ email biên cho `FR-03`, `8` bộ `price/quantity` biên cho `FR-07`, `8` bộ rule coupon biên cho `FR-17`).                                                                                                      | [`data_fr03.csv`](../postman/data_fr03.csv), [`data_fr07.csv`](../postman/data_fr07.csv), [`data_fr17.csv`](../postman/data_fr17.csv)                |
|  8  | **Postman Console Verification**                                | Kiểm tra trực tiếp request headers & log dòng `X-Student-Id: 23120320` trên từng API call trong Postman Console.                                                                                                                                                                                | [`reports/screenshots/call_api.png`](screenshots/call_api.png)                                                                                       |
|  9  | **Newman CLI & `newman-reporter-htmlextra`**                    | Tự động hóa thực thi local và CI bằng `newman run`, xuất song song log CLI và báo cáo HTML trực quan cho cả 3 API và 3 bộ Data-Driven.                                                                                                                                                          | [`reports/newman/`](newman/)                                                                                                                         |

![Postman Console Evidence — X-Student-Id: 23120320](screenshots/call_api.png)
