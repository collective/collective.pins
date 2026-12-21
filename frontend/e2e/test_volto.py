"""End-to-end test of the Volto add-on against a real Plone backend with collective.pins.

Needs: Plone with the site from make_site.py on :8080, Volto (this add-on) on :3000 proxying to it.
Run:   python frontend/e2e/test_volto.py   (env: VOLTO_URL, CHROME for a system Chrome, SCREENSHOTS=<dir>)
"""

import os
import sys

from playwright.sync_api import expect
from playwright.sync_api import sync_playwright

BASE = os.environ.get("VOLTO_URL", "http://localhost:3000").rstrip("/")
SHOTS = os.environ.get("SCREENSHOTS")
expect.set_options(timeout=20000)


def titles(page, scope):
    return page.locator(f"{scope} .pinned-item .pinned-text > a").all_inner_texts()


def wait_order(page, scope, expected):
    page.wait_for_function(
        """([scope, expected]) => JSON.stringify([...document.querySelectorAll(scope + ' .pinned-item .pinned-text > a')]
            .map((a) => a.textContent)) === JSON.stringify(expected)""",
        arg=[scope, expected],
        timeout=20000,
    )


def shot(page, name, selector=None):
    if SHOTS:
        os.makedirs(SHOTS, exist_ok=True)
        page.wait_for_timeout(500)
        target = page.locator(selector) if selector else page
        target.screenshot(path=os.path.join(SHOTS, name))


def run(page):
    # Sign in.
    page.goto(BASE + "/login")
    page.fill("#login", "alice")
    page.fill("#password", "alice-e2e-password")
    page.click("#login-form-submit")
    expect(page.locator("#toolbar-personal")).to_be_visible()

    # Pin four pages with the button above their content.
    for path in ("it/vpn-setup", "human-resources/expense-claims", "office-hours", "human-resources/leave-policy"):
        page.goto(f"{BASE}/{path}")
        button = page.locator(".pins-button")
        expect(button).to_have_text("Pin")
        if path.endswith("leave-policy"):
            shot(page, "volto-pin-button.png")
        button.click()
        expect(button).to_have_text("Unpin")
        expect(button).to_have_attribute("aria-pressed", "true")
    shot(page, "volto-pinned.png")

    # The personal menu links to the Pinned pages page.
    page.click("#toolbar-personal")
    link = page.get_by_role("link", name="Pinned pages")
    expect(link).to_be_visible()
    link.click()
    expect(page).to_have_url(BASE + "/pinned-pages")
    expect(page.get_by_role("heading", name="Pinned pages", level=1)).to_be_visible()
    scope = "#page-pinned-pages"
    wait_order(page, scope, ["Leave policy", "Office opening hours", "Expense claims", "VPN setup"])

    # Star: starred pins come first.
    page.get_by_role("button", name="Star VPN setup").click()
    wait_order(page, scope, ["VPN setup", "Leave policy", "Office opening hours", "Expense claims"])
    expect(page.get_by_role("button", name="Unstar VPN setup")).to_have_attribute("aria-pressed", "true")

    # Move within the unstarred pins.
    page.get_by_role("button", name="Move Expense claims up").click()
    wait_order(page, scope, ["VPN setup", "Leave policy", "Expense claims", "Office opening hours"])
    shot(page, "volto-pinned-page.png", "#page-pinned-pages")

    # Sort by name: starred still first, no move buttons.
    page.select_option(f"{scope} select", "title")
    wait_order(page, scope, ["VPN setup", "Expense claims", "Leave policy", "Office opening hours"])
    expect(page.locator(f"{scope} .pinned-move")).to_have_count(0)

    # Sort by date pinned: dates shown.
    page.select_option(f"{scope} select", "oldest")
    wait_order(page, scope, ["VPN setup", "Expense claims", "Office opening hours", "Leave policy"])
    expect(page.locator(f"{scope} .pinned-meta time")).to_have_count(4)
    shot(page, "volto-pinned-sorted.png", "#page-pinned-pages")
    page.select_option(f"{scope} select", "manual")
    wait_order(page, scope, ["VPN setup", "Leave policy", "Expense claims", "Office opening hours"])

    # The block on a page shows the same list, and can unpin.
    page.goto(BASE + "/my-shortcuts")
    block = ".block.pinned-pages"
    expect(page.locator(f"{block} .pinned-heading")).to_have_text("Pinned pages")
    wait_order(page, block, ["VPN setup", "Leave policy", "Expense claims", "Office opening hours"])
    shot(page, "volto-block.png")
    page.get_by_role("button", name="Unpin Expense claims").click()
    wait_order(page, block, ["VPN setup", "Leave policy", "Office opening hours"])

    # The page's own button agrees.
    page.goto(BASE + "/human-resources/expense-claims")
    expect(page.locator(".pins-button")).to_have_text("Pin")

    # Signed out: no button, no block, a sign-in prompt on /pinned-pages.
    page.goto(BASE + "/logout")
    expect(page.locator("#toolbar-personal")).to_have_count(0)
    page.goto(BASE + "/human-resources/leave-policy")
    expect(page.get_by_role("heading", name="Leave policy")).to_be_visible()
    expect(page.locator(".pins-button")).to_have_count(0)
    page.goto(BASE + "/my-shortcuts")
    expect(page.get_by_role("heading", name="My shortcuts")).to_be_visible()
    expect(page.locator(block)).to_have_count(0)
    page.goto(BASE + "/pinned-pages")
    expect(page.get_by_text("Sign in to see your pinned pages.")).to_be_visible()


def main():
    with sync_playwright() as p:
        options = {"args": ["--no-sandbox"]}
        if os.environ.get("CHROME"):
            options["executable_path"] = os.environ["CHROME"]
        browser = p.chromium.launch(**options)
        page = browser.new_page(viewport={"width": 1280, "height": 900}, device_scale_factor=2 if SHOTS else 1)
        try:
            run(page)
        except Exception:
            if SHOTS:
                page.screenshot(path=os.path.join(SHOTS, "failure.png"))
            raise
        finally:
            browser.close()
    print("Volto end-to-end test passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
