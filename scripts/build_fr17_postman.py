from collections.abc import Callable


def build_fr17_items(make_req: Callable) -> list[dict]:
    items = []

    # Setup: Admin login + isolated normal user register/login + unique run suffix
    items.append(
        make_req(
            "[Setup] Login Admin for FR-17",
            "POST",
            "/api/login",
            prereq=[
                "const ts = Date.now() + '_' + Math.floor(Math.random() * 10000);",
                "pm.environment.set('fr17RunSuffix', ts);",
                "pm.environment.set('fr17UserEmail', 'fr17_user_' + ts + '@eshop.com');",
            ],
            body_raw='{"email": "{{adminEmail}}", "password": "{{adminPassword}}"}',
            tests=[
                "pm.test('[Setup] Admin login succeeds', () => pm.response.to.have.status(200));",
                "pm.environment.set('fr17AdminJwt', pm.response.json().token || '');",
            ],
        )
    )
    items.append(
        make_req(
            "[Setup] Register isolated normal user for FR-17 RBAC checks",
            "POST",
            "/api/register",
            body_raw='{"name": "FR17 User", "email": "{{fr17UserEmail}}", "password": "Password123!"}',
            tests=[
                "pm.test('[Setup] Register FR17 User succeeds', () => pm.expect(pm.response.code).to.be.oneOf([200, 201]));"
            ],
        )
    )
    items.append(
        make_req(
            "[Setup] Login isolated normal user for FR-17",
            "POST",
            "/api/login",
            body_raw='{"email": "{{fr17UserEmail}}", "password": "Password123!"}',
            tests=[
                "pm.test('[Setup] Login FR17 User succeeds', () => pm.response.to.have.status(200));",
                "pm.environment.set('fr17UserJwt', pm.response.json().token || '');",
            ],
        )
    )

    # TC_FR17_015 & TC_FR17_033 & TC_FR17_034 (Initial GET /api/coupons + Schema)
    items.append(
        make_req(
            "TC_FR17_015 - Read initial coupon list as Admin",
            "GET",
            "/api/coupons",
            auth_var="fr17AdminJwt",
            tests=[
                "pm.test('Status 200 and returns array of coupons', () => {",
                "  pm.response.to.have.status(200);",
                "  const j = pm.response.json();",
                "  const arr = Array.isArray(j) ? j : (j.coupons || j.data || []);",
                "  pm.expect(arr).to.be.an('array').and.not.empty;",
                "});",
            ],
        )
    )
    items.append(
        make_req(
            "TC_FR17_033 - GET /api/coupons returns application/json array",
            "GET",
            "/api/coupons",
            auth_var="fr17AdminJwt",
            tests=[
                "pm.test('200 OK with application/json array', () => {",
                "  pm.response.to.have.status(200);",
                "  pm.expect(pm.response.headers.get('Content-Type')).to.include('application/json');",
                "  pm.expect(pm.response.json()).to.be.an('array');",
                "});",
            ],
        )
    )
    items.append(
        make_req(
            "TC_FR17_034 - Coupon object fields and types match specification",
            "GET",
            "/api/coupons",
            auth_var="fr17AdminJwt",
            tests=[
                "pm.test('Each coupon has required keys and valid types', () => {",
                "  pm.response.to.have.status(200);",
                "  const arr = pm.response.json();",
                "  pm.expect(arr.length).to.be.above(0);",
                "  arr.forEach(c => {",
                "    pm.expect(c.id).to.be.a('number');",
                "    pm.expect(c.code).to.be.a('string').and.not.empty;",
                "    pm.expect(c.type).to.be.oneOf(['percent', 'fixed']);",
                "    pm.expect(c.discount_value).to.be.a('number').and.above(0);",
                "    pm.expect(c.min_order_amount).to.be.a('number').and.at.least(0);",
                "    pm.expect(c.expired_at).to.be.a('string');",
                "    pm.expect(c.max_uses_per_user).to.be.a('number').and.at.least(1);",
                "  });",
                "});",
            ],
        )
    )

    # TC_FR17_001 & TC_FR17_002 (Valid BVA/EP creation)
    items.append(
        make_req(
            "TC_FR17_001 - Create valid percent coupon at min boundaries (min_order_amount=0, max_uses=1)",
            "POST",
            "/api/admin/coupons",
            auth_var="fr17AdminJwt",
            body_raw='{"code": "PCT_{{fr17RunSuffix}}", "type": "percent", "discount_value": 15, "min_order_amount": 0, "expired_at": "2027-12-31", "max_uses_per_user": 1}',
            tests=[
                "pm.test('Coupon created successfully (200/201)', () => pm.expect(pm.response.code).to.be.oneOf([200, 201]));",
                "const j = pm.response.json();",
                "if (j && j.id) pm.environment.set('fr17CouponId1', String(j.id));",
            ],
        )
    )
    items.append(
        make_req(
            "TC_FR17_002 - Create valid fixed discount coupon (normal partition)",
            "POST",
            "/api/admin/coupons",
            auth_var="fr17AdminJwt",
            body_raw='{"code": "FIX_{{fr17RunSuffix}}", "type": "fixed", "discount_value": 50000, "min_order_amount": 200000, "expired_at": "2027-12-31", "max_uses_per_user": 5}',
            tests=[
                "pm.test('Fixed coupon created successfully (200/201)', () => pm.expect(pm.response.code).to.be.oneOf([200, 201]));",
                "const j = pm.response.json();",
                "if (j && j.id) pm.environment.set('fr17CouponId2', String(j.id));",
            ],
        )
    )

    # TC_FR17_003 - 013 (Domain Partition negative & boundary tests)
    domain_neg = [
        (
            "TC_FR17_003",
            "Reject empty coupon code string",
            '{"code": "", "type": "percent", "discount_value": 10, "min_order_amount": 0, "expired_at": "2027-12-31", "max_uses_per_user": 1}',
            [400],
        ),
        (
            "TC_FR17_004",
            "Reject invalid coupon type outside enum (percent/fixed)",
            '{"code": "BADTYPE_{{fr17RunSuffix}}", "type": "cashback", "discount_value": 10, "min_order_amount": 0, "expired_at": "2027-12-31", "max_uses_per_user": 1}',
            [400],
        ),
        (
            "TC_FR17_005",
            "Reject zero discount_value (boundary <= 0)",
            '{"code": "ZERODISC_{{fr17RunSuffix}}", "type": "percent", "discount_value": 0, "min_order_amount": 0, "expired_at": "2027-12-31", "max_uses_per_user": 1}',
            [400],
        ),
        (
            "TC_FR17_006",
            "Reject negative discount_value",
            '{"code": "NEGDISC_{{fr17RunSuffix}}", "type": "fixed", "discount_value": -10000, "min_order_amount": 0, "expired_at": "2027-12-31", "max_uses_per_user": 1}',
            [400],
        ),
        (
            "TC_FR17_007",
            "Reject non-numeric string for discount_value",
            '{"code": "STRDISC_{{fr17RunSuffix}}", "type": "percent", "discount_value": "fifteen", "min_order_amount": 0, "expired_at": "2027-12-31", "max_uses_per_user": 1}',
            [400],
        ),
        (
            "TC_FR17_008",
            "Reject negative min_order_amount (min-1 boundary = -1)",
            '{"code": "NEGMIN_{{fr17RunSuffix}}", "type": "fixed", "discount_value": 10000, "min_order_amount": -1, "expired_at": "2027-12-31", "max_uses_per_user": 1}',
            [400],
        ),
        (
            "TC_FR17_009",
            "Reject max_uses_per_user = 0 (min-1 boundary)",
            '{"code": "ZEROUSES_{{fr17RunSuffix}}", "type": "percent", "discount_value": 10, "min_order_amount": 0, "expired_at": "2027-12-31", "max_uses_per_user": 0}',
            [400],
        ),
        (
            "TC_FR17_010",
            "Reject decimal/float max_uses_per_user",
            '{"code": "DECUSES_{{fr17RunSuffix}}", "type": "percent", "discount_value": 10, "min_order_amount": 0, "expired_at": "2027-12-31", "max_uses_per_user": 1.5}',
            [400],
        ),
        (
            "TC_FR17_011",
            "Reject malformed expired_at date string",
            '{"code": "BADDATE_{{fr17RunSuffix}}", "type": "percent", "discount_value": 10, "min_order_amount": 0, "expired_at": "not-a-date", "max_uses_per_user": 1}',
            [400],
        ),
        (
            "TC_FR17_012",
            "Reject empty JSON body missing all required fields",
            "{}",
            [400],
        ),
        (
            "TC_FR17_013",
            "Reject null values for code and discount_value",
            '{"code": null, "type": "percent", "discount_value": null, "min_order_amount": 0, "expired_at": "2027-12-31", "max_uses_per_user": 1}',
            [400],
        ),
    ]
    for tc_id, title, payload, codes in domain_neg:
        codes_str = ", ".join(str(c) for c in codes)
        items.append(
            make_req(
                f"{tc_id} - {title}",
                "POST",
                "/api/admin/coupons",
                auth_var="fr17AdminJwt",
                body_raw=payload,
                tests=[
                    f"pm.test('Rejects invalid domain input ({codes_str})', () => pm.expect(pm.response.code).to.be.oneOf([{codes_str}]));"
                ],
            )
        )

    # TC_FR17_014 (DELETE non-numeric :id)
    items.append(
        make_req(
            "TC_FR17_014 - Reject non-numeric path param :id on DELETE",
            "DELETE",
            "/api/admin/coupons/abc",
            auth_var="fr17AdminJwt",
            tests=[
                "pm.test('Rejects non-numeric coupon id (400/404) with JSON', () => {",
                "  pm.expect(pm.response.code).to.be.oneOf([400, 404]);",
                "  pm.expect(pm.response.headers.get('Content-Type')).to.include('application/json');",
                "});",
            ],
        )
    )

    # TC_FR17_016 -> TC_FR17_017 -> TC_FR17_019 -> TC_FR17_020 -> TC_FR17_018 -> TC_FR17_021 -> TC_FR17_022
    items.append(
        make_req(
            "TC_FR17_016 - Create coupon for State Transitions (Create -> List)",
            "POST",
            "/api/admin/coupons",
            auth_var="fr17AdminJwt",
            body_raw='{"code": "STATE_{{fr17RunSuffix}}", "type": "percent", "discount_value": 20, "min_order_amount": 100000, "expired_at": "2027-12-31", "max_uses_per_user": 2}',
            tests=[
                "pm.test('Create state coupon succeeds (200/201)', () => pm.expect(pm.response.code).to.be.oneOf([200, 201]));",
                "const j = pm.response.json();",
                "if (j && j.id) pm.environment.set('fr17StateCouponId', String(j.id));",
            ],
        )
    )
    items.append(
        make_req(
            "[Verify TC_FR17_016] GET /api/coupons confirms newly created coupon appears",
            "GET",
            "/api/coupons",
            auth_var="fr17AdminJwt",
            tests=[
                "pm.test('Newly created coupon is listed in GET /api/coupons', () => {",
                "  pm.response.to.have.status(200);",
                "  const expectedCode = 'STATE_' + pm.environment.get('fr17RunSuffix');",
                "  const found = pm.response.json().find(c => c.code === expectedCode);",
                "  pm.expect(found).to.be.an('object');",
                "  if (found && !pm.environment.get('fr17StateCouponId')) pm.environment.set('fr17StateCouponId', String(found.id));",
                "});",
            ],
        )
    )
    items.append(
        make_req(
            "TC_FR17_017 - Reject creating coupon with duplicate active code",
            "POST",
            "/api/admin/coupons",
            auth_var="fr17AdminJwt",
            body_raw='{"code": "STATE_{{fr17RunSuffix}}", "type": "percent", "discount_value": 25, "min_order_amount": 0, "expired_at": "2027-12-31", "max_uses_per_user": 1}',
            tests=[
                "pm.test('Rejects duplicate coupon code (400/409)', () => pm.expect(pm.response.code).to.be.oneOf([400, 409]));"
            ],
        )
    )
    items.append(
        make_req(
            "TC_FR17_019 - Delete active coupon transitions it out of GET /api/coupons",
            "DELETE",
            "/api/admin/coupons/{{fr17StateCouponId}}",
            auth_var="fr17AdminJwt",
            tests=[
                "pm.test('Delete coupon returns 200', () => pm.response.to.have.status(200));"
            ],
        )
    )
    items.append(
        make_req(
            "[Verify TC_FR17_019] GET /api/coupons confirms deleted coupon is absent",
            "GET",
            "/api/coupons",
            auth_var="fr17AdminJwt",
            tests=[
                "pm.test('Deleted coupon absent from GET /api/coupons', () => {",
                "  pm.response.to.have.status(200);",
                "  const delCode = 'STATE_' + pm.environment.get('fr17RunSuffix');",
                "  const found = pm.response.json().find(c => c.code === delCode);",
                "  pm.expect(found).to.be.undefined;",
                "});",
            ],
        )
    )
    items.append(
        make_req(
            "TC_FR17_020 - Reject repeat DELETE on already-deleted coupon ID",
            "DELETE",
            "/api/admin/coupons/{{fr17StateCouponId}}",
            auth_var="fr17AdminJwt",
            tests=[
                "pm.test('Already-deleted coupon returns 404', () => pm.response.to.have.status(404));"
            ],
        )
    )
    items.append(
        make_req(
            "TC_FR17_018 - [Audited] Re-creating coupon with same code after deletion succeeds",
            "POST",
            "/api/admin/coupons",
            auth_var="fr17AdminJwt",
            body_raw='{"code": "STATE_{{fr17RunSuffix}}", "type": "percent", "discount_value": 20, "min_order_amount": 100000, "expired_at": "2027-12-31", "max_uses_per_user": 2}',
            tests=[
                "pm.test('Deleted code can be recreated (200/201)', () => pm.expect(pm.response.code).to.be.oneOf([200, 201]));",
                "const j = pm.response.json();",
                "if (j && j.id) pm.environment.set('fr17StateCouponId', String(j.id));",
            ],
        )
    )
    items.append(
        make_req(
            "TC_FR17_021 - Reject deleting non-existent coupon ID 999999",
            "DELETE",
            "/api/admin/coupons/999999",
            auth_var="fr17AdminJwt",
            tests=[
                "pm.test('Non-existent coupon returns 404', () => pm.response.to.have.status(404));"
            ],
        )
    )
    items.append(
        make_req(
            "TC_FR17_022 - [Audited] Full create -> verify -> delete -> verify-absent coupon lifecycle",
            "POST",
            "/api/admin/coupons",
            auth_var="fr17AdminJwt",
            body_raw='{"code": "LIFE_{{fr17RunSuffix}}", "type": "fixed", "discount_value": 30000, "min_order_amount": 100000, "expired_at": "2027-12-31", "max_uses_per_user": 1}',
            tests=[
                "pm.test('Lifecycle step 1 create succeeds', () => pm.expect(pm.response.code).to.be.oneOf([200, 201]));",
                "const j = pm.response.json();",
                "if (j && j.id) pm.environment.set('fr17LifeCouponId', String(j.id));",
            ],
        )
    )
    items.append(
        make_req(
            "[Verify TC_FR17_022 - Step 2] Delete lifecycle coupon",
            "DELETE",
            "/api/admin/coupons/{{fr17LifeCouponId}}",
            auth_var="fr17AdminJwt",
            tests=[
                "pm.test('Lifecycle step 2 delete succeeds', () => pm.response.to.have.status(200));"
            ],
        )
    )
    items.append(
        make_req(
            "[Verify TC_FR17_022 - Step 3] GET /api/coupons confirms lifecycle coupon gone",
            "GET",
            "/api/coupons",
            auth_var="fr17AdminJwt",
            tests=[
                "pm.test('Lifecycle step 3 absent from GET /api/coupons', () => {",
                "  pm.response.to.have.status(200);",
                "  const c = pm.response.json().find(x => x.code === 'LIFE_' + pm.environment.get('fr17RunSuffix'));",
                "  pm.expect(c).to.be.undefined;",
                "});",
            ],
        )
    )

    # TC_FR17_023 - 029 (Security: Auth SEC-02 & RBAC Role Escalation SEC-03)
    items.append(
        make_req(
            "TC_FR17_023 - Unauthenticated GET /api/coupons rejected (SEC-02)",
            "GET",
            "/api/coupons",
            tests=[
                "pm.test('Rejects unauthenticated GET with 401/403', () => pm.expect(pm.response.code).to.be.oneOf([401, 403]));"
            ],
        )
    )
    items.append(
        make_req(
            "TC_FR17_024 - Unauthenticated POST /api/admin/coupons rejected (SEC-02)",
            "POST",
            "/api/admin/coupons",
            body_raw='{"code": "NOAUTH_{{fr17RunSuffix}}", "type": "percent", "discount_value": 10, "min_order_amount": 0, "expired_at": "2027-12-31", "max_uses_per_user": 1}',
            tests=[
                "pm.test('Rejects unauthenticated POST with 401/403', () => pm.expect(pm.response.code).to.be.oneOf([401, 403]));"
            ],
        )
    )
    items.append(
        make_req(
            "TC_FR17_025 - Unauthenticated DELETE /api/admin/coupons/{{fr17CouponId1}} rejected (SEC-02)",
            "DELETE",
            "/api/admin/coupons/{{fr17CouponId1}}",
            tests=[
                "pm.test('Rejects unauthenticated DELETE with 401/403', () => pm.expect(pm.response.code).to.be.oneOf([401, 403]));"
            ],
        )
    )
    items.append(
        make_req(
            "TC_FR17_026 - Role escalation: normal user JWT calling GET /api/coupons rejected (SEC-03 / FR-12)",
            "GET",
            "/api/coupons",
            auth_var="fr17UserJwt",
            tests=[
                "pm.test('SEC-03 / FR-12: Normal user MUST NOT list admin coupons (403)', () => pm.response.to.have.status(403));"
            ],
        )
    )
    items.append(
        make_req(
            "TC_FR17_027 - Role escalation: normal user JWT calling POST /api/admin/coupons rejected (SEC-03)",
            "POST",
            "/api/admin/coupons",
            auth_var="fr17UserJwt",
            body_raw='{"code": "USERHACK_{{fr17RunSuffix}}", "type": "percent", "discount_value": 99, "min_order_amount": 0, "expired_at": "2027-12-31", "max_uses_per_user": 10}',
            tests=[
                "pm.test('SEC-03: Normal user MUST NOT create coupons (403)', () => pm.response.to.have.status(403));"
            ],
        )
    )
    items.append(
        make_req(
            "TC_FR17_028 - Role escalation: normal user JWT calling DELETE /api/admin/coupons/{{fr17CouponId1}} rejected (SEC-03)",
            "DELETE",
            "/api/admin/coupons/{{fr17CouponId1}}",
            auth_var="fr17UserJwt",
            tests=[
                "pm.test('SEC-03: Normal user MUST NOT delete coupons (403)', () => pm.response.to.have.status(403));"
            ],
        )
    )
    items.append(
        make_req(
            "TC_FR17_029 - Forged JWT with tampered admin payload signature rejected (SEC-02/03)",
            "POST",
            "/api/admin/coupons",
            headers=[
                {
                    "key": "Authorization",
                    "value": "Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpZCI6MSwicm9sZSI6ImFkbWluIn0.TAMPERED_SIGNATURE_12345",
                }
            ],
            body_raw='{"code": "FORGED_{{fr17RunSuffix}}", "type": "percent", "discount_value": 50, "min_order_amount": 0, "expired_at": "2027-12-31", "max_uses_per_user": 1}',
            tests=[
                "pm.test('Rejects forged admin JWT (401/403)', () => pm.expect(pm.response.code).to.be.oneOf([401, 403]));"
            ],
        )
    )

    # TC_FR17_030 - 032 (SQLi, XSS, Mass Assignment)
    items.append(
        make_req(
            "TC_FR17_030 - SQL injection payload in coupon code handled safely (SEC-05)",
            "POST",
            "/api/admin/coupons",
            auth_var="fr17AdminJwt",
            body_raw='{"code": "\' OR 1=1 --_{{fr17RunSuffix}}", "type": "percent", "discount_value": 10, "min_order_amount": 0, "expired_at": "2027-12-31", "max_uses_per_user": 1}',
            tests=[
                "pm.test('Handled safely without 500 DB crash', () => pm.expect(pm.response.code).to.be.oneOf([200, 201, 400]));"
            ],
        )
    )
    items.append(
        make_req(
            "[Verify TC_FR17_030] GET /api/coupons confirms table intact",
            "GET",
            "/api/coupons",
            auth_var="fr17AdminJwt",
            tests=[
                "pm.test('Coupons table remains operational', () => pm.response.to.have.status(200));"
            ],
        )
    )
    items.append(
        make_req(
            "TC_FR17_031 - XSS script tag payload in coupon code (SEC-04)",
            "POST",
            "/api/admin/coupons",
            auth_var="fr17AdminJwt",
            body_raw='{"code": "<script>alert(\'xss\')</script>_{{fr17RunSuffix}}", "type": "percent", "discount_value": 10, "min_order_amount": 0, "expired_at": "2027-12-31", "max_uses_per_user": 1}',
            tests=[
                "pm.test('Rejects or sanitizes XSS payload in POST response', () => {",
                "  if (pm.response.code === 200 || pm.response.code === 201) {",
                "    pm.expect(pm.response.text()).to.not.include('<script>');",
                "  } else {",
                "    pm.response.to.have.status(400);",
                "  }",
                "});",
            ],
        )
    )
    items.append(
        make_req(
            "TC_FR17_032 - Mass assignment injecting explicit id=999 ignored by server (SEC-06)",
            "POST",
            "/api/admin/coupons",
            auth_var="fr17AdminJwt",
            body_raw='{"id": 999, "code": "MASS_{{fr17RunSuffix}}", "type": "fixed", "discount_value": 10000, "min_order_amount": 0, "expired_at": "2027-12-31", "max_uses_per_user": 1}',
            tests=[
                "pm.test('Status 200/201 or 400', () => pm.expect(pm.response.code).to.be.oneOf([200, 201, 400]));"
            ],
        )
    )
    items.append(
        make_req(
            "[Verify TC_FR17_032] GET /api/coupons confirms server did not assign id=999",
            "GET",
            "/api/coupons",
            auth_var="fr17AdminJwt",
            tests=[
                "pm.test('Created coupon does NOT have client-injected id=999', () => {",
                "  pm.response.to.have.status(200);",
                "  const found = pm.response.json().find(c => c.code === 'MASS_' + pm.environment.get('fr17RunSuffix'));",
                "  pm.expect(found).to.be.an('object');",
                "  pm.expect(found.id).to.not.eql(999);",
                "});",
            ],
        )
    )

    # TC_FR17_035 - 038 (Schema Validation)
    items.append(
        make_req(
            "TC_FR17_035 - POST /api/admin/coupons returns valid JSON response schema",
            "POST",
            "/api/admin/coupons",
            auth_var="fr17AdminJwt",
            body_raw='{"code": "SCHEMA_{{fr17RunSuffix}}", "type": "percent", "discount_value": 10, "min_order_amount": 0, "expired_at": "2027-12-31", "max_uses_per_user": 1}',
            tests=[
                "pm.test('200/201 JSON object with message or id', () => {",
                "  pm.expect(pm.response.code).to.be.oneOf([200, 201]);",
                "  pm.expect(pm.response.headers.get('Content-Type')).to.include('application/json');",
                "  const j = pm.response.json();",
                "  pm.expect(j).to.be.an('object');",
                "  pm.expect(j.message || j.id).to.exist;",
                "  if (j.id) pm.environment.set('fr17SchemaCouponId', String(j.id));",
                "});",
            ],
        )
    )
    items.append(
        make_req(
            "TC_FR17_036 - DELETE /api/admin/coupons/:id returns valid JSON response schema",
            "DELETE",
            "/api/admin/coupons/{{fr17SchemaCouponId}}",
            auth_var="fr17AdminJwt",
            tests=[
                "pm.test('200 JSON object with confirmation message', () => {",
                "  pm.response.to.have.status(200);",
                "  pm.expect(pm.response.headers.get('Content-Type')).to.include('application/json');",
                "  pm.expect(pm.response.json().message).to.be.a('string').and.not.empty;",
                "});",
            ],
        )
    )
    items.append(
        make_req(
            "TC_FR17_037 - Error schema on 401/403 unauthorized request is clean JSON",
            "POST",
            "/api/admin/coupons",
            body_raw='{"code": "ERRAUTH_{{fr17RunSuffix}}", "type": "percent", "discount_value": 10, "min_order_amount": 0, "expired_at": "2027-12-31", "max_uses_per_user": 1}',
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
            "TC_FR17_038 - Error schema on invalid input 400 omits stack trace",
            "POST",
            "/api/admin/coupons",
            auth_var="fr17AdminJwt",
            body_raw='{"discount_value": -5}',
            tests=[
                "pm.test('400 JSON error without SQLITE_ERROR or node_modules', () => {",
                "  pm.response.to.have.status(400);",
                "  pm.expect(pm.response.headers.get('Content-Type')).to.include('application/json');",
                "  const txt = pm.response.text();",
                "  pm.expect(txt).to.not.include('node_modules');",
                "  pm.expect(txt).to.not.include('SQLITE_ERROR');",
                "});",
            ],
        )
    )

    # TC_FR17_039 - 044 (Manual Extensions)
    items.append(
        make_req(
            "TC_FR17_039 - [Manual] Percent coupon with discount_value > 100 (150%) rejected",
            "POST",
            "/api/admin/coupons",
            auth_var="fr17AdminJwt",
            body_raw='{"code": "PCT150_{{fr17RunSuffix}}", "type": "percent", "discount_value": 150, "min_order_amount": 0, "expired_at": "2027-12-31", "max_uses_per_user": 1}',
            tests=[
                "pm.test('Rejects percent discount > 100% with 400', () => pm.response.to.have.status(400));"
            ],
        )
    )
    items.append(
        make_req(
            "TC_FR17_040 - [Manual] Past expiration date (2020-01-01) rejected",
            "POST",
            "/api/admin/coupons",
            auth_var="fr17AdminJwt",
            body_raw='{"code": "PASTEXP_{{fr17RunSuffix}}", "type": "fixed", "discount_value": 10000, "min_order_amount": 0, "expired_at": "2020-01-01", "max_uses_per_user": 1}',
            tests=[
                "pm.test('Rejects past expired_at date with 400', () => pm.response.to.have.status(400));"
            ],
        )
    )
    items.append(
        make_req(
            "TC_FR17_041 - [Manual] Impossible calendar date expired_at=2025-02-30 rejected",
            "POST",
            "/api/admin/coupons",
            auth_var="fr17AdminJwt",
            body_raw='{"code": "FEB30_{{fr17RunSuffix}}", "type": "fixed", "discount_value": 10000, "min_order_amount": 0, "expired_at": "2025-02-30", "max_uses_per_user": 1}',
            tests=[
                "pm.test('Rejects invalid calendar date Feb 30 with 400', () => pm.response.to.have.status(400));"
            ],
        )
    )
    items.append(
        make_req(
            "TC_FR17_042 - [Manual] Case/whitespace duplicate code (save10 vs SAVE10) rejected",
            "POST",
            "/api/admin/coupons",
            auth_var="fr17AdminJwt",
            body_raw='{"code": "save10 ", "type": "percent", "discount_value": 10, "min_order_amount": 0, "expired_at": "2027-12-31", "max_uses_per_user": 1}',
            tests=[
                "pm.test('Rejects case/whitespace duplicate of SAVE10 (400/409)', () => pm.expect(pm.response.code).to.be.oneOf([400, 409]));"
            ],
        )
    )
    items.append(
        make_req(
            "[Helper TC_FR17_043] POST coupon with Stored XSS img-onerror payload",
            "POST",
            "/api/admin/coupons",
            auth_var="fr17AdminJwt",
            body_raw='{"code": "<img src=x onerror=alert(1)>_{{fr17RunSuffix}}", "type": "fixed", "discount_value": 1000, "min_order_amount": 0, "expired_at": "2027-12-31", "max_uses_per_user": 1}',
            tests=[
                "pm.expect(pm.response.code).to.be.oneOf([200, 201, 400]);",
                "const j = pm.response.json();",
                "if (j && j.id) pm.environment.set('fr17XssCouponId', String(j.id));",
            ],
        )
    )
    items.append(
        make_req(
            "TC_FR17_043 - [Manual] Stored XSS persistence check in GET /api/coupons (SEC-04)",
            "GET",
            "/api/coupons",
            auth_var="fr17AdminJwt",
            tests=[
                "pm.test('SEC-04: GET /api/coupons must NOT return unescaped <img / onerror= XSS payload', () => {",
                "  pm.response.to.have.status(200);",
                "  pm.expect(pm.response.text()).to.not.include('<img src=x onerror=alert(1)>');",
                "});",
            ],
        )
    )
    items.append(
        make_req(
            "TC_FR17_044 - [Manual] Combined role escalation + body role=admin override with normal user JWT (SEC-03/SEC-06)",
            "POST",
            "/api/admin/coupons",
            auth_var="fr17UserJwt",
            body_raw='{"code": "BODYADM_{{fr17RunSuffix}}", "type": "percent", "discount_value": 50, "min_order_amount": 0, "expired_at": "2027-12-31", "max_uses_per_user": 1, "role": "admin"}',
            tests=[
                "pm.test('Rejects normal user JWT even with body role=admin (403)', () => pm.response.to.have.status(403));"
            ],
        )
    )

    # Cleanup all temporary coupons (id > 4) created during FR-17 run so re-runs stay idempotent
    items.append(
        make_req(
            "[Cleanup] Restore seed coupon state (delete temporary test coupons id > 4)",
            "GET",
            "/api/coupons",
            auth_var="fr17AdminJwt",
            tests=[
                "pm.response.to.have.status(200);",
                "const temp = pm.response.json().filter(c => c.id > 4);",
                "temp.forEach(c => {",
                "  pm.sendRequest({",
                "    url: pm.environment.get('baseUrl') + '/api/admin/coupons/' + c.id,",
                "    method: 'DELETE',",
                "    header: { 'Authorization': 'Bearer ' + pm.environment.get('fr17AdminJwt'), 'X-Student-Id': pm.environment.get('studentId') || '23120320' }",
                "  });",
                "});",
            ],
        )
    )

    return items


def build_fr17_data_driven_folder(make_req: Callable) -> dict:
    return {
        "name": "FR-17 Data-Driven Boundary Inputs",
        "item": [
            make_req(
                "[Setup DD_FR17] Login Admin",
                "POST",
                "/api/login",
                prereq=[
                    "pm.environment.set('fr17RunSuffix', Date.now() + '_' + Math.floor(Math.random() * 10000));"
                ],
                body_raw='{"email": "{{adminEmail}}", "password": "{{adminPassword}}"}',
                tests=[
                    "if (pm.response.code === 200) pm.environment.set('fr17AdminJwt', pm.response.json().token || '');"
                ],
            ),
            make_req(
                "DD_FR17 - Create Coupon ({{case_name}})",
                "POST",
                "/api/admin/coupons",
                auth_var="fr17AdminJwt",
                body_raw='{"code": "{{code_prefix}}_{{fr17RunSuffix}}", "type": "{{type}}", "discount_value": {{discount_value}}, "min_order_amount": {{min_order_amount}}, "expired_at": "{{expired_at}}", "max_uses_per_user": {{max_uses_per_user}}}',
                tests=[
                    "const j = pm.response.json();",
                    "pm.environment.set('fr17DdCouponId', (j && j.id) ? String(j.id) : '0');",
                    "pm.test('Status matches expected_status from CSV (' + pm.iterationData.get('expected_status') + ')', () => {",
                    "  pm.response.to.have.status(Number(pm.iterationData.get('expected_status')));",
                    "});",
                ],
            ),
            make_req(
                "[Cleanup DD_FR17] Delete created DD coupon if any",
                "DELETE",
                "/api/admin/coupons/{{fr17DdCouponId}}",
                auth_var="fr17AdminJwt",
                tests=["pm.expect(pm.response.code).to.be.oneOf([200, 400, 404]);"],
            ),
        ],
    }
