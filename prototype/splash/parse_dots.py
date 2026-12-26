import json, re, glob, os, csv
DUR = 3.090105
files = sorted(glob.glob('raw/*.txt'))
nodes = {}
for f in files:
    try: d = json.load(open(f))
    except Exception as e: continue
    if not isinstance(d, dict) or 'nodes' not in d: continue
    for n in d['nodes']:
        nid = n['nodeId']; css = n.get('codeSnippets', {}).get('css', '')
        if '@keyframes' not in css: continue
        num = int(nid.split(':')[1])
        if not (11 <= num <= 1309): continue   # dots only (lettering/panel/buttons handled separately)
        nodes[nid] = (n['nodeName'], css)
def kf(css, prop):
    m = re.search(r'@keyframes kf_\d+_\d+_' + re.escape(prop) + r'_0 \{(.*?)\} \}', css)
    if not m: return None
    body = m.group(1)
    out = []
    for pm in re.finditer(r'([\d.]+)% \{ (.*?) \}', body):
        pct = float(pm.group(1)) / 100.0; inner = pm.group(2)
        ease = re.search(r'animation-timing-function: (cubic-bezier\([^)]*\)|linear|ease[^;]*)', inner)
        val = re.search(r'(?:opacity|--scale[XY]?-transform|background-color): ([^;]+);', inner)
        out.append({'t': round(pct * DUR, 4), 'v': val.group(1).strip() if val else None, 'ease': ease.group(1) if ease else None})
    return out
rows = []
for nid, (name, css) in nodes.items():
    num = int(nid.split(':')[1]); idx = num - 10; row = idx // 25 + 1; col = idx % 25
    if col == 0: continue
    op = kf(css, 'opacity'); sc = kf(css, 'scale'); bg = kf(css, 'background-color')
    if sc is None:  # the one focus dot: opacity 0->1, scaleX/Y 0.29->1, no colour change
        sx = kf(css, 'scaleX'); rows.append({'id': nid, 'row': row, 'col': col, 'popStart': sx[1]['t'], 'popEnd': sx[2]['t'], 'peak': 1.0, 'settleStart': None, 'settleEnd': None, 'fadeStart': op[1]['t'], 'fadeEnd': op[2]['t'], 'restOpacity': float(op[2]['v']), 'popEase': sx[1]['ease'], 'settleEase': None, 'fadeEase': op[1]['ease'], 'bgEase': None, 'bgFrom': None, 'bgTo': None, 'bgStart': None, 'bgEnd': None, 'form': 'focus', 'scaleFrom': float(sx[0]['v']), 'opacityFrom': float(op[0]['v'])}); continue
    # scale: 0.001 (t0) -> 0.001 (popStart) -> peak (popEnd) [-> peak hold (settleStart) -> 1 (settleEnd)]
    popStart = sc[1]['t']; popEnd = sc[2]['t']; peak = float(sc[2]['v'])
    settleStart = settleEnd = None
    if len(sc) >= 5: settleStart = sc[3]['t']; settleEnd = sc[4]['t']
    fadeStart = op[1]['t']; fadeEnd = op[2]['t']; restOpacity = float(op[2]['v'])
    rows.append({'id': nid, 'row': row, 'col': col, 'popStart': popStart, 'popEnd': popEnd, 'peak': peak, 'settleStart': settleStart, 'settleEnd': settleEnd, 'fadeStart': fadeStart, 'fadeEnd': fadeEnd, 'restOpacity': restOpacity,
                 'popEase': sc[1]['ease'], 'settleEase': sc[3]['ease'] if len(sc) >= 5 else None, 'fadeEase': op[1]['ease'], 'bgEase': bg[1]['ease'], 'bgFrom': bg[0]['v'], 'bgTo': bg[2]['v'], 'bgStart': bg[1]['t'], 'bgEnd': bg[2]['t'], 'form': 'pop', 'scaleFrom': float(sc[0]['v']), 'opacityFrom': float(op[0]['v'])})
rows.sort(key=lambda r: (r['row'], r['col']))
json.dump(rows, open('dots.json', 'w'))
with open('dots.csv', 'w', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
print('dots', len(rows), 'rows', len(set(r['row'] for r in rows)), 'cols', len(set(r['col'] for r in rows)))
import collections
print('peaks>1.001:', sum(1 for r in rows if r['peak'] > 1.001), 'max peak', max(r['peak'] for r in rows))
print('popStart range', min(r['popStart'] for r in rows), max(r['popStart'] for r in rows))
print('popDur range', min(r['popEnd']-r['popStart'] for r in rows), max(r['popEnd']-r['popStart'] for r in rows))
print('fadeStart range', min(r['fadeStart'] for r in rows), max(r['fadeStart'] for r in rows), 'fadeEnd set', set(r['fadeEnd'] for r in rows))
print('settleEnd set', set(r['settleEnd'] for r in rows if r['settleEnd']))
print('eases', set(r['popEase'] for r in rows), set(r['settleEase'] for r in rows), set(r['fadeEase'] for r in rows), set(r['bgEase'] for r in rows))
P=[r for r in rows if r['form']=='pop']; print('bg', set((r['bgFrom'], r['bgTo']) for r in P), 'bg==fade times', all(r['bgStart']==r['fadeStart'] and r['bgEnd']==r['fadeEnd'] for r in P))
print('rest opacity', set(r['restOpacity'] for r in rows))
missing = [(r, c) for r in range(1, 53) for c in range(1, 25) if not any(x['row']==r and x['col']==c for x in rows)]
print('missing cells', len(missing), missing[:10])
# where is the latest pop (focus)?
late = max(rows, key=lambda r: r['popStart']); print('latest pop', late['row'], late['col'], late['popStart'])
early = min(rows, key=lambda r: r['popStart']); print('earliest pop', early['row'], early['col'], early['popStart'])
