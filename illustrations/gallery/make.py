#!/usr/bin/env python3
"""The gallery "Chivo illustrated screens": makes its files from the two prototypes as they are built.

Artifact 81db7435-94cf-412c-831c-b04a8328f2c5, https://claude.ai/artifact/H33qVpvF23sMt7HvGpcwcx (public).
One screen for every drawing, in English and Spanish, in two groups: the pre-KYC prototype (the master, `main`) and
the post-KYC prototype (the standalone, branch `postkyc`), plus Welcome with its opening as a clip.
It is pictures, so it does not follow the prototypes by itself: run this after a build that changes a drawing,
a screen that carries one, or Welcome. README.md beside this file has the steps around it.

    python3 illustrations/gallery/make.py <empty work folder>

It reads, and changes nothing in:
  MAIN  the clone of `main`, built            (default /home/claude/chivo-prototype-pipeline; env CHIVO_MAIN)
  PK    a worktree of `postkyc` with outpk_rig (default /home/claude/pk; env CHIVO_PK)
and writes into the work folder: the two renderers and the film tool (the repository's own, plus the phone's
status bar), the pictures, the clips, and `site/`, the 41 files of the artifact, with `site_manifest.json`.
The page itself is index.html beside this file: its list `F` names the screens, the builds and the two headings.
"""
import os, sys, json, hashlib, subprocess, shutil

HERE = os.path.dirname(os.path.abspath(__file__))
MAIN = os.environ.get('CHIVO_MAIN', '/home/claude/chivo-prototype-pipeline')
PK = os.environ.get('CHIVO_PK', '/home/claude/pk')

# ---- the screens: (file name, JUMP row, English steps, Spanish steps, wait in ms, pills) ----------------------------
# One screen for every drawing of a prototype. To check the list: `node scan.js <boards> <suite folder>` prints every
# JUMP row and state that shows a drawing (data-illus), for example `node scan.js $MAIN/prototype/out $MAIN/suite`.
MASTER = [
    ('welcome', 'W', ['PILLS: ON', 9000], ['PÍLDORAS: SÍ', 9000], 0, None),      # the pills hidden, the opening over
    ('r1', 'R1', None, None, 1500, None),                                         # identity-check
    ('r2', 'R2', None, None, 1500, None),                                         # phone
    ('r3', 'R3', None, None, 1500, None),                                         # accounts
    ('r11-unavailable', 'R11', ['SDK: OK', 3000], ['SDK: OK', 3000], 0, None),    # error (the umbrella)
    ('r14-verified', 'R14', ['Not Now', 500], ['Ahora no', 500], 9000, None),     # identity-verified
    ('r18', 'R18', None, None, 1500, None),                                       # centro-historico since build 876
    ('r20-submitting', 'R20', None, None, 0, None),                               # submitting (the torogoz)
    ('r20-ready', 'R20', None, None, 9000, None),                                 # account-ready (the toast)
    ('l5', 'L5', None, None, 1500, None),                                         # biometric
    ('l15', 'L15', None, None, 1500, None),                                       # izote
    ('p6', 'P6', None, None, 1500, None),                                         # pin-reset
    ('c5', 'C5', None, None, 1500, None),                                         # phone-number-updated
]
POSTKYC = [
    ('pk-l7', 'L7', None, None, 1500, ('ROWS: 0', 'FILAS: 0')),                   # maquilishuat, while there are no transactions
    ('pk-a2', 'A2', None, None, 1500, None),                                      # centro-historico
    ('pk-a4', 'A4', None, None, 1500, None),                                      # palm
    ('pk-a5', 'A5', None, None, 1500, None),                                      # izalco
    ('pk-a9', 'A9', None, None, 1500, None),                                      # surfer
    ('pk-a10', 'A10', None, None, 1500, None),                                    # torogoz
]

def shots(rows):
    out = []
    for name, i, en, es, wait, pills in rows:
        for l in ('en', 'es'):
            d = dict(id=i, lang=l, name=name + '_' + l, measure=['h1', 'h2'])
            st = en if l == 'en' else es
            if st: d['steps'] = st
            if pills: d['pills'] = [pills[0] if l == 'en' else pills[1]]
            if wait: d['wait'] = wait
            out.append(d)
    return out

# ---- the phone's status bar, drawn over the top 44px of every picture ----------------------------------------------
SVG = r'''      const d = document.createElement('div'); d.style.cssText = 'position:fixed;left:0;top:0;width:390px;height:44px;z-index:99999;pointer-events:none';
      d.innerHTML = '<svg width="390" height="44" viewBox="0 0 390 44" fill="#fff"><text x="30" y="29" font-family="Articulat CF, ArticulatCF, Inter, Arial" font-size="16" font-weight="600">9:41</text>' +
        '<g transform="translate(291 17)"><rect x="0" y="8" width="3.2" height="4" rx=".9"/><rect x="4.9" y="5.6" width="3.2" height="6.4" rx=".9"/><rect x="9.8" y="2.9" width="3.2" height="9.1" rx=".9"/><rect x="14.7" y="0" width="3.2" height="12" rx=".9"/></g>' +
        '<g transform="translate(323.5 29)" fill="none" stroke="#fff" stroke-width="2.1"><path d="M-7.4 -7.4A10.5 10.5 0 0 1 7.4 -7.4"/><path d="M-4.4 -4.4A6.2 6.2 0 0 1 4.4 -4.4"/><path d="M0 0L-2.1 -2.1A3 3 0 0 1 2.1 -2.1Z" fill="#fff" stroke="none"/></g>' +
        '<g transform="translate(338 16.5)"><rect x=".5" y=".5" width="23" height="12" rx="3.8" fill="none" stroke="#fff" stroke-opacity=".45"/><rect x="2.2" y="2.2" width="19.6" height="8.6" rx="2.3"/><path d="M25 4.6v3.8a2.1 2.1 0 0 0 0-3.8z" fill-opacity=".5"/></g></svg>';
      document.body.appendChild(d);'''
# Since build 875 Welcome's top row (the language switch, Point of Sale) reads the status bar's height from --st, which is 0 in the
# prototype's own frame: it gets the bar's 38px, and the script stops if the two controls did not move by exactly that.
HOME = r'''const S = 38; const g = document.querySelector('[role=group][data-splash=fade]'), b = [...document.querySelectorAll('button')].find(x => /^(Point of Sale|Punto de venta)$/.test(x.textContent.trim())); const y0 = [g, b].map(e => e.getBoundingClientRect().top);
        document.documentElement.style.setProperty('--st', S + 'px'); const y1 = [g, b].map(e => e.getBoundingClientRect().top); if (y1[0] - y0[0] !== S || y1[1] - y0[1] !== S) throw new Error('Welcome top row did not move by ' + S + ': ' + y0 + ' -> ' + y1);'''
BAR = '    await p.evaluate(home => {\n      if (home) { ' + HOME + ' }\n' + SVG + ' }, s.id === \'W\');\n'
SHOT = "    const file = path.join(outdir, s.name + '.png'); await p.screenshot({ path: file });"

def renderer(src, dst, repl):
    """The repository's render.js with the status bar added before the picture is taken; nothing else changes."""
    t = open(src, encoding='utf-8').read()
    assert t.count(SHOT) == 1, 'render.js: the screenshot line was not found once in ' + src
    t = t.replace(SHOT, BAR + SHOT)
    for a, b in repl:
        assert a in t, (src, a)
        t = t.replace(a, b)
    open(dst, 'w', encoding='utf-8').write(t)

def film_tool(dst):
    """prototype/splash26/rn_tools/film.js with the status bar, Welcome's top row under it, the prototype's own controls hidden, 180 frames (3 s)."""
    t = open(MAIN + '/prototype/splash26/rn_tools/film.js', encoding='utf-8').read()
    a = "  await p.evaluate(() => { document.querySelector('canvas').style.display = 'none'; }); await p.screenshot({ path: path.join(outdir, 'rest.png') });"
    assert t.count(a) == 1, 'film.js: the line of the resting picture was not found once'
    add = ('  await p.evaluate(() => {\n      ' + HOME + '\n' + SVG + ' });\n'
           "  const left = await p.evaluate(() => { document.querySelectorAll('[data-tip]').forEach(x => x.style.display = 'none');\n"
           "    [...document.querySelectorAll('div,button')].filter(x => /^(JUMP|IR A|PILLS|PÍLDORAS|DEV)/.test(x.textContent.trim()) && x.textContent.trim().length < 40).forEach(x => x.style.display = 'none');\n"
           "    return [...document.querySelectorAll('button, a, p, span')].filter(x => x.offsetParent !== null && getComputedStyle(x).visibility !== 'hidden' && !x.children.length && x.textContent.trim()).map(x => x.textContent.trim().slice(0, 40)); });\n"
           "  console.log('TEXT ON SCREEN: ' + left.join(' | '));\n")
    t = t.replace(a, add + a)
    b = "const N = mode === 'art' ? 150 : 210; // art: 2.5 s; reference: 3.5 s"
    assert t.count(b) == 1, 'film.js: the frame count was not found once'
    t = t.replace(b, "const N = 180; // the gallery's clip: 3 s, the opening (2.7 s) and a short hold")
    open(dst, 'w', encoding='utf-8').write(t)

def run(cmd, env=None, log=None):
    e = dict(os.environ); e['NODE_PATH'] = subprocess.check_output(['npm', 'root', '-g'], text=True).strip(); e.update(env or {})
    r = subprocess.run(cmd, env=e, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    if log: open(log, 'w', encoding='utf-8').write(r.stdout)
    if r.returncode: sys.exit('FAILED: ' + ' '.join(cmd) + '\n' + r.stdout[-3000:])
    return r.stdout

def main():
    if len(sys.argv) != 2: sys.exit(__doc__)
    W = os.path.abspath(sys.argv[1]); os.makedirs(W, exist_ok=True); os.chdir(W)
    for need in (MAIN + '/prototype/out/Main.dc.html', PK + '/prototype/outpk_rig/Main.dc.html', PK + '/suite/node_modules'):
        if not os.path.exists(need): sys.exit('missing: ' + need + '\nREADME.md beside this script says how to get both prototypes built.')
    from PIL import Image
    # 1. shot lists
    json.dump(shots(MASTER), open('shots_m.json', 'w'), ensure_ascii=False, indent=0)
    json.dump(shots(POSTKYC), open('shots_pk.json', 'w'), ensure_ascii=False, indent=0)
    # 2. the renderers: each prototype is drawn by its own branch's render.js, from its own branch's files
    renderer(MAIN + '/prototype/render.js', 'render_bar_m.js', [])
    renderer(PK + '/prototype/render.js', 'render_bar_pk.js', [
        ("require('/home/claude/suite/ex.js')", "require('" + PK + "/suite/ex.js')"), ("require('/home/claude/suite/rt.js')", "require('" + PK + "/suite/rt.js')"),
        ("'/home/claude/b793/splash26/", "'" + PK + "/prototype/splash26/"), ("'/home/claude/fonts_in/", "'" + PK + "/other/fonts_in/"),
        ("'/home/claude/figdesign/", "'" + PK + "/other/figdesign/"), ("'/home/claude/halftone/prod/", "'" + PK + "/illustrations/masters/"),
        ("__dirname + '/pk/illus/", "'" + PK + "/prototype/pk/illus/")])
    film_tool('film_bar.js')
    # 3. the pictures
    for d in ('m', 'pk', 'f_en', 'f_es', 'site'): shutil.rmtree(d, ignore_errors=True)
    run(['node', 'render_bar_m.js', 'shots_m.json', 'm'], {'CHIVO_SRC': MAIN + '/prototype/out'}, 'm.log')
    run(['node', 'render_bar_pk.js', 'shots_pk.json', 'pk'], {'CHIVO_SRC': PK + '/prototype/outpk_rig'}, 'pk.log')
    bad = []
    for d, rows in (('m', MASTER), ('pk', POSTKYC)):
        idx = {x['name']: x for x in json.load(open(d + '/index.json'))}
        for name, i, *_ in rows:
            for l in ('en', 'es'):
                x = idx[name + '_' + l]; n = len(x['illus'])
                if x['errors'] or n != (0 if i == 'W' else 1): bad.append('%s_%s: %d drawings, errors %s' % (name, l, n, x['errors']))
                else: print('%-22s %-10s %s' % (name + '_' + l, x['where'], ', '.join('%s %dx%d' % (k['illus'], k['w'], k['h']) for k in x['illus']) or 'no drawing (Welcome)'))
    if bad: sys.exit('A screen does not show exactly one drawing:\n' + '\n'.join(bad))
    # 4. the opening of Welcome, 60 frames a second, and the two clips
    os.makedirs('site/img'); os.makedirs('site/video')
    for l in ('en', 'es'):
        out = run(['node', 'film_bar.js', 'f_' + l, l, '2'], log='f_' + l + '.log')
        print([x for x in out.split('\n') if x.startswith('TEXT ON SCREEN')][0])
        run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', '60', '-i', 'f_%s/f_%%04d.png' % l, '-c:v', 'libx264', '-profile:v', 'high', '-pix_fmt', 'yuv420p', '-crf', '16', '-preset', 'slow', '-movflags', '+faststart', 'site/video/welcome_%s.mp4' % l])
        # the picture of Welcome must be the film tool's resting picture: the still under the clip and the clip's end are one screen
        a, b = Image.open('f_%s/rest.png' % l).convert('RGB'), Image.open('m/welcome_%s.png' % l).convert('RGB')
        if a.tobytes() != b.tobytes(): sys.exit('Welcome (%s): the film tool and the renderer draw the resting screen differently' % l)
    # 5. the site: every picture as WebP (quality 90), the page beside this script, and a manifest to compare with the artifact's list_files
    for d, rows in (('m', MASTER), ('pk', POSTKYC)):
        for name, *_ in rows:
            for l in ('en', 'es'):
                im = Image.open('%s/%s_%s.png' % (d, name, l)).convert('RGB'); assert im.size == (780, 1688), (name, l, im.size)
                im.save('site/img/%s_%s.webp' % (name, l), 'WEBP', quality=90, method=6)
    shutil.copy(HERE + '/index.html', 'site/index.html')
    page = open('site/index.html', encoding='utf-8').read()
    for name, *_ in MASTER + POSTKYC:
        if "['%s'," % name not in page: sys.exit('index.html does not list the screen ' + name)
    files = sorted(os.path.relpath(os.path.join(d, f), 'site') for d, _, fs in os.walk('site') for f in fs)
    man = {f: [os.path.getsize('site/' + f), hashlib.sha256(open('site/' + f, 'rb').read()).hexdigest()] for f in files}
    json.dump(man, open('site_manifest.json', 'w'), indent=0)
    print('%d files in %s/site, %d bytes; sizes and sha256 in site_manifest.json' % (len(files), W, sum(v[0] for v in man.values())))

if __name__ == '__main__':
    main()
