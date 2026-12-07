"""Spell Planner checks for the shared smoke suite (tools/smoke_test.py, STYLE.md 7).

run(page, base, check) is called with a fresh 1280x900 page; check(cond, message) records a result.
"""


def run(page, base, check):
    def fresh(url=""):
        page.goto(base + url, wait_until="load")
        page.wait_for_function("document.querySelectorAll('#list .card').length > 0", timeout=15000)
        page.wait_for_timeout(300)

    def search(text):
        page.fill("#search", text)
        page.wait_for_timeout(400)

    def card(name):
        return page.locator("#list .card", has=page.locator(f".nm:text-is('{name}')"))

    page.goto(base, wait_until="load")
    page.evaluate("['dm.lists','dm.char','dnd.characters'].forEach(k => localStorage.removeItem(k))")
    fresh()

    # the default build: a 2024 Wizard 5 with its spell list
    check("Wizard, level 5" in page.inner_text("#rulesTitle"), "[spells] default build is Wizard level 5")
    check(page.locator("#slots .slot").count() == 9, "[spells] spell slot row shows 9 levels")

    # Sources default to the core books only (STYLE 6f)
    check(page.inner_text("#srcSum").strip() == "Books: core", "[spells] Books picker defaults to core books")
    ticked = page.evaluate("[...document.querySelectorAll('#srcList input:checked')].map(i => i.dataset.src)")
    check(ticked == ["XPHB"], f"[spells] only the 2024 Player's Handbook is ticked by default (got {ticked})")

    # picking a class shows its own spell list
    page.select_option("#cls0", "cleric")
    page.wait_for_timeout(400)
    check("Cleric" in page.inner_text("#rulesTitle"), "[spells] picking Cleric updates the rules card")
    search("Guiding Bolt")
    check(card("Guiding Bolt").count() == 1, "[spells] the Cleric list has Guiding Bolt")
    search("Magic Missile")
    check(card("Magic Missile").count() == 0, "[spells] the Cleric list leaves out Magic Missile")
    search("")

    # a tick-box filter narrows the list and goes into the URL
    before = page.locator("#list .card").count()
    page.click("#mPick-lv summary")
    page.click("[data-mk='lv'][data-mo='1']")
    page.wait_for_timeout(300)
    levels = page.evaluate("[...document.querySelectorAll('#list .card .cr')].map(e => e.textContent)")
    check(levels and all(x == "1st" for x in levels), "[spells] Level filter shows only level 1 spells")
    check("lv=1" in page.url, "[spells] the filter is kept in the URL")
    page.keyboard.press("Escape")
    check(not page.locator("#mPick-lv").evaluate("d => d.open"), "[spells] Escape closes the filter menu")
    page.click("#resetBtn")
    page.wait_for_timeout(300)
    check(page.locator("#list .card").count() >= before, "[spells] Reset filters brings the list back")

    # add a spell, rate it, and both survive a reload
    search("Bless")
    card("Bless").locator("[data-add]").click()
    page.wait_for_timeout(200)
    check(page.locator("#groups li.row[data-id='xphb.bless']").count() == 1, "[spells] + adds Bless to My list")
    page.click("#groups [data-rate='xphb.bless'][data-v='4']")
    page.wait_for_timeout(200)
    fresh()
    check(page.locator("#groups li.row[data-id='xphb.bless']").count() == 1, "[spells] My list keeps Bless after a reload")
    stars = page.locator("#groups [data-rate='xphb.bless'][aria-checked='true']").get_attribute("data-v")
    check(stars == "4", f"[spells] the 4-star rating survives a reload (got {stars})")

    # multiclassing: a second class shows a combined build
    page.click("#addCls")
    page.wait_for_timeout(300)
    check(" / " in page.inner_text("#rulesTitle"), "[spells] + Add a class makes a multiclass build")
    check(page.locator("#mcTable table.mc").count() == 1, "[spells] the multiclass table appears")

    # a share link carries the list (spells and ratings) into a fresh browser
    page.evaluate("Object.defineProperty(navigator, 'clipboard', {value: {writeText: t => { window.__shared = t; return Promise.resolve(); }}, configurable: true})")
    page.click("#listMenu summary")
    page.click("[data-act='share']")
    page.wait_for_timeout(300)
    link = page.evaluate("window.__shared || ''")
    check("#list=" in link, "[spells] Copy share link makes a #list= link")
    if "#list=" in link:
        page.evaluate("['dm.lists','dm.char','dnd.characters'].forEach(k => localStorage.removeItem(k))")
        page.goto(base + "?shared=1#" + link.split("#", 1)[1], wait_until="load")
        page.wait_for_function("document.querySelectorAll('#list .card').length > 0", timeout=15000)
        page.wait_for_timeout(300)
        name = page.evaluate("document.querySelector('#listSel').selectedOptions[0].textContent")
        check(name.endswith("(shared)"), f"[spells] the share link adds a '(shared)' list (got {name!r})")
        check(page.locator("#groups li.row[data-id='xphb.bless']").count() == 1, "[spells] the shared list has Bless")
        check(page.locator("#groups [data-rate='xphb.bless'][aria-checked='true']").count() == 1, "[spells] the shared list keeps the rating")
    page.evaluate("['dm.lists','dm.char','dnd.characters'].forEach(k => localStorage.removeItem(k))")

    # Sources bar (shared sources.js v2.0, STYLE 6n): std + facts on by default; OGL and CC BY third-party opt in
    def count():
        return int(page.inner_text("#count").split()[0])

    def wait_count(n):
        page.wait_for_function(f"/^{n} spell/.test(document.querySelector('#count').textContent)", timeout=15000)

    page.evaluate("Object.keys(localStorage).filter(k => k.startsWith('dnd.lic.')).forEach(k => localStorage.removeItem(k))")
    lic_reqs = []
    page.on("request", lambda r: lic_reqs.append(r.url) if "/data/lic-" in r.url else None)
    fresh()
    boxes = page.locator("#licCtl input[data-lic]").evaluate_all("l => l.map(i => [i.dataset.lic, i.checked])")
    check(dict(boxes) == {"std": True, "facts": True, "ogl": False, "third": False}, f"[spells] Sources bar: Standard and facts on, OGL/third-party off by default ({boxes})")
    bar = page.inner_text("#licCtl")
    check(page.locator("#licCtl .lic-n").count() == 4 and "746" in bar and "1,035" in bar, f"[spells] each source class shows its count ({bar!r})")
    n_cards = page.locator("#list .card").count()
    check(page.locator("#list .card .lic-badge.lic-std, #list .card .lic-badge.lic-facts").count() == n_cards and page.locator("#list .card .lic-badge.lic-facts").count() > 0,
          f"[spells] default list: every card has an SRD or facts badge ({n_cards})")
    page.wait_for_timeout(200)
    check(not lic_reqs, "[spells] the OGL and CC BY files are not fetched until ticked")
    fresh("?scope=all")
    n0 = count()
    page.locator("#licCtl input[data-lic=ogl]").check()
    wait_count(n0 + 746)
    check(any("lic-ogl" in u for u in lic_reqs) and "lic=std.facts.ogl" in page.url and page.locator("#list .card .lic-badge.lic-ogl").count() > 0,
          f"[spells] ticking OGL loads it and adds 746 spells with an OGL badge ({n0} -> {count()})")
    page.locator("#licCtl input[data-lic=std]").uncheck()
    page.locator("#licCtl input[data-lic=facts]").uncheck()
    wait_count(746)
    check(page.locator("#list .card .lic-badge.lic-std, #list .card .lic-badge.lic-facts").count() == 0, "[spells] unticking Standard and facts leaves only the OGL spells")
    page.locator("#licCtl input[data-lic=ogl]").uncheck()
    page.locator("#licCtl input[data-lic=third]").check()
    wait_count(1035)
    check(page.locator("#list .card .lic-badge.lic-third").count() == page.locator("#list .card").count(), "[spells] Third-party (CC BY / ORC) alone lists its 1,035 spells, each with its badge")
    # third-party spells join the class lists they name, and their books show under Third-party in the book picker
    fresh("?lic=std.facts.ogl")
    page.wait_for_function("document.querySelectorAll('#list .card .lic-badge.lic-ogl').length > 0", timeout=15000)
    search("Abhorrent Apparition")
    check(card("Abhorrent Apparition").locator(".lic-badge.lic-ogl").count() == 1, "[spells] an OGL Wizard spell is on the Wizard class list")
    search("")
    page.click("#srcSum")
    src = page.inner_text("#srcList")
    deep = page.locator("#srcList input[data-src='o5e-deepm']")
    check("third-party" in src.lower() and deep.count() == 1 and deep.is_checked(), "[spells] the book picker lists Deep Magic under Third-party, ticked")
    page.keyboard.press("Escape")
    # an OGL spell's detail: full text and its OGL credit; a deep link loads the class without ticking it
    page.goto(base + "?spell=ogl-abhorrent-apparition-deepm", wait_until="load")
    page.wait_for_selector("#detail[open]", timeout=15000)
    body = page.inner_text("#dBody")
    check("terrifying visage" in body and "Open Game License" in body and "Section 15" in body and page.locator("#dBody .lic-badge.lic-ogl").count() == 1,
          "[spells] a deep link to an OGL spell loads it and shows its full text with its OGL credit")
    check(page.locator("#notice").is_hidden(), "[spells] the OGL deep link is not reported as unknown")
    page.click("#closeDlg")
    # Credits: Section 15 lines, the CC BY attribution and the full OGL
    page.locator("#licCtl [data-lic-credits]").click()
    page.wait_for_selector("dialog.lic-dlg[open]", timeout=3000)
    dlg = page.inner_text("dialog.lic-dlg")
    check("Tome of Heroes. Copyright 2022, Open Design" in dlg and "A5E System Reference Document" in dlg, "[spells] Credits lists each book's Section 15 / CC BY line")
    page.locator("dialog.lic-dlg summary").first.click()
    pre = page.inner_text("dialog.lic-dlg pre")
    check("OPEN GAME LICENSE" in pre.upper() and "15. COPYRIGHT NOTICE" in pre, "[spells] Credits carries the full OGL 1.0a with Section 15")
    check(page.locator("#licCtl input[data-lic=private]").count() == 0, "[spells] no Private full text box without a loaded pack")
    # a private pack (a tiny test file): the box appears, and a facts spell shows the pack text, marked private
    import json, tempfile, os
    fake = os.path.join(tempfile.mkdtemp(), "test-pack.json")
    with open(fake, "w", encoding="utf-8") as f:
        json.dump({"v": 1, "kind": "dnd-private-pack", "built": "test", "texts": {"spell": {"arcanegate|XPHB": "TEST PACK TEXT for Arcane Gate."}}}, f)
    page.locator("dialog.lic-dlg input[data-lic-file]").set_input_files(fake)
    page.wait_for_function("document.querySelector('#licCtl input[data-lic=private]')", timeout=5000)
    page.locator("dialog.lic-dlg [data-lic-close]").click()
    check(not page.locator("#licCtl input[data-lic=private]").is_checked(), "[spells] a loaded pack adds the Private full text box, unticked")
    page.goto(base + "?lic=std.facts.private&spell=xphb.arcane-gate", wait_until="load")
    page.wait_for_selector("#detail[open]", timeout=15000)
    page.wait_for_function("document.querySelector('#dBody .lic-text-private')", timeout=5000)
    check("TEST PACK TEXT" in page.inner_text("#dBody .lic-text-private"), "[spells] with Private ticked, a facts spell shows the pack text, marked private")
    page.click("#closeDlg")
    page.evaluate("indexedDB.deleteDatabase('dnd-pack'); Object.keys(localStorage).filter(k => k.startsWith('dnd.lic.')).forEach(k => localStorage.removeItem(k))")
