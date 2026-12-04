import json
from pathlib import Path
import build_fr03_postman as fr03_mod
import build_fr17_postman as fr17_mod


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

    raw_url = f"{{{{baseUrl}}}}{path}"
    path_only = path.split("?")[0]
    url_obj = {
        "raw": raw_url,
        "host": ["{{baseUrl}}"],
        "path": [p for p in path_only.strip("/").split("/") if p],
    }
    if "?" in path:
        qs = path.split("?", 1)[1]
        url_obj["query"] = [
            {"key": kv.split("=", 1)[0], "value": kv.split("=", 1)[1] if "=" in kv else ""}
            for kv in qs.split("&")
            if kv
        ]

    req = {
        "method": method,
        "header": hdrs,
        "url": url_obj,
    }
    if body_raw is not None:
        req["body"] = {"mode": "raw", "raw": body_raw, "options": {"raw": {"language": "json"}}}

    events = []
    if prereq:
        events.append({"listen": "prerequest", "script": {"type": "text/javascript", "exec": prereq}})
    if tests:
        events.append({"listen": "test", "script": {"type": "text/javascript", "exec": tests}})

    item = {"name": name, "request": req}
    if events:
        item["event"] = events
    return item


def build_fr07_items() -> list[dict]:
    items = []

    # Setup: register and login 3 isolated users (A, B, C) + login Admin
    items.append(
        make_req(
            "[Setup] Register FR-07 User A",
            "POST",
            "/api/register",
            prereq=[
                "const ts = Date.now() + '_' + Math.floor(Math.random() * 10000);",
                "pm.environment.set('fr07UserA', 'fr07_userA_' + ts + '@eshop.com');",
                "pm.environment.set('fr07UserB', 'fr07_userB_' + ts + '@eshop.com');",
                "pm.environment.set('fr07UserC', 'fr07_userC_' + ts + '@eshop.com');",
            ],
            body_raw='{"name": "FR07 User A", "email": "{{fr07UserA}}", "password": "Password123!"}',
            tests=["pm.test('[Setup] Register User A succeeds', () => pm.expect(pm.response.code).to.be.oneOf([200, 201]));"],
        )
    )
    items.append(
        make_req(
            "[Setup] Login FR-07 User A",
            "POST",
            "/api/login",
            body_raw='{"email": "{{fr07UserA}}", "password": "Password123!"}',
            tests=[
                "pm.test('[Setup] Login User A succeeds', () => pm.response.to.have.status(200));",
                "pm.environment.set('fr07JwtA', pm.response.json().token || '');",
            ],
        )
    )
    items.append(
        make_req(
            "[Setup] Register FR-07 User B",
            "POST",
            "/api/register",
            body_raw='{"name": "FR07 User B", "email": "{{fr07UserB}}", "password": "Password123!"}',
            tests=["pm.test('[Setup] Register User B succeeds', () => pm.expect(pm.response.code).to.be.oneOf([200, 201]));"],
        )
    )
    items.append(
        make_req(
            "[Setup] Login FR-07 User B",
            "POST",
            "/api/login",
            body_raw='{"email": "{{fr07UserB}}", "password": "Password123!"}',
            tests=[
                "pm.test('[Setup] Login User B succeeds', () => pm.response.to.have.status(200));",
                "pm.environment.set('fr07JwtB', pm.response.json().token || '');",
            ],
        )
    )
    items.append(
        make_req(
            "[Setup] Register FR-07 User C (for Tampering/XSS isolation)",
            "POST",
            "/api/register",
            body_raw='{"name": "FR07 User C", "email": "{{fr07UserC}}", "password": "Password123!"}',
            tests=["pm.test('[Setup] Register User C succeeds', () => pm.expect(pm.response.code).to.be.oneOf([200, 201]));"],
        )
    )
    items.append(
        make_req(
            "[Setup] Login FR-07 User C",
            "POST",
            "/api/login",
            body_raw='{"email": "{{fr07UserC}}", "password": "Password123!"}',
            tests=[
                "pm.test('[Setup] Login User C succeeds', () => pm.response.to.have.status(200));",
                "pm.environment.set('fr07JwtC', pm.response.json().token || '');",
            ],
        )
    )
    items.append(
        make_req(
            "[Setup] Login Admin (for cross-user verification)",
            "POST",
            "/api/login",
            body_raw='{"email": "{{adminEmail}}", "password": "{{adminPassword}}"}',
            tests=[
                "pm.test('[Setup] Admin login succeeds', () => pm.response.to.have.status(200));",
                "pm.environment.set('fr07AdminJwt', pm.response.json().token || '');",
            ],
        )
    )

    # TC_FR07_015 (Initial empty cart state for newly registered User A)
    items.append(
        make_req(
            "TC_FR07_015 - Initial empty cart state for newly registered user",
            "GET",
            "/api/cart",
            auth_var="fr07JwtA",
            tests=[
                "pm.test('Status 200 and cart is initially empty array', () => {",
                "  pm.response.to.have.status(200);",
                "  const j = pm.response.json();",
                "  const arr = Array.isArray(j) ? j : (j.items || j.cart || []);",
                "  pm.expect(arr).to.be.an('array').that.is.empty;",
                "});",
            ],
        )
    )

    # TC_FR07_001 (Min quantity = 1)
    items.append(
        make_req(
            "TC_FR07_001 - Add valid product with minimum valid quantity (min=1)",
            "POST",
            "/api/cart",
            auth_var="fr07JwtA",
            body_raw='{"id": 1, "name": "iPhone 15 Pro Max", "price": 30000000, "quantity": 1}',
            tests=["pm.test('Status is 200/201', () => pm.expect(pm.response.code).to.be.oneOf([200, 201]));"],
        )
    )

    # TC_FR07_016 (Empty -> Populated state verified via GET /api/cart)
    items.append(
        make_req(
            "TC_FR07_016 - Empty -> Populated state transition after adding item",
            "GET",
            "/api/cart",
            auth_var="fr07JwtA",
            tests=[
                "pm.test('Cart contains product id=1 with quantity=1', () => {",
                "  pm.response.to.have.status(200);",
                "  const j = pm.response.json();",
                "  const arr = Array.isArray(j) ? j : (j.items || j.cart || []);",
                "  pm.expect(arr.length).to.eql(1);",
                "  pm.expect(arr[0].quantity).to.eql(1);",
                "});",
            ],
        )
    )

    # TC_FR07_017 (Adding same product id merges quantity)
    items.append(
        make_req(
            "TC_FR07_017 - Adding same product id merges quantity (1 + 2 = 3)",
            "POST",
            "/api/cart",
            auth_var="fr07JwtA",
            body_raw='{"id": 1, "name": "iPhone 15 Pro Max", "price": 30000000, "quantity": 2}',
            tests=["pm.test('Add same product succeeds (200)', () => pm.expect(pm.response.code).to.be.oneOf([200, 201]));"],
        )
    )
    items.append(
        make_req(
            "[Verify TC_FR07_017] GET /api/cart confirms single merged row qty=3",
            "GET",
            "/api/cart",
            auth_var="fr07JwtA",
            tests=[
                "pm.test('Single entry for id=1 with merged quantity=3', () => {",
                "  pm.response.to.have.status(200);",
                "  const j = pm.response.json();",
                "  const arr = Array.isArray(j) ? j : (j.items || j.cart || []);",
                "  const matches = arr.filter(x => (x.product_id || x.id) === 1);",
                "  pm.expect(matches.length).to.eql(1);",
                "  pm.expect(matches[0].quantity).to.eql(3);",
                "});",
            ],
        )
    )

    # TC_FR07_019 (Third add increments monotonically without overwriting)
    items.append(
        make_req(
            "TC_FR07_019 - Adding third time accumulates quantity monotonically (3 + 2 = 5)",
            "POST",
            "/api/cart",
            auth_var="fr07JwtA",
            body_raw='{"id": 1, "name": "iPhone 15 Pro Max", "price": 30000000, "quantity": 2}',
            tests=["pm.test('Third add succeeds (200)', () => pm.expect(pm.response.code).to.be.oneOf([200, 201]));"],
        )
    )
    items.append(
        make_req(
            "[Verify TC_FR07_019] GET /api/cart confirms qty=5",
            "GET",
            "/api/cart",
            auth_var="fr07JwtA",
            tests=[
                "pm.test('Accumulated quantity is 5', () => {",
                "  pm.response.to.have.status(200);",
                "  const j = pm.response.json();",
                "  const arr = Array.isArray(j) ? j : (j.items || j.cart || []);",
                "  const matches = arr.filter(x => (x.product_id || x.id) === 1);",
                "  pm.expect(matches.length).to.eql(1);",
                "  pm.expect(matches[0].quantity).to.eql(5);",
                "});",
            ],
        )
    )

    # TC_FR07_018 (Adding distinct product id=2)
    items.append(
        make_req(
            "TC_FR07_018 - Adding distinct product id=2 creates second entry",
            "POST",
            "/api/cart",
            auth_var="fr07JwtA",
            body_raw='{"id": 2, "name": "Samsung Galaxy S24 Ultra", "price": 28000000, "quantity": 1}',
            tests=["pm.test('Add distinct item succeeds (200)', () => pm.expect(pm.response.code).to.be.oneOf([200, 201]));"],
        )
    )
    items.append(
        make_req(
            "[Verify TC_FR07_018] GET /api/cart confirms 2 distinct items",
            "GET",
            "/api/cart",
            auth_var="fr07JwtA",
            tests=[
                "pm.test('Cart has 2 distinct items', () => {",
                "  pm.response.to.have.status(200);",
                "  const j = pm.response.json();",
                "  const arr = Array.isArray(j) ? j : (j.items || j.cart || []);",
                "  pm.expect(arr.length).to.eql(2);",
                "});",
            ],
        )
    )

    # TC_FR07_033, TC_FR07_034, TC_FR07_038 (Schema checks on populated GET /api/cart)
    items.append(
        make_req(
            "TC_FR07_033 - Success response schema on GET /api/cart",
            "GET",
            "/api/cart",
            auth_var="fr07JwtA",
            tests=[
                "pm.test('200 JSON array response', () => {",
                "  pm.response.to.have.status(200);",
                "  pm.expect(pm.response.headers.get('Content-Type')).to.include('application/json');",
                "  const j = pm.response.json();",
                "  const arr = Array.isArray(j) ? j : (j.items || j.cart);",
                "  pm.expect(arr).to.be.an('array');",
                "});",
            ],
        )
    )
    items.append(
        make_req(
            "TC_FR07_034 - Cart item fields and types match spec",
            "GET",
            "/api/cart",
            auth_var="fr07JwtA",
            tests=[
                "pm.test('Each item has numeric id/product_id, string name, positive price, integer quantity >= 1', () => {",
                "  pm.response.to.have.status(200);",
                "  const j = pm.response.json();",
                "  const arr = Array.isArray(j) ? j : (j.items || j.cart || []);",
                "  pm.expect(arr.length).to.be.above(0);",
                "  arr.forEach(item => {",
                "    pm.expect(item.id || item.product_id).to.be.a('number');",
                "    pm.expect(item.name).to.be.a('string').and.not.empty;",
                "    pm.expect(item.price).to.be.a('number').and.above(0);",
                "    pm.expect(item.quantity).to.be.a('number').and.at.least(1);",
                "  });",
                "});",
            ],
        )
    )
    items.append(
        make_req(
            "TC_FR07_038 - Response excludes sensitive user fields (password/token)",
            "GET",
            "/api/cart",
            auth_var="fr07JwtA",
            tests=[
                "pm.test('No password or token leaked in GET /api/cart', () => {",
                "  pm.response.to.have.status(200);",
                "  const txt = pm.response.text();",
                "  pm.expect(txt).to.not.include('\"password\"');",
                "  pm.expect(txt).to.not.include('jwt');",
                "});",
            ],
        )
    )

    # TC_FR07_022 (Cart persistence across re-login)
    items.append(
        make_req(
            "[Helper TC_FR07_022] Re-login User A for fresh JWT",
            "POST",
            "/api/login",
            body_raw='{"email": "{{fr07UserA}}", "password": "Password123!"}',
            tests=[
                "pm.response.to.have.status(200);",
                "pm.environment.set('fr07JwtA', pm.response.json().token || '');",
            ],
        )
    )
    items.append(
        make_req(
            "TC_FR07_022 - Cart persistence across re-login (same user new JWT)",
            "GET",
            "/api/cart",
            auth_var="fr07JwtA",
            tests=[
                "pm.test('Cart still contains 2 items after re-login', () => {",
                "  pm.response.to.have.status(200);",
                "  const j = pm.response.json();",
                "  const arr = Array.isArray(j) ? j : (j.items || j.cart || []);",
                "  pm.expect(arr.length).to.eql(2);",
                "});",
            ],
        )
    )

    # TC_FR07_020 & TC_FR07_021 (Checkout clears cart, re-add starts fresh)
    items.append(
        make_req(
            "[Setup TC_FR07_020] Checkout populated cart for User A",
            "POST",
            "/api/checkout",
            auth_var="fr07JwtA",
            body_raw='{"total_amount": 178000000, "shipping_address": "123 Le Loi, Q1, TP.HCM"}',
            tests=["pm.test('Checkout succeeds (200/201)', () => pm.expect(pm.response.code).to.be.oneOf([200, 201]));"],
        )
    )
    items.append(
        make_req(
            "TC_FR07_020 - Cart state resets to empty after successful checkout",
            "GET",
            "/api/cart",
            auth_var="fr07JwtA",
            tests=[
                "pm.test('Cart is empty after checkout', () => {",
                "  pm.response.to.have.status(200);",
                "  const j = pm.response.json();",
                "  const arr = Array.isArray(j) ? j : (j.items || j.cart || []);",
                "  pm.expect(arr).to.be.an('array').that.is.empty;",
                "});",
            ],
        )
    )
    items.append(
        make_req(
            "TC_FR07_021 - Re-add product after checkout starts fresh from new quantity=1",
            "POST",
            "/api/cart",
            auth_var="fr07JwtA",
            body_raw='{"id": 1, "name": "iPhone 15 Pro Max", "price": 30000000, "quantity": 1}',
            tests=["pm.test('Re-add after checkout succeeds', () => pm.expect(pm.response.code).to.be.oneOf([200, 201]));"],
        )
    )
    items.append(
        make_req(
            "[Verify TC_FR07_021] GET /api/cart confirms fresh qty=1 (not 6)",
            "GET",
            "/api/cart",
            auth_var="fr07JwtA",
            tests=[
                "pm.test('Cart has fresh quantity=1', () => {",
                "  pm.response.to.have.status(200);",
                "  const j = pm.response.json();",
                "  const arr = Array.isArray(j) ? j : (j.items || j.cart || []);",
                "  pm.expect(arr.length).to.eql(1);",
                "  pm.expect(arr[0].quantity).to.eql(1);",
                "});",
            ],
        )
    )

    # TC_FR07_026 (Cart isolation between User A and User B)
    items.append(
        make_req(
            "TC_FR07_026 - Cart isolation between User A and User B (IDOR check)",
            "GET",
            "/api/cart",
            auth_var="fr07JwtB",
            tests=[
                "pm.test('User B cart is completely isolated and empty', () => {",
                "  pm.response.to.have.status(200);",
                "  const j = pm.response.json();",
                "  const arr = Array.isArray(j) ? j : (j.items || j.cart || []);",
                "  pm.expect(arr).to.be.an('array').that.is.empty;",
                "});",
            ],
        )
    )

    # TC_FR07_002 (Normal quantity > 1 on User B) + TC_FR07_035 (POST schema)
    items.append(
        make_req(
            "TC_FR07_002 - Add valid product with quantity=5 (normal partition)",
            "POST",
            "/api/cart",
            auth_var="fr07JwtB",
            body_raw='{"id": 1, "name": "iPhone 15 Pro Max", "price": 30000000, "quantity": 5}',
            tests=["pm.test('Status is 200/201', () => pm.expect(pm.response.code).to.be.oneOf([200, 201]));"],
        )
    )
    items.append(
        make_req(
            "TC_FR07_035 - Success response schema on POST /api/cart",
            "POST",
            "/api/cart",
            auth_var="fr07JwtB",
            body_raw='{"id": 2, "name": "Samsung Galaxy S24 Ultra", "price": 28000000, "quantity": 1}',
            tests=[
                "pm.test('Status 200/201 and application/json response', () => {",
                "  pm.expect(pm.response.code).to.be.oneOf([200, 201]);",
                "  pm.expect(pm.response.headers.get('Content-Type')).to.include('application/json');",
                "  pm.expect(pm.response.json()).to.be.an('object');",
                "});",
            ],
        )
    )

    # TC_FR07_003 - 014 (Domain Partitions Negative & Boundary checks using User B)
    domain_neg_cases = [
        ("TC_FR07_003", "Zero quantity rejected (min-1 boundary)", '{"id": 1, "name": "iPhone 15 Pro Max", "price": 30000000, "quantity": 0}', [400]),
        ("TC_FR07_004", "Negative quantity rejected", '{"id": 1, "name": "iPhone 15 Pro Max", "price": 30000000, "quantity": -3}', [400]),
        ("TC_FR07_005", "Decimal/float quantity rejected", '{"id": 1, "name": "iPhone 15 Pro Max", "price": 30000000, "quantity": 1.5}', [400]),
        ("TC_FR07_006", "Wrong data type for quantity (string)", '{"id": 1, "name": "iPhone 15 Pro Max", "price": 30000000, "quantity": "two"}', [400]),
        ("TC_FR07_007", "Zero price rejected (price <= 0 boundary)", '{"id": 1, "name": "iPhone 15 Pro Max", "price": 0, "quantity": 1}', [400]),
        ("TC_FR07_008", "Negative price rejected", '{"id": 1, "name": "iPhone 15 Pro Max", "price": -10000, "quantity": 1}', [400]),
        ("TC_FR07_009", "Non-existent product id rejected", '{"id": 999999, "name": "Ghost Item", "price": 100000, "quantity": 1}', [400, 404]),
        ("TC_FR07_010", "Negative product id rejected", '{"id": -1, "name": "Invalid ID", "price": 100000, "quantity": 1}', [400, 404]),
        ("TC_FR07_011", "Empty product name rejected", '{"id": 1, "name": "", "price": 30000000, "quantity": 1}', [400]),
        ("TC_FR07_012", "Missing required fields (empty JSON body)", "{}", [400]),
        ("TC_FR07_013", "Null values for id and quantity", '{"id": null, "name": "iPhone 15 Pro Max", "price": 30000000, "quantity": null}', [400]),
        ("TC_FR07_014", "Very large quantity boundary check without server crash", '{"id": 1, "name": "iPhone 15 Pro Max", "price": 30000000, "quantity": 1000000}', [400]),
    ]
    for tc_id, title, payload, expected_codes in domain_neg_cases:
        codes_str = ", ".join(str(c) for c in expected_codes)
        items.append(
            make_req(
                f"{tc_id} - {title}",
                "POST",
                "/api/cart",
                auth_var="fr07JwtB",
                body_raw=payload,
                tests=[f"pm.test('Rejects invalid domain input ({codes_str})', () => pm.expect(pm.response.code).to.be.oneOf([{codes_str}]));"],
            )
        )

    # TC_FR07_023 - 025, 032, 036 (Authentication & JWT Security SEC-02)
    items.append(
        make_req(
            "TC_FR07_023 - Unauthenticated GET /api/cart without Authorization header (SEC-02)",
            "GET",
            "/api/cart",
            tests=["pm.test('Rejects unauthenticated GET with 401/403', () => pm.expect(pm.response.code).to.be.oneOf([401, 403]));"],
        )
    )
    items.append(
        make_req(
            "TC_FR07_024 - Unauthenticated POST /api/cart without Authorization header (SEC-02)",
            "POST",
            "/api/cart",
            body_raw='{"id": 1, "name": "iPhone 15 Pro Max", "price": 30000000, "quantity": 1}',
            tests=["pm.test('Rejects unauthenticated POST with 401/403', () => pm.expect(pm.response.code).to.be.oneOf([401, 403]));"],
        )
    )
    items.append(
        make_req(
            "TC_FR07_025 - Malformed or invalid JWT token rejected (SEC-02)",
            "GET",
            "/api/cart",
            headers=[{"key": "Authorization", "value": "Bearer invalid.jwt.token"}],
            tests=["pm.test('Rejects malformed JWT with 401/403', () => pm.expect(pm.response.code).to.be.oneOf([401, 403]));"],
        )
    )
    items.append(
        make_req(
            "TC_FR07_032 - Tampered JWT signature rejected (SEC-02)",
            "GET",
            "/api/cart",
            headers=[{"key": "Authorization", "value": "Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpZCI6MSwicm9sZSI6ImFkbWluIn0.TAMPERED_SIGNATURE_12345"}],
            tests=["pm.test('Rejects forged JWT signature with 401/403', () => pm.expect(pm.response.code).to.be.oneOf([401, 403]));"],
        )
    )
    items.append(
        make_req(
            "TC_FR07_036 - Error response schema on unauthenticated 401 request",
            "GET",
            "/api/cart",
            tests=[
                "pm.test('401/403 JSON error schema', () => {",
                "  pm.expect(pm.response.code).to.be.oneOf([401, 403]);",
                "  pm.expect(pm.response.headers.get('Content-Type')).to.include('application/json');",
                "  const j = pm.response.json();",
                "  pm.expect(j.error || j.message).to.be.a('string');",
                "});",
            ],
        )
    )
    items.append(
        make_req(
            "TC_FR07_037 - Error response schema on invalid body (400)",
            "POST",
            "/api/cart",
            auth_var="fr07JwtB",
            body_raw='{"quantity": -1}',
            tests=[
                "pm.test('400 JSON error without stack trace', () => {",
                "  pm.response.to.have.status(400);",
                "  pm.expect(pm.response.headers.get('Content-Type')).to.include('application/json');",
                "  const txt = pm.response.text();",
                "  pm.expect(txt).to.not.include('node_modules');",
                "});",
            ],
        )
    )

    # TC_FR07_027 + TC_FR07_039 (Client-side price tampering using User C)
    items.append(
        make_req(
            "TC_FR07_027 - Client-side price tampering sending price=1 for 30M VND product (SEC-06)",
            "POST",
            "/api/cart",
            auth_var="fr07JwtC",
            body_raw='{"id": 1, "name": "iPhone 15 Pro Max", "price": 1, "quantity": 1}',
            tests=["pm.test('Status 200 or 400', () => pm.expect(pm.response.code).to.be.oneOf([200, 201, 400]));"],
        )
    )
    items.append(
        make_req(
            "TC_FR07_039 - [Manual] Persisted price integrity check via GET /api/cart (SEC-06)",
            "GET",
            "/api/cart",
            auth_var="fr07JwtC",
            tests=[
                "pm.test('SEC-06: Cart MUST store authoritative DB price 30000000, NOT client-tampered price=1', () => {",
                "  pm.response.to.have.status(200);",
                "  const j = pm.response.json();",
                "  const arr = Array.isArray(j) ? j : (j.items || j.cart || []);",
                "  const item = arr.find(x => (x.product_id || x.id) === 1);",
                "  if (item) pm.expect(item.price).to.eql(30000000);",
                "});",
            ],
        )
    )

    # TC_FR07_041 (Manual: Cross-FR checkout impact of tampered cart price)
    items.append(
        make_req(
            "TC_FR07_041 - [Manual] Cross-FR impact: tampered cart price into POST /api/checkout (SEC-06 / FR-08)",
            "POST",
            "/api/checkout",
            auth_var="fr07JwtC",
            body_raw='{"total_amount": 1, "shipping_address": "123 Le Loi, Q1"}',
            tests=[
                "const j = pm.response.json();",
                "if (j && j.orderId) pm.environment.set('fr07OrderId', String(j.orderId));",
                "pm.test('SEC-06 / FR-08: Checkout with tampered total_amount=1 should be rejected (400/422)', () => {",
                "  pm.expect(pm.response.code).to.be.oneOf([400, 422]);",
                "});",
            ],
        )
    )
    items.append(
        make_req(
            "[Verify TC_FR07_041] GET /api/orders/{{fr07OrderId}} checks if 1 VND order was persisted",
            "GET",
            "/api/orders/{{fr07OrderId}}",
            auth_var="fr07JwtC",
            tests=[
                "pm.test('Order total_amount MUST equal authoritative DB price 30000000, NOT 1 VND', () => {",
                "  pm.response.to.have.status(200);",
                "  pm.expect(pm.response.json().total_amount).to.eql(30000000);",
                "});",
            ],
        )
    )

    # TC_FR07_040 (Manual: State conflict when merging same product id=1 with tampered price)
    items.append(
        make_req(
            "[Helper TC_FR07_040] Add product id=1 with real price 30000000 to User C",
            "POST",
            "/api/cart",
            auth_var="fr07JwtC",
            body_raw='{"id": 1, "name": "iPhone 15 Pro Max", "price": 30000000, "quantity": 1}',
            tests=["pm.expect(pm.response.code).to.be.oneOf([200, 201]);"],
        )
    )
    items.append(
        make_req(
            "[Helper TC_FR07_040] Add same product id=1 with tampered price=1",
            "POST",
            "/api/cart",
            auth_var="fr07JwtC",
            body_raw='{"id": 1, "name": "iPhone 15 Pro Max", "price": 1, "quantity": 1}',
            tests=["pm.expect(pm.response.code).to.be.oneOf([200, 201, 400]);"],
        )
    )
    items.append(
        make_req(
            "TC_FR07_040 - [Manual] Merge state conflict retains authoritative price 30000000",
            "GET",
            "/api/cart",
            auth_var="fr07JwtC",
            tests=[
                "pm.test('Merged item keeps price 30000000 without price overwrite', () => {",
                "  pm.response.to.have.status(200);",
                "  const j = pm.response.json();",
                "  const arr = Array.isArray(j) ? j : (j.items || j.cart || []);",
                "  const matches = arr.filter(x => (x.product_id || x.id) === 1);",
                "  pm.expect(matches.length).to.eql(1);",
                "  pm.expect(matches[0].price).to.eql(30000000);",
                "});",
            ],
        )
    )

    # TC_FR07_028 (Mass assignment user_id=1)
    items.append(
        make_req(
            "[Helper TC_FR07_028] Count Admin cart items before test",
            "GET",
            "/api/cart",
            auth_var="fr07AdminJwt",
            tests=[
                "pm.response.to.have.status(200);",
                "const j = pm.response.json();",
                "const arr = Array.isArray(j) ? j : (j.items || j.cart || []);",
                "pm.environment.set('fr07AdminCartCountBefore', String(arr.length));",
            ],
        )
    )
    items.append(
        make_req(
            "TC_FR07_028 - Mass assignment attempting to inject user_id=1 (SEC-06)",
            "POST",
            "/api/cart",
            auth_var="fr07JwtC",
            body_raw='{"id": 3, "name": "MacBook Pro M3", "price": 45000000, "quantity": 1, "user_id": 1}',
            tests=["pm.test('Status 200 or 400', () => pm.expect(pm.response.code).to.be.oneOf([200, 201, 400]));"],
        )
    )
    items.append(
        make_req(
            "[Verify TC_FR07_028] Confirm Admin cart unaffected by User C mass assignment",
            "GET",
            "/api/cart",
            auth_var="fr07AdminJwt",
            tests=[
                "pm.test('Admin cart item count unchanged', () => {",
                "  pm.response.to.have.status(200);",
                "  const j = pm.response.json();",
                "  const arr = Array.isArray(j) ? j : (j.items || j.cart || []);",
                "  pm.expect(arr.length).to.eql(Number(pm.environment.get('fr07AdminCartCountBefore')));",
                "});",
            ],
        )
    )

    # TC_FR07_029, TC_FR07_030, TC_FR07_031 (SQLi & XSS)
    items.append(
        make_req(
            "TC_FR07_029 - SQL injection payload in product id field (SEC-05)",
            "POST",
            "/api/cart",
            auth_var="fr07JwtC",
            body_raw='{"id": "1 OR 1=1", "name": "SQLi", "price": 100000, "quantity": 1}',
            tests=["pm.test('Rejects SQLi in product id cleanly (400/404, no 500)', () => pm.expect(pm.response.code).to.be.oneOf([400, 404]));"],
        )
    )
    items.append(
        make_req(
            "TC_FR07_030 - SQL injection payload in product name field (SEC-05)",
            "POST",
            "/api/cart",
            auth_var="fr07JwtC",
            body_raw='{"id": 4, "name": "\'; DROP TABLE cart; --", "price": 6000000, "quantity": 1}',
            tests=["pm.test('Handled safely without 500 DB crash', () => pm.expect(pm.response.code).to.be.oneOf([200, 201, 400]));"],
        )
    )
    items.append(
        make_req(
            "[Verify TC_FR07_030] GET /api/cart confirms cart table still intact",
            "GET",
            "/api/cart",
            auth_var="fr07JwtC",
            tests=["pm.test('Cart endpoint still operational (200)', () => pm.response.to.have.status(200));"],
        )
    )
    items.append(
        make_req(
            "TC_FR07_031 - XSS script tag payload in product name field (SEC-04)",
            "POST",
            "/api/cart",
            auth_var="fr07JwtC",
            body_raw='{"id": 5, "name": "<script>alert(\'xss\')</script>", "price": 4000000, "quantity": 1}',
            tests=[
                "pm.test('Rejects or sanitizes XSS payload (does not echo unescaped script)', () => {",
                "  if (pm.response.code === 200 || pm.response.code === 201) {",
                "    pm.expect(pm.response.text()).to.not.include('<script>');",
                "  } else {",
                "    pm.expect(pm.response.code).to.eql(400);",
                "  }",
                "});",
            ],
        )
    )

    # TC_FR07_042, TC_FR07_043, TC_FR07_044 (Remaining Manual Extensions)
    items.append(
        make_req(
            "TC_FR07_042 - [Manual] Horizontal IDOR via ?user_id=1 query parameter (SEC-02)",
            "GET",
            "/api/cart?user_id=1",
            auth_var="fr07JwtB",
            tests=[
                "pm.test('Query param ?user_id=1 ignored; returns only User B cart', () => {",
                "  pm.response.to.have.status(200);",
                "  const j = pm.response.json();",
                "  const arr = Array.isArray(j) ? j : (j.items || j.cart || []);",
                "  arr.forEach(item => { if (item.user_id !== undefined) pm.expect(item.user_id).to.not.eql(1); });",
                "});",
            ],
        )
    )
    items.append(
        make_req(
            "TC_FR07_043 - [Manual] Boolean true passed as quantity (JS truthy bypass)",
            "POST",
            "/api/cart",
            auth_var="fr07JwtB",
            body_raw='{"id": 1, "name": "iPhone 15 Pro Max", "price": 30000000, "quantity": true}',
            tests=["pm.test('Rejects boolean quantity with 400', () => pm.response.to.have.status(400));"],
        )
    )
    items.append(
        make_req(
            "[Helper TC_FR07_044] Add item with stored XSS img-onerror payload",
            "POST",
            "/api/cart",
            auth_var="fr07JwtC",
            body_raw='{"id": 5, "name": "<img src=x onerror=alert(1)>", "price": 4000000, "quantity": 1}',
            tests=["pm.expect(pm.response.code).to.be.oneOf([200, 201, 400]);"],
        )
    )
    items.append(
        make_req(
            "TC_FR07_044 - [Manual] Stored XSS payload persistence check in GET /api/cart (SEC-04)",
            "GET",
            "/api/cart",
            auth_var="fr07JwtC",
            tests=[
                "pm.test('SEC-04: Stored cart item name must NOT contain unescaped <img / onerror= XSS payload', () => {",
                "  pm.response.to.have.status(200);",
                "  pm.expect(pm.response.text()).to.not.include('<img src=x onerror=alert(1)>');",
                "});",
            ],
        )
    )

    return items


def build_fr07_data_driven_folder() -> dict:
    return {
        "name": "FR-07 Data-Driven Boundary Inputs",
        "item": [
            make_req(
                "[Setup DD_FR07] Login default user",
                "POST",
                "/api/login",
                body_raw='{"email": "{{defaultUserEmail}}", "password": "{{defaultUserPassword}}"}',
                tests=[
                    "if (pm.response.code === 200) pm.environment.set('fr07JwtA', pm.response.json().token || '');",
                ],
            ),
            make_req(
                "DD_FR07 - Add to Cart ({{case_name}})",
                "POST",
                "/api/cart",
                auth_var="fr07JwtA",
                body_raw='{"id": {{product_id}}, "name": "{{product_name}}", "price": {{price}}, "quantity": {{quantity}}}',
                tests=[
                    "pm.test('Status matches expected_status from CSV (' + pm.iterationData.get('expected_status') + ')', () => {",
                    "  pm.response.to.have.status(Number(pm.iterationData.get('expected_status')));",
                    "});",
                ],
            ),
        ],
    }


collection = {
    "info": {
        "_postman_id": "a1b2c3d4-2312-0320-bbbb-000000000001",
        "name": "EShop_HW06_API_Test_Suite",
        "description": "HW06 API Testing Collection for EShop SUT (FR-03, FR-07, FR-17) - Student ID: 23120320",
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
                    "console.log('X-Student-Id:', sid, '|', pm.request.method, pm.request.url.toString());",
                ],
            },
        }
    ],
    "item": [
        {
            "name": "FR-03 Forgot & Reset Password",
            "item": fr03_mod.build_fr03_items(),
        },
        fr03_mod.build_data_driven_folder(),
        {
            "name": "FR-07 Shopping Cart",
            "item": build_fr07_items(),
        },
        build_fr07_data_driven_folder(),
        {
            "name": "FR-17 Coupon Management",
            "item": fr17_mod.build_fr17_items(make_req),
        },
        fr17_mod.build_fr17_data_driven_folder(make_req),
    ],
}

out_path = Path("postman/EShop_HW06_Collection.json")
out_path.write_text(json.dumps(collection, indent=2, ensure_ascii=False), encoding="utf-8")
print(
    f"Wrote {out_path}: FR-03={len(collection['item'][0]['item'])} items, "
    f"FR-07={len(collection['item'][2]['item'])}, FR-17={len(collection['item'][4]['item'])} items."
)
