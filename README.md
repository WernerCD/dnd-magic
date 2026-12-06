# D&D Spell Planner

Plan spell lists for 2014 and 2024 D&D 5e rules: class and subclass spell lists, spell slots and known or prepared counts at any level, and your own ranked, annotated spell lists.

**Live:** https://wernercd.github.io/dnd-magic/ · part of the [D&D Toolbox](https://wernercd.github.io/dnd/) · [Changes](https://wernercd.github.io/dnd-magic/changes.html)

## Features
- Pick the rules (2014 or 2024), a class, subclass and level. Classes: Artificer, Bard, Cleric, Druid, Paladin, Ranger, Sorcerer, Warlock, Wizard, plus the Eldritch Knight (Fighter) and Arcane Trickster (Rogue) third casters. In 2024 mode, older-book subclasses are listed separately under "From older books".
- **Multiclassing:** up to three classes (plus "Other class" for levels without spellcasting, up to character level 20). Spell slots follow the multiclass Spellcaster table: full casters count their whole level, Paladin and Ranger half (rounded down in 2014, up in 2024), Artificer half rounded up, Eldritch Knight and Arcane Trickster a third. If only one class has slots, its own table is used, and Pact Magic stays separate. Each class keeps its own cantrips, known or prepared count, highest learnable spell level and subclass spells, and each spell in your list counts for a class you pick (or "other").
- The spellcasting card shows cantrips, spells known or prepared (with your ability modifier for the 2014 Cleric, Druid, Paladin, Wizard and Artificer formulas), the Wizard spellbook size, the highest spell level, the spell slots, Pact Magic slots and Mystic Arcanum.
- Subclass spells are marked: **Always prepared** (domain, oath, circle and 2024 subclass spells), **Bonus spell** (always known, not counted) and **Expanded list** (2014 warlock patrons). Choices such as the Circle of the Land terrain, the Genie kind or the Divine Soul affinity have their own menu. A subclass that grants another class's list (Divine Soul) adds it.
- Browse the class list, or **All spells** (for feats, Magical Secrets and the like). Filters: name, then tick-box menus with live counts for level, school, casting time, components (no V/S/M, no costly material), concentration and ritual, damage type, saving throw or spell attack, and sources; plus "castable now", "hide picked", and Tasha's optional class spells (2014) or older-book spells (2024).
- Cards at **Basic**, **Stats** or **Full** detail, and a detail dialog with the facts, the full SRD text where there is one, and a 2014/2024 switch when a spell exists in both.
- **My ratings:** 1-5 stars per spell, set from the list row or the detail view (keyboard: arrow keys, 1-5, Delete). Stored per list (`rt`), shown on cards, sortable ("My rating") and filterable (My rating menu), and carried by `#list=` links, character share links and the JSON export. Only the user's own ratings; no third-party ratings are included.
- **My lists:** add spells with **+**; they group by spell level with a count against your cantrip and known/prepared limits. Rank them by dragging the handle (mouse or touch), with the arrow buttons, or with the arrow keys on the focused handle. Give each a tier (S to D) and a short note. Wizards mark prepared spells with **P**.
- **Print my spell sheet** (in the list menu) prints the spellcasting stats and your ranked list, with each spell's casting time, range, components, duration, save, book and page, plus your tiers and notes.
- Keep as many lists as you like (saved in this browser's localStorage), copy a **share link** that carries the whole list in the URL (`#list=...`), and **export/import** every list as a JSON backup.
- Filters live in the URL (`?lv=1,2&school=Evocation,Abjuration&props=conc&comp=nov&view=full`; the old `conc=yes` / `rit=no` still work), and `?spell=xphb.fireball` opens one spell.
- Works offline after one visit (`sw.js`, `offline.js`, `offline.json`), installs as an app (`manifest.webmanifest`, `icons/`) and shows a preview card (`og.png`), STYLE 6h. `site/search.json` lists every spell for the hub's search box (STYLE 6j).
- **Shared characters** (toolbox `dnd.characters`, `site/character.js`): the active character gets its own list (`links['dnd-magic'] = {list}`), filled from its classes, levels, subclasses (matched with `DndChar.sameSub`) and ability scores, its list goes into the character's share link (`DndChar.setShare`, notes dropped if over 6000 characters) and is taken from the inbox when a shared character is accepted (`takeInbox`; a different existing list is kept and the shared one added as "(shared)"), and the list is kept in step when those fields change on another site (STYLE 6c v1.6.1: if the list's classes were changed here, the user chooses "Use the character's classes" or "Keep mine"). Spells and ranks are never touched. "Save as a shared character" and "Unlink" are in the list menu and build bar; `?char=<id>` opens a character.
- Motion and charts (toolbox v1.8): `motion.js` (Motion, MIT, vendored), `ui.js` and `chart.js` copied unchanged from the hub. The spell card grid uses `data-reveal` and `data-spot`; notices and the detail dialog use `DndUI.enter`; the list panel draws "Spells by level" and "My ratings" with `DndPlot.bars`.
- Sheet summary (toolbox v1.9, STYLE 6e): for the character's main linked list, `DndChar.setSheet(id, 'dnd-magic', {v, ed, list, spells: [{n, lvl, t, r, conc, rit, p, always, cls, other, rt}]})` after every list render (`r` dropped, then the highest spells, past 6000 characters).
- Sources (`site/sources.js`, STYLE 6f): sorted and grouped by `DndSources`; the default selection is the core books of the current spell pool (`F.books` null = default, left out of the URL).
- **Sources bar** (`site/sources.js` v2.0, STYLE 6n, `#licCtl`): every spell is in one licence class, `std` (SRD text), `facts` (official non-SRD, facts only), `ogl` or `third` (third-party full text), or `private` (the reader's own pack, box shown only once one is loaded). Default `std` + `facts`; state in `?lic=` / `dnd.lic.dnd-magic`. `site/data/lic-ogl.json` and `lic-third.json` are fetched only when ticked (or when a `?spell=ogl-...` link or a saved list needs them); their spells join the class lists they name for both editions, and their books (group 5, Third-party) are added to the default book selection while the class is on. They are kept out of `search.json` and `offline.json`.
- Imported characters (STYLE 6g): a newer `ch.imp` with spells than `links['dnd-magic'].impAt` shows "Make a list from the spells imported from ..."; names are matched case-insensitively per edition, unmatched ones are listed, and `impAt` is saved either way.
- The header, footer, theme (`dnd.theme`) and update notice follow the shared toolbox conventions (`WernerCD/dnd`, `STYLE.md`). The change log is `site/changes.html`.

## Data and copyright
The repo and site are public, so only freely licensed text is reproduced.

| Data | Where it comes from | What is shown |
|---|---|---|
| SRD 5.1 spells (2014 rules) | [Open5e API v2](https://api.open5e.com/v2/spells/) `document__key__in=srd-2014` | Full text |
| SRD 5.2 spells (2024 rules) | Same endpoint, `srd-2024` | Full text |
| Spells from other official books (Xanathar's, Tasha's, Fizban's, the 2024 PHB beyond the SRD...) | Compiled from the community [5etools-src](https://github.com/5etools-mirror-3/5etools-src) dataset | **Facts only**: name, level, school, casting time, range, components (V/S/M flags, no material text), duration, concentration, ritual, damage types, saves, classes, book and page. No rules text |
| Class tables and subclass spell lists | Same 5etools data | Numbers and spell names only |
| Third-party spells (opt-in) | Open5e via the private dnd-superset: OGL 1.0a (Deep Magic, Tome of Heroes, Warlock Zine...) and CC BY 4.0 (A5e Adventurer's Guide, Spells That Don't Suck) | Full text, with each book's Section 15 / attribution line under Sources > Credits |

Nothing is taken from D&D Beyond. Partnered ("-alt") products and books not yet released are left out.

## Layout
| Path | What |
|---|---|
| `site/` | The static site (HTML/CSS/JS, no build step for the page itself), including `404.html` |
| `site/data/spells.json` | Generated data, rebuilt by CI on every push |
| `tools/build_data.py` | Builds the data from `source/` and `data-src/` (offline), and `site/search.json` for the hub search |
| `tools/fetch_sources.py` | Refreshes `source/` from Open5e and `data-src/` from 5etools (run by hand) |
| `tools/check_site.py` | Shared toolbox smoke check, run by CI before every deploy |
| `source/open5e-spells.json` | SRD 5.1 and 5.2 spells (CC-BY-4.0) |
| `data-src/spell-facts.json` | Facts for every official spell |
| `data-src/classes.json` | Class progressions, subclasses and their spell lists, book names |
| `data-src/lic-ogl.json`, `data-src/lic-third.json` | Third-party spells with full text (OGL 1.0a / CC BY 4.0) and their credit lines, exported from the private dnd-superset; built into `site/data/lic-*.json` |

## Run locally
```bash
python tools/fetch_sources.py   # only to refresh the inputs
python tools/build_data.py
python -m http.server 8773 --directory site
```
Checks (CI runs the same before every deploy): `python tools/check_site.py`, then the browser suite `python tools/smoke_test.py` (Playwright: `pip install playwright` and `python -m playwright install chromium`), which runs the shared toolbox checks plus `tests/site_test.py`. Every push to `main` deploys to GitHub Pages via `.github/workflows/pages.yml`, which stamps the commit id over `?v=dev` on the asset links.

## Credits and license
- Code: MIT, see [LICENSE](LICENSE).
- This work includes material from the System Reference Document 5.1 and 5.2 by Wizards of the Coast LLC, available at https://dnd.wizards.com/resources/systems-reference-document, licensed under the Creative Commons Attribution 4.0 International License (https://creativecommons.org/licenses/by/4.0/legalcode).
- SRD text retrieved through [Open5e](https://open5e.com). Facts for non-SRD spells, the class tables and subclass spell lists compiled from [5etools-src](https://github.com/5etools-mirror-3/5etools-src).
- Unofficial fan content. Not affiliated with or endorsed by Wizards of the Coast.
