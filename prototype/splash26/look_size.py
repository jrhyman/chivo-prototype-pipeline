"""SIZE in the real viewer: does every tap give the next phone, do the boards take their frame from it, does a second
tap in the same place land?

For a build that touches the SIZE pill, the phone box or the frame of the boards (since build 873). Same set-up, same
environment and same arguments as look_viewer.py (read its top):

  /usr/bin/python3 -I - <project folder> <out dir> < prototype/splash26/look_size.py

What it does: opens the prototype, closes the testing guide, lets the opening animation finish. On Welcome it reads the
pill, the phone box and the tray at 390 x 844, then taps SIZE with the real mouse, each time at the very same point (the
middle of the pill as it stands at 390 x 844), and after each tap reads them again: the tap must land every time although
the pill stands 15px higher on the other sizes. A seventh tap must be back at 390 x 844. Then it goes to R6 with JUMP and
taps through the sizes again; there it reads the box of the board's own frame, which is inside the mounted board: it must
be the frame of the phone (--fw x --fh). That is the proof that the sizes, which are custom properties set by rules in
Main's helmet, reach the mounted boards in the real viewer. One picture per size and screen: W_<key>.png, R6_<key>.png
(the viewer's whole window, 1100 x 1040; the board is the box (355, 122) to (745, 966)).

It prints one JSON object; "problems" must be empty.
"""
import json, os, subprocess, sys
from playwright.sync_api import sync_playwright, TimeoutError as WaitTimeout

if len(sys.argv) != 3:
    sys.exit("usage: /usr/bin/python3 -I - <project folder> <out dir> < look_size.py")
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
frame_h = lambda h, st, nb: h + 51 - st - (max(20, nb + 8) - 20) if st else h
READ = """() => { const q = s => document.querySelector(s), box = e => { if (!e) return null; const r = e.getBoundingClientRect(); return [Math.round(r.left), Math.round(r.top), Math.round(r.width), Math.round(r.height)]; };
  const pill = q('button[data-size-hit]'), ph = q('[data-phone]'), cs = ph ? getComputedStyle(ph) : null;
  // the board's own frame: the first element inside the phone whose inline style reads the frame, not counting Main's wrapper around a mounted board
  const frames = ph ? [...ph.querySelectorAll('[style*="width: var(--fw, 390px); height: var(--fh, 844px)"]')] : [];
  const inner = frames.find(e => !/top: var\\(--ft, 0px\\)/.test(e.getAttribute('style') || ''));
  const h = [...document.querySelectorAll('h1, h2')].map(e => e.textContent.trim()).filter(Boolean)[0] || null;
  return { label: pill ? pill.textContent.trim() : null, pill: box(pill), hit: pill ? pill.getAttribute('data-size-hit') : null, size: ph ? ph.getAttribute('data-size') : null, phone: box(ph),
    fw: cs ? cs.getPropertyValue('--fw').trim() : null, fh: cs ? cs.getPropertyValue('--fh').trim() : null, frames: frames.length, wrapper: box(frames[0]), board: box(inner),
    tray: box(q('[data-splash="tray"]')), status: !!q('[data-os-bar="status"]'), nav: !!q('[data-os-bar="nav"]'), title: h }; }"""
serve = subprocess.Popen([COMMAND, "serve", os.path.abspath(TYPE_FILES), "--shell-dir", SHELL_DIR,
                          "--runtime-dir", RUNTIME_DIR, *EXTRA], stdout=subprocess.PIPE, text=True)
res = {"errors": [], "problems": [], "welcome": [], "r6": []}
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
        # where the board is in the window, to turn the board's coordinates into the mouse's
        el = f.frame_element().bounding_box()
        ox, oy = el["x"], el["y"]
        res["board_at"] = [round(ox), round(oy)]

        def run(tag, rows, expect_tray):
            first = f.evaluate(READ)
            rows.append(first)
            if not first["pill"]:
                bad(tag + ": no SIZE pill"); return
            px, py = first["pill"][0] + first["pill"][2] / 2, first["pill"][1] + first["pill"][3] / 2  # the middle of the pill at 390 x 844
            res[tag + "_tap_at"] = [round(px), round(py)]
            page.screenshot(path=OUT + "/%s_390.png" % tag)
            for i in range(1, 7):
                page.mouse.click(ox + px, oy + py)  # a real click, at the same point every time
                page.wait_for_timeout(450)
                r = f.evaluate(READ)
                rows.append(r)
                key, name, w, h, st, nb = SIZES[i % 6]
                if r["label"] != "SIZE: " + name:
                    bad("%s, tap %d: the pill says %s, expected SIZE: %s (the tap did not land?)" % (tag, i, r["label"], name))
                if r["size"] != key:
                    bad("%s, tap %d: data-size is %r, expected %r" % (tag, i, r["size"], key))
                if r["phone"] and r["phone"][2:] != [w, h]:
                    bad("%s, %s: the phone is %s, expected %d x %d" % (tag, name, r["phone"][2:], w, h))
                want_fw, want_fh = ("%dpx" % w, "%dpx" % frame_h(h, st, nb)) if st else ("", "")
                if (r["fw"], r["fh"]) != (want_fw, want_fh):
                    bad("%s, %s: --fw, --fh are %r, %r, expected %r, %r" % (tag, name, r["fw"], r["fh"], want_fw, want_fh))
                if not expect_tray and (not r["board"] or r["board"][2:] != [w, frame_h(h, st, nb)]):
                    bad("%s, %s: the board's own frame is %s, expected %d x %d: the sizes do not reach the mounted board" % (tag, name, r["board"] and r["board"][2:], w, frame_h(h, st, nb)))
                if expect_tray and r["tray"] and r["phone"] and r["tray"][1] + r["tray"][3] != r["phone"][1] + r["phone"][3]:
                    bad("%s, %s: Welcome's tray ends at %d, the phone at %d" % (tag, name, r["tray"][1] + r["tray"][3], r["phone"][1] + r["phone"][3]))
                page.screenshot(path=OUT + "/%s_%s.png" % (tag, key or "390_again"))

        run("W", res["welcome"], True)
        # R6 through JUMP, by script
        f.evaluate("() => { const b = [...document.querySelectorAll('button')].find(x => x.textContent.trim() === 'JUMP'); if (b) b.click(); }")
        page.wait_for_timeout(500)
        went = f.evaluate("() => { const b = [...document.querySelectorAll('button')].find(x => /^R6 ·/.test(x.textContent.trim())); if (b) b.click(); return !!b; }")
        page.wait_for_timeout(900)
        if not went:
            bad("the JUMP row of R6 was not found")
        else:
            run("R6", res["r6"], False)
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
