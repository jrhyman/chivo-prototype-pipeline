"""The small-phone layout in the real viewer: do the values that SIZE sets reach the mounted boards?

For a build that touches the small-phone layout (since build 875): the keypad's key height (--kh), illustrations
(--il), the scrolling area above the keypad (data-keypad-top) or the date of birth fields under 384 wide (--dg, --dl,
--dr, --dc). Same set-up, same environment and same arguments as look_viewer.py (read its top):

  /usr/bin/python3 -I - <project folder> <out dir> < prototype/splash26/look_small.py

What it does: opens the prototype, closes the testing guide, lets the opening animation finish. Then, by script:
- R6 and L6, at each of the six sizes: the height of every key of the keypad (60px; 48px on a phone under 820 high),
  the keypad's box, the box of the scrolling area above it and whether it scrolls, the phone's button bar. On every
  Android size the keypad's last row must end above the bar.
- R2, at each size: is the drawing shown (display of img[data-illus]: block; none on a phone under 820 high, one
  cut-off with the keys since build 877; it was 800 at build 875)?
- R4, at each size: chooses a date of birth (the 5th, May, the 30th year in the list) and reads the three fields: their
  padding, the gap between them, and whether the chosen text fits the room the field leaves it (the text's width is
  measured with the field's own font). Under 384 wide the padding is 10px and 22px and the gap 8px; elsewhere 14px, 26px
  and 10px. This look is why the cut-off is 384: on its first run, with the cut-off at 375, the iPhone SE's fields left
  "05 May" 58px in this viewer and 63.0px on a phone, for a text of 62.2px (63.2px in Spanish).
One picture per screen and size: R6_<key>.png, L6_<key>.png, R2_<key>.png, R4_<key>.png (the viewer's whole window,
1100 x 1040; the board is the box (355, 122) to (745, 966); <key> is 390, a16, c800, c780, se, z569).

It prints one JSON object; "problems" must be empty. The uploaded drawings are not fetched for this look (see the top of
look_viewer.py), so R2 shows an empty place where the drawing is: the check reads its display, not its picture.
Under 348 wide a chosen date is still cut (at 320 x 569: 54px of room for 63px of text, less where the browser draws a
scrollbar in a form that scrolls, which a phone does not): that is reported under "known", not as a problem.
"""
import json, os, subprocess, sys
from playwright.sync_api import sync_playwright, TimeoutError as WaitTimeout

if len(sys.argv) != 3:
    sys.exit("usage: /usr/bin/python3 -I - <project folder> <out dir> < look_small.py")
PROJECT, OUT = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2])
need = ("EMU_COMMAND", "EMU_SHELL_DIR", "EMU_RUNTIME_DIR", "EMU_TYPE_FILES", "EMU_CONTRACT")
missing = [k for k in need if not os.environ.get(k)]
if missing:
    sys.exit("set " + ", ".join(missing) + ": see the top of look_viewer.py")
COMMAND, SHELL_DIR, RUNTIME_DIR, TYPE_FILES, CONTRACT = (os.environ[k] for k in need)
EXTRA = ["--contract", CONTRACT, "--caps-from-meta", "--project", PROJECT]
if os.environ.get("EMU_UPLOADS"):
    EXTRA += ["--uploads", os.environ["EMU_UPLOADS"]]
os.makedirs(OUT, exist_ok=True)
os.environ.setdefault("NO_PROXY", "127.0.0.1,localhost")
for name in ("NODE_OPTIONS", "NODE_PATH", "NODE_COMPILE_CACHE", "PLAYWRIGHT_NODEJS_PATH"):
    os.environ.pop(name, None)
os.environ["WS_NO_BUFFER_UTIL"] = os.environ["WS_NO_UTF_8_VALIDATE"] = "1"
# key, the pill's text, screen width, screen height, status bar, bottom inset: the table of build.py (SIZES_873)
SIZES = [("", "390 × 844", 390, 844, 0, 0), ("a16", "GALAXY A16", 384, 832, 24, 48), ("c800", "360 × 800", 360, 800, 24, 48),
         ("c780", "360 × 780", 360, 780, 24, 48), ("se", "IPHONE SE", 375, 667, 20, 0), ("z569", "320 × 569", 320, 569, 24, 48)]
READ = """() => { const q = s => document.querySelector(s), all = s => [...document.querySelectorAll(s)], box = e => { if (!e) return null; const r = e.getBoundingClientRect(); return [Math.round(r.left), Math.round(r.top), Math.round(r.width), Math.round(r.height)]; };
  const ph = q('[data-phone]'), pad = q('[data-keypad]'), top = q('[data-keypad-top]'), nav = q('[data-os-bar="nav"]'), pill = q('button[data-size-hit]');
  const keys = pad ? [...pad.querySelectorAll('button')].map(b => Math.round(b.getBoundingClientRect().height * 10) / 10) : [];
  const ill = all('[data-phone] img[data-illus]').map(e => ({ name: e.getAttribute('data-illus'), display: getComputedStyle(e).display, box: box(e) }));
  const group = q('[data-phone] [aria-labelledby="dobLabel"]'), cv = document.createElement('canvas').getContext('2d');
  const dob = group ? [...group.querySelectorAll('select')].map(s => { const cs = getComputedStyle(s), o = s.selectedOptions[0]; cv.font = cs.fontWeight + ' ' + cs.fontSize + ' ' + cs.fontFamily; try { cv.letterSpacing = cs.letterSpacing; } catch (e) {}
      const room = s.clientWidth - parseFloat(cs.paddingLeft) - parseFloat(cs.paddingRight), text = o ? o.textContent.trim() : '';
      return { text, textWidth: Math.round(cv.measureText(text).width * 10) / 10, room: Math.round(room * 10) / 10, padLeft: cs.paddingLeft, padRight: cs.paddingRight, width: Math.round(s.getBoundingClientRect().width * 10) / 10 }; }) : [];
  const h = all('[data-phone] h1, [data-phone] h2').map(e => e.textContent.trim()).filter(Boolean)[0] || null;
  return { label: pill ? pill.textContent.trim() : null, size: ph ? ph.getAttribute('data-size') : null, title: h, keys: [...new Set(keys)], nKeys: keys.length, keypad: box(pad), top: box(top),
    scrolls: top ? top.scrollHeight - top.clientHeight : null, nav: box(nav), illus: ill, dob, dobGap: group ? getComputedStyle(group).columnGap : null }; }"""
serve = subprocess.Popen([COMMAND, "serve", os.path.abspath(TYPE_FILES), "--shell-dir", SHELL_DIR,
                          "--runtime-dir", RUNTIME_DIR, *EXTRA], stdout=subprocess.PIPE, text=True)
res = {"errors": [], "problems": [], "known": [], "R6": [], "L6": [], "R2": [], "R4": []}
bad = lambda msg: res["problems"].append(msg)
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
                and "ERR_TUNNEL_CONNECTION_FAILED" not in m.text and res["errors"].append(m.text[:200]))
        page.on("pageerror", lambda e: res["errors"].append("uncaught: " + str(e)[:300]))
        page.goto(ready["shellUrl"])
        try:
            page.wait_for_function(
                "() => (window.__frameEmulator?.diag()?.marks ?? []).some(m => m.ev === 'ready')", timeout=15000)
            page.wait_for_function("() => !document.getElementById('loading')", timeout=1500)
        except WaitTimeout:
            pass
        page.wait_for_timeout(2500)
        tour = '[aria-labelledby="tourTitle"]'
        f = None
        for fr in page.frames:
            try:
                if fr.locator(tour).count():
                    f = fr
            except Exception:
                pass
        if not f:
            sys.exit("the testing guide was not found: the prototype did not open")
        n = 0
        while f.locator(tour).count() and n < 40:  # by script, never the mouse: see the top of look_viewer.py
            f.evaluate("() => { const t = document.querySelector('[aria-labelledby=\"tourTitle\"]');"
                       " const b = t && [...t.querySelectorAll('button')].pop(); if (b) b.click(); }")
            n += 1
            page.wait_for_timeout(120)
        page.wait_for_timeout(300)
        f.evaluate("() => document.getAnimations().forEach(x => { try { x.finish(); } catch (e) {} })")
        page.wait_for_timeout(900)

        def jump(row):
            f.evaluate("() => { const b = [...document.querySelectorAll('button')].find(x => x.textContent.trim() === 'JUMP'); if (b) b.click(); }")
            page.wait_for_timeout(500)
            went = f.evaluate("(row) => { const b = [...document.querySelectorAll('button')].find(x => x.textContent.trim().indexOf(row + ' ·') === 0); if (b) b.click(); return !!b; }", row)
            page.wait_for_timeout(900)
            if not went:
                bad("the JUMP row of %s was not found" % row)
            return went

        def to_size(key):  # taps SIZE, by script, until the phone has this size
            for _ in range(7):
                if f.evaluate("() => { const p = document.querySelector('[data-phone]'); return p ? p.getAttribute('data-size') : null; }") == key:
                    return True
                f.evaluate("() => { const b = document.querySelector('button[data-size-hit]'); if (b) b.click(); }")
                page.wait_for_timeout(350)
            return False

        def each_size(row, check, before=None):
            if not jump(row):
                return
            for key, name, w, h, st, nb in SIZES:
                if not to_size(key):
                    bad("%s: SIZE did not reach %s" % (row, name)); continue
                if before:
                    before()
                page.wait_for_timeout(250)
                r = f.evaluate(READ)
                r["name"] = name
                res[row].append(r)
                check(r, name, w, h, st, nb)
                page.screenshot(path=OUT + "/%s_%s.png" % (row, key or "390"))
            to_size("")

        def keypad(row):
            def check(r, name, w, h, st, nb):
                want = 48 if h < 820 else 60
                if r["nKeys"] != 11 or r["keys"] != [want]:
                    bad("%s, %s: the keypad's keys are %s (%d keys), expected eleven keys %dpx high" % (row, name, r["keys"], r["nKeys"], want))
                if not r["top"] or not r["keypad"]:
                    bad("%s, %s: the keypad or the scrolling area above it was not found" % (row, name)); return
                if r["top"][1] + r["top"][3] > r["keypad"][1] + 1:
                    bad("%s, %s: the scrolling area ends at %d, under the keypad's top %d" % (row, name, r["top"][1] + r["top"][3], r["keypad"][1]))
                if r["nav"] and r["keypad"][1] + r["keypad"][3] > r["nav"][1]:
                    bad("%s, %s: the keypad ends at %d, under the top of the phone's button bar %d" % (row, name, r["keypad"][1] + r["keypad"][3], r["nav"][1]))
                if r["scrolls"] and r["scrolls"] > 0 and h >= 780:
                    bad("%s, %s: the area above the keypad scrolls by %dpx on a phone the design is judged on" % (row, name, r["scrolls"]))
                if r["scrolls"] and r["scrolls"] > 0 and h < 780:
                    res["known"].append("%s, %s: the area above the keypad scrolls by %dpx" % (row, name, r["scrolls"]))
            each_size(row, check)

        keypad("R6")
        keypad("L6")

        def illus(r, name, w, h, st, nb):
            want = "none" if h < 820 else "block"  # build 877: one cut-off, with the keys
            if not r["illus"]:
                bad("R2, %s: no drawing on the screen" % name)
            for i in r["illus"]:
                if i["display"] != want:
                    bad("R2, %s: the drawing %s has display %s, expected %s" % (name, i["name"], i["display"], want))
        each_size("R2", illus)

        def choose():
            for i, idx in enumerate((5, 5, 30)):
                try:
                    f.locator('[data-phone] [aria-labelledby="dobLabel"] select').nth(i).select_option(index=idx, timeout=3000)
                except Exception as e:
                    bad("R4: could not choose a date of birth (field %d): %s" % (i + 1, str(e)[:120]))
            page.wait_for_timeout(200)

        def dob(r, name, w, h, st, nb):
            tight = w < 384
            if len(r["dob"]) != 3:
                bad("R4, %s: %d date of birth fields found, expected three" % (name, len(r["dob"]))); return
            if r["dobGap"] != ("8px" if tight else "10px"):
                bad("R4, %s: the gap between the fields is %s, expected %s" % (name, r["dobGap"], "8px" if tight else "10px"))
            for d in r["dob"]:
                if (d["padLeft"], d["padRight"]) != (("10px", "22px") if tight else ("14px", "26px")):
                    bad("R4, %s: a field's padding is %s and %s, expected %s" % (name, d["padLeft"], d["padRight"], "10px and 22px" if tight else "14px and 26px"))
                if d["textWidth"] > d["room"]:
                    (res["known"].append if w < 348 else bad)("R4, %s: “%s” is %spx wide and the field leaves it %spx" % (name, d["text"], d["textWidth"], d["room"]))
        each_size("R4", dob, before=choose)
except SystemExit:
    raise
except Exception as e:
    bad("stopped: " + str(e)[:400])
finally:
    serve.terminate()
    try:
        serve.wait(timeout=10)
    except subprocess.TimeoutExpired:
        pass
print(json.dumps(res, indent=1, ensure_ascii=False))
sys.exit(1 if res["problems"] else 0)
