"""Optional browser smoke test. Use an isolated local Chromium install."""

import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path
from playwright.sync_api import expect, sync_playwright

URL = (
    os.environ.get("EXPLORER_URL")
    or (Path(__file__).resolve().parents[1] / "docs" / "index.html").as_uri()
)


def check(page, width):
    errors = []
    page.on("pageerror", lambda err: errors.append(str(err)))
    page.set_viewport_size({"width": width, "height": 980})
    page.goto(URL)
    assert "Uzbek–English Scholarship Retrieval Benchmark" in page.title()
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
    expect(page.locator("#contrast-pair option")).to_have_count(20)
    expect(page.locator("#contrast-stat")).to_contain_text(
        "17 pairs and ranked first overall in 14"
    )
    page.select_option("#contrast-pair", "c03")
    expect(page.locator("#contrast-results")).to_contain_text("Abay")
    page.locator("#contrast-results button").first.click()
    expect(page.locator("#doc-title")).to_contain_text("Gates Cambridge")
    page.keyboard.press("Escape")
    page.select_option("#contrast-direction", "en-uz")
    page.select_option("#contrast-model", label="Word BM25")
    expect(page.locator("#contrast-stat")).to_contain_text("in 0 pairs")
    assert page.evaluate("document.body.scrollWidth <= innerWidth")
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
    interactive(page, width)
    if width == 1360:
        parity(page)
    assert not errors, errors


def interactive(page, width):
    page.goto(URL + "#explore/q06/uz/en+uz/0")
    expect(page.locator("#order-note")).to_contain_text("16 of 96")
    expect(page.locator(".doc").first).to_contain_text("ETH Zurich")
    assert page.evaluate("document.body.scrollWidth <= innerWidth")
    if len(sys.argv) > 1:
        page.screenshot(path=f"{sys.argv[1]}/joined-{width}.png", full_page=True)
    page.locator('#ordering [data-value="uz+en"]').click()
    expect(page.locator(".doc").first).to_contain_text("Edinburgh")
    page.locator("#next-change").click()
    expect(page.locator("#question")).to_have_value("q16")
    page.locator('#ordering [data-value="rrf"]').click()
    expect(page.locator("#order-note")).to_contain_text("rank fusion")
    page.locator('#ordering [data-value="mean"]').click()
    expect(page.locator("#order-note")).to_contain_text("averaging")
    page.locator("#study-link").click()
    expect(page.locator("#evidence")).to_contain_text("averaged")
    expect(page.locator(".bar")).to_have_count(9)
    page.locator("#search-link").click()
    expect(page.locator("#live-query")).to_be_visible()
    address = page.url
    page.locator("#examples button").first.click()
    expect(page.locator(".hit").first).to_contain_text("Edinburgh")
    expect(page.locator(".hit mark").first).to_be_visible()
    if len(sys.argv) > 1:
        page.screenshot(path=f"{sys.argv[1]}/search-{width}.png")
    page.locator("#more-results").click()
    assert page.locator(".hit").count() >= 10
    page.locator("#examples button").last.click()
    expect(page.locator("#converted")).to_contain_text("Oksfordda")
    expect(page.locator(".hit").first).to_contain_text("Clarendon")
    page.locator(".hit button").first.click()
    expect(page.locator("#status")).to_have_text("United Kingdom")
    page.keyboard.press("Escape")
    assert page.evaluate("document.body.scrollWidth <= innerWidth")
    page.locator("#convert").uncheck()
    expect(page.locator("#result-count")).to_have_text("No matching text")
    page.locator('#live-view [data-value="uz"]').click()
    page.locator('#live-method [data-value="word"]').click()
    page.locator("#live-query").fill("Oksfordda")
    expect(page.locator(".hit").first).to_be_visible()
    page.locator("#live-query").fill("zzzzzzzz")
    expect(page.locator(".hit")).to_have_count(0)
    assert address == page.url
    page.locator("#clear-query").click()
    expect(page.locator("#live-query")).to_have_value("")


def parity(page):
    mismatches = page.evaluate("""
      () => {
        const problems = [];
        for (const [id, item] of Object.entries(questions)) {
          if (toLatin(item["uz-Cyrl"]) !== item["uz-converted"]) problems.push(id);
        }
        for (const view of ["en", "uz", "en+uz", "uz+en"]) {
          for (const [name, method] of [["Word BM25","word"], ["Trigram BM25","trigram"]]) {
            const score = buildIndex(docs, view, method);
            for (const q of Object.keys(variants)) {
              for (const [id, item] of Object.entries(questions)) {
                const ordered = score(item[q]);
                const groups = [];
                for (const {rank, key} of ordered) {
                  if (!groups[rank]) groups[rank] = [];
                  groups[rank].push(key);
                }
                const expected = decode(runs[q + "/" + view][name].items[id]);
                const actual = groups.filter(Boolean);
                if (JSON.stringify(actual) !== JSON.stringify(expected)) {
                  problems.push([view, name, q, id]);
                }
              }
            }
          }
        }
        return problems;
      }
    """)
    assert not mismatches, (len(mismatches), mismatches[:5])
    print("Browser matches Python on all BM25 rankings, ties and Cyrillic conversions")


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
