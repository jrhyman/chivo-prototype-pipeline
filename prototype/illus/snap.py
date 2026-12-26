#!/usr/bin/env python3
"""Chivo ink snap: make every halftone use exactly the two brand inks, without touching the dots.

Usage: python3 snap.py IN.png OUT.png [--navy 101A3C] [--gold F9AE00] [--alpha]   (--alpha: transparent background, for placement in the app)

Each pixel is read as 'how much ink' (its darkness relative to white) and 'which ink' (gold by hue, otherwise navy),
and rewritten as white mixed with that exact ink by that amount. Dot shapes, sizes, edges and the reflection are
unchanged; only the ink colours are made identical across images. Transparent pixels are treated as white.
"""
import argparse
import numpy as np
from PIL import Image

def hex_rgb(h): h = h.lstrip('#'); return np.array([int(h[i:i+2], 16) for i in (0, 2, 4)], dtype=float)

def snap(src, dst, navy='101A3C', gold='F9AE00', gold_gain=1.0, alpha=False):
    im = Image.open(src).convert('RGBA'); W, H = im.size
    bg = Image.new('RGBA', (W, H), (255, 255, 255, 255)); a = np.asarray(Image.alpha_composite(bg, im).convert('RGB')).astype(float)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    mx = a.max(2); mn = a.min(2); d = mx - mn + 1e-9
    sat = np.where(mx > 0, (mx - mn) / np.maximum(mx, 1e-6), 0)
    hue = np.where(mx == r, ((g - b) / d) % 6, np.where(mx == g, (b - r) / d + 2, (r - g) / d + 4)) * 60
    is_gold = (sat > 0.25) & (hue > 20) & (hue < 75) & (mx > 90)
    N = hex_rgb(navy); G = hex_rgb(gold)
    # navy ink amount: darkness relative to white, normalised so the source's own ink colour maps to 100%
    lum = 0.299 * r + 0.587 * g + 0.114 * b
    core = (lum < 0.35 * 255) & ~is_gold
    src_navy_lum = np.median(lum[core]) if core.sum() > 100 else 40.0
    k_navy = np.clip((255 - lum) / max(255 - src_navy_lum, 1), 0, 1)
    k_navy = np.clip((k_navy - 0.06) / 0.86, 0, 1)   # pixels at or past the source's dot core print as full ink; faint anti-alias fringe stays white
    # gold ink amount: how far from white along the saturation axis, normalised so the source's own gold maps to 100%
    gcore = is_gold & (sat > 0.5)
    src_gold_sat = np.median(sat[gcore]) if gcore.sum() > 50 else 0.9
    k_gold = np.clip(sat / max(src_gold_sat, 0.2), 0, 1) * gold_gain
    out = np.empty_like(a)
    for c in range(3):
        navy_mix = 255 * (1 - k_navy) + N[c] * k_navy
        gold_mix = 255 * (1 - k_gold) + G[c] * k_gold
        out[..., c] = np.where(is_gold, gold_mix, navy_mix)
    if alpha:
        # transparent version: pure ink colour with the ink amount as alpha, so the dots sit on any background (the app's screens are not white)
        rgba = np.empty(a.shape[:2] + (4,), dtype=float)
        for c in range(3): rgba[..., c] = np.where(is_gold, G[c], N[c])
        rgba[..., 3] = 255 * np.where(is_gold, k_gold, k_navy)
        Image.fromarray(np.clip(rgba, 0, 255).astype(np.uint8), 'RGBA').save(dst)
    else:
        Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).save(dst)
    return dict(src_navy_lum=round(float(src_navy_lum), 1), src_gold_sat=round(float(src_gold_sat), 2), gold_px=int(is_gold.sum()))

if __name__ == '__main__':
    p = argparse.ArgumentParser(); p.add_argument('src'); p.add_argument('out'); p.add_argument('--navy', default='101A3C'); p.add_argument('--gold', default='F9AE00'); p.add_argument('--gold-gain', type=float, default=1.0); p.add_argument('--alpha', action='store_true', help='write RGBA: ink colour with the ink amount as alpha, transparent background')
    a = p.parse_args(); print(snap(a.src, a.out, a.navy, a.gold, a.gold_gain, a.alpha))
