# Compare how two engines lay out the same screens (build 872, Dec 30, 2026).
#
#   sh engines.sh chromium out /abs/run_chromium      every screen, tray and state with the pills hidden, in Chromium
#   sh engines.sh webkit   out /abs/run_webkit        the same in Safari's engine (WebKit)
#   python3 engines.py /abs/run_chromium /abs/run_webkit
#
# Each run is a folder of shot lists made by render.js with CHIVO_RECTS=1: index.json then holds, for every shot, the box of
# every element that has text of its own or is a picture, a drawing or a control, the number of lines its text takes, the
# word each line starts with and how many words the last line holds. The page is the same HTML in both engines, so the two
# lists pair up element by element. Reported: a box that moved or changed size by more than 1px (2px for the width of a
# text), a text that takes another number of lines, texts that keep their number of lines but break at other words, and
# last lines of one word (headings and hidden labels aside). SHOW=<n> prints n examples, WHERE=<n> names n elements.
#
# What it cannot see: colours, shadows and blur (look at the pictures), and anything a real phone does on its own
# (touch gestures, the on-screen keyboard, text size settings). Playwright's WebKit for Linux accepts backdrop-filter and
# does not draw it, so the glass of Welcome's tray looks unblurred there; an iPhone draws it.
# To see the screens as a Safari that does not know text-wrap: pretty draws them (iOS 18 and earlier), render with
#   CHIVO_CSS='*:not(h1):not(h2):not(h3):not([style*="text-wrap"]){text-wrap:wrap !important}'
import sys, os, re, json, collections
mask = lambda s: re.sub(r'\d', '#', (s or '').replace('\u00a0', ' '))   # a random SMS code differs between two runs of one engine too, and the no-widows helper of build 873 puts a no-break space between two words
A, B = sys.argv[1], sys.argv[2]
folders = sys.argv[3].split(',') if len(sys.argv) > 3 else sorted(d for d in os.listdir(A) if os.path.isdir(os.path.join(A, d)))
TOL = 1.0      # px: a box that moves or grows by more than this is reported
shots = same = 0; kinds = collections.Counter(); report = []; breaks = []; lone = {A: [], B: []}
for f in folders:
    ia = {x['name']: x for x in json.load(open(os.path.join(A, f, 'index.json')))}
    ib = {x['name']: x for x in json.load(open(os.path.join(B, f, 'index.json')))}
    assert list(ia) == list(ib), ('the two runs do not hold the same shots', f)
    for name in ia:
        shots += 1; ra, rb = ia[name].get('rects'), ib[name].get('rects'); notes = []
        if ra is None or rb is None: raise SystemExit('no boxes in %s/%s: render with CHIVO_RECTS=1' % (f, name))
        ra, rb = [p for p in ra if p['g'] not in ('style', 'script')], [p for p in rb if p['g'] not in ('style', 'script')]   # rules added with CHIVO_CSS are an element too
        if len(ra) != len(rb) or any((p['g'], mask(p['s'])) != (q['g'], mask(q['s'])) for p, q in zip(ra, rb)):
            notes.append(('structure', 'the two engines do not hold the same elements (%d and %d)' % (len(ra), len(rb))))
        else:
            for p, q in zip(ra, rb):
                what = '<%s> %s' % (p['g'], p['s'] or '')
                if p.get('z') != q.get('z'): notes.append(('shown', what + ': takes room in one engine only')); continue
                if p.get('z'): continue
                if p['n'] != q['n']: notes.append(('lines', '%s: %d lines and %d lines' % (what, p['n'], q['n'])))
                elif p.get('br') != q.get('br'): breaks.append((f, name, what, p.get('br'), p.get('l'), q.get('br'), q.get('l')))
                d = {k: round(q[k] - p[k], 1) for k in 'xywh'}
                if max(abs(d['x']), abs(d['y'])) > TOL: notes.append(('moved', '%s: moved by x %+.1f, y %+.1f' % (what, d['x'], d['y'])))
                if abs(d['h']) > TOL: notes.append(('height', '%s: height %s and %s' % (what, p['h'], q['h'])))
                if abs(d['w']) > (2.0 if p['k'] == 't' else TOL): notes.append(('width', '%s: width %s and %s' % (what, p['w'], q['w'])))
        for run, rr in ((A, ra), (B, rb)):
            for p in rr:
                if p.get('l') == 1 and p['g'] not in ('h1', 'h2', 'h3'): lone[run].append((f, name, p['s'], (p.get('br') or ['?'])[-1], p['g'], p['w'], p['n']))
        sa, sb = ia[name].get('scrollers') or [], ib[name].get('scrollers') or []
        if [(s.get('sh'), s.get('ch')) for s in sa] != [(s.get('sh'), s.get('ch')) for s in sb]: notes.append(('scroll', 'scrolling areas differ: %s and %s' % ([(s.get('sh'), s.get('ch')) for s in sa], [(s.get('sh'), s.get('ch')) for s in sb])))
        if not notes: same += 1
        else:
            for k, _ in notes: kinds[k] += 1
            report.append((f, name, notes))
print('%d screens and states: laid out the same in both engines in %d, different in %d' % (shots, same, shots - same))
print('differences by kind:', dict(kinds))
for f, name, notes in report:
    print('%s/%s: %d' % (f, name, len(notes)))
    for k, n in notes[:8]: print('    [%s] %s' % (k, n))
    if len(notes) > 8: print('    … and %d more' % (len(notes) - 8))
print()
print('same number of lines, but the lines break at other words: %d texts on %d screens and states' % (len(breaks), len({(b[0], b[1]) for b in breaks})))
for b in breaks[:int(os.environ.get('SHOW', '6'))]: print('    %s/%s %s\n        A starts its lines with %s (last line: %s words)\n        B starts its lines with %s (last line: %s words)' % b)
for run in (A, B):
    u = {(x[2], x[3]) for x in lone[run]}
    if os.environ.get('WHERE'): print('   ', sorted({(x[2][:22], x[4], x[5], x[6], x[1]) for x in lone[run]})[:int(os.environ['WHERE'])])
    print('%s: a last line of one word in %d places on %d screens and states (%d different texts)' % (os.path.basename(run), len(lone[run]), len({(x[0], x[1]) for x in lone[run]}), len(u)))
    for x in sorted(u)[:int(os.environ.get('SHOW', '6'))]: print('    “%s…” ends on a line with only “%s”' % x)
