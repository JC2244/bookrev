from playwright.sync_api import Page, expect

BASE_URL = "http://127.0.0.1:3000"


def test_valid_login(page: Page): # Test the login functionality with valid credentials
    page.goto(BASE_URL + "/login")
    page.get_by_label("Username").fill("mckenny")
    page.get_by_label("Password").fill("sotr")
    page.get_by_role("button", name="Log in").click()
    expect(page).to_have_url(BASE_URL + "/")
    expect(page.get_by_text("Welcome, mckenny")).to_be_visible()

def test_wrong_password(page: Page): # Test the login functionality with an incorrect password
    page.goto(BASE_URL + "/login")
    page.get_by_label("Username").fill("mckenny")
    page.get_by_label("Password").fill("wrongpassword")
    page.get_by_role("button", name="Log in").click()
    expect(page.get_by_text("Invalid username or password")).to_be_visible()
    expect(page.get_by_text("Welcome, mckenny")).not_to_be_visible()