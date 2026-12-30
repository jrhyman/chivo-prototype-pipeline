#!/usr/bin/env python3
"""Fit gate: part of the tests of every build since Dec 30, 2026.

Lays every state of the shot lists out at the frames of the SIZE pill's phones (fit.js) and fails when a state has
something that the list of known findings does not hold: text or a control outside a scrolling area that is cut off,
covered, overlapping a control or clipped sideways and is not so at 390 x 844, or that lies under the phone's own bar.

Usage, from prototype/ after sh setup_links.sh:
    python3 fit_gate.py                 the boards in out/; about three minutes
    python3 fit_gate.py --src outeng    another folder of boards
    python3 fit_gate.py --update        record what is found now as known (see below), then pass
    python3 fit_gate.py --keep DIR      keep the two result files of fit.js in DIR (fit_report.py reads them)

The sizes are frames, not screens: a phone of height H with a status bar S and a bottom inset N behaves like a frame of
H + 51 - S - (max(20, N + 8) - 20). The third number is the px at the bottom of the frame that lie under the phone's
bar: 12 with the three-button bar, 0 on the iPhone SE.
    Galaxy A16  384 x 832  ->  384 x 823, 12        360 x 800  ->  360 x 791, 12        360 x 780  ->  360 x 771, 12
    iPhone SE   375 x 667  ->  375 x 698, 0         320 x 569  ->  320 x 560, 12

A finding is (state, size, kind). fit_known.json holds the ones a build is allowed to have. The rule for that file:
  - Galaxy A16, 360 x 800 and 360 x 780 are the sizes the design is judged at ("fits" means: fits there). A new finding
    at one of them is a defect of the build. Fix it. Do not record it.
  - iPhone SE and 320 x 569 are below the design target. A new finding there is looked at; if the screen is simply not
    fitted for that size yet, record it with --update and say so in the change record.
  - --update also drops findings that are gone. Commit fit_known.json with the build.
"""
import json, os, subprocess, sys, tempfile, time, collections

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from fit_report import hard, at          # the same test of "new against 390 x 844" as the report

SIZES = [[390, 844, 0], [384, 823, 12], [360, 791, 12], [360, 771, 12], [375, 698, 0], [320, 560, 12]]
NAMES = {'384x823': 'Galaxy A16', '360x791': '360 x 800', '360x771': '360 x 780', '375x698': 'iPhone SE', '320x560': '320 x 569'}
JUDGED = ['384x823', '360x791', '360x771']          # the sizes "fits" is judged at
LISTS = [['shots_all_en.json', 'shots_all_es.json', 'shots_fit_extra.json', 'shots_trays.json', 'shots_pin_sms.json',
          'shots_results.json', 'shots_scan_app.json'], ['shots_survey.json']]
KNOWN = os.path.join(HERE, 'fit_known.json')


def run(src, keep):
    out = keep or tempfile.mkdtemp(prefix='fitgate-')
    os.makedirs(out, exist_ok=True)
    root = subprocess.run(['npm', 'root', '-g'], capture_output=True, text=True).stdout.strip()
    env = dict(os.environ, SIZES=json.dumps(SIZES), NODE_PATH=root, CHIVO_SRC=os.path.abspath(src))
    procs = []
    for n, lists in enumerate(LISTS):
        f = os.path.join(out, 'ab'[n] + '.json')
        if os.path.exists(f): os.remove(f)
        procs.append((f, subprocess.Popen(['node', 'fit.js', f] + lists, cwd=HERE, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)))
    D = []
    for f, p in procs:
        log = p.communicate()[0]
        if p.returncode != 0 or not os.path.exists(f):
            sys.exit('fit gate: fit.js stopped\n' + log[-1500:])
        skipped = [l for l in log.splitlines() if l.startswith('SKIP')]
        if skipped: sys.exit('fit gate: fit.js could not build ' + str(len(skipped)) + ' states:\n' + '\n'.join(skipped[:8]))
        D += json.load(open(f))
    return D


def findings(D):
    """{size: {(state, kind): text of the first thing found}}"""
    F = collections.OrderedDict((f'{w}x{h}', {}) for w, h, _ in SIZES[1:])
    for d in D:
        for w, h, _ in SIZES[1:]:
            s = at(d, w, h); k = f'{w}x{h}'
            for kind, v in hard(d, s).items():
                x = v[0]; F[k][(d['name'], kind)] = (x.get('t') or (x.get('a', '') + ' / ' + x.get('b', '')))[:40]
            if s.get('bar') and not s['alert']:
                x = max(s['bar'], key=lambda q: q['into']); F[k][(d['name'], 'bar')] = f"{x['t'][:32]} ({x['into']}px under the bar)"
    return F


def main():
    a = sys.argv[1:]; src = 'out'; keep = None; update = '--update' in a
    if '--src' in a: src = a[a.index('--src') + 1]
    if '--keep' in a: keep = a[a.index('--keep') + 1]
    t0 = time.time()
    D = run(os.path.join(HERE, src) if not os.path.isabs(src) else src, keep)
    names = [d['name'] for d in D]
    if len(set(names)) != len(names): sys.exit('fit gate: two shots share a name: ' + str([n for n, c in collections.Counter(names).items() if c > 1][:5]))
    F = findings(D)
    known = json.load(open(KNOWN)) if os.path.exists(KNOWN) else {'known': {}}
    K = {k: {(n, kind) for n, kind in v} for k, v in known.get('known', {}).items()}
    bad = 0
    print(f'fit gate: {len(D)} states at {len(SIZES) - 1} sizes against 390 x 844 ({src}/, {round(time.time() - t0)} s)')
    for k, f in F.items():
        new = sorted(set(f) - K.get(k, set())); gone = sorted(K.get(k, set()) - set(f))
        states = len({n for n, _ in f})
        print(f'  {NAMES[k]:<11} frame {k:<8} {len(f):>4} findings on {states:>3} states; known {len(set(f) & K.get(k, set())):>4}, new {len(new):>3}, gone {len(gone):>3}' + ('   <- the design is judged here' if k in JUDGED else ''))
        for n, kind in new[:12]: print(f'      NEW   {n}: {kind}: {f[(n, kind)]}')
        if len(new) > 12: print(f'      ... and {len(new) - 12} more')
        for n, kind in gone[:6]: print(f'      gone  {n}: {kind}')
        if len(gone) > 6: print(f'      ... and {len(gone) - 6} more')
        if not update: bad += len(new)
    if update:
        json.dump({'note': 'Findings a build is allowed to have at the frames of the SIZE pill: [state, kind] by frame. Written by fit_gate.py --update; read its header before using that.',
                   'sizes': SIZES, 'states': len(D),
                   'known': {k: sorted([n, kind] for n, kind in f) for k, f in F.items()}}, open(KNOWN, 'w'), indent=0, ensure_ascii=False)
        print('fit gate: recorded as known in fit_known.json')
    print('fit gate: ' + ('PASS' if not bad else f'FAIL, {bad} new'))
    sys.exit(1 if bad else 0)


if __name__ == '__main__': main()
