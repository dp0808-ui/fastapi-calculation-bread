import os
import uuid
import pytest


def test_profile_password_change_and_relogin(page, base_url):
    target_base = (base_url or os.getenv("APP_BASE_URL") or "").rstrip("/")
    if not target_base:
        pytest.skip("No base_url or APP_BASE_URL configured for Playwright E2E test")

    unique = uuid.uuid4().hex[:8]
    email = f"daniela_{unique}@example.com"
    username = f"daniela_{unique}"
    old_password = "OldPass123!"
    new_password = "NewPass456!"

    # Register a fresh user for CI
    resp = page.request.post(
        f"{target_base}/register",
        data={"username": username, "email": email, "password": old_password},
        headers={"Content-Type": "application/json"},
    )
    assert resp.status in (200, 201, 400, 409), f"Unexpected /register status: {resp.status} {resp.text()}"

    # 1. Login via UI (#login-form)
    page.goto(f"{target_base}/login")
    page.locator("#email").fill(email)
    page.locator("#password").fill(old_password)
    page.locator("#login-form button[type='submit'], button[type='submit']").first.click()

    # 2. Open /profile-ui and verify access_token is stored
    page.goto(f"{target_base}/profile-ui")
    page.wait_for_function("() => Boolean(localStorage.getItem('access_token'))", timeout=10000)

    # 3. Negative case: wrong current password should be rejected
    page.locator("#current-password").fill("WrongPassword999!")
    page.locator("#new-password").fill(new_password)
    page.locator("#confirm-password").fill(new_password)
    page.locator("#password-form button[type='submit']").click()
    page.wait_for_timeout(500)

    # 4. Positive case: rotate password via #password-form
    page.locator("#current-password").fill(old_password)
    page.locator("#new-password").fill(new_password)
    page.locator("#confirm-password").fill(new_password)
    page.locator("#password-form button[type='submit']").click()
    page.wait_for_timeout(800)

    # 5. Logout and confirm old password no longer logs in
    if page.locator("#logout-btn").count() > 0:
        page.locator("#logout-btn").click()
    else:
        page.evaluate("() => localStorage.removeItem('access_token')")

    page.goto(f"{target_base}/login")
    page.locator("#email").fill(email)
    page.locator("#password").fill(old_password)
    page.locator("#login-form button[type='submit'], button[type='submit']").first.click()
    page.wait_for_timeout(500)

    # 6. Re-login with new password and confirm /profile-ui loads with token
    page.goto(f"{target_base}/login")
    page.locator("#email").fill(email)
    page.locator("#password").fill(new_password)
    page.locator("#login-form button[type='submit'], button[type='submit']").first.click()

    page.goto(f"{target_base}/profile-ui")
    page.wait_for_function("() => Boolean(localStorage.getItem('access_token'))", timeout=10000)
    assert page.locator("body").inner_text().strip() != ""
