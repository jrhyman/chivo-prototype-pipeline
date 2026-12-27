"""Welcome's halftone in the illustrations' manner (Jeff, Dec 27, 2026: option B): staggered rows 7 pt apart, one solid colour, dots that grow until they nearly touch.
Writes dots.json (the opening wave on this grid, timing taken from the designer's 00D26 at the same place) and welcome_dots.svg (Welcome at rest)."""
import json, numpy as np
from scipy.interpolate import LinearNDInterpolator, NearestNDInterpolator
W, H, P = 390, 844, 7.0; RY = P*.92
D = json.load(open('prototype.json')); FX, FY, FR = D['focus']
src = np.array([d[:8] for d in D['d'] if d[2] > 0], float); xy = src[:, :2]/D['u']
def field(v, X, Y):
    a = LinearNDInterpolator(xy, v)(X, Y); return np.where(np.isnan(a), NearestNDInterpolator(xy, v)(X, Y), a)
def box(X, Y, cx, cy, w, h, k): return 1 - k*np.exp(-(((X-cx)/w)**4 + ((Y-cy)/h)**4))
def tone(X, Y):
    a = np.clip(1-np.hypot(X/415, Y/500), 0, 1); b = np.clip(1-np.hypot((W-X)/415, (H+30-Y)/455), 0, 1); t = 1.0*a**1.35 + .9*b**1.35
    t = t * box(X, Y, 185, 392, 178, 78, .9)                             # the logo and the two lines under it
    return np.clip(t * box(X, Y, 71, 38, 66, 34, .72) * box(X, Y, 338, 38, 62, 32, .9), 0, .86)   # the language switch, Point of Sale
k0 = int(FY//RY)+2; X = []; Y = []
for j in range(-k0, int((H-FY)//RY)+3):
    for i in range(-32, 32):
        x = FX + i*P + (P/2 if j % 2 else 0); y = FY + j*RY
        if -P < x < W+P and -P < y < H+P: X.append(x); Y.append(y)
X, Y = np.array(X), np.array(Y); t = tone(X, Y)
r1 = np.where(t < .8, np.sqrt(t*P*RY/np.pi), np.sqrt(.8*P*RY/np.pi)+(t-.8)*.25*P); r1[t < .008] = 0
r0 = field(src[:, 2], X, Y)/1000*P/16.25                                 # the same share of ink as her dot at that place
rows = np.stack([X*10, Y*10, r0*100, field(src[:, 3], X, Y), field(src[:, 5], X, Y)-1000, field(src[:, 6], X, Y)-500, r1*100], 1).round().astype(int); rows[:, 4] = np.maximum(rows[:, 4], 0)
keep = np.hypot(X-FX, Y-FY) > .1; rows = rows[keep]
out = {k: D[k] for k in ('letters', 'pen', 'penLen', 'focus', 'logo')}; out['n'] = len(rows)
# every value is two base-36 digits, column by column
b36 = lambda v, w: np.base_repr(int(v), 36).lower().zfill(w)
out['p'] = P; out['ry'] = RY; out['k0'] = k0   # the engine walks the same grid in the same order
for n, c in zip('abcde', range(2, 7)): out[n] = ''.join(b36(v, 2) for v in rows[:, c])
json.dump(out, open('dots.json', 'w'), separators=(',', ':'))
f = lambda v: ('%.2f' % v).rstrip('0').rstrip('.')
p = ''.join('M%s %sa%s %s 0 1 0 %s 0a%s %s 0 1 0 -%s 0' % (f(a/10-c/100), f(b/10), f(c/100), f(c/100), f(c/50), f(c/100), f(c/100), f(c/50)) for a, b, c in rows[:, [0, 1, 6]] if c > 0)
open('welcome_dots.svg', 'w').write('<svg xmlns="http://www.w3.org/2000/svg" width="390" height="844" viewBox="0 0 390 844"><path fill="#33406F" d="%s"></path></svg>\n' % p)
print(len(rows), 'dots in the wave;', int((rows[:, 6] > 0).sum()), 'at rest; max ink radius', r1.max().round(2), 'pop', rows[:, 3].min(), rows[:, 3].max(), 'fade', rows[:, 5].min()+500, rows[:, 5].max()+500)
