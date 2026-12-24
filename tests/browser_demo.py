"""Optional browser smoke test. Use an isolated local Chromium install."""

import sys
from pathlib import Path
from playwright.sync_api import expect, sync_playwright

URL = (Path(__file__).resolve().parents[1] / "docs" / "index.html").as_uri()


def check(page, width):
    errors = []
    page.on("pageerror", lambda err: errors.append(str(err)))
    page.set_viewport_size({"width": width, "height": 980})
    page.goto(URL)
    expect(page.locator("#query")).to_contain_text("Oksfordda")
    expect(page.locator(".doc").first).to_contain_text("Reach Oxford")
    if len(sys.argv) > 1:
        page.screenshot(path=f"{sys.argv[1]}/demo-{width}.png", full_page=True)
    assert page.evaluate("document.body.scrollWidth <= innerWidth")
    page.locator(".doc").nth(1).click()
    expect(page.locator("dialog")).to_be_visible()
    expect(page.locator("#doc-title")).to_contain_text("Clarendon")
    page.keyboard.press("Escape")
    page.locator("#next").click()
    expect(page.locator("#question")).to_have_value("q03")
    page.locator("#question").select_option("q26")
    expect(page.locator("#matches")).to_contain_text("Lund")
    page.locator('[data-value="uz-Cyrl"]').click()
    page.locator(".model").nth(1).click()
    expect(page.locator(".tie")).to_contain_text("All 24")
    page.locator("#more").click()
    expect(page.locator(".doc")).to_have_count(24)
    page.locator("#study-link").click()
    page.locator('#corpus [data-value="uz"]').click()
    expect(page.locator(".bar")).to_have_count(9)
    expect(page.locator(".bar").nth(1)).to_have_text("0.678")
    assert page.evaluate("document.body.scrollWidth <= innerWidth")
    if len(sys.argv) > 1:
        page.screenshot(path=f"{sys.argv[1]}/study-{width}.png", full_page=True)
    page.locator(".bar").nth(2).click()
    expect(page.locator("#query")).to_contain_text("Shvesiyada")
    page.reload()
    expect(page.locator("#query")).to_contain_text("Shvesiyada")
    assert not errors, errors


if __name__ == "__main__":
    with sync_playwright() as p, p.chromium.launch() as browser:
        for viewport in (1360, 390, 320):
            tab = browser.new_page()
            check(tab, viewport)
            tab.close()
            print("Passed", viewport)
