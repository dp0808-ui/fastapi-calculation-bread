def test_profile_password_change_and_relogin(page, base_url):
    page.goto(f"{base_url}/login")
    page.fill('input[type="text"], input[name="username"]', "daniela_e2e")
    page.fill('input[type="password"]', "OldPass123!")
    page.click('button[type="submit"]')

    page.goto(f"{base_url}/profile-ui")
    page.fill("#current-password", "OldPass123!")
    page.fill("#new-password", "NewPass123!")
    page.fill("#confirm-password", "NewPass123!")
    page.click('#password-form button[type="submit"]')

    page.wait_for_url("**/login")
    page.fill('input[type="password"]', "NewPass123!")
    page.click('button[type="submit"]')
    page.wait_for_url("**/calculations-ui")
