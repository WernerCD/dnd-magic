"""Build site/data/spells.json from source/ and data-src/ (offline; CI runs this).

  python tools/build_data.py

- data-src/spell-facts.json : facts for every official spell (from 5etools, no text)
- data-src/classes.json     : class progressions and subclass spell lists (facts)
- source/open5e-spells.json : SRD 5.1 / 5.2 spell text (CC-BY-4.0), matched by name
- data-src/lic-ogl.json     : third-party spells under the OGL 1.0a (Deep Magic, Tome of Heroes...) and
- data-src/lic-third.json     under CC BY 4.0 (A5e Adventurer's Guide, Spells That Don't Suck): FULL text, exported by
                              the private dnd-superset (tools/export_site.py lic) with their Section 15 / attribution
                              lines. Each becomes site/data/lic-<class>.json, fetched only when a reader ticks that
                              class in the Sources bar (sources.js v2.0, STYLE 6n). Never in search.json or offline.json.

Output: site/data/spells.json {"generated", "books", "classes", "spells",
        "lic": {"ogl"|"third": {"count", "credits": [{name, line}], "books": {code: book}}}}
        and site/data/lic-<class>.json {"generated", "class", "spells": [...]} (5e spells for either rules edition).
"""
import datetime
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# a fixed hue per book, so the source colours stay put between builds
HUES = {"PHB": 140, "XPHB": 205, "XGE": 30, "TCE": 285, "FTD": 0, "SCC": 255, "EGW": 175, "GGR": 340,
        "AAG": 225, "AI": 60, "IDRotF": 190, "SatO": 315, "BMT": 45, "FRHoF": 100, "EFA": 20, "AU": 265,
        "DMG": 10, "SCAG": 80, "VRGR": 350, "DSotDQ": 240, "RHW": 300}
SHORT = {"PHB": "PHB 2014", "XPHB": "PHB 2024", "XGE": "Xanathar's", "TCE": "Tasha's", "FTD": "Fizban's",
         "SCC": "Strixhaven", "EGW": "Wildemount", "GGR": "Ravnica", "AAG": "Astral Adv.", "AI": "Acq. Inc.",
         "IDRotF": "Icewind Dale", "SatO": "Sigil", "BMT": "Many Things", "FRHoF": "Heroes of Faerun",
         "EFA": "Forge of the Artificer", "AU": "Arcana Unleashed", "DMG": "DMG 2014", "SCAG": "Sword Coast",
         "VRGR": "Van Richten's", "DSotDQ": "Dragonlance", "RHW": "Horrors Within"}
CORE = ["PHB", "XPHB", "XGE", "TCE"]


def norm(s):
    return re.sub(r"[^a-z0-9]", "", s.lower())


def inline(t):
    """Open5e markdown -> tiny safe HTML (escape first, then bold/italic)."""
    t = t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    t = re.sub(r"\*\*\*(.+?)\*\*\*", r"<b><i>\1</i></b>", t)
    t = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", t)
    t = re.sub(r"(?<![\w*])[_*]([^_*\n]+?)[_*](?![\w*])", r"<i>\1</i>", t)
    return t


def table_rows(lines):
    rows = []
    for ln in lines:
        cells = [c.strip() for c in ln.strip().strip("|").split("|")]
        if all(re.fullmatch(r":?-{2,}:?", c) for c in cells if c):
            continue
        rows.append([inline(c) for c in cells])
    return rows


def blocks(text):
    """Split SRD text into [{'p': html} | {'t': title, 'rows': [[...]]} | {'li': [html]}]."""
    out = []
    if not text:
        return out
    text = text.replace("\r", "")
    paras = re.split(r"\n\s*\n", text)
    for para in paras:
        lines = [l for l in para.split("\n") if l.strip()]
        if not lines:
            continue
        # tables spread over lines
        if sum(1 for l in lines if l.strip().startswith("|")) >= 2:
            head = [l for l in lines if not l.strip().startswith("|")]
            tl = [l for l in lines if l.strip().startswith("|")]
            title = None
            for h in head:
                m = re.match(r"\s*(?:\*\*)?Table:?\s*(.+?)(?:\*\*)?\s*$", h)
                if m:
                    title = m.group(1)
                else:
                    out.append({"p": inline(h)})
            out.append({"t": title, "rows": table_rows(tl)})
            continue
        # a table squeezed onto one line: "Table: Omens | a | b | |---|---| | x | y | Rest of text"
        one = " ".join(l.strip() for l in lines)
        m = re.search(r"(?:Table:\s*([^|]+?)\s*)?(\|.*\|)", one)
        if m and "---" in m.group(2):
            before, after = one[:m.start()].strip(), one[m.end():].strip()
            if before:
                out.append({"p": inline(before)})
            rows = re.split(r"\|\s+\|", m.group(2))
            out.append({"t": m.group(1), "rows": table_rows(["|" + r.strip(" |") + "|" for r in rows])})
            if after:
                out.append({"p": inline(after)})
            continue
        if all(re.match(r"\s*[-*]\s+", l) for l in lines):
            out.append({"li": [inline(re.sub(r"^\s*[-*]\s+", "", l)) for l in lines]})
            continue
        for l in lines:
            if re.match(r"\s*[-*]\s+", l) and out and "li" in out[-1]:
                out[-1]["li"].append(inline(re.sub(r"^\s*[-*]\s+", "", l)))
            elif re.match(r"\s*[-*]\s+", l):
                out.append({"li": [inline(re.sub(r"^\s*[-*]\s+", "", l))]})
            else:
                out.append({"p": inline(l.strip())})
    # SRD 5.1 lists sometimes run straight into the next paragraph ("...especially good or bad The spell
    # doesn't..."): split the last item where a sentence obviously starts
    fixed = []
    for b in out:
        fixed.append(b)
        if "li" in b and len(b["li"][-1]) > 120:
            m = re.search(r"(?<=[a-z]) (?=(?:The|You|If|Each|This|While|When|Until|A|An|On|For) [a-z])", b["li"][-1])
            if m and m.start() > 15:
                last = b["li"][-1]
                b["li"][-1] = last[:m.start()].strip()
                fixed.append({"p": last[m.start():].strip()})
    return fixed


# third-party books (group 5 in sources.js): short labels and fixed hues for the source tags
LIC_SHORT = {"o5e-deepm": "Deep Magic", "o5e-deepmx": "Deep Magic Ext.", "o5e-toh": "Tome of Heroes", "o5e-wz": "Warlock Zine",
             "o5e-kp": "Kobold Press", "o5e-open5e": "Open5e", "o5e-a5e-ag": "A5e Adv. Guide",
             "o5e-spells-that-dont-suck": "Spells That Don't Suck", "o5e-vom": "Vault of Magic"}
LIC_HUES = {"o5e-deepm": 160, "o5e-deepmx": 120, "o5e-toh": 25, "o5e-wz": 290, "o5e-kp": 5, "o5e-open5e": 215,
            "o5e-a5e-ag": 50, "o5e-spells-that-dont-suck": 330, "o5e-vom": 270}
LIC_WANT = {"ogl": "OGL-1.0a", "third": "CC-BY-4.0"}


def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")


def lic_plain(t):
    """Superset text -> plain Markdown for blocks(): <br> becomes a line break, any other tag is dropped."""
    t = re.sub(r"<br\s*/?>", "\n", t or "")
    return re.sub(r"<[^>]+>", "", t).strip()


def lic_time(r):
    ct = (r.get("casting_time") or "").strip()
    m = re.fullmatch(r"(\d*)\s*(minute|hour)s?", ct)
    if ct == "action":
        return "1 action", "action"
    if ct == "bonus-action":
        return "1 bonus action", "bonus"
    if ct == "reaction":
        trig = (r.get("reaction_trigger") or "").strip().rstrip(".")
        return "1 reaction" + (", " + trig if trig else ""), "reaction"
    if m:
        n = int(m.group(1) or 1)
        return f"{n} {m.group(2)}{'s' if n != 1 else ''}", "long"
    if ct in ("round", "turn"):
        return "1 " + ct, "long"
    return ct.replace("-", " ") or "Special", "long"


def lic_spell(r, cls, known):
    """A superset spell (lic-<class>.json) -> this site's spell shape, with its full OGL / CC BY text."""
    time, tcat = lic_time(r)
    rng = (r.get("range") or "").strip()
    dur = (r.get("duration") or "").strip()
    dur = dur[:1].upper() + dur[1:]
    if r.get("concentration"):
        dur = "Concentration, up to " + dur[:1].lower() + dur[1:]
    names = [c for c in (r.get("classes") or []) if c in known]
    rec = {"id": f"{cls}-{slug(r['name'])}-{slug(r['source'].replace('o5e-', ''))}", "name": r["name"].strip(),
           "src": r["source"], "page": r.get("page"), "ed": "2014", "lic": cls, "lvl": int(r["level"]),
           "school": r.get("school") or "", "time": time, "tcat": tcat, "range": rng[:1].upper() + rng[1:],
           "comp": r.get("components") or "", "dur": dur,
           "dmg": sorted({d.lower() for d in (r.get("damage_types") or [])}),
           "save": [r["saving_throw"].capitalize()] if r.get("saving_throw") else [],
           "srd": None, "lists": {ed: {c: 1 for c in names} for ed in ("2014", "2024")} if names else {}}
    if r.get("attack_roll"):
        rec["atk"] = "Melee" if re.match(r"(touch|self)", rng.lower()) else "Ranged"
    try:
        if float(r.get("material_cost") or 0) > 0:
            rec["mcost"] = True
    except ValueError:
        pass
    if r.get("concentration"):
        rec["conc"] = True
    if r.get("ritual"):
        rec["ritual"] = True
    rec["text"] = blocks(lic_plain(r.get("text")))
    if r.get("higher_level"):
        rec["higher"] = blocks(lic_plain(r["higher_level"]))
    if r.get("material"):
        rec["mat"] = inline(lic_plain(r["material"]) + (" (consumed)" if r.get("material_consumed") else ""))
    return {k: v for k, v in rec.items() if k == "srd" or v not in (None, [], "")}


def load_lic(cls, known):
    """data-src/lic-<cls>.json -> (spells, summary for spells.json). Refuses a wrong licence or anything scraped."""
    p = ROOT / "data-src" / f"lic-{cls}.json"
    if not p.exists():
        return [], {"count": 0, "credits": [], "books": {}}
    doc = json.loads(p.read_text(encoding="utf-8"))
    want = LIC_WANT[cls]
    assert doc.get("class") == cls and doc.get("license") == want, f"{p.name}: must be class {cls}, licence {want}"
    rows, books, seen = [], {}, set()
    for r in doc["records"].get("spell", []):
        assert r.get("license") == want, f"{r['name']}: licence {r.get('license')} in {p.name}"
        assert not r.get("scraped") and r.get("source_dataset") != "dnd-data", f"{r['name']}: scraped record refused"
        assert 0 <= int(r["level"]) <= 9, f"{r['name']}: level {r['level']}"
        s = lic_spell(r, cls, known)
        base, i = s["id"], 2
        while s["id"] in seen:
            s["id"] = f"{base}-{i}"
            i += 1
        seen.add(s["id"])
        code = r["source"]
        if code not in books:
            books[code] = {"name": r.get("source_name") or code, "short": LIC_SHORT.get(code, r.get("source_name") or code),
                           "pub": "", "h": LIC_HUES.get(code, (len(books) * 53 + 15) % 360), "core": False}
        rows.append(s)
    rows.sort(key=lambda s: (s["lvl"], s["name"], s["src"]))
    summary = {"count": len(rows), "credits": [{"name": c["name"], "line": c["line"]} for c in doc.get("credits", [])],
               "books": books}
    return rows, summary


def write_search(spells):
    """site/search.json for the hub's "Search every tool" box (STYLE 6j): names and short facts only.
    One entry per spell name; the link opens the 2024 version when there is one."""
    by = {}
    for s in spells:
        by.setdefault(s["name"].lower(), []).append(s)
    items = []
    for group in by.values():
        group.sort(key=lambda s: (s["ed"] != "2024", s.get("legacy", False)))
        s = group[0]
        line = f"{s['school']} cantrip" if s["lvl"] == 0 else f"Level {s['lvl']} {s['school'].lower()}"
        cls = sorted({c.lower() for x in group for ed in x["lists"].values() for c in ed})
        if cls:
            line += ", " + "/".join(cls)
        eds = sorted({x["ed"] for x in group})
        line += " (" + " and ".join(eds) + ")"
        it = {"n": s["name"], "t": line, "k": "Spell", "u": "?spell=" + s["id"]}
        old14 = [x for x in group if x["ed"] == "2014"]
        if s["ed"] == "2024" and old14:
            it["u14"] = "?spell=" + old14[0]["id"]   # STYLE 6j: 2014 text elsewhere links to the 2014 version
        items.append(it)
    items.sort(key=lambda x: x["n"].lower())
    p = ROOT / "site" / "search.json"
    p.write_text(json.dumps({"v": 1, "items": items}, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print(f"{len(items)} search entries -> {p} ({p.stat().st_size // 1024} KB)")


def main():
    facts = json.loads((ROOT / "data-src" / "spell-facts.json").read_text(encoding="utf-8"))["spells"]
    classes = json.loads((ROOT / "data-src" / "classes.json").read_text(encoding="utf-8"))
    o5 = json.loads((ROOT / "source" / "open5e-spells.json").read_text(encoding="utf-8"))
    srd = {(r["document"], norm(r["name"])): r for r in o5}

    books = {}
    for k, v in classes.pop("books").items():
        books[k] = {"name": v["name"], "short": SHORT.get(k, k), "pub": v["published"], "h": HUES.get(k, (len(books) * 47) % 360),
                    "core": k in CORE}

    spells, matched, missing = [], 0, []
    by_ref = {}
    # names that have a 2024-rules version in any book (the 2024 PHB or a later one, e.g. Catnap)
    new_names = {norm(s["name"]) for s in facts if s["ed"] == "2024"}
    for s in facts:
        rec = dict(s)
        rec.pop("srdName", None)
        rec.pop("reprint", None)
        # in the 2024 rules, an older spell that no 2024 book reprinted is still usable ("from older books")
        reprinted = s["ed"] == "2014" and ("XPHB" in s["reprint"] or norm(s["name"]) in new_names)
        rec["legacy"] = s["ed"] == "2014" and not reprinted and "2024" in s["lists"]
        if reprinted:
            rec["lists"].pop("2024", None)
        if s["srd"]:
            doc = "srd-2024" if s["srd"] == "5.2" else "srd-2014"
            r = srd.get((doc, norm(s.get("srdName") or s["name"]))) or srd.get((doc, norm(s["name"])))
            if r:
                matched += 1
                rec["text"] = blocks(r["desc"])
                if r.get("higher_level"):
                    rec["higher"] = blocks(r["higher_level"])
                if r.get("material_specified"):
                    rec["mat"] = inline(r["material_specified"])
                if r["name"] != s["name"]:
                    rec["srdName"] = r["name"]
            else:
                missing.append(f"{s['name']} ({s['srd']})")
                rec["srd"] = None
        for k in ("dmg", "save", "cond"):
            if not rec[k]:
                rec.pop(k)
        for k in ("atk", "mcost", "conc", "ritual", "legacy"):
            if not rec.get(k):
                rec.pop(k, None)
        spells.append(rec)
        by_ref[f"{norm(s['name'])}|{s['src']}"] = rec["id"]

    # resolve subclass spell refs ("bless|PHB") to spell ids; keep the 2024 reprint where there is one
    unresolved = set()
    by_name = {}
    for s in spells:
        by_name.setdefault(norm(s["name"]), []).append(s)
    for ed, cls in classes.items():
        for c in cls:
            for sub in c["subclasses"]:
                for opt in sub["options"]:
                    keep = []
                    for sp in opt["spells"]:
                        nm, src = sp.pop("ref").rsplit("|", 1)
                        sid = by_ref.get(f"{norm(nm)}|{src}")
                        cands = by_name.get(norm(nm), [])
                        if ed == "2024":
                            new = [x for x in cands if x["ed"] == "2024"]
                            if new:
                                sid = new[0]["id"]
                        elif not sid and cands:
                            sid = next((x["id"] for x in cands if x["ed"] == "2014"), cands[0]["id"])
                        if not sid:
                            unresolved.add(nm)
                            continue
                        sp["id"] = sid
                        if not sp["bySpellLevel"]:
                            sp.pop("bySpellLevel")
                        keep.append(sp)
                    opt["spells"] = keep

    # third-party classes: their own files, loaded by the page only when ticked; counts and credits go in spells.json
    known = {c["name"] for cls in classes.values() for c in cls}
    lic = {}
    for cls in ("ogl", "third"):
        rows, lic[cls] = load_lic(cls, known)
        clash = {r["id"] for r in rows} & {s["id"] for s in spells}
        assert not clash, f"lic-{cls} ids clash with official ids: {sorted(clash)[:5]}"
        lp = ROOT / "site" / "data" / f"lic-{cls}.json"
        lp.write_text(json.dumps({"generated": datetime.date.today().isoformat(), "class": cls, "spells": rows},
                                 ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
        on = sum(1 for r in rows if r["lists"])
        print(f"{cls}: {len(rows)} spells ({on} on a class list), {len(lic[cls]['books'])} books -> {lp} "
              f"({lp.stat().st_size // 1024} KB)")

    out = {
        "generated": datetime.date.today().isoformat(),
        "books": books,
        "classes": classes,
        "spells": spells,
        "lic": lic,
    }
    p = ROOT / "site" / "data" / "spells.json"
    p.write_text(json.dumps(out, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print(f"{len(spells)} spells ({matched} with SRD text) -> {p} ({p.stat().st_size // 1024} KB)")
    write_search(spells)
    if missing:
        print("  SRD spells without an Open5e match:", ", ".join(missing))
    if unresolved:
        print("  unresolved subclass spells:", ", ".join(sorted(unresolved)))


if __name__ == "__main__":
    main()
