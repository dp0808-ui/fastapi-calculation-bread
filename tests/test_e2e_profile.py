import os
import uuid
import pytest


def _login_ui(page, target_base: str, email: str, password: str, expect_ok: bool = True):
    page.goto(f"{target_base}/login")
    page.locator("#email").fill(email)
    page.locator("#password").fill(password)
    with page.expect_response(lambda r: r.url.endswith("/login") and r.request.method == "POST") as resp_info:
        page.locator("#login-form button[type='submit'], button[type='submit']").first.click()
    resp = resp_info.value
    if expect_ok:
        assert resp.ok, f"Login failed ({resp.status}): {resp.text()}"
    else:
        assert not resp.ok, f"Expected login failure for stale password, got {resp.status}"
    return resp


def test_profile_password_change_and_relogin(page, base_url):
    target_base = (base_url or os.getenv("APP_BASE_URL") or "").rstrip("/")
    if not target_base:
        pytest.skip("No base_url or APP_BASE_URL configured for Playwright E2E test")

    unique = uuid.uuid4().hex[:8]
    email = f"daniela_{unique}@example.com"
    username = f"daniela_{unique}"
    old_password = "OldPass123!"
    new_password = "NewPass456!"

    # 1. Register a fresh user via Playwright APIRequestContext (uses data=, not json=)
    reg_resp = page.request.post(
        f"{target_base}/register",
        data={"username": username, "email": email, "password": old_password},
    )
    assert reg_resp.status in (200, 201), f"/register failed ({reg_resp.status}): {reg_resp.text()}"

    # 2. Login via UI and wait for token storage
    _login_ui(page, target_base, email, old_password, expect_ok=True)
    page.goto(f"{target_base}/profile-ui")
    page.wait_for_function("() => Boolean(localStorage.getItem('access_token'))", timeout=10000)

    # 3. Negative case: wrong current password should be rejected
    page.locator("#current-password").fill("WrongPassword999!")
    page.locator("#new-password").fill(new_password)
    page.locator("#confirm-password").fill(new_password)
    with page.expect_response(lambda r: "/profile/password" in r.url and r.request.method == "POST") as bad_pw:
        page.locator("#password-form button[type='submit']").click()
    assert not bad_pw.value.ok, f"Expected wrong current password to fail, got {bad_pw.value.status}"

    # 4. Positive case: rotate password via #password-form
    page.locator("#current-password").fill(old_password)
    page.locator("#new-password").fill(new_password)
    page.locator("#confirm-password").fill(new_password)
    with page.expect_response(lambda r: "/profile/password" in r.url and r.request.method == "POST") as good_pw:
        page.locator("#password-form button[type='submit']").click()
    assert good_pw.value.ok, f"Password change failed ({good_pw.value.status}): {good_pw.value.text()}"

    # 5. Logout and confirm old password is rejected
    if page.locator("#logout-btn").count() > 0:
        page.locator("#logout-btn").click()
    else:
        page.evaluate("() => localStorage.removeItem('access_token')")

    _login_ui(page, target_base, email, old_password, expect_ok=False)

    # 6. Re-login with new password and confirm /profile-ui loads
    _login_ui(page, target_base, email, new_password, expect_ok=True)
    page.goto(f"{target_base}/profile-ui")
    page.wait_for_function("() => Boolean(localStorage.getItem('access_token'))", timeout=10000)
    assert page.locator("body").inner_text().strip() != ""
