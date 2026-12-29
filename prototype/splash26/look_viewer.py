"""Welcome in the real viewer: does the opening animation play, does it end on Welcome, is the glass tray there?

For a build that touches Welcome (the longer check set). Run it on the previous build's boards and on the new ones,
then compare the pictures and the JSON it prints. Used for build 856; build 852 made the same look by hand.

Before it runs, do steps 1 and 2 of the artifact-emulator skill (the emulator, the type's files, the uploads) for the
master, 56538118-0422-4284-a4b1-fa709c5c24f6, and pass what those steps print in the environment:

  EMU_COMMAND, EMU_SHELL_DIR, EMU_RUNTIME_DIR   command, shellDir and runtimeDir of the skill's bootstrap line
  EMU_TYPE_FILES, EMU_CONTRACT                  typeFiles and contract of the skill's type_files.py
  EMU_UPLOADS                                   optional: the uploads folder of the skill's uploads.py

  /usr/bin/python3 -I - <project folder> <out dir> < prototype/splash26/look_viewer.py

<project folder> is a folder named project/ that holds the 31 boards of the build to look at and the master's canvas:
  mkdir -p /tmp/look/project && cp prototype/out/*.dc.html /tmp/look/project/ \
    && cp prototype/canvas.master.json /tmp/look/project/canvas.json
For the previous build take the boards from git: git show <commit>:prototype/out/<board> for each board.

What it does: opens the prototype, closes the testing guide, pauses the opening animation and steps it to ten moments
(one picture each, anim_<ms>.png), lets it finish (rest_en.png), reads the Point of Sale link and the tray behind the two
buttons, switches to Spanish (rest_es.png), and replays the animation through the SPLASH pill in real time
(replay_mid.png, replay_end.png). Then compare two runs with look_compare.py, which looks inside the phone screen only
and sets the build line apart (the grey line under the logo that names the build: it differs between any two builds).
replay_mid.png is taken in real time, in the middle of the replay: it shows that the replay runs and is not comparable.

Two things to know:
- Every click is made by script (element.click()). With the window enlarged, real mouse clicks below the emulator's own
  window height do not reach the board, and the testing guide then looks stuck.
- The pictures show the viewer's whole window, 1100 x 1040. The phone screen is the box (355, 122) to (745, 966). The
  viewer's own toolbar under it can differ by a few grey levels between two runs; it is not part of the prototype.
- Welcome's dots at rest are an uploaded SVG of 362 KB. The skill does not fetch text uploads of that size, so Welcome
  at rest shows without its dots here, in every build. Compare the dots at rest with render.js instead.
"""
import json, os, subprocess, sys, traceback
from playwright.sync_api import sync_playwright, TimeoutError as WaitTimeout

if len(sys.argv) != 3:
    sys.exit("usage: /usr/bin/python3 -I - <project folder> <out dir> < look_viewer.py")
PROJECT, OUT = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2])
need = ("EMU_COMMAND", "EMU_SHELL_DIR", "EMU_RUNTIME_DIR", "EMU_TYPE_FILES", "EMU_CONTRACT")
missing = [k for k in need if not os.environ.get(k)]
if missing:
    sys.exit("set " + ", ".join(missing) + ": see the top of this file")
COMMAND, SHELL_DIR, RUNTIME_DIR, TYPE_FILES, CONTRACT = (os.environ[k] for k in need)
EXTRA = ["--contract", CONTRACT, "--caps-from-meta", "--project", PROJECT]
if os.environ.get("EMU_UPLOADS"):
    EXTRA += ["--uploads", os.environ["EMU_UPLOADS"]]
os.makedirs(OUT, exist_ok=True)
os.environ.setdefault("NO_PROXY", "127.0.0.1,localhost")
for name in ("NODE_OPTIONS", "NODE_PATH", "NODE_COMPILE_CACHE", "PLAYWRIGHT_NODEJS_PATH"):
    os.environ.pop(name, None)
os.environ["WS_NO_BUFFER_UTIL"] = os.environ["WS_NO_UTF_8_VALIDATE"] = "1"
serve = subprocess.Popen([COMMAND, "serve", os.path.abspath(TYPE_FILES), "--shell-dir", SHELL_DIR,
                          "--runtime-dir", RUNTIME_DIR, *EXTRA], stdout=subprocess.PIPE, text=True)
res = {"errors": [], "steps": []}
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

        def find(sel):
            for fr in page.frames:
                try:
                    if fr.locator(sel).count():
                        return fr
                except Exception:
                    pass
            return None

        tour = '[aria-labelledby="tourTitle"]'
        f = find(tour)
        res["steps"].append("guide frame found: %s" % bool(f))
        if not f:
            sys.exit("the testing guide was not found: the prototype did not open")
        clicks = 0
        # by script, never the mouse: see the top of this file
        while f.locator(tour).count() and clicks < 40:
            f.evaluate("() => { const t = document.querySelector('[aria-labelledby=\"tourTitle\"]');"
                       " const b = t && [...t.querySelectorAll('button')].pop(); if (b) b.click(); }")
            clicks += 1
            page.wait_for_timeout(120)
        # the opening starts when the guide closes: pause it at once, then step through it
        n = f.evaluate("() => { const a = document.getAnimations(); a.forEach(x => x.pause());"
                       " return [a.length, a.length ? a[0].currentTime : null, document.querySelectorAll('canvas').length]; }")
        res["after_guide"] = {"clicks": clicks, "animations": n[0], "paused_at_ms": n[1], "canvases": n[2]}
        for t in (120, 400, 660, 900, 1150, 1400, 1700, 2000, 2300, 2650):
            f.evaluate("t => document.getAnimations().forEach(x => { x.currentTime = t; })", t)
            page.wait_for_timeout(220)
            page.screenshot(path=OUT + "/anim_%04d.png" % t)
        f.evaluate("() => document.getAnimations().forEach(x => { try { x.finish(); } catch (e) {} })")
        page.wait_for_timeout(900)
        res["after_finish"] = {"animations": f.evaluate("() => document.getAnimations().length"),
                               "canvases": f.locator("canvas").count()}
        page.screenshot(path=OUT + "/rest_en.png")

        def link(label):
            return f.evaluate("""l => { const b = [...document.querySelectorAll('button')].find(x => x.textContent.trim() === l);
                if (!b) return null; const c = getComputedStyle(b), r = b.getBoundingClientRect();
                return { deco: c.textDecorationLine, thick: c.textDecorationThickness, offset: c.textUnderlineOffset,
                  color: c.color, size: c.fontSize, weight: c.fontWeight, opacity: c.opacity,
                  box: [Math.round(r.left), Math.round(r.top), Math.round(r.width), Math.round(r.height)] }; }""", label)

        res["link_en"] = link("Point of Sale")
        res["tray"] = f.evaluate("""() => { const t = document.querySelector('[data-splash="tray"]'); if (!t) return null;
            const c = getComputedStyle(t), r = t.getBoundingClientRect();
            return { box: [Math.round(r.left), Math.round(r.top), Math.round(r.width), Math.round(r.height)],
              backdrop: c.backdropFilter || c.webkitBackdropFilter, border: c.border,
              shadow: (c.boxShadow || '').slice(0, 160), background: (c.backgroundImage || c.background || '').slice(0, 120) }; }""")
        # Spanish
        try:
            res["steps"].append("ES clicked: %s" % f.evaluate(
                "() => { const b = [...document.querySelectorAll('button')].find(x => x.textContent.trim() === 'ES');"
                " if (b) b.click(); return !!b; }"))
            page.wait_for_timeout(900)
            f.evaluate("() => document.getAnimations().forEach(x => { try { x.finish(); } catch (e) {} })")
            page.wait_for_timeout(600)
            page.screenshot(path=OUT + "/rest_es.png")
            res["link_es"] = link("Punto de venta")
        except Exception as e:
            res["steps"].append("ES failed: " + str(e)[:200])
        # replay through the SPLASH pill, in real time
        try:
            f.evaluate("() => { const b = [...document.querySelectorAll('button')].find(x => x.textContent.trim() === 'EN');"
                       " if (b) b.click(); }")
            page.wait_for_timeout(500)
            pill = ("() => { const b = document.querySelector('button[aria-label=\"Demo: opening animation on or off\"]');"
                    " if (b) b.click(); return !!b; }")
            res["steps"].append("pill found: %s" % f.evaluate(pill))
            page.wait_for_timeout(250)
            f.evaluate(pill)
            page.wait_for_timeout(700)
            res["replay_mid"] = {"animations": f.evaluate("() => document.getAnimations().length"),
                                 "canvases": f.locator("canvas").count(),
                                 "clock_ms": f.evaluate("() => { const a = document.getAnimations();"
                                                        " return a.length ? Math.round(a[a.length-1].currentTime) : null; }")}
            page.screenshot(path=OUT + "/replay_mid.png")
            page.wait_for_timeout(2600)
            res["replay_end"] = {"animations": f.evaluate("() => document.getAnimations().length"),
                                 "canvases": f.locator("canvas").count()}
            page.screenshot(path=OUT + "/replay_end.png")
        except Exception as e:
            res["steps"].append("replay failed: " + str(e)[:200])
        print(json.dumps(res, indent=1)[:3800])
except Exception:
    print("FAILED", traceback.format_exc()[-1500:])
    print(json.dumps(res)[:1500])
finally:
    serve.terminate()
    try:
        serve.wait(timeout=10)
    except subprocess.TimeoutExpired:
        pass
