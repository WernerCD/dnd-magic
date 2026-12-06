/* dnd-shared sources.js v2.1 (canonical copy: WernerCD/dnd shared/sources.js). Copy unchanged to site/sources.js.
 * 1. BOOKS: one table of D&D books for every "Books" picker, so they all sort and default the same way (STYLE.md 6f):
 *    1 Core rules (SRD + core rulebooks: listed first, ON by default), 2 Official supplements, 3 Settings and adventures,
 *    4 Partner and licensed, 5 Third-party (OGL / CC BY publishers). Data may use a short code ("XPHB") or a full name.
 *      DndSources.info(key) -> { code, name, group, groupName, core, rank }   (unknown books land in group 3)
 *      DndSources.isCore(key), .sort(keys), .defaults(keys), .groupName(n)
 * 2. CLASSES (v2.0, STYLE 6n): every record belongs to one licence class, and a shared "Sources" control filters them:
 *      std     Standard: SRD 5.1 / 5.2 content, full text (CC BY 4.0)
 *      facts   Official, facts only: Wizards of the Coast books outside the SRD (names and numbers, no rules text)
 *      ogl     OGL: third-party content under the Open Game License 1.0a, full text (OGL notice + Section 15)
 *      third   Third-party (CC BY / ORC): other publishers' CC BY 4.0 content, full text, with credits
 *      camp    Campaign homebrew (v2.1): the Winterdeep campaign's own items (our summaries), linked back to its journal
 *      private Private full text: text from the reader's OWN private pack file, kept in this browser only.
 *              It never comes from the site: the box appears only after a pack is loaded (Credits > Private pack).
 *      var ctl = DndSources.control({ el, site: '<repo>', counts: {std: 656, ogl: 2525, ...}, def: ['std'],
 *                                     credits: { std: 'html', facts: 'html', ogl: [{name, line}], third: [{name, line}], camp: 'html' },
 *                                     onChange: function (on) {...} })
 *      ctl.on() -> ['std', ...]   ctl.has('ogl')   ctl.set([...])   ctl.counts({...})   ctl.openCredits(cls?)
 *      State: URL ?lic=std.ogl (left out when it equals def), else localStorage dnd.lic.<site>, else def.
 *      DndSources.badge(cls, extraTitle?) -> '<span class="lic-badge lic-ogl" ...>OGL</span>'
 *      DndSources.load(url) -> Promise of parsed JSON, fetched once (for class files loaded only when ticked)
 *      DndSources.pack.ready (Promise), .loaded, .meta, .text(kind, name, book) -> Markdown or null,
 *        .onChange(fn); kinds: 'monster', 'spell', 'item', 'feat', 'species', 'background'
 * The control styles itself (CSS below uses only the shared tokens), so no styles.css change is needed.
 */
(function () {
  var G = { 1: 'Core rules', 2: 'Official supplements', 3: 'Settings and adventures', 4: 'Partner and licensed', 5: 'Third-party', 6: 'Campaign homebrew' };
  // [code, name, group, aliases...]; core books carry their rank in the order they should be listed
  var B = [
    ['SRD51', 'SRD 5.1', 1, 'SRD 5.1 (2014)', 'srd-2014', 'wotc-srd'],
    ['SRD52', 'SRD 5.2', 1, 'SRD 5.2 (2024)', 'SRD 5.2.1', 'srd-2024'],
    ['PHB', "Player's Handbook (2014)", 1, "Player's Handbook"],
    ['XPHB', "Player's Handbook (2024)", 1],
    ['DMG', "Dungeon Master's Guide (2014)", 1, "Dungeon Master's Guide"],
    ['XDMG', "Dungeon Master's Guide (2024)", 1],
    ['MM', 'Monster Manual (2014)', 1, 'Monster Manual'],
    ['XMM', 'Monster Manual (2025)', 1, 'Monster Manual (2024)'],
    ['XGE', "Xanathar's Guide to Everything", 2],
    ['TCE', "Tasha's Cauldron of Everything", 2],
    ['VGM', "Volo's Guide to Monsters", 2],
    ['MTF', "Mordenkainen's Tome of Foes", 2],
    ['MPMM', 'Mordenkainen Presents: Monsters of the Multiverse', 2],
    ['FTD', "Fizban's Treasury of Dragons", 2],
    ['BGG', 'Bigby Presents: Glory of the Giants', 2],
    ['BMT', 'The Book of Many Things', 2],
    ['BAM', "Boo's Astral Menagerie", 2],
    ['SCAG', "Sword Coast Adventurer's Guide", 3],
    ['EGW', "Explorer's Guide to Wildemount", 3],
    ['ERLW', 'Eberron: Rising from the Last War', 3],
    ['EFA', 'Eberron: Forge of the Artificer', 3],
    ['GGR', "Guildmasters' Guide to Ravnica", 3],
    ['MOT', 'Mythic Odysseys of Theros', 3],
    ['VRGR', "Van Richten's Guide to Ravenloft", 3],
    ['RHW', 'Ravenloft: The Horrors Within', 3],
    ['SCC', 'Strixhaven: A Curriculum of Chaos', 3],
    ['AAG', "Astral Adventurer's Guide", 3],
    ['SatO', 'Sigil and the Outlands', 3],
    ['DSotDQ', 'Dragonlance: Shadow of the Dragon Queen', 3],
    ['FRHoF', 'Forgotten Realms: Heroes of Faerûn', 3, 'Forgotten Realms: Heroes of Faerun'],
    ['FRAiF', 'Forgotten Realms: Adventures in Faerûn', 3, 'Forgotten Realms: Adventures in Faerun'],
    ['AI', 'Acquisitions Incorporated', 3],
    ['AU', 'Arcana Unleashed', 4],
    ['AUD', 'Arcana Unleashed: Deadfall', 4],
    ['WoW', 'World of Warcraft', 4],
    ['WoWIC', 'World of Warcraft: Icecrown Citadel', 4],
    ['ST', 'Stranger Things: Welcome to the Hellfire Club', 4],
    // third-party books (from Open5e), group 5
    ['o5e-tob', 'Tome of Beasts', 5],
    ['o5e-tob-2023', 'Tome of Beasts 1 (2023 Edition)', 5],
    ['o5e-tob2', 'Tome of Beasts 2', 5],
    ['o5e-tob3', 'Tome of Beasts 3', 5],
    ['o5e-ccdx', 'Creature Codex', 5],
    ['o5e-bfrd', 'Black Flag SRD', 5],
    ['o5e-a5e-mm', 'Monstrous Menagerie', 5],
    ['o5e-a5e-ag', "Adventurer's Guide", 5],
    ['o5e-a5e-ddg', "Dungeon Delver's Guide", 5],
    ['o5e-a5e-gpg', 'Gate Pass Gazette', 5],
    ['o5e-deepm', 'Deep Magic for 5th Edition', 5],
    ['o5e-deepmx', 'Deep Magic Extended', 5],
    ['o5e-kp', 'Kobold Press Compilation', 5],
    ['o5e-wz', 'Warlock Zine', 5],
    ['o5e-toh', 'Tome of Heroes', 5],
    ['o5e-vom', 'Vault of Magic', 5],
    ['o5e-tdcs', "Tal'Dorei Campaign Setting", 5],
    ['o5e-spells-that-dont-suck', "Spells That Don't Suck", 5],
    ['o5e-open5e', 'Open5e Originals', 5],
    ['o5e-open5e-2024', 'Open5e Originals (2024)', 5],
    // our own campaign's homebrew, group 6
    ['camp-winterdeep', 'Winterdeep Campaign (homebrew)', 6, 'Winterdeep']
  ];
  var by = {}, rank = 0;
  function norm(k) { return String(k == null ? '' : k).replace(/\s+p\.?\s*\d+.*$/i, '').replace(/û/g, 'u').replace(/[‘’]/g, "'").trim().toLowerCase(); }
  B.forEach(function (b) {
    var rec = { code: b[0], name: b[1], group: b[2], groupName: G[b[2]], core: b[2] === 1, rank: b[2] === 1 ? rank++ : 99 };
    [b[0], b[1]].concat(b.slice(3)).forEach(function (a) { by[norm(a)] = rec; });
  });
  function info(key) {
    var r = by[norm(key)];
    if (r) return r;
    var third = /^o5e-/.test(String(key));
    return { code: String(key), name: String(key), group: third ? 5 : 3, groupName: G[third ? 5 : 3], core: false, rank: 99 };
  }

  // ---------------------------------------------------------------- licence classes
  var ORDER = ['std', 'facts', 'ogl', 'third', 'camp', 'private'];
  var LIC = {
    std: { label: 'Standard (SRD)', badge: 'SRD', title: 'System Reference Document 5.1 / 5.2, CC BY 4.0: full text' },
    facts: { label: 'Official, facts only', badge: 'Facts', title: 'Official Wizards of the Coast book outside the SRD: names and numbers only, no rules text' },
    ogl: { label: 'OGL', badge: 'OGL', title: 'Third-party content under the Open Game License 1.0a: full text' },
    third: { label: 'Third-party (CC BY / ORC)', badge: '3rd party', title: "Another publisher's CC BY 4.0 or ORC content: full text" },
    camp: { label: 'Campaign homebrew (Winterdeep)', badge: 'Campaign', title: "The Winterdeep campaign's own homebrew, summarised in the campaign journal" },
    private: { label: 'Private full text', badge: 'Private', title: 'Text from your own private pack file, kept in this browser only' }
  };
  function esc(s) { return String(s == null ? '' : s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  function badge(cls, extra) {
    var L = LIC[cls] || LIC.std;
    return '<span class="lic-badge lic-' + (LIC[cls] ? cls : 'std') + '" title="' + esc(L.title + (extra ? ' (' + extra + ')' : '')) + '">' + esc(L.badge) + '</span>';
  }
  var loads = {};
  function load(url) {
    if (!loads[url]) {
      loads[url] = fetch(url).then(function (r) { if (!r.ok) throw new Error(url + ': HTTP ' + r.status); return r.json(); });
      loads[url].catch(function () { delete loads[url]; });
    }
    return loads[url];
  }

  // ---------------------------------------------------------------- styles (shared tokens only)
  var CSS = [
    '.lic-ctl{display:flex;flex-wrap:wrap;align-items:center;gap:4px 12px;margin:8px 0;padding:6px 10px;border:1px solid var(--line);border-radius:var(--radius,10px);background:var(--surface);font-size:.9rem}',
    '.lic-ctl .lic-h{font-weight:600;color:var(--ink-2)}',
    '.lic-ctl label{display:inline-flex;align-items:center;gap:5px;min-height:24px;cursor:pointer;white-space:nowrap}',
    '.lic-ctl .lic-n{color:var(--muted);font-size:.82rem}',
    '.lic-ctl button{font:inherit;font-size:.85rem;min-height:28px;padding:2px 10px;border-radius:8px;border:1px solid var(--line);background:var(--surface-2);color:var(--ink);cursor:pointer;margin-left:auto}',
    '.lic-badge{display:inline-block;font-size:.7rem;font-weight:600;line-height:1.2;padding:1px 5px;border-radius:5px;border:1px solid var(--line);color:var(--ink-2);background:var(--surface-2);vertical-align:middle;white-space:nowrap;text-transform:none;letter-spacing:0}',
    '.lic-badge.lic-std{color:var(--accent);border-color:var(--accent)}',
    '.lic-badge.lic-ogl,.lic-badge.lic-third{color:var(--gold);border-color:var(--gold)}',
    '.lic-badge.lic-camp{color:var(--site,var(--accent));border-color:var(--site,var(--accent))}',
    '.lic-badge.lic-private{color:var(--warn,#b45309);border-color:var(--warn,#b45309)}',
    '.lic-dlg{max-width:min(760px,94vw);width:100%;border:1px solid var(--line);border-radius:var(--radius,10px);background:var(--surface);color:var(--ink);padding:0}',
    '.lic-dlg::backdrop{background:rgba(0,0,0,.45)}',
    '.lic-dlg .lic-in{padding:14px 18px;max-height:80vh;overflow:auto}',
    '.lic-dlg h2{margin:0 0 6px;font-size:1.2rem}.lic-dlg h3{margin:14px 0 4px;font-size:1rem}',
    '.lic-dlg ul{margin:4px 0;padding-left:20px}.lic-dlg li{margin:2px 0;font-size:.88rem}',
    '.lic-dlg pre{white-space:pre-wrap;font-size:.78rem;background:var(--surface-2);padding:8px;border-radius:8px;max-height:40vh;overflow:auto}',
    '.lic-dlg .lic-x{float:right;font:inherit;min-height:28px;padding:2px 10px;border-radius:8px;border:1px solid var(--line);background:var(--surface-2);color:var(--ink);cursor:pointer}',
    '.lic-dlg .lic-pk button{font:inherit;font-size:.85rem;min-height:28px;padding:2px 10px;border-radius:8px;border:1px solid var(--line);background:var(--surface-2);color:var(--ink);cursor:pointer}',
    '.lic-text-private{border-left:3px solid var(--warn,#b45309);padding-left:10px}'
  ].join('\n');
  function addCss() {
    if (document.getElementById('lic-css')) return;
    var s = document.createElement('style'); s.id = 'lic-css'; s.textContent = CSS; document.head.appendChild(s);
  }

  // ---------------------------------------------------------------- private pack (this browser only)
  var pack = { loaded: false, meta: null, texts: null, fns: [] };
  function nkey(s) { return String(s || '').toLowerCase().replace(/[‘’]/g, "'").replace(/[^a-z0-9]+/g, ''); }
  function idb(mode, fn) {
    return new Promise(function (res, rej) {
      if (!window.indexedDB) { rej(new Error('no IndexedDB')); return; }
      var q = indexedDB.open('dnd-pack', 1);
      q.onupgradeneeded = function () { q.result.createObjectStore('p'); };
      q.onerror = function () { rej(q.error); };
      q.onsuccess = function () {
        var db = q.result, tx = db.transaction('p', mode), st = tx.objectStore('p'), r = fn(st);
        tx.oncomplete = function () { db.close(); res(r && r.result); };
        tx.onerror = function () { db.close(); rej(tx.error); };
      };
    });
  }
  function setPack(p) {
    pack.texts = p ? p.texts : null; pack.meta = p ? p.meta : null; pack.loaded = !!p;
    pack.fns.forEach(function (f) { try { f(pack.loaded); } catch (e) { /* listener error */ } });
  }
  var ready = idb('readonly', function (st) { return st.get('pack'); }).then(function (p) {
    if (p && p.v === 1 && p.texts) setPack(p);
    return pack.loaded;
  }).catch(function () { return false; });
  function readFile(file) {
    var gz = /\.gz$/i.test(file.name);
    if (gz && typeof DecompressionStream === 'function') {
      return new Response(file.stream().pipeThrough(new DecompressionStream('gzip'))).text();
    }
    return file.text();
  }
  function loadFile(file) {
    return readFile(file).then(function (t) {
      var p = JSON.parse(t);
      if (!p || p.kind !== 'dnd-private-pack' || p.v !== 1 || !p.texts) throw new Error('This is not a D&D Toolbox private pack file.');
      var n = 0; Object.keys(p.texts).forEach(function (k) { n += Object.keys(p.texts[k]).length; });
      var rec = { v: 1, texts: p.texts, meta: { built: p.built || '', count: n, file: file.name } };
      return idb('readwrite', function (st) { return st.put(rec, 'pack'); }).then(function () { setPack(rec); return rec.meta; });
    });
  }
  function clearPack() { return idb('readwrite', function (st) { return st.delete('pack'); }).then(function () { setPack(null); }); }
  function packText(kind, name, book) {
    if (!pack.loaded || !pack.texts) return null;
    var t = pack.texts[kind]; if (!t) return null;
    var n = nkey(name);
    return t[n + '|' + info(book).code] || t[n + '|' + book] || t['n:' + n] || null;
  }

  // ---------------------------------------------------------------- credits
  var OGL_TEXT = "The following text is the property of Wizards of the Coast, Inc. and is Copyright 2000 Wizards of the Coast, Inc (\"Wizards\"). All Rights Reserved.\n1. Definitions: (a)\"Contributors\" means the copyright and/or trademark owners who have contributed Open Game Content; (b)\"Derivative Material\" means copyrighted material including derivative works and translations (including into other computer languages), potation, modification, correction, addition, extension, upgrade, improvement, compilation, abridgment or other form in which an existing work may be recast, transformed or adapted; (c) \"Distribute\" means to reproduce, license, rent, lease, sell, broadcast, publicly display, transmit or otherwise distribute; (d)\"Open Game Content\" means the game mechanic and includes the methods, procedures, processes and routines to the extent such content does not embody the Product Identity and is an enhancement over the prior art and any additional content clearly identified as Open Game Content by the Contributor, and means any work covered by this License, including translations and derivative works under copyright law, but specifically excludes Product Identity. (e) \"Product Identity\" means product and product line names, logos and identifying marks including trade dress; artifacts; creatures characters; stories, storylines, plots, thematic elements, dialogue, incidents, language, artwork, symbols, designs, depictions, likenesses, formats, poses, concepts, themes and graphic, photographic and other visual or audio representations; names and descriptions of characters, spells, enchantments, personalities, teams, personas, likenesses and special abilities; places, locations, environments, creatures, equipment, magical or supernatural abilities or effects, logos, symbols, or graphic designs; and any other trademark or registered trademark clearly identified as Product identity by the owner of the Product Identity, and which specifically excludes the Open Game Content; (f) \"Trademark\" means the logos, names, mark, sign, motto, designs that are used by a Contributor to identify itself or its products or the associated products contributed to the Open Game License by the Contributor (g) \"Use\", \"Used\" or \"Using\" means to use, Distribute, copy, edit, format, modify, translate and otherwise create Derivative Material of Open Game Content. (h) \"You\" or \"Your\" means the licensee in terms of this agreement.\n2. The License: This License applies to any Open Game Content that contains a notice indicating that the Open Game Content may only be Used under and in terms of this License. You must affix such a notice to any Open Game Content that you Use. No terms may be added to or subtracted from this License except as described by the License itself. No other terms or conditions may be applied to any Open Game Content distributed using this License.\n3. Offer and Acceptance: By Using the Open Game Content You indicate Your acceptance of the terms of this License.\n4. Grant and Consideration: In consideration for agreeing to use this License, the Contributors grant You a perpetual, worldwide, royalty-free, non-exclusive license with the exact terms of this License to Use, the Open Game Content.\n5.Representation of Authority to Contribute: If You are contributing original material as Open Game Content, You represent that Your Contributions are Your original creation and/or You have sufficient rights to grant the rights conveyed by this License.\n6.Notice of License Copyright: You must update the COPYRIGHT NOTICE portion of this License to include the exact text of the COPYRIGHT NOTICE of any Open Game Content You are copying, modifying or distributing, and You must add the title, the copyright date, and the copyright holder's name to the COPYRIGHT NOTICE of any original Open Game Content you Distribute.\n7. Use of Product Identity: You agree not to Use any Product Identity, including as an indication as to compatibility, except as expressly licensed in another, independent Agreement with the owner of each element of that Product Identity. You agree not to indicate compatibility or co-adaptability with any Trademark or Registered Trademark in conjunction with a work containing Open Game Content except as expressly licensed in another, independent Agreement with the owner of such Trademark or Registered Trademark. The use of any Product Identity in Open Game Content does not constitute a challenge to the ownership of that Product Identity. The owner of any Product Identity used in Open Game Content shall retain all rights, title and interest in and to that Product Identity.\n8. Identification: If you distribute Open Game Content You must clearly indicate which portions of the work that you are distributing are Open Game Content.\n9. Updating the License: Wizards or its designated Agents may publish updated versions of this License. You may use any authorized version of this License to copy, modify and distribute any Open Game Content originally distributed under any version of this License.\n10. Copy of this License: You MUST include a copy of this License with every copy of the Open Game Content You Distribute.\n11. Use of Contributor Credits: You may not market or advertise the Open Game Content using the name of any Contributor unless You have written permission from the Contributor to do so.\n12. Inability to Comply: If it is impossible for You to comply with any of the terms of this License with respect to some or all of the Open Game Content due to statute, judicial order, or governmental regulation then You may not Use any Open Game Material so affected.\n13. Termination: This License will terminate automatically if You fail to comply with all terms herein and fail to cure such breach within 30 days of becoming aware of the breach. All sublicenses shall survive the termination of this License.\n14. Reformation: If any provision of this License is held to be unenforceable, such provision shall be reformed only to the extent necessary to make it enforceable.\n15. COPYRIGHT NOTICE Open Game License v 1.0a Copyright 2000, Wizards of the Coast, Inc.\nSystem Reference Document Copyright 2000-2003, Wizards of the Coast, Inc.; Authors Jonathan Tweet, Monte Cook, Skip Williams, Rich Baker, Andy Collins, David Noonan, Rich Redman, Bruce R. Cordell, John D. Rateliff, Thomas Reid, James Wyatt, based on original material by E. Gary Gygax and Dave Arneson.\nEND OF LICENSE";
  var SRD_CREDIT = 'This work includes material from the System Reference Document 5.1 and 5.2 ("SRD 5.1", "SRD 5.2") by Wizards of the Coast LLC, ' +
    'available at https://www.dndbeyond.com/srd. The SRD 5.1 and SRD 5.2 are licensed under the Creative Commons Attribution 4.0 ' +
    'International License, available at https://creativecommons.org/licenses/by/4.0/legalcode.';
  var dlg = null;
  function creditsHtml(c, counts) {
    var h = '<button type="button" class="lic-x" data-lic-close>Close</button><h2>Sources and credits</h2>';
    h += '<p class="small">Each entry carries a badge for its source class. Untick a class in the Sources bar to hide it.</p>';
    h += '<h3>' + badge('std') + ' Standard (SRD)</h3><p class="small">' + (c.std || esc(SRD_CREDIT)) + '</p>';
    if (counts.facts) h += '<h3>' + badge('facts') + ' Official, facts only</h3><p class="small">' + (c.facts || 'Names, numbers and page references from official Wizards of the Coast books outside the SRD. No rules text is reproduced: look them up in the book named on each entry.') + '</p>';
    function list(a) { return '<ul>' + (a || []).map(function (b) { return '<li><b>' + esc(b.name) + '</b>' + (b.line ? ': ' + esc(b.line) : '') + '</li>'; }).join('') + '</ul>'; }
    if (counts.ogl) {
      h += '<h3>' + badge('ogl') + ' OGL third-party content</h3><p class="small">Open Game Content under the Open Game License 1.0a, from these products (Section 15 below). ' +
        'Only the game mechanics and text of these entries are Open Game Content; product names and logos are not.</p>' + list(c.ogl) +
        '<details><summary>Open Game License 1.0a, full text, with Section 15</summary><pre>' + esc(OGL_TEXT) +
        '\n\nSection 15 additions for this site:\n' + (c.ogl || []).map(function (b) { return b.line || b.name; }).join('\n') + '</pre></details>';
    }
    if (counts.camp) h += '<h3>' + badge('camp') + ' Campaign homebrew (Winterdeep)</h3><p class="small">' + (c.camp || "Items created by the Winterdeep campaign's DM; summaries from the campaign journal.") + '</p>';
    if (counts.third) h += '<h3>' + badge('third') + ' Third-party (CC BY 4.0 / ORC)</h3><p class="small">Licensed under the Creative Commons Attribution 4.0 International License (https://creativecommons.org/licenses/by/4.0/), or the ORC License where the line below for a book carries the ORC notice.</p>' + list(c.third);
    h += '<h3>' + badge('private') + ' Private full text</h3><div class="lic-pk"><p class="small">For your own table: load a private pack file you already have. ' +
      'It stays in this browser (IndexedDB) and is never uploaded or shared; the site itself carries none of this text. ' +
      'With a pack loaded, a "Private full text" box appears in the Sources bar.</p>' +
      (pack.loaded ? '<p class="small"><b>Loaded:</b> ' + esc(pack.meta.count) + ' texts' + (pack.meta.built ? ', built ' + esc(pack.meta.built) : '') +
        '. <button type="button" data-lic-clear>Remove pack</button></p>' : '') +
      '<p class="small"><label>Load a pack file: <input type="file" accept=".json,.gz" data-lic-file></label> <span data-lic-msg></span></p></div>';
    return h;
  }

  // ---------------------------------------------------------------- the control
  function control(o) {
    addCss();
    var site = o.site || 'dnd', key = 'dnd.lic.' + site, def = (o.def || ['std']).slice(), counts = o.counts || {}, cur;
    function clean(a) { return ORDER.filter(function (k) { return a.indexOf(k) >= 0; }); }
    function fromUrl() { var m = /[?&]lic=([a-z.]*)/.exec(location.search); return m ? clean(m[1].split('.')) : null; }
    cur = fromUrl();
    if (!cur) { try { var s = localStorage.getItem(key); if (s) cur = clean(JSON.parse(s)); } catch (e) { /* storage off */ } }
    if (!cur) cur = def.slice();
    function same(a, b) { return a.join('.') === b.join('.'); }
    function save() {
      try { if (same(cur, clean(def))) localStorage.removeItem(key); else localStorage.setItem(key, JSON.stringify(cur)); } catch (e) { /* storage off */ }
      try {
        var u = new URL(location.href);
        if (same(cur, clean(def))) u.searchParams.delete('lic'); else u.searchParams.set('lic', cur.join('.'));
        history.replaceState(history.state, '', u.toString());
      } catch (e) { /* old browser */ }
    }
    function on() { return cur.filter(function (k) { return k !== 'private' || pack.loaded; }); }
    function render() {
      if (!o.el) return;
      var h = '<span class="lic-h">Sources:</span>';
      ORDER.forEach(function (k) {
        var show = k === 'std' || (k === 'private' ? pack.loaded : counts[k] > 0);
        if (!show) return;
        var n = k === 'private' ? '' : ' <span class="lic-n">' + Number(counts[k] || 0).toLocaleString() + '</span>';
        h += '<label title="' + esc(LIC[k].title) + '"><input type="checkbox" data-lic="' + k + '"' + (cur.indexOf(k) >= 0 ? ' checked' : '') + '> ' + esc(LIC[k].label) + n + '</label>';
      });
      h += '<button type="button" data-lic-credits>Credits</button>';
      o.el.classList.add('lic-ctl'); o.el.setAttribute('role', 'group'); o.el.setAttribute('aria-label', 'Sources');
      o.el.innerHTML = h;
    }
    function fire() { if (o.onChange) o.onChange(on()); }
    function set(a) { cur = clean(a); save(); render(); fire(); }
    if (o.el) {
      o.el.addEventListener('change', function (ev) {
        var k = ev.target.getAttribute('data-lic'); if (!k) return;
        var a = cur.filter(function (x) { return x !== k; }); if (ev.target.checked) a.push(k);
        set(a);
      });
      o.el.addEventListener('click', function (ev) { if (ev.target.closest('[data-lic-credits]')) openCredits(); });
    }
    function openCredits() {
      if (!dlg) {
        dlg = document.createElement('dialog'); dlg.className = 'lic-dlg'; document.body.appendChild(dlg);
        dlg.addEventListener('click', function (ev) {
          if (ev.target === dlg || ev.target.closest('[data-lic-close]')) dlg.close();
          if (ev.target.closest('[data-lic-clear]')) clearPack().then(function () { dlg.querySelector('.lic-in').innerHTML = creditsHtml(dlg._c, dlg._n); });
        });
        dlg.addEventListener('change', function (ev) {
          var f = ev.target.closest('[data-lic-file]'); if (!f || !f.files[0]) return;
          var msg = dlg.querySelector('[data-lic-msg]'); msg.textContent = 'Loading...';
          loadFile(f.files[0]).then(function (m) { dlg.querySelector('.lic-in').innerHTML = creditsHtml(dlg._c, dlg._n); var x = dlg.querySelector('[data-lic-msg]'); if (x) x.textContent = 'Loaded ' + m.count + ' texts.'; })
            .catch(function (e) { msg.textContent = e.message; });
        });
      }
      dlg._c = o.credits || {}; dlg._n = counts;
      dlg.innerHTML = '<div class="lic-in">' + creditsHtml(dlg._c, counts) + '</div>';
      if (dlg.showModal) dlg.showModal(); else dlg.setAttribute('open', '');
    }
    pack.fns.push(function () { render(); fire(); });
    render();
    return {
      on: on,
      has: function (k) { return on().indexOf(k) >= 0; },
      set: set,
      counts: function (c) { counts = c || counts; render(); },
      openCredits: openCredits
    };
  }

  window.DndSources = {
    info: info,
    isCore: function (k) { return info(k).core; },
    groupName: function (n) { return G[n] || ''; },
    sort: function (keys) {
      return (keys || []).slice().sort(function (a, b) {
        var x = info(a), y = info(b);
        return x.group - y.group || x.rank - y.rank || x.name.localeCompare(y.name);
      });
    },
    defaults: function (keys) {
      var c = (keys || []).filter(function (k) { return info(k).core; });
      return c.length ? c : (keys || []).slice();
    },
    LIC: LIC,
    CLASSES: ORDER.slice(),
    badge: badge,
    load: load,
    control: control,
    pack: { ready: ready, text: packText, onChange: function (f) { pack.fns.push(f); },
      get loaded() { return pack.loaded; }, get meta() { return pack.meta; }, loadFile: loadFile, clear: clearPack }
  };
})();
