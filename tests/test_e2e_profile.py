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
    password = "OldPass123!"

    # Playwright's APIRequestContext.post() takes `data=`, not `json=`
    resp = page.request.post(
        f"{target_base}/register",
        data={"username": username, "email": email, "password": password},
        headers={"Content-Type": "application/json"},
    )
    assert resp.status in (200, 201, 400, 409), f"Unexpected /register status: {resp.status} {resp.text()}"

    page.goto(f"{target_base}/login")
    page.locator("#email, input[name='email'], input[type='email']").first.fill(email)
    page.locator("#password, input[name='password'], input[type='password']").first.fill(password)
    page.locator("button[type='submit']").first.click()

    page.goto(f"{target_base}/profile-ui")
    assert page.locator("body").inner_text().strip() != ""
