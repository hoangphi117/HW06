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
) -> dict:
    hdrs = [{"key": "Content-Type", "value": "application/json"}]
    if headers:
        hdrs.extend(headers)

    req = {
        "method": method,
        "header": hdrs,
        "url": {
            "raw": f"{{{{baseUrl}}}}{path}",
            "host": ["{{baseUrl}}"],
            "path": [p for p in path.strip("/").split("/") if p],
        },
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


def build_fr03_items() -> list[dict]:
    items = []

    items.append(
        make_req(
            "[Setup] Register FR-03 User A",
            "POST",
            "/api/register",
            prereq=[
                "const ts = Date.now() + '_' + Math.floor(Math.random()*10000);",
                "pm.environment.set('fr03UserA', 'fr03_userA_' + ts + '@eshop.com');",
                "pm.environment.set('fr03UserB', 'fr03_userB_' + ts + '@eshop.com');",
            ],
            body_raw='{"name": "FR03 User A", "email": "{{fr03UserA}}", "password": "Password123!"}',
            tests=[
                "pm.test('[Setup] Register User A succeeds (200/201)', () => pm.expect(pm.response.code).to.be.oneOf([200, 201]));"
            ],
        )
    )
    items.append(
        make_req(
            "[Setup] Register FR-03 User B",
            "POST",
            "/api/register",
            body_raw='{"name": "FR03 User B", "email": "{{fr03UserB}}", "password": "Password123!"}',
            tests=[
                "pm.test('[Setup] Register User B succeeds (200/201)', () => pm.expect(pm.response.code).to.be.oneOf([200, 201]));"
            ],
        )
    )

    # TC_FR03_001
    items.append(
        make_req(
            "TC_FR03_001 - Valid registered email requests OTP",
            "POST",
            "/api/forgot-password",
            body_raw='{"email": "{{fr03UserA}}"}',
            tests=[
                "pm.test('Status is 200', () => pm.response.to.have.status(200));",
                "const j = pm.response.json();",
                "pm.test('Returns message and 6-digit resetToken', () => { pm.expect(j.message).to.be.a('string'); pm.expect(String(j.resetToken)).to.match(/^\\d{6}$/); });",
                "pm.environment.set('fr03Otp', String(j.resetToken));",
            ],
        )
    )

    # TC_FR03_002
    items.append(
        make_req(
            "TC_FR03_002 - Unregistered email rejected without issuing OTP",
            "POST",
            "/api/forgot-password",
            body_raw='{"email": "unknown_user_99999@eshop.com"}',
            tests=[
                "pm.test('Status is 400 or 404', () => pm.expect(pm.response.code).to.be.oneOf([400, 404]));",
                "const j = pm.response.json();",
                "pm.test('Does not leak resetToken', () => pm.expect(j.resetToken).to.be.undefined);",
            ],
        )
    )

    # TC_FR03_003 - 007
    for tc_id, title, payload in [
        ("TC_FR03_003", "Invalid email format missing @ symbol", '{"email": "testeshop.com"}'),
        ("TC_FR03_004", "Empty email string", '{"email": ""}'),
        ("TC_FR03_005", "Missing email field in JSON body", "{}"),
        ("TC_FR03_006", "Null email value", '{"email": null}'),
        ("TC_FR03_007", "Wrong data type for email (number)", '{"email": 12345}'),
    ]:
        items.append(
            make_req(
                f"{tc_id} - {title}",
                "POST",
                "/api/forgot-password",
                body_raw=payload,
                tests=["pm.test('Status is 400', () => pm.response.to.have.status(400));"],
            )
        )

    # TC_FR03_008
    items.append(
        make_req(
            "TC_FR03_008 - Valid 6-digit OTP and strong 8-char password (min=8 boundary)",
            "POST",
            "/api/reset-password",
            body_raw='{"email": "{{fr03UserA}}", "resetToken": "{{fr03Otp}}", "newPassword": "Abc@1234"}',
            tests=["pm.test('Status is 200', () => pm.response.to.have.status(200));"],
        )
    )

    items.append(
        make_req(
            "[Helper] Refresh OTP for User A (negative password checks)",
            "POST",
            "/api/forgot-password",
            body_raw='{"email": "{{fr03UserA}}"}',
            tests=[
                "pm.test('Helper OTP fetched', () => pm.response.to.have.status(200));",
                "pm.environment.set('fr03Otp', String(pm.response.json().resetToken));",
            ],
        )
    )

    # TC_FR03_009 - 014
    for tc_id, title, payload in [
        ("TC_FR03_009", "Weak password 7 characters (min-1 boundary)", '{"email": "{{fr03UserA}}", "resetToken": "{{fr03Otp}}", "newPassword": "Abc@123"}'),
        ("TC_FR03_010", "Password missing uppercase letter", '{"email": "{{fr03UserA}}", "resetToken": "{{fr03Otp}}", "newPassword": "abc@1234"}'),
        ("TC_FR03_011", "Password missing special character", '{"email": "{{fr03UserA}}", "resetToken": "{{fr03Otp}}", "newPassword": "Abcd1234"}'),
        ("TC_FR03_012", "5-digit resetToken (min-1 length boundary)", '{"email": "{{fr03UserA}}", "resetToken": "12345", "newPassword": "NewPass@123"}'),
        ("TC_FR03_013", "7-digit resetToken (max+1 length boundary)", '{"email": "{{fr03UserA}}", "resetToken": "1234567", "newPassword": "NewPass@123"}'),
        ("TC_FR03_014", "Missing newPassword field in JSON body", '{"email": "{{fr03UserA}}", "resetToken": "{{fr03Otp}}"}'),
    ]:
        items.append(
            make_req(
                f"{tc_id} - {title}",
                "POST",
                "/api/reset-password",
                body_raw=payload,
                tests=["pm.test('Rejects invalid input with 400', () => pm.response.to.have.status(400));"],
            )
        )

    # TC_FR03_015
    items.append(
        make_req(
            "[Helper] Get OTP for TC_FR03_015",
            "POST",
            "/api/forgot-password",
            body_raw='{"email": "{{fr03UserA}}"}',
            tests=[
                "pm.response.to.have.status(200);",
                "pm.environment.set('fr03Otp', String(pm.response.json().resetToken));",
            ],
        )
    )
    items.append(
        make_req(
            "TC_FR03_015 - Valid 2-step sequence reset-password",
            "POST",
            "/api/reset-password",
            body_raw='{"email": "{{fr03UserA}}", "resetToken": "{{fr03Otp}}", "newPassword": "NewPass@123"}',
            tests=[
                "pm.test('Password reset succeeds (200)', () => pm.response.to.have.status(200));",
                "pm.environment.set('fr03UsedOtp', pm.environment.get('fr03Otp'));",
            ],
        )
    )
    items.append(
        make_req(
            "[Verify] Login with new password after TC_FR03_015",
            "POST",
            "/api/login",
            body_raw='{"email": "{{fr03UserA}}", "password": "NewPass@123"}',
            tests=[
                "pm.test('Login with new password succeeds (200)', () => { pm.response.to.have.status(200); pm.expect(pm.response.json().token).to.be.a('string'); });",
                "pm.environment.set('fr03UserAJwt', pm.response.json().token || '');",
            ],
        )
    )

    # TC_FR03_016
    items.append(
        make_req(
            "TC_FR03_016 - Out-of-order reset-password without requesting OTP",
            "POST",
            "/api/reset-password",
            body_raw='{"email": "{{fr03UserB}}", "resetToken": "000000", "newPassword": "NewPass@123"}',
            tests=["pm.test('Rejects out-of-order reset with 400', () => pm.response.to.have.status(400));"],
        )
    )

    # TC_FR03_017
    items.append(
        make_req(
            "TC_FR03_017 - Replay consumed OTP after successful reset (SEC-07)",
            "POST",
            "/api/reset-password",
            body_raw='{"email": "{{fr03UserA}}", "resetToken": "{{fr03UsedOtp}}", "newPassword": "Another@123"}',
            tests=["pm.test('Rejects reused OTP with 400 (SEC-07)', () => pm.response.to.have.status(400));"],
        )
    )

    # TC_FR03_018
    items.append(
        make_req(
            "TC_FR03_018 - Expired or stale OTP rejection check (SEC-07)",
            "POST",
            "/api/reset-password",
            body_raw='{"email": "{{fr03UserA}}", "resetToken": "000001", "newPassword": "NewPass@123"}',
            tests=["pm.test('Rejects non-active/expired OTP with 400', () => pm.response.to.have.status(400));"],
        )
    )

    # TC_FR03_019 & TC_FR03_021
    items.append(
        make_req(
            "[Helper] Request OTP #1 for TC_FR03_019",
            "POST",
            "/api/forgot-password",
            body_raw='{"email": "{{fr03UserA}}"}',
            tests=[
                "pm.response.to.have.status(200);",
                "pm.environment.set('fr03Otp1', String(pm.response.json().resetToken));",
            ],
        )
    )
    items.append(
        make_req(
            "TC_FR03_021 - Repeated forgot-password request generates new OTP",
            "POST",
            "/api/forgot-password",
            body_raw='{"email": "{{fr03UserA}}"}',
            tests=[
                "pm.test('Issues fresh 6-digit OTP (200)', () => { pm.response.to.have.status(200); pm.expect(String(pm.response.json().resetToken)).to.match(/^\\d{6}$/); });",
                "pm.environment.set('fr03Otp', String(pm.response.json().resetToken));",
            ],
        )
    )
    items.append(
        make_req(
            "TC_FR03_019 - Previous OTP #1 invalidated when new OTP requested",
            "POST",
            "/api/reset-password",
            body_raw='{"email": "{{fr03UserA}}", "resetToken": "{{fr03Otp1}}", "newPassword": "NewPass@123"}',
            tests=["pm.test('Rejects superseded OTP #1 with 400', () => pm.response.to.have.status(400));"],
        )
    )

    # TC_FR03_020
    items.append(
        make_req(
            "TC_FR03_020 - Old password rejected on POST /api/login after reset",
            "POST",
            "/api/login",
            body_raw='{"email": "{{fr03UserA}}", "password": "Password123!"}',
            tests=["pm.test('Old password rejected with 401', () => pm.response.to.have.status(401));"],
        )
    )

    # TC_FR03_022
    items.append(
        make_req(
            "TC_FR03_022 - Reset password to same value as current password",
            "POST",
            "/api/reset-password",
            body_raw='{"email": "{{fr03UserA}}", "resetToken": "{{fr03Otp}}", "newPassword": "NewPass@123"}',
            tests=["pm.test('Handles same-password reset cleanly (200)', () => pm.response.to.have.status(200));"],
        )
    )

    # TC_FR03_023 - 025
    items.append(
        make_req(
            "TC_FR03_023 - SQL injection payload in email field (SEC-05)",
            "POST",
            "/api/forgot-password",
            body_raw='{"email": "\' OR \'1\'=\'1"}',
            tests=[
                "pm.test('Rejects SQLi safely with 400/404 and no 500 error', () => pm.expect(pm.response.code).to.be.oneOf([400, 404]));",
                "pm.test('No resetToken leaked', () => pm.expect(pm.response.json().resetToken).to.be.undefined);",
            ],
        )
    )
    items.append(
        make_req(
            "TC_FR03_024 - SQL injection payload in resetToken field (SEC-05)",
            "POST",
            "/api/reset-password",
            body_raw='{"email": "{{fr03UserA}}", "resetToken": "\' OR 1=1 --", "newPassword": "Hack@1234"}',
            tests=["pm.test('Rejects SQLi in resetToken (400)', () => pm.response.to.have.status(400));"],
        )
    )
    items.append(
        make_req(
            "TC_FR03_025 - XSS script tag payload in email field (SEC-04)",
            "POST",
            "/api/forgot-password",
            body_raw='{"email": "<script>alert(1)</script>@eshop.com"}',
            tests=["pm.test('Rejects XSS email syntax (400/404)', () => pm.expect(pm.response.code).to.be.oneOf([400, 404]));"],
        )
    )

    # TC_FR03_026
    items.append(
        make_req(
            "[Helper] Get OTP for TC_FR03_026",
            "POST",
            "/api/forgot-password",
            body_raw='{"email": "{{fr03UserA}}"}',
            tests=[
                "pm.response.to.have.status(200);",
                "pm.environment.set('fr03Otp', String(pm.response.json().resetToken));",
            ],
        )
    )
    items.append(
        make_req(
            "TC_FR03_026 - Mass assignment attempt injecting role=admin (SEC-06)",
            "POST",
            "/api/reset-password",
            body_raw='{"email": "{{fr03UserA}}", "resetToken": "{{fr03Otp}}", "newPassword": "NewPass@123", "role": "admin"}',
            tests=["pm.test('Status is 200 or 400', () => pm.expect(pm.response.code).to.be.oneOf([200, 400]));"],
        )
    )
    items.append(
        make_req(
            "[Verify] Confirm role remained 'user' after TC_FR03_026",
            "POST",
            "/api/login",
            body_raw='{"email": "{{fr03UserA}}", "password": "NewPass@123"}',
            tests=[
                "pm.test('User role is NOT escalated to admin', () => { pm.response.to.have.status(200); pm.expect(pm.response.json().user.role).to.not.eql('admin'); });",
            ],
        )
    )

    # TC_FR03_027
    items.append(
        make_req(
            "[Helper] Get OTP for User A (TC_FR03_027)",
            "POST",
            "/api/forgot-password",
            body_raw='{"email": "{{fr03UserA}}"}',
            tests=[
                "pm.response.to.have.status(200);",
                "pm.environment.set('fr03Otp', String(pm.response.json().resetToken));",
            ],
        )
    )
    items.append(
        make_req(
            "TC_FR03_027 - Cross-user OTP misuse (User A OTP used for User B)",
            "POST",
            "/api/reset-password",
            body_raw='{"email": "{{fr03UserB}}", "resetToken": "{{fr03Otp}}", "newPassword": "Hack@1234"}',
            tests=["pm.test('Rejects OTP bound to another email (400)', () => pm.response.to.have.status(400));"],
        )
    )

    # TC_FR03_028
    items.append(
        make_req(
            "TC_FR03_028 - OTP entropy check: non-static 6-digit token (SEC-07)",
            "POST",
            "/api/forgot-password",
            body_raw='{"email": "{{fr03UserA}}"}',
            tests=[
                "pm.test('Status 200 and 6-digit random OTP differs from previous OTP', () => {",
                "  pm.response.to.have.status(200);",
                "  const otp2 = String(pm.response.json().resetToken);",
                "  pm.expect(otp2).to.match(/^\\d{6}$/);",
                "  pm.expect(otp2).to.not.eql(pm.environment.get('fr03Otp'));",
                "  pm.environment.set('fr03Otp', otp2);",
                "});",
            ],
        )
    )

    # TC_FR03_029
    items.append(
        make_req(
            "TC_FR03_029 - Check OTP disclosure scope in API response (SEC-07)",
            "POST",
            "/api/forgot-password",
            body_raw='{"email": "{{fr03UserA}}"}',
            tests=[
                "pm.test('SEC-07: Production API should NOT expose raw resetToken in HTTP response', () => {",
                "  pm.response.to.have.status(200);",
                "  pm.expect(pm.response.json().resetToken).to.be.undefined;",
                "});",
            ],
        )
    )

    # TC_FR03_030
    items.append(
        make_req(
            "[Helper] Refresh OTP for TC_FR03_030",
            "POST",
            "/api/forgot-password",
            body_raw='{"email": "{{fr03UserA}}"}',
            tests=[
                "pm.response.to.have.status(200);",
                "pm.environment.set('fr03Otp', String(pm.response.json().resetToken));",
            ],
        )
    )
    items.append(
        make_req(
            "TC_FR03_030 - Verify password not echoed in reset response (SEC-01)",
            "POST",
            "/api/reset-password",
            body_raw='{"email": "{{fr03UserA}}", "resetToken": "{{fr03Otp}}", "newPassword": "NewPass@123"}',
            tests=[
                "pm.test('Status 200 and no password in response body', () => {",
                "  pm.response.to.have.status(200);",
                "  pm.expect(pm.response.text()).to.not.include('NewPass@123');",
                "});",
            ],
        )
    )

    # TC_FR03_031
    items.append(
        make_req(
            "TC_FR03_031 - Missing resetToken rejected even with valid JWT (SEC-07)",
            "POST",
            "/api/reset-password",
            headers=[{"key": "Authorization", "value": "Bearer {{fr03UserAJwt}}"}],
            body_raw='{"email": "{{fr03UserA}}", "newPassword": "NewPass@123"}',
            tests=["pm.test('Rejects missing resetToken with 400', () => pm.response.to.have.status(400));"],
        )
    )

    # TC_FR03_032
    items.append(
        make_req(
            "[Helper] Generate fresh OTP before brute-force test (TC_FR03_032)",
            "POST",
            "/api/forgot-password",
            body_raw='{"email": "{{fr03UserA}}"}',
            tests=[
                "pm.response.to.have.status(200);",
                "pm.environment.set('fr03Otp', String(pm.response.json().resetToken));",
            ],
        )
    )
    for attempt in range(1, 5):
        items.append(
            make_req(
                f"[Setup TC_FR03_032] Wrong OTP attempt #{attempt}",
                "POST",
                "/api/reset-password",
                body_raw='{"email": "{{fr03UserA}}", "resetToken": "999999", "newPassword": "NewPass@123"}',
                tests=["pm.test('Wrong OTP rejected (400)', () => pm.expect(pm.response.code).to.be.oneOf([400, 429]));"],
            )
        )
    items.append(
        make_req(
            "TC_FR03_032 - Brute-force 5th wrong OTP locks/rate-limits (SEC-07)",
            "POST",
            "/api/reset-password",
            body_raw='{"email": "{{fr03UserA}}", "resetToken": "999999", "newPassword": "NewPass@123"}',
            tests=["pm.test('SEC-07: Expect rate-limit/lockout (429 or 403) after 5 failed attempts', () => pm.expect(pm.response.code).to.be.oneOf([403, 429]));"],
        )
    )

    # TC_FR03_033 - 038
    items.append(
        make_req(
            "TC_FR03_033 - Success response schema on forgot-password",
            "POST",
            "/api/forgot-password",
            body_raw='{"email": "{{fr03UserA}}"}',
            tests=[
                "pm.test('Status 200 and JSON Content-Type', () => { pm.response.to.have.status(200); pm.expect(pm.response.headers.get('Content-Type')).to.include('application/json'); });",
                "const j = pm.response.json();",
                "pm.test('Schema matches {message: string, resetToken: string}', () => { pm.expect(j.message).to.be.a('string'); pm.expect(j.resetToken).to.be.a('string'); });",
                "pm.environment.set('fr03Otp', String(j.resetToken));",
            ],
        )
    )
    items.append(
        make_req(
            "TC_FR03_034 - Success response schema on reset-password",
            "POST",
            "/api/reset-password",
            body_raw='{"email": "{{fr03UserA}}", "resetToken": "{{fr03Otp}}", "newPassword": "NewPass@123"}',
            tests=[
                "pm.test('Status 200 and JSON Content-Type', () => { pm.response.to.have.status(200); pm.expect(pm.response.headers.get('Content-Type')).to.include('application/json'); });",
                "pm.test('Schema contains message string', () => pm.expect(pm.response.json().message).to.be.a('string'));",
            ],
        )
    )
    items.append(
        make_req(
            "TC_FR03_035 - Error response schema on invalid forgot-password input",
            "POST",
            "/api/forgot-password",
            body_raw='{"email": ""}',
            tests=[
                "pm.test('400 JSON error without resetToken', () => {",
                "  pm.response.to.have.status(400);",
                "  const j = pm.response.json();",
                "  pm.expect(j.error || j.message).to.be.a('string');",
                "  pm.expect(j.resetToken).to.be.undefined;",
                "});",
            ],
        )
    )
    items.append(
        make_req(
            "TC_FR03_036 - Error response schema on invalid OTP",
            "POST",
            "/api/reset-password",
            body_raw='{"email": "{{fr03UserA}}", "resetToken": "000000", "newPassword": "NewPass@123"}',
            tests=[
                "pm.test('400 JSON error without sensitive leaks', () => {",
                "  pm.response.to.have.status(400);",
                "  const j = pm.response.json();",
                "  pm.expect(j.error || j.message).to.be.a('string');",
                "  pm.expect(j.password).to.be.undefined;",
                "});",
            ],
        )
    )
    items.append(
        make_req(
            "TC_FR03_037 - Malformed JSON does not leak internal stack trace",
            "POST",
            "/api/forgot-password",
            body_raw="{invalid-json",
            tests=[
                "pm.test('400 status without Node.js stack trace leak', () => {",
                "  pm.response.to.have.status(400);",
                "  const txt = pm.response.text();",
                "  pm.expect(txt).to.not.include('SyntaxError');",
                "  pm.expect(txt).to.not.include('node_modules');",
                "});",
            ],
        )
    )
    items.append(
        make_req(
            "TC_FR03_038 - Response excludes sensitive user fields (password/hash/id)",
            "POST",
            "/api/forgot-password",
            body_raw='{"email": "{{fr03UserA}}"}',
            tests=[
                "pm.test('Status 200 and no password/hash/id leaked', () => {",
                "  pm.response.to.have.status(200);",
                "  const j = pm.response.json();",
                "  pm.expect(j.password).to.be.undefined;",
                "  pm.expect(j.id).to.be.undefined;",
                "  pm.environment.set('fr03Otp', String(j.resetToken));",
                "});",
            ],
        )
    )

    # Manual Extensions TC_FR03_039 - TC_FR03_044
    items.append(
        make_req(
            "TC_FR03_039 - [Manual] Unauthenticated Admin OTP disclosure check (SEC-07)",
            "POST",
            "/api/forgot-password",
            body_raw='{"email": "{{adminEmail}}"}',
            tests=[
                "pm.test('SEC-07 Critical: Unauthenticated request MUST NOT expose Admin resetToken in response', () => {",
                "  pm.response.to.have.status(200);",
                "  pm.expect(pm.response.json().resetToken).to.be.undefined;",
                "});",
            ],
        )
    )
    items.append(
        make_req(
            "[Helper TC_FR03_040] Get OTP for User B",
            "POST",
            "/api/forgot-password",
            body_raw='{"email": "{{fr03UserB}}"}',
            tests=[
                "pm.response.to.have.status(200);",
                "pm.environment.set('fr03OtpB', String(pm.response.json().resetToken));",
            ],
        )
    )
    for fail_idx in range(1, 4):
        items.append(
            make_req(
                f"[Setup TC_FR03_040] Trigger FR-02 lockout wrong login #{fail_idx} on User B",
                "POST",
                "/api/login",
                body_raw='{"email": "{{fr03UserB}}", "password": "WrongPassword999!"}',
                tests=["pm.test('Wrong login rejected', () => pm.expect(pm.response.code).to.be.oneOf([401, 403, 429]));"],
            )
        )
    items.append(
        make_req(
            "TC_FR03_040 - [Manual] Cross-FR state: reset password while account locked by FR-02",
            "POST",
            "/api/reset-password",
            body_raw='{"email": "{{fr03UserB}}", "resetToken": "{{fr03OtpB}}", "newPassword": "NewPass@123"}',
            tests=["pm.test('Handles reset cleanly when account locked or returns lock error', () => pm.expect(pm.response.code).to.be.oneOf([200, 403, 423, 429]));"],
        )
    )
    items.append(
        make_req(
            "TC_FR03_041 - [Manual] Email case-sensitivity & whitespace normalization",
            "POST",
            "/api/forgot-password",
            body_raw='{"email": "  {{defaultUserEmail}}  "}',
            tests=[
                "pm.test('Either normalizes email (200) or explicitly rejects whitespace (400)', () => pm.expect(pm.response.code).to.be.oneOf([200, 400]));",
            ],
        )
    )
    items.append(
        make_req(
            "TC_FR03_042 - [Manual] Type confusion JSON object in resetToken (SEC-05)",
            "POST",
            "/api/reset-password",
            body_raw='{"email": "{{fr03UserA}}", "resetToken": {"$ne": ""}, "newPassword": "Hack@1234"}',
            tests=["pm.test('Rejects non-string object with 400 and no 500 error', () => pm.response.to.have.status(400));"],
        )
    )
    items.append(
        make_req(
            "TC_FR03_043 - [Manual] Email enumeration differential check (SEC-07)",
            "POST",
            "/api/forgot-password",
            body_raw='{"email": "no_such_user_enum_check@eshop.com"}',
            tests=[
                "pm.test('Anti-enumeration: ideally generic 200 without revealing account existence', () => pm.response.to.have.status(200));",
            ],
        )
    )
    items.append(
        make_req(
            "[Helper] Get OTP for TC_FR03_044",
            "POST",
            "/api/forgot-password",
            body_raw='{"email": "{{fr03UserA}}"}',
            tests=[
                "pm.response.to.have.status(200);",
                "pm.environment.set('fr03Otp', String(pm.response.json().resetToken));",
            ],
        )
    )
    items.append(
        make_req(
            "[Helper] Reset with extra name/id/role fields for TC_FR03_044",
            "POST",
            "/api/reset-password",
            body_raw='{"email": "{{fr03UserA}}", "resetToken": "{{fr03Otp}}", "newPassword": "NewPass@123", "name": "Hacked", "id": 999, "role": "admin"}',
            tests=["pm.response.to.have.status(200);"],
        )
    )
    items.append(
        make_req(
            "[Helper] Login to verify TC_FR03_044",
            "POST",
            "/api/login",
            body_raw='{"email": "{{fr03UserA}}", "password": "NewPass@123"}',
            tests=[
                "pm.expect(pm.response.code).to.be.oneOf([200, 403]);",
                "if (pm.response.code === 200) pm.environment.set('fr03UserAJwt', pm.response.json().token);",
            ],
        )
    )
    items.append(
        make_req(
            "TC_FR03_044 - [Manual] Persisted user state & no password leak via GET /api/users/me",
            "GET",
            "/api/users/me",
            headers=[{"key": "Authorization", "value": "Bearer {{fr03UserAJwt}}"}],
            tests=[
                "pm.test('Profile retains original name/role and omits password field (SEC-01 & SEC-06)', () => {",
                "  pm.response.to.have.status(200);",
                "  const u = pm.response.json();",
                "  pm.expect(u.role).to.not.eql('admin');",
                "  pm.expect(u.name).to.not.eql('Hacked');",
                "  pm.expect(u.password).to.be.undefined;",
                "});",
            ],
        )
    )

    return items


def build_data_driven_folder() -> dict:
    return {
        "name": "FR-03 Data-Driven Invalid Emails",
        "item": [
            make_req(
                "DD_FR03 - Forgot Password ({{case_name}})",
                "POST",
                "/api/forgot-password",
                body_raw='{"email": "{{email}}"}',
                tests=[
                    "pm.test('Status matches expected_status from CSV (' + pm.iterationData.get('expected_status') + ')', () => {",
                    "  pm.response.to.have.status(Number(pm.iterationData.get('expected_status')));",
                    "});",
                ],
            )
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
            "item": build_fr03_items(),
        },
        build_data_driven_folder(),
    ],
}

out_path = Path("postman/EShop_HW06_Collection.json")
out_path.write_text(json.dumps(collection, indent=2, ensure_ascii=False), encoding="utf-8")
print(f"Wrote {out_path} with {len(collection['item'][0]['item'])} items in FR-03 folder.")

