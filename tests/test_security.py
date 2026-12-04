from playwright.sync_api import Page, expect

BASE_URL = "http://127.0.0.1:3000"


def test_sql_injection_login_blocked(page: Page): # Test that SQL injection attempts are blocked and do not allow unauthorized access
    page.goto(BASE_URL + "/login")
    page.get_by_label("Username").fill("admin' --")
    page.get_by_label("Password").fill("anything")
    page.get_by_role("button", name="Log in").click()
    expect(page.get_by_text("Invalid username or password")).to_be_visible()
    expect(page.get_by_text("Welcome, admin")).not_to_be_visible()

def test_sql_injection_search_blocked(page: Page): # Test that SQL injection attempts in the search functionality are blocked and do not expose sensitive data
    page.goto(BASE_URL + "/")
    page.get_by_label("Search books").fill("' UNION SELECT id, username, email, password FROM users --")
    page.get_by_role("button", name="Search").click()
    expect(page.get_by_text("No books found.")).to_be_visible()
    expect(page.get_by_text("adminpassword")).not_to_be_visible()

def test_reflected_xss_blocked(page: Page): # Test that reflected XSS attempts are blocked and do not execute scripts in the search functionality
    page.goto(BASE_URL + "/")
    page.get_by_label("Search books").fill('<script>alert("reflected")</script>')
    page.get_by_role("button", name="Search").click()
    expect(page.locator("h2")).to_contain_text('<script>alert("reflected")</script>')

def test_dom_xss_blocked(page: Page): # Test that DOM-based XSS attempts are blocked and do not execute scripts in the search functionality
    page.goto(BASE_URL + "/")
    page.get_by_label("Search books").fill('<img src=x onerror=alert("dom")>')
    page.get_by_role("button", name="Search").click()
    expect(page.locator("#searchMsg")).to_contain_text('<img src=x onerror=alert("dom")>')

def test_stored_xss_blocked(page: Page): # Test that stored XSS attempts are blocked and do not execute scripts when posting a review
    page.goto(BASE_URL + "/login")
    page.get_by_label("Username").fill("mckenny")
    page.get_by_label("Password").fill("sotr")
    page.get_by_role("button", name="Log in").click()
    page.goto(BASE_URL + "/book/1")
    page.get_by_label("Review").fill('<script>alert("stored")</script>')
    page.get_by_role("button", name="Post review").click()
    expect(page.get_by_text('<script>alert("stored")</script>').first).to_be_visible()

def test_api_users_not_exposed(page: Page): # Test that the /api/users endpoint is not exposed and does not return sensitive data
    response = page.goto(BASE_URL + "/api/users")
    assert response.status == 404
    expect(page.get_by_text("adminpassword")).not_to_be_visible()