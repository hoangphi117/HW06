# AI Critique (HW06 – API Testing)

- **Student ID:** `23120320`
- **Public GitHub Repository:** <https://github.com/hoangphi117/HW06>
- **Scope Evaluated:** `FR-03` (Forgot & Reset Password), `FR-07` (Shopping Cart), `FR-17` (Coupon Management)
- **Full AI Interaction Audit Log:** [`reports/ai_audit_report.md`](ai_audit_report.md) | [`reports/ai_audit_report.pdf`](ai_audit_report.pdf)

---

## Critical Evaluation (243 words)

Applying our custom four-pass `eshop-api-test-generator` Agent Skill significantly accelerated baseline API test design, systematically producing 114 structured test cases across `FR-03`, `FR-07`, and `FR-17` (38 per feature) covering Equivalence Partitioning, Boundary Value Analysis, State Transitions, `SEC-01`–`SEC-07`, and JSON schemas. However, strict human auditing revealed critical weaknesses showing that AI outputs cannot be trusted blindly without verification against exact backend specifications.

First, AI suffered from specification hallucinations and REST convention assumptions. Across the 114 AI-generated cases, human review flagged 7 INVALID (6.1%) and 20 INCOMPLETE (17.5%) cases. Notable hallucinations included inventing a UI-implied `confirmPassword` field (`TC_FR03_014`), a nonexistent `DELETE /api/cart/1` route (`TC_FR07_019`), and a fabricated `PUT /api/admin/coupons/:id` endpoint (`TC_FR17_018`). AI also misclassified `POST /api/reset-password` as requiring JWT auth (`TC_FR03_031`), assumed strict HTTP `201` on coupon creation instead of `200`, and referenced cross-feature endpoints without setup preconditions (`TC_FR07_020`, `TC_FR17_022`). Furthermore, 20 incomplete cases lacked post-action state verification (`GET /api/cart` or `GET /api/coupons`) or stack-trace leak assertions.

Second, AI exhibited blind spots on chained security flaws and non-trivial domain boundaries, necessitating 18 manual test cases (6 per API). AI missed exploiting public `resetToken` exposure on `admin@eshop.com` (`BUG-FR03-01`), chained plaintext password verification via `GET /api/users/me` (`BUG-FR03-02`), cross-FR cart price tampering persisting `total_amount: 1` into `GET /api/orders/:id` (`BUG-FR07-01`), Stored XSS across `POST -> GET` (`BUG-FR07-02`, `BUG-FR17-03`), JavaScript truthy coercion (`quantity: true`), impossible calendar dates (`2025-02-30`), and combined JWT-plus-body role escalation (`TC_FR17_044`). Overall, AI excels at breadth, while human auditing remains essential for contract accuracy and adversarial security depth.
