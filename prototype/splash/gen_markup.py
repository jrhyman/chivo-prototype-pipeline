import json, csv
dots = json.load(open('dots.json'))           # designer grid, 52 x 24
cells = {(d['row'], d['col']): d for d in dots}
pats = json.load(open('pat/circles.json'))    # prototype pattern circles (local coords)
PLACE = {'pattern_topright': (15, 77), 'pattern_bottomleft': (0, 421)}
REST = 1.4601                                  # every dot is settled and faded by 1.46 s
def cell_for(x, y):
    col = min(24, max(1, int(round((x - 8.1) / 16.5)) + 1)); row = min(52, max(1, int(round((y - 8.1) / 16.2)) + 1)); return cells[(row, col)]
def fmt(v): s = ('%.3f' % v).rstrip('0').rstrip('.'); return s if s else '0'
svgs = {}; used = set(); rows_out = []
for name, (ox, oy) in PLACE.items():
    parts = []
    for cx, cy, r in pats[name]:
        d = cell_for(ox + cx, oy + cy); used.add((d['row'], d['col']))
        pop = d['popEnd'] - d['popStart']
        parts.append('<circle cx="%s" cy="%s" r="%s" style="--d:%ss;--p:%ss;--k:%s;--f:%ss"/>' % (fmt(cx), fmt(cy), fmt(r), fmt(d['popStart']), fmt(pop), fmt(d['peak']), fmt(d['fadeStart'])))
        rows_out.append({'pattern': name, 'screen_x': round(ox + cx, 2), 'screen_y': round(oy + cy, 2), 'r': r, 'grid_row': d['row'], 'grid_col': d['col'], 'pop_start_s': d['popStart'], 'pop_end_s': d['popEnd'], 'peak_scale': d['peak'], 'settle_end_s': REST, 'fade_start_s': d['fadeStart'], 'fade_end_s': REST})
    svgs[name] = ('<svg data-splash="dots" aria-hidden="true" viewBox="0 0 375 373" width="375" height="373" style="position: absolute; left: %dpx; top: %dpx; width: 375px; height: 373px; display: block; pointer-events: none; overflow: visible">'
                  '<g fill="#505D8F" fill-opacity="0.34">%s</g></svg>') % (ox, oy, ''.join(parts))
open('welcome_svgs.json', 'w').write(json.dumps(svgs))
print({k: len(v) for k, v in svgs.items()}, 'cells used', len(used))
# engineering table: the designer's full grid (what engineering implements on the real splash) + the prototype mapping
with open('splash_grid_timing.csv', 'w', newline='') as f:
    w = csv.writer(f); w.writerow(['row', 'col', 'centre_x', 'centre_y', 'pop_start_s', 'pop_end_s', 'peak_scale', 'settle_end_s', 'fade_start_s', 'fade_end_s', 'rest_opacity', 'form', 'pop_ease', 'settle_ease', 'fade_ease', 'colour_ease'])
    for d in dots:
        w.writerow([d['row'], d['col'], round(8.1 + 16.5 * (d['col'] - 1), 1), round(8.1 + 16.2 * (d['row'] - 1), 1), d['popStart'], d['popEnd'], d['peak'], d['settleEnd'] or '', d['fadeStart'], d['fadeEnd'], d['restOpacity'], d['form'], d['popEase'], d['settleEase'] or '', d['fadeEase'], d['bgEase'] or ''])
with open('splash_prototype_dots.csv', 'w', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(rows_out[0].keys())); w.writeheader(); w.writerows(rows_out)
print('wrote splash_grid_timing.csv (%d rows) and splash_prototype_dots.csv (%d rows)' % (len(dots), len(rows_out)))
