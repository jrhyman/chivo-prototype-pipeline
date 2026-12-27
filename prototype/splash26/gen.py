"""Data for the opening animation (00D26). designer.json: the designer's own geometry (to test the engine against her video).
prototype.json: the same grid and timing moved so the wave closes on the 'i' of the approved Welcome's logo; every dot then glides into its approved place or fades out."""
import json, re, math, numpy as np
from scipy.optimize import linear_sum_assignment
rows = json.load(open('designer_dots.json')); tr = {}
for s in json.load(open('translations.json')): a = s.split(','); tr[(int(a[0]), int(a[1]))] = (float(a[2]), float(a[3]))
svg = open('/home/claude/figdesign/svg/logotype_white.svg').read(); letters = re.search(r' d="([^"]+)"', svg).group(1)
pen = "M51.5 1.25C47.7 .45 43.9 .05 40.7 .05C17.2 .05 0 15.15 0 39.35C0 64.95 18.8 76.95 42.9 76.95C65.3 76.95 80.1 64.05 80.1 49.75L79.65 0L80.15 76.35C87.7 62.55 90.9 55.05 95.3 55.05C100.3 55.05 100.3 76.35 111.8 76.35C119.7 76.35 124 63.05 127 55.15C130.3 65.05 134.2 76.35 141.7 76.35C150.8 76.35 156.3 54.95 159.7 54.95C163.1 54.95 169.3 76.15 175.3 76.15C180.2 76.15 184.4 62.15 186.9 55.25L211.6 54.65C205.9 54.45 201.4 59.25 201.4 65.95C201.4 72.85 205.6 76.85 211.6 76.85C218.6 76.85 222.6 71.55 222.6 65.35C222.6 58.85 218.1 54.45 212.9 54.45L240.5 54.45"
def plen(d):
    n = [float(x) for x in re.findall(r'-?\d*\.?\d+', d)]; ops = re.findall(r'[MCL]', d); i = 0; L = 0; c = None
    for o in ops:
        if o == 'M': c = np.array(n[i:i+2]); i += 2
        elif o == 'L': p = np.array(n[i:i+2]); L += np.linalg.norm(p-c); c = p; i += 2
        else:
            q = np.array(n[i:i+6]).reshape(3, 2); i += 6; s = np.linspace(0, 1, 2001)[:, None]
            P = (1-s)**3*c + 3*(1-s)**2*s*q[0] + 3*(1-s)*s*s*q[1] + s**3*q[2]; L += np.linalg.norm(np.diff(P, axis=0), axis=1).sum(); c = q[2]
    return L
U = 100; I = lambda v, k=1000: int(round(v*k)); base = {'u': U, 'letters': letters, 'pen': pen, 'penLen': round(plen(pen), 2)}
G = {(int(r[0]), int(r[1])): r for r in rows}
D = [[I(r[2], U), I(r[3], U), I(r[4]/2), I(r[7]), I(r[8]), I(r[9]), I(r[10]), I(r[6]), *[I(v) for v in tr.get(k, (0, 0))]] for k, r in G.items() if len(r) > 6]
json.dump({**base, 'd': D, 'focus': [202.072, 424.268, 5.7556], 'logo': [69.8994, 378.3832, 1]}, open('designer.json', 'w'))
# prototype geometry
S = 87/88; LX, LY = 70 + (250 - 251*S)/2, 337; FX, FY, FR = LX + 132.174*S, LY + 45.982*S, 5.755*S
dx, dy = FX - 202.072, FY - 424.365
ys = [G[(r, 1)][3] for r in range(1, 53)]; pr = lambda r: ys[r-1] if r <= 52 else ys[51] + 16.23*(r-52)
top = 27 - (424.365 + dy - 8.1)/16.1; bot = 27 + (844 - 8 - (424.365 + dy))/16.45   # the first and last grid rows still on the screen
def src(r):  # which designer row a shifted row takes its size and timing from: itself near the logo, stretched so both corners start as designed
    u = r - 27
    return 27 + (u if abs(u) <= 3 else -3 + (u+3)*(26-3)/(27-top-3) if u < 0 else 3 + (u-3)*(25-3)/(bot-27-3))
def at(q, c, j):
    q = min(52, max(1, q)); a = int(math.floor(q)); b = min(52, a+1); f = q-a; ga, gb = G[(a, c)], G[(b, c)]
    if len(ga) < 7: return gb[j]
    if len(gb) < 7: return ga[j]
    return ga[j]*(1-f) + gb[j]*f
P = []
for r in range(1, 57):
    y = pr(r) + dy
    if y < -7 or y > 851: continue
    for c in range(1, 25):
        if (r, c) == (27, 13): continue
        q = src(r); t = tr.get((r, c), (0, 0)); P.append([G[(1, c)][2] + dx, y, at(q, c, 4)/2, at(q, c, 7), at(q, c, 8), at(q, c, 9), at(q, c, 10), at(q, c, 6), *t])
pat = json.load(open('../splash/pat/circles.json'))
A = [(15+x, 77+y, r) for x, y, r in pat['pattern_topright']] + [(x, 421+y, r) for x, y, r in pat['pattern_bottomleft']]
A = [a for a in A if a[2] >= .1 and -8 < a[0] < 398]   # smaller than that cannot be seen at 34 %
C = np.array([[math.hypot(p[0]-a[0], p[1]-a[1]) for a in A] for p in P]); C2 = np.where(C > 13, 1e4, C**2)
pi, ai = linear_sum_assignment(C2); m = {p: a for p, a in zip(pi, ai) if C[p, a] <= 13}
out = []
for i, p in enumerate(P):
    e = [I(A[m[i]][0], U), I(A[m[i]][1], U), I(A[m[i]][2])] if i in m else [0, 0, -1]
    out.append([I(p[0], U), I(p[1], U), *[I(v) for v in p[2:8]], I(p[8]), I(p[9]), *e])
left = [a for j, a in enumerate(A) if j not in set(m.values())]
for x, y, r in left: # approved dots with no partner grow in during the glide
    out.append([I(x, U), I(y, U), 0, 0, 1, 1000, 600, 0, 0, 0, I(x, U), I(y, U), I(r)])
json.dump({**base, 'd': out, 'focus': [round(FX, 2), round(FY, 2), round(FR, 3)], 'logo': [round(LX, 3), LY, round(S, 5)]}, open('prototype.json', 'w'), separators=(',', ':'))
g = [C[p, a] for p, a in m.items()]; print('dots', len(P), 'approved', len(A), 'matched', len(m), 'glide mean/max px %.1f %.1f' % (np.mean(g), max(g)), 'approved without partner', len(left), 'pen', base['penLen'], 'shift %.2f %.2f' % (dx, dy))
