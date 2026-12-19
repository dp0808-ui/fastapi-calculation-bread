import os
import uuid
from playwright.sync_api import Page, expect

BASE_URL = os.getenv("APP_BASE_URL", "http://127.0.0.1:8000")


def register_and_login(page: Page) -> str:
    email = f"calc_{uuid.uuid4().hex[:8]}@example.com"
    password = "StrongPassword123!"

    page.goto(f"{BASE_URL}/register")
    page.fill('input[name="email"], #email', email)
    page.fill('input[name="password"], #password', password)
    with page.expect_response(
        lambda r: r.url.endswith("/register") and r.request.method == "POST"
    ) as reg_info:
        page.click('button[type="submit"]')
    assert reg_info.value.status in (200, 201), f"Register failed: {reg_info.value.status}"
    page.wait_for_url("**/login", wait_until="load")
    page.fill('input[name="email"], #email', email)
    page.fill('input[name="password"], #password', password)
    page.click('button[type="submit"]')

    page.wait_for_function("() => Boolean(localStorage.getItem('access_token'))")
    return page.evaluate("() => localStorage.getItem('access_token')")


def test_calculations_bread_positive_flow(page: Page):
    register_and_login(page)
    page.goto(f"{BASE_URL}/calculations-ui")

    page.select_option("#add-op", "add")
    page.fill("#add-operands", "12, 8")
    page.click('#add-form button[type="submit"]')
    expect(page.locator("#calc-tbody")).to_contain_text("20")

    first_id = page.locator("#calc-tbody tr").first.locator("td").first.inner_text().strip()
    page.fill("#read-id", first_id)
    page.click('#read-form button[type="submit"]')
    expect(page.locator("#read-output")).to_contain_text('"result": 20.0')

    page.locator("#calc-tbody tr").first.get_by_role("button", name="Edit").click()
    page.select_option("#edit-op", "multiply")
    page.fill("#edit-operands", "12, 8")
    page.click('#edit-form button[type="submit"]')
    expect(page.locator("#calc-tbody")).to_contain_text("96")

    page.locator("#calc-tbody tr").first.get_by_role("button", name="Delete").click()
    expect(page.locator("#calc-tbody")).not_to_contain_text(first_id)


def test_calculations_negative_unauthorized_and_invalid_input(page: Page):
    res = page.request.get(f"{BASE_URL}/calculations")
    assert res.status in (401, 403)

    token = register_and_login(page)
    bad_res = page.request.post(
        f"{BASE_URL}/calculations",
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
        },
        data='{"operation": "divide", "operands": [10, 0]}',
    )
    assert bad_res.status in (400, 422)

    missing_res = page.request.get(
        f"{BASE_URL}/calculations/999999",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert missing_res.status == 404
