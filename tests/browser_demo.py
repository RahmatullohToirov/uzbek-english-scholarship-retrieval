"""Optional browser smoke test. Use an isolated local Chromium install."""

import json
import subprocess
import sys
import tempfile
from pathlib import Path
from playwright.sync_api import expect, sync_playwright

URL = (Path(__file__).resolve().parents[1] / "docs" / "index.html").as_uri()


def check(page, width):
    errors = []
    page.on("pageerror", lambda err: errors.append(str(err)))
    page.set_viewport_size({"width": width, "height": 980})
    page.goto(URL)
    expect(page.locator("#query")).to_contain_text("Oksfordda")
    expect(page.locator(".doc").first).to_contain_text("Pershing Square")
    if len(sys.argv) > 1:
        page.screenshot(path=f"{sys.argv[1]}/demo-{width}.png", full_page=True)
    assert page.evaluate("document.body.scrollWidth <= innerWidth")
    page.locator(".doc").filter(has_text="Clarendon").click()
    expect(page.locator("dialog")).to_be_visible()
    expect(page.locator("#doc-title")).to_contain_text("Clarendon")
    page.keyboard.press("Escape")
    page.locator("#next").click()
    expect(page.locator("#question")).to_have_value("q03")
    page.locator("#question").select_option("q26")
    expect(page.locator("#matches")).to_contain_text("Lund")
    page.locator('[data-value="uz-Cyrl"]').click()
    page.locator(".model").nth(1).click()
    expect(page.locator(".tie")).to_contain_text("All 72")
    page.locator("#more").click()
    expect(page.locator(".doc")).to_have_count(72)
    page.locator("#study-link").click()
    page.locator('#corpus [data-value="uz"]').click()
    expect(page.locator(".bar")).to_have_count(9)
    expect(page.locator(".bar").nth(1)).to_have_text("0.583")
    assert page.evaluate("document.body.scrollWidth <= innerWidth")
    if len(sys.argv) > 1:
        page.screenshot(path=f"{sys.argv[1]}/study-{width}.png", full_page=True)
    page.locator(".bar").nth(2).click()
    expect(page.locator("#query")).to_contain_text("Shvesiyada")
    page.reload()
    expect(page.locator("#query")).to_contain_text("Shvesiyada")
    page.locator("#sources-link").click()
    expect(page.locator(".program")).to_have_count(72)
    page.select_option("#edition", "2")
    expect(page.locator(".program")).to_have_count(48)
    page.select_option("#destination", "Uzbekistan")
    expect(page.locator(".program")).to_have_count(2)
    page.fill("#search-source", "o'zbekiston fuqarolari")
    expect(page.locator(".program")).to_have_count(1)
    page.locator(".program button").click()
    expect(page.locator("#doc-title")).to_contain_text("WIUT")
    expect(page.locator("#source")).to_have_attribute(
        "href", "https://www.wiut.uz/scholarship"
    )
    page.keyboard.press("Escape")
    page.locator("#clear").click()
    expect(page.locator(".program")).to_have_count(72)
    assert page.evaluate("document.body.scrollWidth <= innerWidth")
    if len(sys.argv) > 1 and width != 320:
        page.screenshot(path=f"{sys.argv[1]}/sources-{width}.png")
    assert not errors, errors


def review(page, folder):
    html = folder / "review.html"
    subprocess.run(
        [
            sys.executable,
            "-m",
            "benchmark.review",
            "make",
            str(html),
            "--ids",
            "q02",
            "--seed",
            "1",
        ],
        check=True,
    )
    page.goto(html.as_uri())
    expect(page.locator("#count")).to_have_text("0 of 72 answered")
    page.locator('[data-key="?"]').click()
    page.locator('[data-key="1"]').click()
    expect(page.locator("#step")).to_have_text("3 / 72")
    output = folder / "partial.json"
    with page.expect_download() as download:
        page.locator("#save").click()
    download.value.save_as(output)
    assert [x[1] for x in json.loads(output.read_text())[:3]] == ["?", "1", ""]
    page.reload()
    page.locator("#open").set_input_files(output)
    expect(page.locator("#count")).to_have_text("2 of 72 answered")
    expect(page.locator("#step")).to_have_text("3 / 72")


if __name__ == "__main__":
    with sync_playwright() as p, p.chromium.launch() as browser:
        for viewport in (1360, 390, 320):
            tab = browser.new_page()
            check(tab, viewport)
            tab.close()
            print("Passed", viewport)
        with tempfile.TemporaryDirectory() as tmp:
            review(browser.new_page(), Path(tmp))
            print("Passed offline review export and resume")
