#!/usr/bin/env python3
"""Report on the output of fit.js: what is new at each frame size against the first size (the prototype's 390 x 844).
Usage: python3 fit_report.py out.json [out2.json ...] [--width 360] [--sizes 384x810,360x780,360x760]
Prints: 1 how many states have something newly cut off, covered, overlapping or clipped sideways at each size;
2 for each JUMP row or board, the tallest frame at which that starts at the chosen width and what goes first;
3 the height of every drawing at the chosen sizes; 4 how many form states scroll at them, and the states that newly scroll.
Mock-ups of the phone's own alerts are left out. A covered control inside a scrolling area is left out: it scrolls clear (see "ends")."""
import json, sys, collections

def key(x, kind): return (x['a'], x['b']) if kind == 'overlap' else (x.get('k'), x['t'])
def new(shot, size, kind):
    base = {key(x, kind) for x in shot['sizes'][0][kind]}
    return [x for x in size[kind] if key(x, kind) not in base]
def hard(shot, size):
    if size['alert']: return {}
    r = {'cut': new(shot, size, 'cut'), 'covered': [x for x in new(shot, size, 'covered') if not x.get('sc')],
         'overlap': new(shot, size, 'overlap'), 'clipx': new(shot, size, 'clipx')}
    return {k: v for k, v in r.items() if v}
def at(shot, W, H):
    for s in shot['sizes']:
        if s['W'] == W and s['H'] == H: return s
def more(s): return max([x['more'] for x in s['scroll']], default=0)

def main():
    args = sys.argv[1:]; width = 360; pick = [(384, 810), (360, 780), (360, 760)]; files = []
    while args:
        a = args.pop(0)
        if a == '--width': width = int(args.pop(0))
        elif a == '--sizes': pick = [tuple(int(v) for v in p.split('x')) for p in args.pop(0).split(',')]
        else: files.append(a)
    D = [d for f in files for d in json.load(open(f))]
    sizes = [(s['W'], s['H']) for s in D[0]['sizes']]
    print(f'{len(D)} states, {len(sizes)} sizes; baseline {sizes[0][0]} x {sizes[0][1]}\n')
    print('1. states with something new that is cut / covered / overlapping / clipped sideways, and with any of them')
    for W, H in sizes:
        c = collections.Counter(); n = 0
        for d in D:
            i = hard(d, at(d, W, H)); n += bool(i)
            for k in i: c[k] += 1
        print(f'   {W} x {H:<4} {c["cut"]:>4} {c["covered"]:>4} {c["overlap"]:>4} {c["clipx"]:>4}   {n:>4}')
    print(f'\n2. at {width} wide: the tallest frame height of the ladder at which a state of the screen breaks, and what goes first')
    hs = sorted({h for w, h in sizes if w == width}, reverse=True); rows = collections.OrderedDict()
    for d in D:
        first = None
        for h in hs:
            i = hard(d, at(d, width, h))
            if i: first = (h, i); break
        rows.setdefault(d['id'] or d['board'], []).append((d['name'], first))
    for k, v in rows.items():
        br = [x for x in v if x[1]]
        if not br: print(f'   {k:<18} {len(v):>3} states: fits down to {hs[-1]}'); continue
        name, (h, i) = max(br, key=lambda x: x[1][0]); kind = list(i)[0]; x = i[kind][0]
        amt = max(x.get('down', 0), x.get('up', 0)) if kind == 'cut' else 0
        print(f'   {k:<18} {len(v):>3} states: breaks at {h}' + (f' (needs about {round(h + amt)})' if amt else '') + f'; {name}: {kind} {x.get("t", x.get("a", ""))[:32]!r}; {len(br)} of {len(v)} states')
    print('\n3. height of each drawing in px: baseline, then ' + ', '.join(f'{w}x{h}' for w, h in pick))
    for d in D:
        b = d['sizes'][0]
        for n, il in enumerate(b['illus']):
            if not il['shown']: continue
            vals = []
            for w, h in pick:
                s = at(d, w, h); x = s['illus'][n] if s and n < len(s['illus']) else None
                vals.append(round(x['h']) if x and x['shown'] else 0)
            print(f'   {d["name"]:<36} {il["id"]:<22} {round(il["h"]):>4} ' + ' '.join(f'{v:>5}' for v in vals))
    print('\n4. forms: states with a scrolling area, how many scroll, and the ones that newly scroll (px)')
    forms = [d for d in D if d['sizes'][0]['scroll'] and more(d['sizes'][0]) < 5000]
    print(f'   baseline: {sum(more(d["sizes"][0]) > 0 for d in forms)} of {len(forms)} scroll')
    for w, h in pick:
        sc = [d for d in forms if at(d, w, h) and more(at(d, w, h)) > 0]
        nw = sorted(((more(at(d, w, h)), d['name']) for d in sc if more(d['sizes'][0]) == 0), reverse=True)
        print(f'   {w} x {h}: {len(sc)} of {len(forms)} scroll; {len(nw)} newly: ' + ', '.join(f'{n} {px}' for px, n in nw[:10]) + (' …' if len(nw) > 10 else ''))
        bad = [(d['name'], e) for d in forms for e in (at(d, w, h) or {}).get('ends', []) if not e['ok']]
        if bad: print('      last control not clear at the end of the form:', bad[:5])
if __name__ == '__main__': main()
