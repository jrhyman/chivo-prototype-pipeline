"""The PIN screens in the real viewer: empty, after wrong PINs, locked, and the way out of the lock.

For a build that changes what a PIN screen shows or does (PinEnter: L4 and L10; Unlock: L6 and L11). No JUMP row opens
the wrong-PIN or the locked state, and render.js reaches them only by setting the board's state, so this enters the PINs
the way a person does. Run it on the previous build's boards and on the new ones, then compare the pictures with
look_compare.py and the values in look.json. First used for build 861 (the locked PIN shows Reset Your PIN), after its
release.

Same set-up, environment and project folder as look_viewer.py (EMU_COMMAND, EMU_SHELL_DIR, EMU_RUNTIME_DIR,
EMU_TYPE_FILES, EMU_CONTRACT, optional EMU_UPLOADS: see the top of that file):

  /usr/bin/python3 -I - <project folder> <out dir> [rows] < prototype/splash26/look_pin.py

rows: JUMP rows with a language, comma-separated; default "L4:en,L6:en,L10:en,L11:en,L4:es,L6:es".
For each row it jumps there (<row>_<lang>_0_empty.png), enters 000000 five times (_1_wrong.png after the 1st wrong PIN,
_4_wrong.png after the 4th, _5_locked.png after the 5th, which locks the PIN) and takes the way out of the lock: Reset
Your PIN if that button is there, else Forgot Your PIN? (_6_after.png). look.json holds what was on the screen each
time, in the phone's own coordinates (390 x 844): how many digit keys, the boxes of the keypad, of the link, of the Reset
Your PIN button with its colours and of Log Out, the red line, the bar title, and after the way out the bar title and the
main button of the screen it opened.

Compare two runs:  python3 prototype/splash26/look_compare.py <run of the previous build> <run of the new build>
Every picture of a state the build did not change must show 0 everywhere. The "build line" that script sets apart is
ordinary screen here (the PIN screens have no build line), so its count must be 0 too.

Things to know:
- Every click is made by script, as in look_viewer.py. Pictures are the viewer's whole window, 1100 x 1040; the phone
  screen is (355, 122) to (745, 966). The yellow test pills are on; since build 866 their row is at the top of these screens.
- The testing guide shows on the first load of a run only. A second load (the script loads again to change the
  language) opens straight on Welcome.
- The viewer puts a bound text into a span of its own, so a button is found as the closest button around its text. It
  keeps no sc-if element in the page: what an sc-if holds is in the page or it is not.
- A PIN takes 0.8 s to be checked (CHECK_MS in the boards); the script waits 1.5 s after the sixth digit.
- An uploaded picture that the skill's set-up did not fetch shows as a broken image (at build 861 the drawing of First
  Let's Verify Your Identity, on the previous build's boards as well). That is the set-up, not the build: the error
  lines in look.json end with the file's address, and two builds must name the same files.
"""
import json, os, subprocess, sys, traceback
from playwright.sync_api import sync_playwright, TimeoutError as WaitTimeout

if len(sys.argv) < 3:
    sys.exit("usage: /usr/bin/python3 -I - <project folder> <out dir> [rows] < look_pin.py")
PROJECT, OUT = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2])
ROWS = [r.split(":") for r in (sys.argv[3] if len(sys.argv) > 3 else "L4:en,L6:en,L10:en,L11:en,L4:es,L6:es").split(",")]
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
  const key = d => [...document.querySelectorAll('button')].filter(b => vis(b) && (txt(b) === d || b.getAttribute('aria-label') === d));
  const root = el => { let e = el; while (e) { const r = e.getBoundingClientRect();
    if (Math.abs(r.width - 390) < 1 && Math.abs(r.height - 844) < 1) return e; e = e.parentElement; } return null; };
  const rel = el => { const R = root(el), r = el.getBoundingClientRect(), o = R ? R.getBoundingClientRect() : { left: 0, top: 0 };
    const f = v => Math.round(v * 10) / 10; return [f(r.left - o.left), f(r.top - o.top), f(r.width), f(r.height)]; };
  window.__look = { vis, txt, key, root, rel };
  return true; }"""

SNAP = r"""() => {
  const L = window.__look, q = s => [...document.querySelectorAll(s)].filter(L.vis);
  const leaf = re => q('button, a, p, h1, h2, h3, span, div').filter(e => re.test(L.txt(e)) && ![...e.children].some(c => re.test(L.txt(c))));
  const out = {};
  const digits = ['1','2','3','4','5','6','7','8','9','0'];
  out.keys = digits.reduce((n, d) => n + L.key(d).length, 0);
  const k1 = L.key('1')[0], k0 = L.key('0')[0];
  if (k1) { out.key1 = L.rel(k1); let g = k1.parentElement; while (g && getComputedStyle(g).display !== 'grid') g = g.parentElement;
    if (g) { out.grid = L.rel(g); out.gridParent = g.parentElement.tagName.toLowerCase() + ':' + getComputedStyle(g.parentElement).display; } }
  if (k0) out.key0 = L.rel(k0);
  // the viewer puts a bound text into a span of its own, so the button is the closest one around the text
  const btn = re => [...new Set(leaf(re).map(e => e.closest('button')).filter(Boolean))];
  const forgot = btn(/^(Forgot Your PIN\?|¿Olvidaste tu PIN\?)$/);
  out.forgot = forgot.map(e => ({ tag: e.tagName.toLowerCase(), box: L.rel(e), deco: getComputedStyle(e).textDecorationLine,
    parent: e.parentElement.tagName.toLowerCase() + ':' + getComputedStyle(e.parentElement).display }));
  const reset = btn(/^(Reset Your PIN|Restablece tu PIN)$/);
  out.reset = reset.map(e => { const c = getComputedStyle(e); return { text: L.txt(e), box: L.rel(e), bg: c.backgroundColor, color: c.color,
    size: c.fontSize, weight: c.fontWeight, radius: c.borderRadius, pos: c.position, primary: e.getAttribute('data-btn'),
    parent: e.parentElement.tagName.toLowerCase() + ':' + getComputedStyle(e.parentElement).display }; });
  out.logout = btn(/(Log Out|Cerrar sesión)$/).map(e => ({ text: L.txt(e), box: L.rel(e) }));
  out.h1 = q('h1').map(e => L.txt(e) + ' @' + L.rel(e).slice(0, 2).join(','));
  out.msg = leaf(/(Too many attempts|Demasiados intentos|Incorrect PIN|PIN incorrecto|attempt|intento|Checking|Verificando)/i)
    .filter(e => e.tagName !== 'BUTTON').slice(0, 3).map(e => ({ text: L.txt(e).slice(0, 90), box: L.rel(e), color: getComputedStyle(e).color }));
  const sc = [...document.querySelectorAll('sc-if')];
  out.scIf = sc.length ? { n: sc.length, display: [...new Set(sc.map(e => getComputedStyle(e).display))] } : 0;
  const anyRoot = L.root(k1 || reset[0] || forgot[0] || document.querySelector('h1') || document.body);
  out.root = anyRoot ? (() => { const r = anyRoot.getBoundingClientRect(); return [Math.round(r.left), Math.round(r.top), Math.round(r.width), Math.round(r.height)]; })() : null;
  return out; }"""

serve = subprocess.Popen([COMMAND, "serve", os.path.abspath(TYPE_FILES), "--shell-dir", SHELL_DIR,
                          "--runtime-dir", RUNTIME_DIR, *EXTRA], stdout=subprocess.PIPE, text=True)
res = {"errors": [], "steps": [], "rows": {}}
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

        def fresh():
            page.goto(ready["shellUrl"])
            try:
                page.wait_for_function(
                    "() => (window.__frameEmulator?.diag()?.marks ?? []).some(m => m.ev === 'ready')", timeout=15000)
                page.wait_for_function("() => !document.getElementById('loading')", timeout=1500)
            except WaitTimeout:
                pass
            page.wait_for_timeout(2500)
            # the guide shows on the first load only: a second load of the same run opens straight on Welcome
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
            f.evaluate("() => document.getAnimations().forEach(x => { try { x.finish(); } catch (e) {} })")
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
            f.evaluate("() => document.getAnimations().forEach(x => { try { x.finish(); } catch (e) {} })")
            page.wait_for_timeout(300)
            return {"pill": opened, **hit}

        def zeros(f):
            n = 0
            for _ in range(6):
                n += f.evaluate("() => { const b = window.__look.key('0'); if (b[0]) b[0].click(); return b.length ? 1 : 0; }")
                page.wait_for_timeout(70)
            page.wait_for_timeout(1500)
            return n

        lang_now, f = None, None
        for row, lang in ROWS:
            tag = "%s_%s" % (row, lang)
            r = res["rows"][tag] = {}
            try:
                if lang != lang_now:
                    f = fresh()
                    if lang == "es":
                        r["es_clicked"] = f.evaluate("() => { const b = window.__look.key('ES'); if (b[0]) b[0].click(); return b.length; }")
                        page.wait_for_timeout(900)
                        f.evaluate("() => document.getAnimations().forEach(x => { try { x.finish(); } catch (e) {} })")
                        page.wait_for_timeout(500)
                    lang_now = lang
                r["jump"] = jump(f, row)
                page.screenshot(path="%s/%s_0_empty.png" % (OUT, tag))
                r["empty"] = f.evaluate(SNAP)
                for i in range(1, 6):
                    pressed = zeros(f)
                    if pressed != 6:
                        r["pressed_%d" % i] = pressed
                    if i in (1, 4):
                        page.screenshot(path="%s/%s_%d_wrong.png" % (OUT, tag, i))
                        r["wrong%d" % i] = f.evaluate(SNAP)
                page.screenshot(path="%s/%s_5_locked.png" % (OUT, tag))
                r["locked"] = f.evaluate(SNAP)
                # a key press on a locked PIN must do nothing: there is no key to press in 861, a dead one in 860
                r["way_out"] = f.evaluate(r"""() => { const L = window.__look;
                    const all = [...document.querySelectorAll('button')].filter(L.vis);
                    const b = all.find(x => /^(Reset Your PIN|Restablece tu PIN)$/.test(L.txt(x)))
                           || all.find(x => /^(Forgot Your PIN\?|¿Olvidaste tu PIN\?)$/.test(L.txt(x)));
                    if (b) b.click(); return b ? L.txt(b) : null; }""")
                page.wait_for_timeout(1200)
                f.evaluate("() => document.getAnimations().forEach(x => { try { x.finish(); } catch (e) {} })")
                page.wait_for_timeout(300)
                page.screenshot(path="%s/%s_6_after.png" % (OUT, tag))
                r["after"] = f.evaluate("""() => { const L = window.__look, q = s => [...document.querySelectorAll(s)].filter(L.vis);
                    return { h1: q('h1').map(L.txt), keys: ['1','2','3','4','5','6','7','8','9','0'].reduce((n, d) => n + L.key(d).length, 0),
                             buttons: q('button[data-btn="primary"]').map(L.txt).slice(0, 4) }; }""")
            except SystemExit:
                raise
            except Exception as e:
                r["failed"] = str(e)[:300]
                lang_now = None
        with open(OUT + "/look.json", "w") as fh:
            json.dump(res, fh, indent=1, ensure_ascii=False)
        print(json.dumps({"errors": res["errors"][:8], "rows": list(res["rows"])}, ensure_ascii=False))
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
