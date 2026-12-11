"""Plays through all three exams in a real browser, on a laptop and a phone screen.

Usage: python3 tests/play_through.py [--screenshots]
"""
import json
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
PAGE = (ROOT / "index.html").as_uri()
KEY = "ccaof-mock-v1"
MISS = (3, 10, 20)  # questions answered wrong on purpose
SHOTS = "--screenshots" in sys.argv

exams = {k: json.loads((ROOT / "questions" / f"{k}.json").read_text("utf-8")) for k in ("easy", "medium", "hard")}
for n in range(1, 11):
    test = json.loads((ROOT / "questions" / f"test-{n:02}.json").read_text("utf-8"))
    context = {x["title"]: x["context"] for x in test["roles"]}
    exams[f"t{n}"] = [{**q, "context": context[q["role"]]} for q in test["questions"]]
exams["full1"] = [q for n in range(1, 6) for q in exams[f"t{n}"]]
exams["full"] = [q for n in range(6, 11) for q in exams[f"t{n}"]]


def play(page, name, shots):
    by_text = {q["question"]: q for q in exams[name]}
    page.click(f"[data-go={name}]")
    total = len(by_text)
    for n in range(total):
        q = by_text[page.inner_text("#qbox .stem")]
        if "role" in q:
            assert page.inner_text("#qbox .role h2") == q["role"] and page.inner_text("#qbox .role p") == q["context"]
            if page.viewport_size["width"] > 760:
                left, right = page.locator("#qbox .role").bounding_box(), page.locator("#qbox .stem").bounding_box()
                assert left["x"] + left["width"] < right["x"], "role is on the left, question on the right"
        else:
            assert page.locator("#qbox .role").count() == 0
        picks = q["wrong"][: len(q["correct"])] if n in MISS else q["correct"]
        for text in picks:
            page.locator(".opt", has=page.get_by_text(text, exact=True)).click()
        if n == 5:
            page.click("#flag")
        if n == 7:
            # Pausing hides the question, and a reload resumes in the same place.
            page.click("#pause")
            assert page.locator("#qbox").is_hidden()
            page.reload()
            page.click(f"[data-go={name}]")
            assert f"Question 8 of {total}" in page.inner_text(".qh")
            assert page.locator("input:checked").count() == len(picks)
            if shots and name == "t4":
                page.screenshot(path=ROOT / "docs" / "question.png")
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), f"{name} {n + 1} is too wide"
        if shots:
            page.clock.fast_forward(85_000)  # a realistic pace for the screenshots
        page.click("#next")
    page.click("#submit")
    missed = sum(n < total for n in MISS)
    assert page.inner_text("#pct") == f"{round((total - missed) / total * 100)}%"
    assert page.locator(".rv").count() == missed
    if shots and name == "t4":
        page.screenshot(path=ROOT / "docs" / "results.png")
    page.click("#back")


def run_out_of_time(page):
    page.click("[data-go=easy]")
    page.click("#pause")
    page.click("#leave")
    saved = page.evaluate(f"localStorage['{KEY}']")
    state = json.loads(saved)
    state["run"]["easy"]["left"] = 1
    # Block saving so that leaving the page does not overwrite the edited clock.
    page.evaluate(f"s => {{ localStorage['{KEY}'] = s; Storage.prototype.setItem = () => {{}} }}", json.dumps(state))
    page.reload()
    page.click("[data-go=easy]")
    page.wait_for_selector("#result:not([hidden])", timeout=5000)
    assert "Time ran out" in page.inner_text("#rsub")


errors = []
with sync_playwright() as p:
    browser = p.chromium.launch()
    for width, height, scheme in ((1200, 800, "light"), (390, 844, "dark")):
        context = browser.new_context(viewport={"width": width, "height": height}, color_scheme=scheme)
        page = context.new_page()
        page.on("pageerror", lambda e: errors.append(str(e)))
        shots = SHOTS and width == 1200
        if shots:
            page.clock.install()
        page.goto(PAGE)
        if shots:
            page.evaluate("document.fonts.ready")
            page.screenshot(path=ROOT / "docs" / "home.png")
        for name in exams:
            play(page, name, shots)
        run_out_of_time(page)
        print(f"{width}px {scheme}: passed")
        context.close()
    browser.close()
assert not errors, errors
