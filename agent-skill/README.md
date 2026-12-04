# Agent Skill: EShop AI-Driven API Test Generator (HW06 – G9.5)

Thư mục này chứa thiết kế và hiện thực của **AI-driven API Test Generator** theo chuẩn Agent Skill để sử dụng xuyên suốt các giai đoạn kiểm thử `FR-03`, `FR-07`, `FR-17`.

## 1. Cấu trúc thư mục

- [`eshop-api-test-generator/SKILL.md`](eshop-api-test-generator/SKILL.md): Định nghĩa Reusable Agent Skill (quy trình 4 pass tách biệt, cổng kiểm tra `>= 35` test cases/API, `PENDING_AUDIT` gate và rule ghi log).
- [`eshop-api-test-generator/references/step-prompts.md`](eshop-api-test-generator/references/step-prompts.md): Bộ prompt theo từng bước (`Spec Extraction` $\rightarrow$ `Domain Partitions` $\rightarrow$ `State Transitions` $\rightarrow$ `Security SEC-01..07` $\rightarrow$ `Schema Validation`).
- [`eshop-api-test-generator/references/ai-audit-template.md`](eshop-api-test-generator/references/ai-audit-template.md): Template chuẩn Mục 9 để ghi nhận mọi lần tương tác AI.
- [`pseudocode.md`](pseudocode.md) & [`pseudocode.py`](pseudocode.py): Mã giả chi tiết cho kiến trúc generator.
- `diagram.png` *(Bạn tự vẽ — xem hướng dẫn bên dưới)*.

---

## 2. Hướng dẫn TỰ VẼ sơ đồ `agent-skill/diagram.png` (Bắt buộc — Anti-AI-Cheat)

> [!CAUTION]
> Theo **Mục 7** và **Mục 11 (Anti-AI-Cheat Constraints)** trong đề bài:
> *"The AI test-generator diagram, which must be self-drawn — designed by you, not generated directly by an AI."*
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
   - *(Mỗi Pass đều có mũi tên nối ra **AI Audit Log** để lưu Tool + Timestamp + Prompt + Output)*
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
3. Chạy lần lượt **Pass 0 $\rightarrow$ Pass 1 $\rightarrow$ Pass 2 $\rightarrow$ Pass 3 $\rightarrow$ Pass 4** theo `references/step-prompts.md`.
4. Sau mỗi Pass, ghi ngay log vào file `reports/ai_critique_audit.md` theo mẫu `references/ai-audit-template.md` và tạo **Git commit** riêng cho từng bước.
5. *(Khuyến khích)* Quay màn hình thao tác chạy Agent Skill sinh test cho `FR-03`, upload YouTube (Unlisted/Public) để chèn link demo vào báo cáo (Mục 7).
