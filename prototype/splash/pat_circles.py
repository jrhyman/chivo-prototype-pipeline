import re, json
def circles(svg_path):
    s = open(svg_path).read()
    d = re.search(r' d="([^"]*)"', s).group(1)
    subs = re.findall(r'M[^M]*', d)
    out = []
    for sp in subs:
        nums = [float(x) for x in re.findall(r'-?\d*\.?\d+(?:e-?\d+)?', sp)]
        # M x y, then 4 x (C c1x c1y c2x c2y x y): on-curve points are index 0 and every 6th pair's last
        pts = [(nums[0], nums[1])]
        rest = nums[2:]
        for i in range(0, len(rest) - 5, 6): pts.append((rest[i+4], rest[i+5]))
        xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
        cx = (min(xs) + max(xs)) / 2; cy = (min(ys) + max(ys)) / 2
        r = ((max(xs) - min(xs)) + (max(ys) - min(ys))) / 4
        out.append((round(cx, 3), round(cy, 3), round(r, 3), len(pts)))
    return out
res = {}
for name in ['pattern_topright', 'pattern_bottomleft']:
    cs = circles('/home/claude/figdesign/svg/%s.svg' % name)
    res[name] = [c[:3] for c in cs]
    print(name, len(cs), 'segments per dot', set(c[3] for c in cs), 'r range', min(c[2] for c in cs), max(c[2] for c in cs))
    # write a circle-only svg for the fidelity check
    body = ''.join('<circle cx="%g" cy="%g" r="%g"/>' % c[:3] for c in cs)
    open('pat/%s_circles.svg' % name, 'w').write('<svg width="375" height="373" viewBox="0 0 375 373" fill="none" xmlns="http://www.w3.org/2000/svg"><g fill="#505D8F" fill-opacity="0.34">%s</g></svg>' % body)
json.dump(res, open('pat/circles.json', 'w'))
# grid of positions: where are the big dots?
for name, cs in res.items():
    big = sorted(cs, key=lambda c: -c[2])[:5]; print(name, 'largest', big)
    print(name, 'x range', min(c[0] for c in cs), max(c[0] for c in cs), 'y range', min(c[1] for c in cs), max(c[1] for c in cs))
