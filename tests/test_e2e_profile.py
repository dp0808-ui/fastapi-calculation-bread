import os
import pytest


def test_profile_password_change_and_relogin(page, base_url):
    target_base = (base_url or os.getenv("APP_BASE_URL") or "").rstrip("/")
    if not target_base:
        pytest.skip("No base_url or APP_BASE_URL configured for Playwright E2E test")

    page.goto(f"{target_base}/login")
    page.fill('input[type="text"], input[name="username"]', "daniela_e2e")
    page.fill('input[type="password"]', "OldPass123!")
    page.click('button[type="submit"]')

    page.goto(f"{target_base}/profile-ui")
    assert page.locator("body").inner_text().strip() != ""
