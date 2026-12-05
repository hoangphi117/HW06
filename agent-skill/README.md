# Agent Skill: EShop AI-Driven API Test Generator (HW06 – G9.5)

Thư mục này chứa thiết kế và hiện thực của **AI-driven API Test Generator** theo chuẩn Agent Skill để sử dụng xuyên suốt các giai đoạn kiểm thử `FR-03`, `FR-07`, `FR-17`.

## 1. Cấu trúc thư mục

- [`eshop-api-test-generator/SKILL.md`](eshop-api-test-generator/SKILL.md): Định nghĩa Reusable Agent Skill (quy trình 4 pass tách biệt, cổng kiểm tra `>= 35` test cases/API và `PENDING_AUDIT` gate; prompt từng bước và ghi nhận AI Audit Log do người dùng thực hiện thủ công).
- [`pseudocode.md`](pseudocode.md) & [`pseudocode.py`](pseudocode.py): Mã giả chi tiết cho kiến trúc generator.
- [`diagram.png`](diagram.png): Sơ đồ kiến trúc tự vẽ (Anti-AI-Cheat, Mục 7 & Mục 11).
- **Video Demo Agent Skill (YouTube):** <https://youtu.be/QLDdLB2AS-4>

---

## 2. Hướng dẫn TỰ VẼ sơ đồ `agent-skill/diagram.png` (Bắt buộc — Anti-AI-Cheat)

> [!CAUTION]
> Theo **Mục 7** và **Mục 11 (Anti-AI-Cheat Constraints)** trong đề bài:
> _"The AI test-generator diagram, which must be self-drawn — designed by you, not generated directly by an AI."_
> Bạn **tuyệt đối không** dùng AI sinh trực tiếp hình ảnh hay file sơ đồ. Hãy tự mở **Draw.io (diagrams.net)** hoặc **Excalidraw** và tự vẽ theo cấu trúc khớp với `pseudocode.md` dưới đây, sau đó export thành `agent-skill/diagram.png`.

### Các khối & luồng gợi ý để bạn tự vẽ:

1. **Khối Input (bên trái / trên cùng):**
   - `api_specification.md` + `FR-XX` (`FR-03`, `FR-07`, `FR-17`) + `SEC-01..SEC-07` + `StudentID`
2. **Module 1 — Spec Extractor:**
   - Trích xuất: Endpoints, Parameters & Types, Auth/Role, State Rules, Response Schemas $\rightarrow$ tạo `APIContract`.
3. **Module 2 — Iterative 4-Pass Generator (khối trung tâm, 4 nhánh tuần tự):**
   - **Pass 1:** Domain Partitions (EP & BVA, $\ge 12$ TCs)
   - **Pass 2:** State Transitions (Valid, Out-of-order, Terminal, $\ge 7$ TCs)
   - **Pass 3:** Security (`SEC-01..07`, IDOR, RBAC, SQLi/XSS, $\ge 10$ TCs)
   - **Pass 4:** Schema Validation (Status, JSON shape, No secret leak, $\ge 6$ TCs)
   - _(Prompt từng Pass và ghi nhận **AI Audit Log** được thực hiện thủ công bởi người kiểm thử)_
4. **Decision Gate (Hình thoi):**
   - `Deduplicate & Unique TCs >= 35?`
   - Nhánh **No** $\rightarrow$ quay lại `Gap Expansion Prompt` bổ sung boundary/negative cases.
   - Nhánh **Yes** $\rightarrow$ đi tiếp sang **Module 3**.
5. **Module 3 — Human Audit & Extension Gate (Cổng bắt buộc):**
   - Gắn nhãn `VALID` / `INVALID` / `INCOMPLETE` + sửa lỗi.
   - Tự thêm $\ge 5$ manual test cases + giải thích lý do AI sót.
6. **Module 4 — Exporter & Runner Output (bên phải / dưới cùng):**
   - File Excel Test Cases + Summary
   - Postman Collection (`.json`) kèm Pre-request Script `X-Student-Id: {StudentID}` $\rightarrow$ Newman (`http://localhost:3000`) + HTML Report.

---

## 3. Cách sử dụng Agent Skill cho các Giai đoạn tiếp theo

1. Chọn 1 FR cần kiểm thử (`FR-03` $\rightarrow$ `FR-07` $\rightarrow$ `FR-17`).
2. Trích xuất phần spec tương ứng từ `api_specification.md` và `README.md` của `eshop-sut`.
3. Chạy lần lượt **Pass 0 $\rightarrow$ Pass 1 $\rightarrow$ Pass 2 $\rightarrow$ Pass 3 $\rightarrow$ Pass 4** bằng cách tự nhập prompt từng bước theo hướng dẫn trong `SKILL.md`.
4. Sau mỗi Pass, tự ghi nhận prompt và kết quả vào file `reports/ai_audit_report.md` (theo Mục 9) và tạo **Git commit** riêng cho từng bước.
5. **Video Demo thực thi Agent Skill (Mục 7):** Xem minh họa chạy Skill sinh test cases cho `FR-03` tại <https://youtu.be/QLDdLB2AS-4>.
