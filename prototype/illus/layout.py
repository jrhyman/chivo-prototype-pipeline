#!/usr/bin/env python3
"""Dot layout check: are a halftone's dots in staggered rows (triangles) or on a square grid, and how far apart are they?

Usage: python3 layout.py IMG.png [...] [--line FRACTION]   (FRACTION: height of the horizon line; found automatically when left out)

2-D autocorrelation in small windows. The shortest repeat vector is found, then the pattern is compared with itself turned:
a square grid repeats at 90 degrees from it, staggered rows at 60 and 120. Reported for the subject (above the horizon line) and for the
reflection (below it). Spacing is the distance from a dot to its nearest neighbour, in px at 1024 px width. check.py's pitch comes from row
and column sums, which read staggered rows as finer than they are; use this spacing for staggered art. Requires numpy and Pillow.
"""
import sys
import numpy as np
from PIL import Image

def ink(p):
    im = Image.open(p).convert('RGBA'); bg = Image.new('RGBA', im.size, (255,) * 4)
    a = np.asarray(Image.alpha_composite(bg, im).convert('RGB').resize((2048, round(im.height * 2048 / im.width)), Image.LANCZOS)).astype(float)
    return 1 - a.min(2) / 255 * 1.0

def horizon(a):
    H, W = a.shape; run = (a > .5).mean(1); lo = int(H * .5)
    best = max(range(lo, int(H * .92)), key=lambda y: run[y] - .5 * (run[max(0, y - 14)] + run[min(H - 1, y + 14)]))
    return best / H

def window(w, lo=9, hi=26):
    n = w.shape[0]; w = (w - w.mean()) * np.outer(np.hanning(n), np.hanning(n))
    f = np.fft.fft2(w, (2 * n, 2 * n)); ac = np.fft.fftshift(np.fft.ifft2(abs(f) ** 2).real); ac /= ac[n, n]
    h = np.fft.fftshift(np.fft.ifft2(abs(np.fft.fft2(np.outer(np.hanning(n), np.hanning(n)), (2 * n, 2 * n))) ** 2).real); ac = ac / np.maximum(h / h[n, n], .05)
    pk = []
    for dy in range(0, hi + 1):
        for dx in range(-hi, hi + 1):
            r = np.hypot(dx, dy)
            if not lo <= r <= hi or (dy == 0 and dx < 0): continue
            v = ac[n + dy, n + dx]
            if v > .22 and v >= ac[n + dy - 1:n + dy + 2, n + dx - 1:n + dx + 2].max(): pk.append((r, v, dx, dy))
    if not pk: return None
    r0 = min(p[0] for p in pk if p[1] > .6 * max(q[1] for q in pk)); r, v, dx, dy = max((p for p in pk if p[0] < r0 * 1.12), key=lambda p: p[1]); t = np.arctan2(dy, dx)
    def at(deg):
        s = []
        for sg in (1, -1):
            for q in np.linspace(.9, 1.12, 7):
                for d in (-6, -3, 0, 3, 6):
                    u = t + np.radians(sg * deg + d); s.append((sg, ac[n + round(r * q * np.sin(u)), n + round(r * q * np.cos(u))]))
        return np.mean([max(x for g, x in s if g == sg) for sg in (1, -1)])
    return r, (at(60) + at(120)) / 2 - at(90), v

def measure(p, line=None):
    a = ink(p); H, W = a.shape; hz = line or horizon(a); out = {}
    for name, y0, y1, c0, c1 in (('subject', .03, hz - .02, .2, .85), ('reflection', hz + .012, min(.99, hz + .22), .05, .8)):
        n = 96 if name == 'subject' else 72; res = []
        for y in range(int(y0 * H), int(y1 * H) - n, n // 2):
            for x in range(0, W - n, n // 2):
                w = a[y:y + n, x:x + n]
                if c0 < w.mean() < c1:
                    m = window(w)
                    if m: res.append(m)
        if len(res) < 4: out[name] = None; continue
        r = np.array(res); st = (r[:, 1] > .08).mean(); sq = (r[:, 1] < -.08).mean()
        out[name] = dict(layout='staggered' if st > 2 * sq else 'square' if sq > 2 * st else 'mixed', staggered=round(float(st), 2), square=round(float(sq), 2), spacing=round(float(np.median(r[:, 0])) / 2, 2), windows=len(res))
    return hz, out

if __name__ == '__main__':
    args = sys.argv[1:]; line = None
    if '--line' in args: i = args.index('--line'); line = float(args[i + 1]); del args[i:i + 2]
    for p in args:
        hz, o = measure(p, line); print(p.split('/')[-1], 'line %.2f' % hz, *('| %s: %s' % (k, '%(layout)s (%(staggered).2f staggered, %(square).2f square) spacing %(spacing).2f, %(windows)d windows' % v if v else 'too little to read') for k, v in o.items()))
