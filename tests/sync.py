"""Checks that progress follows a person between devices when the page runs on claude.ai.

The page's account store is replaced here by a small stand-in shared by two browsers.
"""
import json
from pathlib import Path

from playwright.sync_api import sync_playwright

PAGE = (Path(__file__).resolve().parent.parent / "index.html").as_uri()
KEY = "ccaof-mock-v1"
store = {}
writes = []

FAKE = """
window.claude = {use: async name => {
  await new Promise(r => setTimeout(r, 300));
  if (window.__noStore) return null;
  if (name === 'user') return {id: async () => window.__person || 'person-1', can: async () => !window.__viewOnly};
  return {collection: path => ({
    doc: id => ({set: async data => { await storeSet(path + '/' + id, JSON.stringify(data)); }}),
    onSnapshot: next => { let last = null; const poll = async () => {
      const all = await storeAll();
      if (all !== last) { last = all; const docs = Object.entries(JSON.parse(all)).filter(([p]) => p.startsWith(path + "/")).map(([p, d]) =>
        ({id: p.split('/').pop(), exists: true, data: () => d})); next({docs, metadata: {fromCache: false}}); }
      setTimeout(poll, 100); }; poll(); return () => {}; }
  })};
}};
"""


def put(path, data):
    assert path.startswith("data/users/person-") and path.count("/") == 3, path
    store[path] = json.loads(data)
    writes.append(path)


def device(browser, width, saved=None, no_store=False, setup=""):
    context = browser.new_context(viewport={"width": width, "height": 800})
    context.expose_function("storeSet", put)
    context.expose_function("storeAll", lambda: json.dumps(store, sort_keys=True))
    context.add_init_script(("window.__noStore = true;" if no_store else "") + setup + FAKE)
    page = context.new_page()
    page.on("pageerror", lambda e: errors.append(str(e)))
    if saved:
        # Progress left behind by the first version of the page, which had no sync.
        context.add_init_script(f"if (!localStorage['{KEY}']) localStorage['{KEY}'] = {json.dumps(json.dumps(saved))}")
    page.goto(PAGE)
    return page


def loaded(page):
    page.wait_for_function("document.querySelector('#where').textContent.includes('Claude account. Open')")


def card(page, n):
    return page.locator("#cards .card").nth(n).inner_text()


errors = []
old = {
    "run": {"medium": {"seed": 12345, "ans": {str(i): [0] for i in (0, 1, 2)}, "flag": {"3": True}, "pos": 9, "left": 3000}},
    "last": {"easy": {"seed": 777, "ans": {str(i): [0] for i in range(33)}, "flag": {}, "used": 2192, "late": False}},
    "best": {"easy": 94},
}
with sync_playwright() as p:
    browser = p.chromium.launch()

    computer = device(browser, 1200, old)
    assert computer.locator("[data-go=easy]").is_disabled(), "cannot start before saved progress is checked"
    loaded(computer)
    computer.wait_for_timeout(500)
    assert set(store) == {"data/users/person-1/easy", "data/users/person-1/medium"}, store.keys()

    phone = device(browser, 390)
    loaded(phone)
    assert "Best score: 94%" in card(phone, 0) and "50:00 left" in card(phone, 1), card(phone, 1)
    phone.click("[data-res=easy]")
    assert phone.inner_text("#pct") == "94%"
    phone.click("#back")
    print("old progress reaches a second device: passed")

    computer.click("[data-go=medium]")
    assert "Question 10 of 35" in computer.inner_text(".qh")
    stem = computer.inner_text("#qbox .stem")
    computer.wait_for_timeout(1200)
    phone.click("[data-go=medium]")
    assert phone.inner_text("#qbox .stem") == stem, "same question on both devices"
    phone.locator(".opt").first.click()
    phone.click("#next")
    computer.wait_for_selector("#home:not([hidden])")
    assert "continued on another device" in computer.inner_text("#note")
    phone.click("#pause")
    phone.wait_for_timeout(1200)
    computer.click("[data-go=medium]")
    assert "Question 11 of 35" in computer.inner_text(".qh")
    computer.click("#prev")
    assert computer.locator("input:checked").count() == 1, "the phone's answer is on the computer"
    print("switching devices mid-exam, both ways: passed")

    computer.wait_for_timeout(1200)
    before = len(writes)
    computer.wait_for_timeout(7000)
    assert len(writes) == before, "the running clock alone does not write to the store"

    # A laptop that slept for hours must pause, not submit and overwrite newer work.
    computer.evaluate("() => { const n = Date.now; Date.now = () => n() + 3 * 3600 * 1000 }")
    computer.wait_for_selector("#pbox:not([hidden])")
    computer.wait_for_timeout(1000)
    assert store["data/users/person-1/medium"]["run"], "still in progress"
    print("sleep pauses the exam: passed")

    # Finish on the phone, and the computer shows the result.
    phone.locator("#leave").click() if phone.locator("#leave").is_visible() else None
    phone.click("[data-go=medium]")
    phone.click("#toReview")
    phone.click("#submit")
    phone.click("#submit")
    phone.wait_for_timeout(1500)
    assert store["data/users/person-1/medium"]["run"] is None and store["data/users/person-1/medium"]["last"]
    computer.wait_for_selector("#home:not([hidden])")
    assert "Best score" in card(computer, 1)
    print("result reaches the other device: passed")

    # Two separate attempts started without sync: the fuller one is kept.
    store["data/users/person-1/hard"] = {"at": 5, "best": None, "last": None,
        "run": {"seed": 99, "ans": {str(i): [0] for i in range(20)}, "flag": {}, "pos": 20, "left": 1800}}
    tablet = device(browser, 800, {"run": {"hard": {"seed": 5, "ans": {"0": [0]}, "flag": {}, "pos": 1, "left": 3500}},
                                   "last": {}, "best": {}, "at": {"hard": 9999}})
    loaded(tablet)
    assert "30:00 left" in card(tablet, 2), card(tablet, 2)
    print("fuller attempt wins: passed")

    # A friend with their own account sees none of this, and changes none of it.
    mine = json.dumps({k: v for k, v in store.items() if "/person-1/" in k}, sort_keys=True)
    friend = device(browser, 800, setup="window.__person = 'person-2';")
    loaded(friend)
    assert friend.locator("[data-res]").count() == 0 and "Best score" not in friend.inner_text("#home")
    friend.click("[data-go=easy]")
    friend.locator(".opt").first.click()
    friend.wait_for_timeout(1500)
    assert "data/users/person-2/easy" in store
    assert mine == json.dumps({k: v for k, v in store.items() if "/person-1/" in k}, sort_keys=True)
    print("each person has separate scores: passed")

    # A second person signing in on the same browser does not inherit the first one's scores.
    shared = device(browser, 800, {**old, "uid": "person-1", "at": {"easy": 5, "medium": 5}}, setup="window.__person = 'person-3';")
    loaded(shared)
    assert "Best score" not in shared.inner_text("#home") and " left" not in shared.inner_text("#cards")
    assert not any("/person-3/" in k for k in store)
    print("shared browser, different accounts: passed")

    # A view-only visitor never writes to the store but still keeps progress after a reload.
    before = len(writes)
    visitor = device(browser, 800, setup="window.__person = 'person-4'; window.__viewOnly = true;")
    visitor.wait_for_function("document.querySelector('#where').textContent.includes('only in this browser')")
    visitor.click("[data-go=easy]")
    visitor.click("#next")
    visitor.wait_for_timeout(1200)
    visitor.reload()
    visitor.wait_for_function("document.querySelector('#where').textContent.includes('only in this browser')")
    visitor.click("[data-go=easy]")
    assert "Question 2 of 35" in visitor.inner_text(".qh") and len(writes) == before
    print("view-only visitor: passed")

    alone = device(browser, 800, no_store=True)
    alone.wait_for_function("document.querySelector('#where').textContent.includes('only in this browser')")
    alone.click("[data-go=easy]")
    assert "Question 1 of 35" in alone.inner_text(".qh")
    print("works without an account store: passed")
    browser.close()
assert not errors, errors
