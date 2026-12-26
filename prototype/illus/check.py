#!/usr/bin/env python3
"""Chivo halftone check: measure a candidate against the approved set and flag outliers.

Usage: python3 check.py IMG.png [IMG2.png ...]
Prints, per image: dot grid pitch in px at 1024 px width (sub-pixel), median ink coverage in the body,
the navy and gold ink colours, and OK or FLAG with the reasons.

Thresholds (from the production set of Dec 25, 2026, measured with this script at 1024 px width):
  pitch     6.8 to 9.2 px (target 8; the set runs 7.05 to 9.05)
  coverage  0.45 to 0.68 (the set runs 0.48 to 0.61)
  navy      within 12 of (16, 26, 60) and gold within 30 of (249, 174, 0): run snap.py first, then these are exact.
Measure at 1024 px width for comparable numbers (resize larger files down first, or compare only same-size files).
Requires numpy and Pillow.
"""
import sys
import numpy as np
from PIL import Image

PITCH_LO, PITCH_HI = 6.8, 9.2
COV_LO, COV_HI = 0.45, 0.68
NAVY, GOLD = (16, 26, 60), (249, 174, 0)

def load(p):
    im = Image.open(p).convert('RGBA'); bg = Image.new('RGBA', im.size, (255, 255, 255, 255))
    return np.asarray(Image.alpha_composite(bg, im).convert('RGB')).astype(float)

def period(sig, lo, hi):
    """Dominant period of a 1-D signal by autocorrelation, with parabolic sub-pixel interpolation."""
    s = sig - sig.mean(); ac = np.correlate(s, s, 'full')[len(s) - 1:]; ac = ac / max(ac[0], 1e-9)
    seg = ac[lo:hi + 1]; i = int(np.argmax(seg)) + lo
    if ac[i] < 0.25 or i <= lo or i >= hi: return None
    y1, y2, y3 = ac[i - 1], ac[i], ac[i + 1]; den = y1 - 2 * y2 + y3
    return i + ((y1 - y3) / (2 * den) if den != 0 else 0.0)

def measure(path):
    a = load(path); H, W, _ = a.shape; scale = 1024.0 / W
    lum = (0.299 * a[..., 0] + 0.587 * a[..., 1] + 0.114 * a[..., 2]) / 255; ink = (lum < 0.6).astype(float)
    win = max(96, int(96 * W / 1024)); lo, hi = max(3, int(3 / scale)), int(14 / scale)
    pitches, covs = [], []
    for y0 in range(int(H * 0.08), int(H * 0.75), win // 2):
        for x0 in range(int(W * 0.1), int(W * 0.9), win // 2):
            w = ink[y0:y0 + win, x0:x0 + win]
            if w.shape != (win, win): continue
            c = w.mean()
            if not (0.35 < c < 0.8): continue          # body windows only: not background, not solid shadow
            for sig in (w.mean(0), w.mean(1)):
                p = period(sig, lo, hi)
                if p is not None: pitches.append(p * scale); covs.append(c)
    core = lum < 0.35
    navy = tuple(int(v) for v in np.median(a[core].reshape(-1, 3), axis=0)) if core.sum() else None
    r, g, b = a[..., 0], a[..., 1], a[..., 2]; mx = a.max(2); mn = a.min(2); d = mx - mn + 1e-9
    sat = (mx - mn) / np.maximum(mx, 1e-6)
    hue = np.where(mx == r, ((g - b) / d) % 6, np.where(mx == g, (b - r) / d + 2, (r - g) / d + 4)) * 60
    gm = (sat > 0.35) & (hue > 25) & (hue < 70) & (mx > 120)
    gold = tuple(int(v) for v in np.median(a[gm].reshape(-1, 3), axis=0)) if gm.sum() > 50 else None
    pitch = round(float(np.median(pitches)), 2) if pitches else None
    cov = round(float(np.median(covs)), 2) if covs else None
    flags = []
    if pitch is None or not (PITCH_LO <= pitch <= PITCH_HI): flags.append('PITCH')
    if cov is None or not (COV_LO <= cov <= COV_HI): flags.append('COVERAGE')
    if navy and max(abs(navy[i] - NAVY[i]) for i in range(3)) > 12: flags.append('NAVY')
    if gold and max(abs(gold[i] - GOLD[i]) for i in range(3)) > 30: flags.append('GOLD')
    return dict(size=(W, H), pitch=pitch, coverage=cov, navy=navy, gold=gold, windows=len(pitches), flags=flags)

if __name__ == '__main__':
    for path in sys.argv[1:]:
        m = measure(path)
        print(f"{path}: size {m['size'][0]}x{m['size'][1]}  pitch@1024 {m['pitch']}  body coverage {m['coverage']}  "
              f"navy {m['navy']}  gold {m['gold']}  {'OK' if not m['flags'] else 'FLAG ' + ' '.join(m['flags'])}")
