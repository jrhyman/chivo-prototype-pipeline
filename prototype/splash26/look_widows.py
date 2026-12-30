"""No widowed words, in the real viewer (build 873).

Main joins the last two words of a text whose last line holds one word, in a browser that does not know
text-wrap: pretty. The rig has no page and the pictures of render.js run no board code, so neither sees the helper at
work inside the viewer, where React owns the page. This script does: it opens the prototype in the real viewer and
walks every row of the JUMP menu in English and in Spanish, in up to three ways.

- normal: as the viewer's browser draws it. It knows text-wrap: pretty, so the helper must be off
  (window.__chivoWidows === 'off') and must have joined nothing.
- plain: with one style rule added that takes text-wrap: pretty away, which is how a Safari before 26 wraps. The
  helper is still off, so this shows the lone last words that such a browser would show without it.
- forced: the same rule, and window.__chivoWidowsForce = true set before the board loads, which makes the helper run
  as it does in a browser that does not know the rule. No lone last word may be left, the words of every screen must
  be the words of the normal run, and the page must log no error. It then types a PIN, types a phone number and
  waits on the SMS code screen while its timer runs, and switches the language there and back, to see that React and
  the helper do not get in each other's way.

The count of lone last words is this script's own measure, not the helper's: for every element that is a box of its
own, the words of its text in reading order, cut where a line break or a block follows; a run of three words or more
whose last word sits on a line below the word before it is a lone last word. Headings are counted too.

It is Chromium, the viewer's own browser, with the rule taken away: not Safari. What Safari's engine does with the
same helper is what render.js shows with CHIVO_ENGINE=webkit CHIVO_WIDOWS=1 (README, "Safari's engine (WebKit)").

Same set-up, environment and project folder as look_viewer.py (EMU_COMMAND, EMU_SHELL_DIR, EMU_RUNTIME_DIR,
EMU_TYPE_FILES, EMU_CONTRACT, optional EMU_UPLOADS: see the top of that file):

  /usr/bin/python3 -I - <project folder> <out dir> [ways] [languages] < prototype/splash26/look_widows.py

ways: comma-separated, default "normal,plain,forced". languages: default "en,es".
look.json holds every row of every run; the line it prints is the summary.
"""
import json, os, subprocess, sys, traceback
from playwright.sync_api import sync_playwright, TimeoutError as WaitTimeout

if len(sys.argv) < 3:
    sys.exit("usage: /usr/bin/python3 -I - <project folder> <out dir> [ways] [languages] < look_widows.py")
PROJECT, OUT = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2])
WAYS = (sys.argv[3] if len(sys.argv) > 3 else "normal,plain,forced").split(",")
LANGS = (sys.argv[4] if len(sys.argv) > 4 else "en,es").split(",")
need = ("EMU_COMMAND", "EMU_SHELL_DIR", "EMU_RUNTIME_DIR", "EMU_TYPE_FILES", "EMU_CONTRACT")
missing = [k for k in need if not os.environ.get(k)]
if missing:
    sys.exit("set " + ", ".join(missing))
COMMAND, SHELL_DIR, RUNTIME_DIR, TYPE_FILES, CONTRACT = (os.environ[k] for k in need)
EXTRA = ["--contract", CONTRACT, "--caps-from-meta", "--project", PROJECT]
if os.environ.get("EMU_UPLOADS"):
    EXTRA += ["--uploads", os.environ["EMU_UPLOADS"]]
os.makedirs(OUT, exist_ok=True)
os.environ.setdefault("NO_PROXY", "127.0.0.1,localhost")
for name in ("NODE_OPTIONS", "NODE_PATH", "NODE_COMPILE_CACHE", "PLAYWRIGHT_NODEJS_PATH"):
    os.environ.pop(name, None)
os.environ["WS_NO_BUFFER_UTIL"] = os.environ["WS_NO_UTF_8_VALIDATE"] = "1"

# what a Safari before 26 does with the rule of build 802: it does not know text-wrap: pretty (it knows balance since 17.5)
PLAIN = '*:not(h1):not(h2):not(h3):not([style*="text-wrap"]){text-wrap:wrap !important}'

# this script's own measure of the screen that is open
MEASURE = r"""() => { const F = document.querySelector('[data-lang]'); if (!F) return null;
  const NB = '\u00a0', lone = []; let runs = 0, nbsp = 0;
  const own = e => { const d = getComputedStyle(e).display; return d !== 'inline' && d !== 'contents'; };   // a box of its own
  const judge = (words, fs) => { if (words.length < 3) return; runs++; const a = words[words.length - 1], b = words[words.length - 2];
    if (a.top > b.top + Math.max(2, fs * 0.5)) lone.push(words.slice(-4).map(w => w.t).join(' ')); };
  const walk = (C, fs) => { let words = [];
    const go = n => { for (const c of n.childNodes) {
        if (c.nodeType === 3) { const re = /\S+/g; let m; while ((m = re.exec(c.data))) { const r = document.createRange(); r.setStart(c, m.index); r.setEnd(c, m.index + m[0].length); const q = r.getClientRects()[0]; if (q && q.width > 0) words.push({ t: m[0], top: q.top }); }
          if (c.data.indexOf(NB) >= 0) nbsp++; }
        else if (c.nodeType === 1) { if (c.tagName === 'BR') { judge(words, fs); words = []; } else if (/^(SCRIPT|STYLE|TEXTAREA|SELECT|OPTION)$/.test(c.tagName) || getComputedStyle(c).display === 'none') continue;
          else if (own(c)) { judge(words, fs); words = []; } else go(c); } } };
    go(C); judge(words, fs); };
  for (const e of [F, ...F.querySelectorAll('*')]) { if (!own(e) || /^(SCRIPT|STYLE|TEXTAREA|SELECT|OPTION)$/.test(e.tagName)) continue;
    const r = e.getBoundingClientRect(); if (r.width < 40 || r.height <= 0) continue;
    const ws = getComputedStyle(e).whiteSpace; if (/nowrap/.test(ws) || ws === 'pre') continue;
    walk(e, parseFloat(getComputedStyle(e).fontSize) || 14); }
  const h = [...F.querySelectorAll('h1, h2')].find(x => x.getBoundingClientRect().height > 0);
  return { lone, runs, nbsp, title: h ? h.textContent.trim().replace(/\s+/g, ' ').slice(0, 40) : null,
    words: F.innerText.replace(/\u00a0/g, ' ').replace(/\b\d\d?:\d\d\b/g, '0:00').replace(/\s+/g, ' ').trim(),
    helper: window.__chivoWidows || null, forced: !!window.__chivoWidowsForce, count: window.__chivoWidowsCount || null,
    pretty: !!(window.CSS && CSS.supports && CSS.supports('text-wrap', 'pretty')) }; }"""

serve = subprocess.Popen([COMMAND, "serve", os.path.abspath(TYPE_FILES), "--shell-dir", SHELL_DIR,
                          "--runtime-dir", RUNTIME_DIR, *EXTRA], stdout=subprocess.PIPE, text=True)
res = {"errors": {}, "ways": WAYS, "languages": LANGS, "runs": {}, "steps": []}
try:
    line = serve.stdout.readline()
    if not line:
        sys.exit("serve did not start")
    ready = json.loads(line)
    with sync_playwright() as pw:
        browser = pw.chromium.connect_over_cdp(ready["cdp"])
        tour = '[aria-labelledby="tourTitle"]'
        settle = "() => document.getAnimations().forEach(x => { try { x.finish(); } catch (e) {} })"
        noise = "Unrecognized Content-Security-Policy directive"

        def open_page(way):
            page = browser.contexts[0].new_page()
            errs = res["errors"].setdefault(way, [])
            page.on("console", lambda m: m.type == "error" and not m.text.startswith(noise)
                    and "ERR_TUNNEL_CONNECTION_FAILED" not in m.text and "404" not in m.text
                    and errs.append(m.text[:120] + " [" + (m.location.get("url") or "").split("?")[0][-60:] + "]"))
            page.on("pageerror", lambda e: errs.append("uncaught: " + str(e)[:300]))
            if way == "forced":
                page.add_init_script("window.__chivoWidowsForce = true;")
            return page

        def find(page, sel):
            for fr in page.frames:
                try:
                    if fr.locator(sel).count():
                        return fr
                except Exception:
                    pass
            return None

        def fresh(page, way, lang):
            page.goto(ready["shellUrl"])
            try:
                page.wait_for_function(
                    "() => (window.__frameEmulator?.diag()?.marks ?? []).some(m => m.ev === 'ready')", timeout=15000)
                page.wait_for_function("() => !document.getElementById('loading')", timeout=1500)
            except WaitTimeout:
                pass
            page.wait_for_timeout(2500)
            f = find(page, tour) or find(page, '[aria-label="Jump to a section of the flow"]')
            if not f:
                sys.exit("neither the testing guide nor the JUMP pill was found: the prototype did not open")
            clicks = 0
            while f.locator(tour).count() and clicks < 40:
                f.evaluate("() => { const t = document.querySelector('[aria-labelledby=\"tourTitle\"]');"
                           " const b = t && [...t.querySelectorAll('button')].pop(); if (b) b.click(); }")
                clicks += 1
                page.wait_for_timeout(120)
            page.wait_for_timeout(300)
            f.evaluate(settle)
            page.wait_for_timeout(700)
            if way in ("plain", "forced"):
                f.add_style_tag(content=PLAIN)
            if lang == "es":
                click_text(page, f, "^ES$")
                page.wait_for_timeout(900)
                f.evaluate(settle)
            page.wait_for_timeout(500)
            return f

        def click_text(page, f, pattern):
            return f.evaluate(r"""p => { const re = new RegExp(p), t = b => b.textContent.replace(/\u00a0/g, ' ').trim().replace(/\s+/g, ' ');
                const b = [...document.querySelectorAll('button')].filter(x => x.getBoundingClientRect().width > 0).find(x => re.test(t(x)));
                if (b) b.click(); return b ? t(b) : null; }""", pattern)

        def rows_of(page, f):
            f.evaluate("() => { const b = document.querySelector('[aria-label=\"Jump to a section of the flow\"]'); if (b) b.click(); }")
            page.wait_for_timeout(400)
            rows = f.evaluate(r"""() => { const d = document.querySelector('[role="dialog"][aria-label="Jump to a section"]'); if (!d) return [];
                const out = [...d.querySelectorAll('button')].map(b => (/^([A-Z]+[0-9]+)\b/.exec(b.textContent.trim()) || [])[1]).filter(Boolean);
                const x = d.querySelector('button[aria-label="Close the jump menu"]'); if (x) x.click(); return out; }""")
            page.wait_for_timeout(300)
            return rows

        def jump(page, f, row):
            f.evaluate("() => { const b = document.querySelector('[aria-label=\"Jump to a section of the flow\"]'); if (b) b.click(); }")
            page.wait_for_timeout(350)
            hit = f.evaluate(r"""row => { const d = document.querySelector('[role="dialog"][aria-label="Jump to a section"]'); if (!d) return null;
                const bs = [...d.querySelectorAll('button')], re = new RegExp('^' + row + '(?![0-9])'), t = b => b.textContent.trim().replace(/\s+/g, ' ');
                const b = bs.find(x => re.test(t(x))); if (b) b.click(); return b ? t(b).slice(0, 60) : null; }""", row)
            page.wait_for_timeout(900)
            f.evaluate(settle)
            page.wait_for_timeout(350)
            return hit

        for way in WAYS:
            page = open_page(way)
            for lang in LANGS:
                key = way + "_" + lang
                out = {"rows": {}}
                try:
                    f = fresh(page, way, lang)
                    out["W"] = f.evaluate(MEASURE)
                    rows = rows_of(page, f)
                    out["row_list"] = len(rows)
                    for row in rows:
                        hit = jump(page, f, row)
                        m = f.evaluate(MEASURE) or {}
                        m["hit"] = hit
                        out["rows"][row] = m
                    if way == "forced" and lang == LANGS[0]:
                        # React and the helper side by side: a PIN typed, a phone number typed and the SMS code screen with its timer, the language switched and back
                        st = {}
                        jump(page, f, "R6")
                        for k in "135792":
                            click_text(page, f, "^" + k + "$")
                            page.wait_for_timeout(120)
                        page.wait_for_timeout(600)
                        st["pin_typed"] = f.evaluate(MEASURE)
                        jump(page, f, "R2")
                        try:
                            f.locator('input[type="tel"], input[inputmode="numeric"], input').first.fill("70001234", timeout=3000)
                            page.wait_for_timeout(300)
                            st["next"] = click_text(page, f, "^(Next|Siguiente)$")
                            page.wait_for_timeout(3200)
                            st["sms_screen"] = f.evaluate(MEASURE)
                        except Exception as e:
                            st["sms_failed"] = str(e)[:200]
                        f2 = fresh(page, way, "en")
                        a = f2.evaluate(MEASURE)
                        click_text(page, f2, "^ES$")
                        page.wait_for_timeout(900)
                        b = f2.evaluate(MEASURE)
                        click_text(page, f2, "^EN$")
                        page.wait_for_timeout(900)
                        c = f2.evaluate(MEASURE)
                        st["language"] = {"en_then_es_then_en_same_words": bool(a and c and a["words"] == c["words"]), "es_differs": bool(a and b and a["words"] != b["words"]),
                                          "lone": [len(x["lone"]) if x else None for x in (a, b, c)]}
                        # the SIZE pill (build 873) with the helper live: a tap gives the phone another width, and every join is decided again there
                        sz = {}
                        for row in ("L5", "R1", "C5", "R16", "R19"):
                            jump(page, f2, row)
                            seq = []
                            for n in range(6):
                                click_text(page, f2, r"^(SIZE|TAMAÑO): ")
                                page.wait_for_timeout(400)
                                m = f2.evaluate(MEASURE) or {}
                                seq.append({"size": f2.evaluate("() => { const e = document.querySelector('[data-size]'); return e ? (e.getAttribute('data-size') || '390') : null; }"),
                                            "lone": m.get("lone"), "nbsp": m.get("nbsp"), "helper": m.get("helper")})
                            sz[row] = seq
                        st["sizes"] = sz
                        out["with_react"] = st
                except SystemExit:
                    raise
                except Exception as e:
                    out["failed"] = str(e)[:400]
                res["runs"][key] = out
            page.close()

        # the summary: lone last words per run, what the helper says of itself, and the words of every row against the normal run
        summary = {}
        for key, out in res["runs"].items():
            rows = dict(out.get("rows", {}))
            if out.get("W"):
                rows["W"] = out["W"]
            lone = {r: m["lone"] for r, m in rows.items() if m and m.get("lone")}
            helper = sorted({str(m.get("helper")) for m in rows.values() if m})
            counts = [m.get("count") for m in rows.values() if m and m.get("count")]
            base = res["runs"].get("normal_" + key.split("_")[1], {})
            base_rows = dict(base.get("rows", {}))
            if base.get("W"):
                base_rows["W"] = base["W"]
            differ = [r for r, m in rows.items() if m and r in base_rows and base_rows[r] and m.get("words") != base_rows[r].get("words")] if not key.startswith("normal") else []
            summary[key] = {"rows": len(rows), "lone_last_words": sum(len(v) for v in lone.values()), "rows_with_one": len(lone), "helper": helper,
                            "joined": max([c.get("joined", 0) for c in counts] or [0]), "left": max([c.get("left", 0) for c in counts] or [0]),
                            "rows_whose_words_differ_from_normal": differ, "failed": out.get("failed"), "examples": [v[0] for v in list(lone.values())[:4]]}
            if out.get("with_react"):
                summary[key]["with_react"] = {k: (v if k in ("language", "next", "sms_failed", "sizes") else {"lone": len(v["lone"]), "helper": v["helper"]}) for k, v in out["with_react"].items()}
        res["summary"] = summary
        with open(OUT + "/look.json", "w") as fh:
            json.dump(res, fh, indent=1, ensure_ascii=False)
        print(json.dumps({"summary": summary, "errors": {k: v[:5] for k, v in res["errors"].items() if v}}, ensure_ascii=False, indent=1))
except SystemExit as e:
    print("STOPPED", e)
except Exception:
    print("FAILED", traceback.format_exc()[-1500:])
finally:
    try:
        with open(OUT + "/look.json", "w") as fh:
            json.dump(res, fh, indent=1, ensure_ascii=False)
    except Exception:
        pass
    serve.terminate()
    try:
        serve.wait(timeout=10)
    except subprocess.TimeoutExpired:
        pass
