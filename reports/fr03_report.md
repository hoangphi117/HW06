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
