# Bug Report — EShop SUT (HW06 API Testing)

Tài liệu tổng hợp các lỗi thật phát hiện được trong quá trình chạy Postman + Newman trên `http://localhost:3000`. Mỗi lỗi đều đã được báo cáo công khai tại trang **GitHub Issues** của repository [`hoangphi117/HW06`](https://github.com/hoangphi117/HW06/issues).

---

## 1. Tổng hợp lỗi API 1 — `FR-03` (Forgot Password & Reset Password)

| Bug ID | Mức độ | Liên quan Spec / SEC | Tóm tắt lỗi | Test Case phát hiện | Nguồn phát hiện | GitHub Issue |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **BUG-FR03-01** | **Critical** | `SEC-07` | `POST /api/forgot-password` không xác thực trả thẳng `resetToken` trong response JSON (kể cả `admin@eshop.com`), dẫn tới chiếm quyền Admin tức thì. | `TC_FR03_029`, `TC_FR03_039` | AI + **Manual Extension** | [#1](https://github.com/hoangphi117/HW06/issues/1) |
| **BUG-FR03-02** | **Critical** | `SEC-01` | Mật khẩu sau khi đặt lại được lưu và trả về dạng **plaintext** (`"password": "NewPass@123"`) trong `GET /api/users/me`. | `TC_FR03_044` | **Manual Extension (AI bỏ sót)** | [#2](https://github.com/hoangphi117/HW06/issues/2) |
| **BUG-FR03-03** | **High** | `FR-03`, `SEC-07` | OTP sinh ra chỉ có **4 chữ số** (VD: `7697`, `8568`) thay vì tối thiểu **6 chữ số** như đặc tả. | `TC_FR03_001`, `TC_FR03_021`, `TC_FR03_028` | AI-Generated | [#3](https://github.com/hoangphi117/HW06/issues/3) |
| **BUG-FR03-04** | **High** | `SEC-07` | `POST /api/reset-password` không có rate-limit / khóa OTP sau 5+ lần nhập sai liên tiếp, cho phép brute-force 9.000 mã 4 chữ số. | `TC_FR03_032` | AI-Generated (Audited) | [#4](https://github.com/hoangphi117/HW06/issues/4) |
| **BUG-FR03-05** | **Medium** | `FR-01`, `FR-03` | `POST /api/reset-password` chấp nhận mật khẩu yếu 7 ký tự (`"Abc@123"`, trả về `200 OK`) thay vì từ chối `400` (`min = 8`). | `TC_FR03_009` | AI-Generated | [#5](https://github.com/hoangphi117/HW06/issues/5) |
| **BUG-FR03-06** | **Medium** | `FR-03`, `SEC-07` | `POST /api/forgot-password` bỏ qua kiểm tra đầu vào (`""`, `null`, `{}`, `12345`, sai định dạng, khoảng trắng) và trả về `404` thay vì `400`, đồng thời gây lộ sự tồn tại của email (Email Enumeration). | `TC_FR03_003`–`007`, `035`, `041`, `043`, `data_fr03.csv` | AI + **Manual Extension** | [#7](https://github.com/hoangphi117/HW06/issues/7) |
| **BUG-FR03-07** | **Medium** | Error Handling | Gửi JSON sai cú pháp (`{invalid-json`) tới `POST /api/forgot-password` trả về trang HTML mặc định của Express làm lộ `SyntaxError` và đường dẫn `node_modules`. | `TC_FR03_037` | AI-Generated (Audited) | [#6](https://github.com/hoangphi117/HW06/issues/6) |

> [!NOTE]
> **Ghi chú bằng chứng ảnh (Screenshots):** Toàn bộ chi tiết request/response đã được lưu trong [`reports/newman/fr03_newman_report.html`](newman/fr03_newman_report.html) và [`reports/newman/fr03_newman_cli.txt`](newman/fr03_newman_cli.txt). Hãy đính kèm ảnh chụp màn hình Postman/Newman tương ứng vào từng GitHub Issue `#1`–`#7` và lưu bản sao vào `reports/screenshots/`.
