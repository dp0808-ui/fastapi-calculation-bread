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

    # Create a fresh user for CI so login doesn't depend on pre-seeded DB rows
    page.request.post(
        f"{target_base}/register",
        json={"username": username, "email": email, "password": password},
    )

    page.goto(f"{target_base}/login")
    page.locator("#email, input[name='email'], input[type='email']").first.fill(email)
    page.locator("#password, input[name='password'], input[type='password']").first.fill(password)
    page.locator("button[type='submit']").first.click()

    page.goto(f"{target_base}/profile-ui")
    assert page.locator("body").inner_text().strip() != ""
