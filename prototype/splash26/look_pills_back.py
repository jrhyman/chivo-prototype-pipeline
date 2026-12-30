"""PILLS: OFF and the way back, in the real viewer, with a real mouse, a real keyboard and emulated touch.

For build 871: with the test pills hidden, a double click or a double tap anywhere on the screen that is not a control
brings them back (Main's pillsTap, on the frame's own element through onClickCapture); the two corner hotspots are
gone and one button, SHOW PILLS, is left for the keyboard, where the row of pills starts; it shows and takes a click
only while it has the focus. The test rig calls the handler with made-up events; this
script proves the parts the rig cannot: that the viewer's runtime forwards onClickCapture at all, what a real double
click sends (two clicks, their times and places, and the word it selects), that Tab reaches the hidden button and
shows it, and what a double tap sends under Chromium's touch emulation. It is not Safari: an iPhone can still differ.

Same set-up, environment and project folder as look_viewer.py (EMU_COMMAND, EMU_SHELL_DIR, EMU_RUNTIME_DIR,
EMU_TYPE_FILES, EMU_CONTRACT, optional EMU_UPLOADS: see the top of that file):

  /usr/bin/python3 -I - <project folder> <out dir> [phases] < prototype/splash26/look_pills_back.py

phases: comma-separated, default "facts,mouse,keys,touch,pics".
- facts: on R6 with the pills on and off: the computed touch-action, cursor and tap highlight of the frame's element
  and of a key, the hidden button's box, opacity and pointer-events, whether (hover: none) holds, and which ancestor
  of the frame's element is React's root container (iOS sends no click to a plain element unless an ancestor below
  <body> listens for clicks or shows a pointer cursor; React listens on its root container).
- mouse: every click is a real one (page.mouse), so the window keeps the size the viewer gave it and only what lies
  inside it can be clicked; "reach" in look.json says how far down that is. On R6: PILLS off; one click on the title;
  a double click on the key 1 (two digits typed, pills stay hidden); a double click on the title (pills back, no word
  left selected, JUMP menu closed); a double click on an empty spot; two clicks 60px apart; two clicks 250 ms apart.
  The log of what the page received (click, dblclick with time, place, detail) is kept for each step.
- keys: PILLS off with the mouse, then Tab until the hidden button has the focus (how many presses, its opacity and
  pointer-events then, a picture), then Enter. Once more with Space, once from a click on the title, and once with a
  real click on the button while it has the focus.
- touch: Chromium's touch emulation on the page and on the artifact's frame, then taps through CDP
  (Input.dispatchTouchEvent): PILLS off by a tap, one tap, a double tap on a key, a double tap on the title.
- pics: the window enlarged to 1100 x 1040 (clicks by script from here on): the message on Welcome and on R6 in
  English and on R9 in Spanish, and the button with the keyboard's focus in both languages.
- cover (not in the default): every row of the JUMP menu, with the pills off: a grid of points 30px apart over the
  phone screen, and how many of them are not on a control, which is where a double click counts ("cover" in look.json,
  the rows with the smallest share first). "Anywhere" has to be true on every screen: a screen that is one big button
  would leave only the keyboard.
look.json holds all of it; each step has "ok". The pictures are the viewer's whole window.
"""
import json, os, subprocess, sys, traceback
from playwright.sync_api import sync_playwright, TimeoutError as WaitTimeout

if len(sys.argv) < 3:
    sys.exit("usage: /usr/bin/python3 -I - <project folder> <out dir> [phases] < look_pills_back.py")
PROJECT, OUT = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2])
PHASES = (sys.argv[3] if len(sys.argv) > 3 else "facts,mouse,keys,touch,pics").split(",")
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
  const frame = () => document.querySelector('[data-lang]');
  const PILLS = { jump: 'Jump to a section of the flow', pills: 'Test pills: show or hide the yellow test controls on every screen', dev: 'Show developer overlay' };
  const pill = k => [...document.querySelectorAll('button[aria-label="' + PILLS[k] + '"]')].filter(vis)[0] || null;
  const CONTROL = 'button, a, input, select, textarea, label, [role="button"], [role="radio"], [role="option"], [role="checkbox"], [role="switch"], [contenteditable="true"]';
  const box = el => { const r = el.getBoundingClientRect(); return [r.left, r.top, r.width, r.height]; };
  const centre = el => { const r = el.getBoundingClientRect(); return [r.left + r.width / 2, r.top + r.height / 2]; };
  const name = e => e ? (e.tagName.toLowerCase() + (e.id ? '#' + e.id : '') + ' ' + (e.getAttribute('aria-label') || txt(e)).slice(0, 40)).trim() : null;
  window.__pb = { vis, txt, frame, pill, CONTROL, box, centre, name };
  if (!window.__pbLog) { window.__pbLog = [];
    ['click', 'dblclick', 'touchstart', 'touchend'].forEach(t => window.addEventListener(t, e => window.__pbLog.push(
      [t, Math.round(e.timeStamp), Math.round(e.clientX || 0), Math.round(e.clientY || 0), e.detail, e.isTrusted, name(e.target)]), true)); }
  return true; }"""

STATE = r"""() => { const L = window.__pb, b = document.querySelector('[data-pills-back]'), a = document.activeElement, pin = document.getElementById('pinNew');
  const toast = [...document.querySelectorAll('p, div, span')].filter(e => e.children.length === 0 && /^(Pills hidden|Píldoras ocultas)\./.test(e.textContent) && L.vis(e))[0];
  const log = window.__pbLog.splice(0);
  return { pills: !!L.pill('jump') && !!L.pill('dev'), toast: toast ? L.txt(toast) : null,
    back: b ? { text: L.txt(b), opacity: getComputedStyle(b).opacity, pointer: getComputedStyle(b).pointerEvents, focus: a === b, ring: b.matches(':focus-visible'),
      box: L.box(b).map(Math.round), frame: L.box(L.frame()).map(Math.round) } : null,
    menu: !!document.querySelector('[role="dialog"][aria-label="Jump to a section"]'), selected: String(getSelection()), pin: pin ? pin.value : null, active: L.name(a), log }; }"""

FACTS = r"""() => { const L = window.__pb, el = L.frame(), c = getComputedStyle(el), chain = [];
  for (let n = el; n; n = n.parentElement) chain.push({ tag: n.tagName.toLowerCase(), id: n.id || null, reactRoot: Object.keys(n).some(k => k.indexOf('__reactContainer') === 0) });
  const key = [...document.querySelectorAll('button')].filter(L.vis).find(b => L.txt(b) === '1'), k = key ? getComputedStyle(key) : null;
  const h = [...document.querySelectorAll('h1, h2')].filter(L.vis)[0], hc = h ? getComputedStyle(h) : null, b = document.querySelector('[data-pills-back]');
  return { frames: document.querySelectorAll('[data-lang]').length, frameBox: L.box(el).map(Math.round), chain,
    frame: { touch: c.touchAction, cursor: c.cursor, tap: c.webkitTapHighlightColor, select: c.userSelect },
    key: k ? { touch: k.touchAction, cursor: k.cursor, tap: k.webkitTapHighlightColor } : null,
    title: hc ? { cursor: hc.cursor, tap: hc.webkitTapHighlightColor, select: hc.userSelect } : null,
    back: b ? { text: L.txt(b), opacity: getComputedStyle(b).opacity, pointer: getComputedStyle(b).pointerEvents, cursor: getComputedStyle(b).cursor, display: getComputedStyle(b).display, tabIndex: b.tabIndex } : null,
    media: { hoverNone: matchMedia('(hover: none)').matches, coarse: matchMedia('(pointer: coarse)').matches, anyCoarse: matchMedia('(any-pointer: coarse)').matches },
    touchPoints: navigator.maxTouchPoints, viewport: (document.querySelector('meta[name="viewport"]') || {}).content || null, inner: [innerWidth, innerHeight] }; }"""

# a point of the frame, in the frame's own coordinates: the centre of the pill, of the title, of a key, or an empty spot
POINT = r"""what => { const L = window.__pb, F = L.frame(), fr = F.getBoundingClientRect();
  const out = (el, p) => ({ at: p || L.centre(el), frame: [fr.left, fr.top, fr.width, fr.height], on: L.name(document.elementFromPoint(...(p || L.centre(el)))) });
  if (what === 'pills') { const p = L.pill('pills'); return p ? out(p) : null; }
  if (what === 'title') { const h = [...document.querySelectorAll('h1, h2')].filter(L.vis)[0]; return h ? out(h) : null; }
  if (what.indexOf('key:') === 0) { const k = [...document.querySelectorAll('button')].filter(L.vis).find(b => L.txt(b) === what.slice(4)); return k ? out(k) : null; }
  if (what.indexOf('empty') === 0) { const max = +(what.split(':')[1] || 1e9);
    for (let y = fr.top + 150; y < Math.min(fr.bottom - 20, max); y += 12) for (let x = fr.left + 30; x < fr.right - 30; x += 20) {
      const e = document.elementFromPoint(x, y); if (!e || !F.contains(e) || e.closest(L.CONTROL)) continue;
      if ([...e.childNodes].some(n => n.nodeType === 3 && n.textContent.trim())) continue;
      const ok = [[-8, 0], [8, 0], [0, -8], [0, 8], [60, 0]].every(d => { const o = document.elementFromPoint(x + d[0], y + d[1]); return o && F.contains(o) && !o.closest(L.CONTROL); });
      if (ok) return out(e, [x, y]); }
    return null; }
  return null; }"""

serve = subprocess.Popen([COMMAND, "serve", os.path.abspath(TYPE_FILES), "--shell-dir", SHELL_DIR,
                          "--runtime-dir", RUNTIME_DIR, *EXTRA], stdout=subprocess.PIPE, text=True)
res = {"errors": [], "phases": PHASES}
try:
    line = serve.stdout.readline()
    if not line:
        sys.exit("serve did not start")
    ready = json.loads(line)
    with sync_playwright() as pw:
        browser = pw.chromium.connect_over_cdp(ready["cdp"])
        page = browser.contexts[0].new_page()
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
            f.evaluate("() => { const b = document.querySelector('[aria-label=\"Jump to a section of the flow\"]'); if (b) b.click(); }")
            page.wait_for_timeout(400)
            hit = f.evaluate(r"""row => { const d = document.querySelector('[role="dialog"][aria-label="Jump to a section"]');
                if (!d) return null;
                const bs = [...d.querySelectorAll('button')], re = new RegExp('^' + row + '(?![0-9])');
                const t = b => b.textContent.trim().replace(/\s+/g, ' ');
                const b = bs.find(x => re.test(t(x))); if (b) b.click();
                return b ? t(b).slice(0, 70) : null; }""", row)
            page.wait_for_timeout(1100)
            f.evaluate(settle)
            page.wait_for_timeout(300)
            f.evaluate(STATE)            # empties the log of what the page received
            return hit

        def script_click(f, what):
            return f.evaluate(r"""what => { const L = window.__pb;
                const b = what === 'pills' ? L.pill('pills') : [...document.querySelectorAll('button')].filter(L.vis).find(x => new RegExp(what).test(L.txt(x)));
                if (b) b.click(); return b ? L.txt(b) : null; }""", what)

        def where(f, what):
            """A point of the frame as the page's own coordinates, through the frame element's box as Playwright sees it."""
            p = f.evaluate(POINT, what)
            if not p:
                return None
            el = f.evaluate_handle("() => window.__pb.frame()").as_element()
            pb = el.bounding_box()
            fx, fy, fw, fh = p["frame"]
            sx, sy = pb["width"] / fw, pb["height"] / fh
            return {"x": pb["x"] + (p["at"][0] - fx) * sx, "y": pb["y"] + (p["at"][1] - fy) * sy, "on": p["on"],
                    "phone": [round((p["at"][0] - fx) * 390 / fw), round((p["at"][1] - fy) * 844 / fh)], "scale": round(sx, 3)}

        steps = []

        def step(f, phase, what, expect, extra=None):
            page.wait_for_timeout(180)
            s = f.evaluate(STATE)
            ok = all(s.get(k) == v for k, v in expect.items())
            rec = {"phase": phase, "step": what, "ok": ok, "expected": expect, "state": s}
            if extra:
                rec.update(extra)
            steps.append(rec)
            return s

        f = fresh()
        res["window"] = page.evaluate("() => [innerWidth, innerHeight]")
        # try to make the real window taller, so that real clicks reach the whole phone screen; if the browser refuses, "reach" stays as it is
        try:
            cdp = page.context.new_cdp_session(page)
            w = cdp.send("Browser.getWindowForTarget")
            cdp.send("Browser.setWindowBounds", {"windowId": w["windowId"], "bounds": {"width": 1200, "height": 1120}})
            page.wait_for_timeout(700)
            res["window_after"] = page.evaluate("() => [innerWidth, innerHeight]")
        except Exception as e:
            cdp = None
            res["window_after"] = "not resized: " + str(e)[:160]
        reach = page.evaluate("() => innerHeight") - 4
        res["reach"] = reach
        res["jump"] = jump(f, "R6")

        def can(p):
            return bool(p) and p["y"] < reach

        if "facts" in PHASES:
            try:
                fa = {"on": f.evaluate(FACTS)}
                script_click(f, "pills")
                page.wait_for_timeout(400)
                fa["off"] = f.evaluate(FACTS)
                b = f.evaluate("() => { const b = document.querySelector('[data-pills-back]'); if (!b) return null; const c = window.__pb.centre(b), e = document.elementFromPoint(c[0], c[1]); return { topmost: window.__pb.name(e), isButton: e === b }; }")
                fa["off"]["backHit"] = b
                page.wait_for_timeout(3600)
                # back on by script: two clicks on the frame element itself, as the handler would get them from a real double click
                f.evaluate("() => { const el = window.__pb.frame(); el.click(); el.click(); }")
                page.wait_for_timeout(400)
                fa["scripted_double_click_brings_back"] = f.evaluate(STATE)["pills"]
                res["facts"] = fa
            except Exception as e:
                res["facts"] = {"failed": str(e)[:400]}

        if "mouse" in PHASES:
            try:
                pts = {k: where(f, k) for k in ("pills", "title", "key:1")}
                res["points"] = pts
                if not can(pts["pills"]):
                    steps.append({"phase": "mouse", "step": "skipped: the PILLS pill is below what a real click reaches", "ok": False})
                else:
                    page.mouse.click(pts["pills"]["x"], pts["pills"]["y"])
                    s = step(f, "mouse", "real click on PILLS", {"pills": False})
                    steps[-1]["toast_shown"] = s["toast"]
                    page.wait_for_timeout(3500)
                    step(f, "mouse", "3.5 s later the message is gone", {"pills": False, "toast": None})
                    page.mouse.click(pts["title"]["x"], pts["title"]["y"])
                    step(f, "mouse", "one real click on the title", {"pills": False})
                    page.wait_for_timeout(900)
                    if can(pts["key:1"]):
                        page.mouse.dblclick(pts["key:1"]["x"], pts["key:1"]["y"])
                        step(f, "mouse", "real double click on the key 1", {"pills": False, "pin": "11"})
                        page.wait_for_timeout(900)
                    else:
                        steps.append({"phase": "mouse", "step": "skipped: the key 1 is below what a real click reaches", "ok": False})
                    page.mouse.dblclick(pts["title"]["x"], pts["title"]["y"])
                    step(f, "mouse", "real double click on the title", {"pills": True, "menu": False, "selected": "", "toast": None})
                    page.screenshot(path=OUT + "/mouse_back_r6.png")
                    # an empty spot
                    page.mouse.click(pts["pills"]["x"], pts["pills"]["y"])
                    step(f, "mouse", "real click on PILLS again", {"pills": False})
                    page.wait_for_timeout(600)
                    emp = where(f, "empty:%d" % 10**6)
                    res["points"]["empty"] = emp
                    if can(emp):
                        page.mouse.click(emp["x"], emp["y"])
                        page.wait_for_timeout(120)
                        page.mouse.click(emp["x"] + 60 * emp["scale"], emp["y"])
                        step(f, "mouse", "two real clicks 60px apart on an empty spot", {"pills": False})
                        page.wait_for_timeout(900)
                        page.mouse.click(emp["x"], emp["y"])
                        page.wait_for_timeout(750)
                        page.mouse.click(emp["x"], emp["y"])
                        step(f, "mouse", "two real clicks 0.75 s apart on an empty spot", {"pills": False})
                        page.wait_for_timeout(900)
                        page.mouse.click(emp["x"], emp["y"])
                        page.wait_for_timeout(250)
                        page.mouse.click(emp["x"] + 6, emp["y"] + 4)
                        step(f, "mouse", "two real clicks 0.25 s and a few px apart on an empty spot", {"pills": True, "menu": False})
                        page.mouse.click(pts["pills"]["x"], pts["pills"]["y"])
                        step(f, "mouse", "real click on PILLS a third time (no message this time)", {"pills": False, "toast": None})
                        page.mouse.dblclick(emp["x"], emp["y"])
                        step(f, "mouse", "real double click on an empty spot", {"pills": True, "menu": False, "selected": ""})
                    else:
                        steps.append({"phase": "mouse", "step": "skipped: no empty spot within reach", "ok": False})
            except Exception as e:
                steps.append({"phase": "mouse", "step": "failed", "ok": False, "error": str(e)[:400]})

        if "keys" in PHASES:
            try:
                for key in ("Enter", "Space"):
                    pts = {k: where(f, k) for k in ("pills", "title")}
                    if can(pts["pills"]):
                        page.mouse.click(pts["pills"]["x"], pts["pills"]["y"])
                    else:
                        script_click(f, "pills")
                    s = step(f, "keys", "PILLS off before " + key, {"pills": False})
                    steps[-1]["button_before_focus"] = s["back"]
                    presses, seen = 0, []
                    while presses < 60:
                        page.keyboard.press("Tab")
                        presses += 1
                        page.wait_for_timeout(60)
                        st = f.evaluate("() => { const a = document.activeElement, b = document.querySelector('[data-pills-back]'); return { on: a === b, name: window.__pb.name(a) }; }")
                        seen.append(st["name"])
                        if st["on"]:
                            break
                    s = step(f, "keys", "Tab until the button has the focus", {"pills": False}, {"presses": presses, "passed": seen[:-1][:12]})
                    steps[-1]["ok"] = bool(s["back"] and s["back"]["focus"] and s["back"]["opacity"] == "1" and s["back"]["ring"] and s["back"]["pointer"] == "auto")
                    page.screenshot(path=OUT + "/keys_focus_%s.png" % key.lower())
                    page.keyboard.press(key)
                    step(f, "keys", key + " on the button", {"pills": True, "menu": False})
                    page.wait_for_timeout(300)
                # and from a click in the middle of the screen: how many presses then
                pts = {k: where(f, k) for k in ("pills", "title")}
                if can(pts["pills"]):
                    page.mouse.click(pts["pills"]["x"], pts["pills"]["y"])
                    page.wait_for_timeout(300)
                    page.mouse.click(pts["title"]["x"], pts["title"]["y"])
                    presses = 0
                    while presses < 60:
                        page.keyboard.press("Tab")
                        presses += 1
                        page.wait_for_timeout(60)
                        if f.evaluate("() => document.activeElement === document.querySelector('[data-pills-back]')"):
                            break
                    step(f, "keys", "Tab from a click on the title", {"pills": False}, {"presses": presses})
                    page.keyboard.press("Enter")
                    step(f, "keys", "Enter", {"pills": True})
                    # the button takes a real click while it has the focus, and none before
                    pts = {k: where(f, k) for k in ("pills",)}
                    page.mouse.click(pts["pills"]["x"], pts["pills"]["y"])
                    page.wait_for_timeout(300)
                    el = f.evaluate_handle("() => document.querySelector('[data-pills-back]')").as_element()
                    bb = el.bounding_box()
                    page.mouse.click(bb["x"] + bb["width"] / 2, bb["y"] + bb["height"] / 2)
                    s = step(f, "keys", "one real click where the button is, without the focus", {"pills": False})
                    steps[-1]["went_to"] = [e[6] for e in s["log"] if e[0] == "click"][-1:]
                    page.wait_for_timeout(900)
                    presses = 0
                    while presses < 60:
                        page.keyboard.press("Tab")
                        presses += 1
                        page.wait_for_timeout(60)
                        if f.evaluate("() => document.activeElement === document.querySelector('[data-pills-back]')"):
                            break
                    page.mouse.click(bb["x"] + bb["width"] / 2, bb["y"] + bb["height"] / 2)
                    s = step(f, "keys", "one real click on the button while it has the focus", {"pills": True, "menu": False}, {"presses": presses})
                    steps[-1]["went_to"] = [e[6] for e in s["log"] if e[0] == "click"][-1:]
            except Exception as e:
                steps.append({"phase": "keys", "step": "failed", "ok": False, "error": str(e)[:400]})

        if "touch" in PHASES:
            try:
                if not cdp:
                    cdp = page.context.new_cdp_session(page)
                t = {}
                cdp.send("Emulation.setTouchEmulationEnabled", {"enabled": True, "maxTouchPoints": 5})
                try:
                    fcdp = page.context.new_cdp_session(f)
                    fcdp.send("Emulation.setTouchEmulationEnabled", {"enabled": True, "maxTouchPoints": 5})
                    t["frame_session"] = True
                except Exception as e:
                    t["frame_session"] = "none: " + str(e)[:120]
                page.wait_for_timeout(300)
                t["media"] = f.evaluate("() => ({ hoverNone: matchMedia('(hover: none)').matches, coarse: matchMedia('(pointer: coarse)').matches, touchPoints: navigator.maxTouchPoints })")
                res["touch"] = t

                def tap(p, dx=0, dy=0):
                    pt = {"x": round(p["x"] + dx), "y": round(p["y"] + dy)}
                    cdp.send("Input.dispatchTouchEvent", {"type": "touchStart", "touchPoints": [pt]})
                    page.wait_for_timeout(40)
                    cdp.send("Input.dispatchTouchEvent", {"type": "touchEnd", "touchPoints": []})

                pts = {k: where(f, k) for k in ("pills", "title", "key:1")}
                f.evaluate(STATE)
                tap(pts["pills"])
                s = step(f, "touch", "tap on PILLS", {"pills": False})
                if s["pills"]:
                    steps[-1]["note"] = "the tap sent no click: touch through CDP does not reach this frame, so touch stays unchecked here"
                else:
                    page.wait_for_timeout(3500)
                    tap(pts["title"])
                    step(f, "touch", "one tap on the title", {"pills": False})
                    page.wait_for_timeout(900)
                    tap(pts["key:1"])
                    page.wait_for_timeout(140)
                    tap(pts["key:1"])
                    step(f, "touch", "double tap on the key 1", {"pills": False})
                    steps[-1]["pin"] = steps[-1]["state"]["pin"]
                    page.wait_for_timeout(900)
                    tap(pts["title"])
                    page.wait_for_timeout(140)
                    tap(pts["title"], 3, 2)
                    step(f, "touch", "double tap on the title", {"pills": True, "menu": False})
                    page.screenshot(path=OUT + "/touch_back_r6.png")
                    t["facts_off"] = None
                    tap(pts["pills"])
                    page.wait_for_timeout(300)
                    t["facts_off"] = f.evaluate(FACTS)
                    tap(pts["title"])
                    page.wait_for_timeout(140)
                    tap(pts["title"])
                    step(f, "touch", "double tap on the title once more", {"pills": True})
                cdp.send("Emulation.setTouchEmulationEnabled", {"enabled": False})
            except Exception as e:
                steps.append({"phase": "touch", "step": "failed", "ok": False, "error": str(e)[:400]})

        if "pics" in PHASES:
            try:
                page.set_viewport_size({"width": 1100, "height": 1040})
                f = fresh()
                script_click(f, "pills")
                page.wait_for_timeout(500)
                step(f, "pics", "Welcome, English: PILLS off by script", {"pills": False})
                page.screenshot(path=OUT + "/pics_w_off_en.png")
                page.wait_for_timeout(3400)
                page.keyboard.press("Tab")
                n = 1
                while n < 60 and not f.evaluate("() => document.activeElement === document.querySelector('[data-pills-back]')"):
                    page.keyboard.press("Tab")
                    n += 1
                step(f, "pics", "Welcome, English: Tab to the button", {"pills": False}, {"presses": n})
                page.screenshot(path=OUT + "/pics_w_button_en.png")
                page.keyboard.press("Enter")
                step(f, "pics", "Welcome, English: Enter", {"pills": True})
                jump(f, "R6")
                script_click(f, "pills")
                page.wait_for_timeout(500)
                page.screenshot(path=OUT + "/pics_r6_off_en.png")
                page.wait_for_timeout(3400)
                page.keyboard.press("Tab")
                n = 1
                while n < 60 and not f.evaluate("() => document.activeElement === document.querySelector('[data-pills-back]')"):
                    page.keyboard.press("Tab")
                    n += 1
                step(f, "pics", "R6, English: Tab to the button", {"pills": False}, {"presses": n})
                page.screenshot(path=OUT + "/pics_r6_button_en.png")
                f.evaluate("() => { const el = window.__pb.frame(); el.click(); el.click(); }")
                step(f, "pics", "R6, English: two scripted clicks on the frame", {"pills": True})
                f = fresh()
                script_click(f, "^ES$")
                page.wait_for_timeout(900)
                f.evaluate(settle)
                page.wait_for_timeout(500)
                jump(f, "R9")
                script_click(f, "pills")
                page.wait_for_timeout(500)
                step(f, "pics", "R9, Spanish: PILLS off by script", {"pills": False})
                page.screenshot(path=OUT + "/pics_r9_off_es.png")
                page.wait_for_timeout(3400)
                page.keyboard.press("Tab")
                n = 1
                while n < 60 and not f.evaluate("() => document.activeElement === document.querySelector('[data-pills-back]')"):
                    page.keyboard.press("Tab")
                    n += 1
                step(f, "pics", "R9, Spanish: Tab to the button", {"pills": False}, {"presses": n})
                page.screenshot(path=OUT + "/pics_r9_button_es.png")
                page.keyboard.press("Enter")
                step(f, "pics", "R9, Spanish: Enter", {"pills": True})
            except Exception as e:
                steps.append({"phase": "pics", "step": "failed", "ok": False, "error": str(e)[:400]})

        if "cover" in PHASES:
            try:
                f = fresh()
                f.evaluate("() => { const b = document.querySelector('[aria-label=\"Jump to a section of the flow\"]'); if (b) b.click(); }")
                page.wait_for_timeout(400)
                rows = f.evaluate(r"""() => { const d = document.querySelector('[role="dialog"][aria-label="Jump to a section"]');
                    const out = [...d.querySelectorAll('button')].map(b => (/^([A-Z]+[0-9]+) ·/.exec(b.textContent.trim()) || [])[1]).filter(Boolean);
                    const x = d.querySelector('button[aria-label="Close the jump menu"]'); if (x) x.click(); return out; }""")
                page.wait_for_timeout(300)
                cover = []
                for row in rows:
                    hit = jump(f, row)
                    script_click(f, "pills")
                    page.wait_for_timeout(250)
                    c = f.evaluate(r"""() => { const L = window.__pb, F = L.frame(), fr = F.getBoundingClientRect(); let n = 0, free = 0, off = !L.pill('jump');
                        for (let y = fr.top + 15; y < fr.bottom; y += 30) for (let x = fr.left + 15; x < fr.right; x += 30) {
                          n++; const e = document.elementFromPoint(x, y); if (e && F.contains(e) && !e.closest(L.CONTROL)) free++; }
                        const h = [...document.querySelectorAll('h1, h2')].filter(L.vis)[0];
                        return { points: n, free, off, title: h ? L.txt(h).slice(0, 40) : null }; }""")
                    f.evaluate("() => { const el = window.__pb.frame(); el.click(); el.click(); }")
                    page.wait_for_timeout(200)
                    c["row"], c["back"] = row, f.evaluate("() => !!window.__pb.pill('jump')")
                    c["share"] = round(c["free"] / c["points"], 2)
                    cover.append(c)
                res["cover"] = sorted(cover, key=lambda c: c["share"])
                bad = [c["row"] for c in cover if not c["off"] or not c["back"]]
                steps.append({"phase": "cover", "step": "%d rows: the pills went and came back on every row" % len(cover), "ok": not bad and len(cover) >= 40, "rows_that_failed": bad,
                              "smallest_share": res["cover"][0] if cover else None})
            except Exception as e:
                steps.append({"phase": "cover", "step": "failed", "ok": False, "error": str(e)[:400]})

        res["steps"] = steps
        with open(OUT + "/look.json", "w") as fh:
            json.dump(res, fh, indent=1, ensure_ascii=False)
        print(json.dumps({"errors": len(res["errors"]), "window": res.get("window"), "window_after": res.get("window_after"), "reach": res.get("reach"),
                          "steps": len(steps), "not_ok": [s["phase"] + ": " + s["step"] for s in steps if not s.get("ok")]}, ensure_ascii=False))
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
