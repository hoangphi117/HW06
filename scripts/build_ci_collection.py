import argparse
import json
from pathlib import Path


def make_req(
    name: str,
    method: str,
    path: str,
    body_raw: str | None = None,
    tests: list[str] | None = None,
    prereq: list[str] | None = None,
    headers: list[dict] | None = None,
    auth_var: str | None = None,
) -> dict:
    hdrs = [{"key": "Content-Type", "value": "application/json"}]
    if auth_var:
        hdrs.append({"key": "Authorization", "value": f"Bearer {{{{{auth_var}}}}}"})
    if headers:
        hdrs.extend(headers)

    url_obj = {
        "raw": f"{{{{baseUrl}}}}{path}",
        "host": ["{{baseUrl}}"],
        "path": [p for p in path.split("?")[0].strip("/").split("/") if p],
    }
    req = {"method": method, "header": hdrs, "url": url_obj}
    if body_raw is not None:
        req["body"] = {
            "mode": "raw",
            "raw": body_raw,
            "options": {"raw": {"language": "json"}},
        }

    events = []
    if prereq:
        events.append(
            {
                "listen": "prerequest",
                "script": {"type": "text/javascript", "exec": prereq},
            }
        )
    if tests:
        events.append(
            {"listen": "test", "script": {"type": "text/javascript", "exec": tests}}
        )

    item = {"name": name, "request": req}
    if events:
        item["event"] = events
    return item


def build_ci_collection(inject_single_fail: bool = False) -> dict:
    otp_test = (
        "pm.test('[CI-GATE FAIL DEMO] OTP must be 6 digits (SEC-07)', () => { pm.expect(pm.response.json().resetToken).to.match(/^\\d{6}$/); });"
        if inject_single_fail
        else "pm.test('Forgot password returns 200 and resetToken', () => { pm.response.to.have.status(200); pm.expect(pm.response.json().resetToken).to.be.a('string').and.not.empty; });"
    )

    items = [
        # FR-03 Smoke / Regression
        make_req(
            "[FR-03] Setup isolated user & login",
            "POST",
            "/api/register",
            prereq=[
                "const ts = Date.now() + '_' + Math.floor(Math.random() * 10000);",
                "pm.environment.set('ciUserEmail', 'ci_user_' + ts + '@eshop.com');",
            ],
            body_raw='{"name": "CI User", "email": "{{ciUserEmail}}", "password": "Password123!"}',
            tests=[
                "pm.test('Register returns 200/201', () => pm.expect(pm.response.code).to.be.oneOf([200, 201]));"
            ],
        ),
        make_req(
            "[FR-03] Forgot password issues resetToken",
            "POST",
            "/api/forgot-password",
            body_raw='{"email": "{{ciUserEmail}}"}',
            tests=[
                otp_test,
                "pm.environment.set('ciOtp', String(pm.response.json().resetToken || ''));",
            ],
        ),
        make_req(
            "[FR-03] Reset password succeeds with valid token",
            "POST",
            "/api/reset-password",
            body_raw='{"email": "{{ciUserEmail}}", "resetToken": "{{ciOtp}}", "newPassword": "NewPassword123!"}',
            tests=[
                "pm.test('Reset password returns 200', () => pm.response.to.have.status(200));"
            ],
        ),
        make_req(
            "[FR-03] Reused OTP is rejected (400)",
            "POST",
            "/api/reset-password",
            body_raw='{"email": "{{ciUserEmail}}", "resetToken": "{{ciOtp}}", "newPassword": "AnotherPass123!"}',
            tests=[
                "pm.test('Consumed OTP rejected with 400', () => pm.response.to.have.status(400));"
            ],
        ),
        make_req(
            "[FR-03] Login with updated password succeeds",
            "POST",
            "/api/login",
            body_raw='{"email": "{{ciUserEmail}}", "password": "NewPassword123!"}',
            tests=[
                "pm.test('Login with new password succeeds (200)', () => pm.response.to.have.status(200));",
                "pm.environment.set('ciUserJwt', pm.response.json().token || '');",
            ],
        ),
        # FR-07 Smoke / Regression
        make_req(
            "[FR-07] Unauthenticated GET /api/cart rejected (401)",
            "GET",
            "/api/cart",
            tests=[
                "pm.test('Unauthenticated GET /api/cart returns 401', () => pm.response.to.have.status(401));"
            ],
        ),
        make_req(
            "[FR-07] Tampered JWT rejected (403)",
            "GET",
            "/api/cart",
            headers=[{"key": "Authorization", "value": "Bearer invalid.jwt.sig"}],
            tests=[
                "pm.test('Invalid JWT returns 401/403', () => pm.expect(pm.response.code).to.be.oneOf([401, 403]));"
            ],
        ),
        make_req(
            "[FR-07] Add item to cart and verify via GET /api/cart",
            "POST",
            "/api/cart",
            auth_var="ciUserJwt",
            body_raw='{"id": 1, "name": "iPhone 15 Pro Max", "price": 30000000, "quantity": 1}',
            tests=[
                "pm.test('POST /api/cart returns 200', () => pm.response.to.have.status(200));"
            ],
        ),
        make_req(
            "[FR-07] GET /api/cart returns array with added product",
            "GET",
            "/api/cart",
            auth_var="ciUserJwt",
            tests=[
                "pm.test('GET /api/cart returns non-empty array without password leak', () => {",
                "  pm.response.to.have.status(200);",
                "  pm.expect(pm.response.json()).to.be.an('array').and.not.empty;",
                "  pm.expect(pm.response.text()).to.not.include('\"password\"');",
                "});",
            ],
        ),
        # FR-17 Smoke / Regression
        make_req(
            "[FR-17] Login Admin",
            "POST",
            "/api/login",
            body_raw='{"email": "{{adminEmail}}", "password": "{{adminPassword}}"}',
            tests=[
                "pm.test('Admin login returns 200', () => pm.response.to.have.status(200));",
                "pm.environment.set('ciAdminJwt', pm.response.json().token || '');",
            ],
        ),
        make_req(
            "[FR-17] Unauthenticated GET /api/coupons rejected (401)",
            "GET",
            "/api/coupons",
            tests=[
                "pm.test('Unauthenticated GET /api/coupons returns 401', () => pm.response.to.have.status(401));"
            ],
        ),
        make_req(
            "[FR-17] Admin create -> list -> delete coupon lifecycle",
            "POST",
            "/api/admin/coupons",
            auth_var="ciAdminJwt",
            prereq=["pm.environment.set('ciCouponCode', 'CI_' + Date.now());"],
            body_raw='{"code": "{{ciCouponCode}}", "type": "percent", "discount_value": 10, "min_order_amount": 0, "expired_at": "2027-12-31", "max_uses_per_user": 1}',
            tests=[
                "pm.test('Admin creates coupon (200)', () => pm.response.to.have.status(200));",
                "pm.environment.set('ciCouponId', String(pm.response.json().id || '0'));",
            ],
        ),
        make_req(
            "[FR-17] Delete created CI coupon",
            "DELETE",
            "/api/admin/coupons/{{ciCouponId}}",
            auth_var="ciAdminJwt",
            tests=[
                "pm.test('Admin deletes coupon (200)', () => pm.response.to.have.status(200));"
            ],
        ),
    ]

    return {
        "info": {
            "_postman_id": "a1b2c3d4-2312-0320-cccc-000000000001",
            "name": "EShop_HW06_CI_Smoke_Suite",
            "description": "CI/CD Regression Gate for EShop SUT (FR-03, FR-07, FR-17) - Student ID: 23120320",
            "schema": "https://schema.getpostman.com/json/collection/v2.1.0/collection.json",
        },
        "event": [
            {
                "listen": "prerequest",
                "script": {
                    "type": "text/javascript",
                    "exec": [
                        "const sid = pm.environment.get('studentId') || '23120320';",
                        "pm.request.headers.upsert({ key: 'X-Student-Id', value: sid });",
                    ],
                },
            }
        ],
        "item": items,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--fail1",
        action="store_true",
        help="Enable 1 failing assertion to demonstrate CI failure detection",
    )
    args = parser.parse_args()
    col = build_ci_collection(inject_single_fail=args.fail1)
    out = Path("postman/EShop_CI_Smoke_Collection.json")
    out.write_text(json.dumps(col, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Wrote {out} (fail1={args.fail1}, items={len(col['item'])})")
