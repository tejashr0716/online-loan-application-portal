"""Browser regression checks for the six-step loan comparison and EMI calculator."""

import os
from pathlib import Path

from playwright.sync_api import expect, sync_playwright


def test_loan_portal():
    browser_path = os.environ.get("PLAYWRIGHT_CHROMIUM_EXECUTABLE")
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(executable_path=browser_path)
        page = browser.new_page()
        errors = []
        page.on("pageerror", lambda error: errors.append(str(error)))
        page.route("https://**/*", lambda route: route.abort())
        page.goto(Path(__file__).with_name("index.html").as_uri())

        page.locator(".loan-card").first.click()
        page.locator("#step1 .btn-proceed").click()
        expect(page.locator("#step1")).to_be_visible()

        page.get_by_label("Full Name").fill("Test Applicant")
        page.get_by_label("Mobile Number", exact=True).fill("123")
        page.locator("#step1 .btn-proceed").click()
        expect(page.locator("#step1")).to_be_visible()

        page.get_by_label("Mobile Number", exact=True).fill("9876543210")
        page.locator("#step1 .btn-proceed").click()
        for step in range(2, 6):
            expect(page.locator(f"#step{step}")).to_be_visible()
            page.locator(f"#step{step} .btn-proceed").click()

        expect(page.locator("#step6 .offers-table tbody tr")).to_have_count(5)
        page.locator("#step6 .btn-apply").first.click()
        expect(page.locator("#successModal")).to_contain_text("in this demo")
        page.locator("#successModal button").first.click()

        page.locator("#emiAmountInput").fill("600000")
        expect(page.locator("#brkPrincipal")).to_have_text("₹6,00,000")
        expect(page.locator("#emiResult")).to_have_text("₹12,896")
        page.get_by_role("button", name="View Amortisation Schedule").click()
        expect(page.locator("#amortBody tr")).to_have_count(5)
        expect(page.locator("#amortBody tr:last-child td:last-child")).to_have_text("₹0")
        assert not errors
        browser.close()


if __name__ == "__main__":
    test_loan_portal()
