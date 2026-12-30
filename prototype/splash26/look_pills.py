"""The row of five test pills in the real viewer: where it sits, what it covers, and what covers it.

For a build that moves or restyles the test pills (JUMP, SCREEN NAME, PILLS, CHANGE LOG, DEV). render.js shows the row
with "keepChrome"; this looks at it where reviewers and engineers use it. First used for build 866, which moved the row
to the top of every screen with a title bar and left it at the bottom on Welcome, the ID scan and the home screen.

Same set-up, environment and project folder as look_viewer.py (EMU_COMMAND, EMU_SHELL_DIR, EMU_RUNTIME_DIR,
EMU_TYPE_FILES, EMU_CONTRACT, optional EMU_UPLOADS: see the top of that file):

  /usr/bin/python3 -I - <project folder> <out dir> [rows] < prototype/splash26/look_pills.py

rows: JUMP rows with a language, comma-separated; default "R9:en,R6:en,R16:en,L2:en,R11:en,L7:en,R9:es".
What it does:
- Welcome (W_en.png), then each row (<row>_<lang>.png): the box of each of the five pills in the phone's own
  coordinates (390 x 844), its data-tip-at, the box of the link under the main button if there is one, and whether that
  link is the topmost thing at its own centre (false means that something, a pill for instance, lies over it).
- On the first row it reads which way the tooltip of DEV would open (the computed top and bottom of its ::after: top
  "calc(100% + 6px)" is downward, bottom "calc(100% + 6px)" is upward). A scripted hover does not make the tooltip show
  in this viewer, so <row>_<lang>_tip.png usually shows none.
- The SMS code screen, from R2: types a number, taps Next, waits for the SMS banner (sms_ios_en.png), then switches the
  OS pill to Android and waits for that banner (sms_android_en.png). For each it says what is topmost at the centre of
  the JUMP pill and of the DEV pill: the banner must be, while it shows.
- The ID scan, from R11 (build 867, which put the row at the top on the screens of the app that the scan board shows):
  the capture as it opens (row at the bottom), the outage screen after the SDK pill is set to CAN'T START
  (scan_out_start_en.png; row at the top, Exit free), the capture again after Try Again (bottom); then the SDK pill on
  CAN'T SEND and the capture played through by tapping Continue until the second outage screen shows
  (scan_out_send_en.png; top); then, on a fresh load, SKIP: TEST ONLY to the verifying screen (scan_verifying_en.png;
  top, with Not Now of the notifications tray free), the NETKI pill to EXPIRED (scan_expired_en.png; top, Exit for Now
  free) and BACK: TEST ONLY into the capture (bottom).
- The CHANGE LOG panel, from R9 (build 868, which took its NEW COPY tab out): what the pill reads, then the open panel
  (panel_log_en.png): its label, its buttons and how its text starts. It must have GUIDE and the close button and no tab.
look.json holds all of it. Compare two runs with look_compare.py; the pills are meant to differ, so read the boxes.

Things to know (see look_pin.py for more): every click is made by script; pictures are the viewer's whole window,
1100 x 1040, with the phone screen at (355, 122) to (745, 966); the testing guide shows on the first load of a run only.
"""
import json, os, subprocess, sys, traceback
from playwright.sync_api import sync_playwright, TimeoutError as WaitTimeout

if len(sys.argv) < 3:
    sys.exit("usage: /usr/bin/python3 -I - <project folder> <out dir> [rows] < look_pills.py")
PROJECT, OUT = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2])
ROWS = [r.split(":") for r in (sys.argv[3] if len(sys.argv) > 3 else "R9:en,R6:en,R16:en,L2:en,R11:en,L7:en,R9:es").split(",")]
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

LIB = r"""() => {
  const vis = el => { const r = el.getBoundingClientRect(), c = getComputedStyle(el);
    return r.width > 0 && r.height > 0 && c.visibility !== 'hidden' && c.display !== 'none'; };
  const txt = el => el.textContent.trim().replace(/\s+/g, ' ');
  const root = el => { let e = el; while (e) { const r = e.getBoundingClientRect();
    if (Math.abs(r.width - 390) < 1 && Math.abs(r.height - 844) < 1) return e; e = e.parentElement; } return null; };
  const rel = el => { const R = root(el), r = el.getBoundingClientRect(), o = R ? R.getBoundingClientRect() : { left: 0, top: 0 };
    const f = v => Math.round(v * 10) / 10; return [f(r.left - o.left), f(r.top - o.top), f(r.width), f(r.height)]; };
  const PILLS = { jump: 'Jump to a section of the flow', screen: 'Demo: copy the current screen reference for a review comment',
    pills: 'Test pills: show or hide the yellow test controls on every screen', log: 'Show the change log', dev: 'Show developer overlay' };
  const pill = k => [...document.querySelectorAll('button[aria-label="' + PILLS[k] + '"]')].filter(vis)[0] || null;
  const top = el => { const r = el.getBoundingClientRect(), e = document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2);
    return e ? { same: e === el || el.contains(e), tag: e.tagName.toLowerCase(), label: (e.closest('button') || e).getAttribute('aria-label') || txt(e.closest('button') || e).slice(0, 40) } : null; };
  window.__look = { vis, txt, root, rel, pill, top, PILLS };
  return true; }"""

SNAP = r"""() => {
  const L = window.__look, out = { pills: {} };
  for (const k of Object.keys(L.PILLS)) { const p = L.pill(k); out.pills[k] = p ? { box: L.rel(p), tip: p.getAttribute('data-tip-at'), text: L.txt(p), top: L.top(p) } : null; }
  const links = [...document.querySelectorAll('[data-bar-link]')].filter(L.vis);
  out.links = links.map(e => ({ text: L.txt(e), box: L.rel(e), top: L.top(e) }));
  const h = [...document.querySelectorAll('h1, h2')].filter(L.vis)[0]; out.title = h ? L.txt(h) : null;
  return out; }"""

serve = subprocess.Popen([COMMAND, "serve", os.path.abspath(TYPE_FILES), "--shell-dir", SHELL_DIR,
                          "--runtime-dir", RUNTIME_DIR, *EXTRA], stdout=subprocess.PIPE, text=True)
res = {"errors": [], "rows": {}, "sms": {}, "scan": {}, "panel": {}}
try:
    line = serve.stdout.readline()
    if not line:
        sys.exit("serve did not start")
    ready = json.loads(line)
    with sync_playwright() as pw:
        browser = pw.chromium.connect_over_cdp(ready["cdp"])
        page = browser.contexts[0].new_page()
        page.set_viewport_size({"width": 1100, "height": 1040})
        noise = "Unrecognized Content-Security-Policy directive"
        page.on("console", lambda m: m.type == "error" and not m.text.startswith(noise)
                and "ERR_TUNNEL_CONNECTION_FAILED" not in m.text
                and res["errors"].append(m.text[:80] + " [" + (m.location.get("url") or "").split("?")[0][-60:] + "]"))
        page.on("pageerror", lambda e: res["errors"].append("uncaught: " + str(e)[:300]))

        def find(sel):
            for fr in page.frames:
                try:
                    if fr.locator(sel).count():
                        return fr
                except Exception:
                    pass
            return None

        tour = '[aria-labelledby="tourTitle"]'
        settle = "() => document.getAnimations().forEach(x => { try { x.finish(); } catch (e) {} })"

        def fresh():
            page.goto(ready["shellUrl"])
            try:
                page.wait_for_function(
                    "() => (window.__frameEmulator?.diag()?.marks ?? []).some(m => m.ev === 'ready')", timeout=15000)
                page.wait_for_function("() => !document.getElementById('loading')", timeout=1500)
            except WaitTimeout:
                pass
            page.wait_for_timeout(2500)
            f = find(tour) or find('[aria-label="Jump to a section of the flow"]')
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
            page.wait_for_timeout(900)
            f.evaluate(LIB)
            return f

        def jump(f, row):
            opened = f.evaluate("() => { const b = document.querySelector('[aria-label=\"Jump to a section of the flow\"]');"
                                " if (b) b.click(); return !!b; }")
            page.wait_for_timeout(400)
            hit = f.evaluate(r"""row => { const d = document.querySelector('[role="dialog"][aria-label="Jump to a section"]');
                if (!d) return { dialog: false };
                const bs = [...d.querySelectorAll('button')], re = new RegExp('^' + row + '(?![0-9])');
                const t = b => b.textContent.trim().replace(/\s+/g, ' ');
                const b = bs.find(x => re.test(t(x))); if (b) b.click();
                return { dialog: true, rows: bs.length, hit: b ? t(b).slice(0, 70) : null }; }""", row)
            page.wait_for_timeout(1100)
            f.evaluate(settle)
            page.wait_for_timeout(300)
            return {"pill": opened, **hit}

        def click_text(f, pattern):
            return f.evaluate(r"""p => { const L = window.__look, re = new RegExp(p);
                const b = [...document.querySelectorAll('button')].filter(L.vis).find(x => re.test(L.txt(x)));
                if (b) b.click(); return b ? L.txt(b) : null; }""", pattern)

        f = fresh()
        page.screenshot(path=OUT + "/W_en.png")
        res["rows"]["W_en"] = f.evaluate(SNAP)
        lang_now, first = "en", True
        for row, lang in ROWS:
            tag = "%s_%s" % (row, lang)
            r = {}
            try:
                if lang != lang_now:
                    f = fresh()
                    if lang == "es":
                        r["es_clicked"] = click_text(f, "^ES$")
                        page.wait_for_timeout(900)
                        f.evaluate(settle)
                        page.wait_for_timeout(500)
                    lang_now = lang
                r["jump"] = jump(f, row)
                page.screenshot(path="%s/%s.png" % (OUT, tag))
                r.update(f.evaluate(SNAP))
                if first:
                    first = False
                    # which way the tooltip of DEV opens: move the real mouse over the pill
                    box = f.evaluate("() => { const p = window.__look.pill('dev'); if (!p) return null; const r = p.getBoundingClientRect(); return [r.left + r.width / 2, r.top + r.height / 2]; }")
                    fr = page.frame_locator("iframe").first
                    if box:
                        try:
                            el = f.locator('button[aria-label="Show developer overlay"]').first
                            el.hover(timeout=3000, force=True)
                            page.wait_for_timeout(500)
                            r["tip"] = f.evaluate("() => { const p = window.__look.pill('dev'); const c = getComputedStyle(p, '::after'); return { top: c.top, bottom: c.bottom, hovered: p.matches(':hover'), shown: (c.content || 'none') !== 'none' }; }")
                            page.screenshot(path="%s/%s_tip.png" % (OUT, tag))
                            page.mouse.move(5, 5)
                            page.wait_for_timeout(200)
                        except Exception as e:
                            r["tip"] = "hover failed: " + str(e)[:160]
            except SystemExit:
                raise
            except Exception as e:
                r["failed"] = str(e)[:300]
                lang_now = None
            res["rows"][tag] = r

        # the SMS code screen and its two banners
        try:
            f = fresh()
            s = res["sms"]
            s["jump"] = jump(f, "R2")
            inp = f.get_by_placeholder("Phone number").first      # the first field on the screen is the country code
            inp.fill("70001234", timeout=4000)
            page.wait_for_timeout(300)
            s["next"] = click_text(f, "^Next$")
            page.wait_for_timeout(2900)          # the SMS arrives 1.8 s after the code screen opens and its banner stays 6 s
            s["ios"] = f.evaluate(SNAP)
            s["ios"]["banner"] = f.evaluate("() => { const L = window.__look; const b = [...document.querySelectorAll('button')].filter(L.vis).find(x => /Chivo code|código de Chivo/.test(L.txt(x)) && L.rel(x)[1] < 40); return b ? { box: L.rel(b), z: getComputedStyle(b).zIndex } : null; }")
            page.screenshot(path=OUT + "/sms_ios_en.png")
            s["os"] = click_text(f, "^OS: IOS$")
            page.wait_for_timeout(2200)
            s["android"] = f.evaluate(SNAP)
            s["android"]["banner"] = f.evaluate("() => { const L = window.__look; const b = [...document.querySelectorAll('button')].filter(L.vis).find(x => /Chivo code|código de Chivo/.test(L.txt(x)) && L.rel(x)[1] < 40); return b ? { box: L.rel(b), z: getComputedStyle(b).zIndex } : null; }")
            page.screenshot(path=OUT + "/sms_android_en.png")
        except SystemExit:
            raise
        except Exception as e:
            res["sms"]["failed"] = str(e)[:300]
        # the ID scan (build 867): Netki's capture keeps the row at the bottom; the screens of the app that the scan board
        # shows itself, its two outage screens and the verifying screens, have it at the top
        BYTEXT = r"""p => { const L = window.__look, re = new RegExp(p);
            const b = [...document.querySelectorAll('button')].filter(L.vis).find(x => re.test(L.txt(x)));
            return b ? { text: L.txt(b), box: L.rel(b), top: L.top(b) } : null; }"""
        try:
            f = fresh()
            sc = res["scan"]
            sc["jump"] = jump(f, "R11")
            sc["capture"] = f.evaluate(SNAP)
            sc["sdk_1"] = click_text(f, "^SDK: OK$")
            page.wait_for_timeout(800)
            sc["out_start"] = f.evaluate(SNAP)
            page.screenshot(path=OUT + "/scan_out_start_en.png")
            sc["try_again"] = click_text(f, "^Try Again$")
            page.wait_for_timeout(800)
            sc["capture_again"] = f.evaluate(SNAP)
            # the capture that cannot be sent: the SDK pill to CAN'T SEND, then the capture is played through
            sc["sdk_2"] = [click_text(f, "^SDK: OK$")]
            page.wait_for_timeout(500)
            sc["sdk_2"].append(click_text(f, "^SDK: CAN.T START$"))
            page.wait_for_timeout(600)
            sc["capture_send"] = f.evaluate(SNAP)
            taps = 0
            for _ in range(80):
                if f.evaluate("() => [...document.querySelectorAll('h1, h2')].filter(window.__look.vis).some(h => /Unavailable/.test(h.textContent))"):
                    break
                if click_text(f, "^Continue$"):
                    taps += 1
                page.wait_for_timeout(500)
            sc["send_taps"] = taps
            page.wait_for_timeout(600)
            sc["out_send"] = f.evaluate(SNAP)
            page.screenshot(path=OUT + "/scan_out_send_en.png")
            # the verifying screens reached through the scan
            f = fresh()
            sc["jump_2"] = jump(f, "R11")
            sc["skip"] = click_text(f, "^SKIP: TEST ONLY$")
            page.wait_for_timeout(1500)
            f.evaluate(settle)
            page.wait_for_timeout(400)
            sc["verifying"] = f.evaluate(SNAP)
            sc["verifying"]["not_now"] = f.evaluate(BYTEXT, "^Not Now$")
            page.screenshot(path=OUT + "/scan_verifying_en.png")
            sc["not_now"] = click_text(f, "^Not Now$")
            page.wait_for_timeout(600)
            sc["netki"] = [click_text(f, "^NETKI: "), None]
            page.wait_for_timeout(300)
            sc["netki"][1] = click_text(f, "^NETKI: ")
            page.wait_for_timeout(8500)
            f.evaluate(settle)
            page.wait_for_timeout(400)
            sc["expired"] = f.evaluate(SNAP)
            page.screenshot(path=OUT + "/scan_expired_en.png")
            sc["back"] = click_text(f, "BACK: TEST ONLY")
            page.wait_for_timeout(900)
            sc["capture_back"] = f.evaluate(SNAP)
        except SystemExit:
            raise
        except Exception as e:
            res["scan"]["failed"] = str(e)[:300]
        # the CHANGE LOG panel (build 868 took its NEW COPY tab out): opened from R9, what its pill reads and what the panel holds
        try:
            f = fresh()
            pn = res["panel"]
            pn["jump"] = jump(f, "R9")
            pn["pill"] = f.evaluate("() => { const p = window.__look.pill('log'); return p ? window.__look.txt(p) : null; }")
            f.evaluate("() => { const p = window.__look.pill('log'); if (p) p.click(); }")
            page.wait_for_timeout(700)
            pn["open"] = f.evaluate(r"""() => { const L = window.__look;
                const r = [...document.querySelectorAll('[role="region"]')].filter(L.vis).find(x => /change log/i.test(x.getAttribute('aria-label') || ''));
                if (!r) return null;
                return { aria: r.getAttribute('aria-label'), box: L.rel(r), buttons: [...r.querySelectorAll('button')].filter(L.vis).map(L.txt).slice(0, 12), text: L.txt(r).slice(0, 170) }; }""")
            page.screenshot(path=OUT + "/panel_log_en.png")
        except SystemExit:
            raise
        except Exception as e:
            res["panel"]["failed"] = str(e)[:300]
        with open(OUT + "/look.json", "w") as fh:
            json.dump(res, fh, indent=1, ensure_ascii=False)
        print(json.dumps({"errors": len(res["errors"]), "rows": list(res["rows"]), "sms": list(res["sms"]), "scan": list(res["scan"]), "panel": list(res["panel"])}, ensure_ascii=False))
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
