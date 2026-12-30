#!/usr/bin/env python3
"""Ink snap for a drawing that carries a third ink beside navy and gold: the maquilishuat's pink blossom (Dec 30, 2026).

Usage: python3 snap_three_inks.py IN.png OUT.png --ink3 E03C70 [--navy 101A3C] [--gold F9AE00] [--alpha] [--hue-width 42]
       python3 snap_three_inks.py SNAPPED.png OUT.png --ink3 NEW --reink-from E03C70      (another pink, from the finished file alone)

The two-ink drawings keep using prototype/illus/snap.py, which this script copies for navy and gold: gold by hue, navy by darkness.
What it adds: a pixel whose hue lies within --hue-width degrees of the third ink's hue, and which is neither grey nor dark, is the third ink.
How much of it is printed there is read from the pixel's darkness, measured against the source's own deepest pink, so the light and
the deep pinks the generator painted become tints of ONE ink: the blossom can then be re-inked in any pink by changing --ink3 alone.
A pixel darker than that ink (pink mixed with a navy twig) prints the ink at 100 percent.
Stray specks: the generator leaves a few reddish pixels on the edges of gold dots, far from any blossom. A piece of the third ink that has no
larger piece of it (400 px or more) within 80 px is not printed in that ink: it becomes gold where gold surrounds it, and paper otherwise.
With --alpha every pixel is one exact ink colour with its amount as alpha, on a transparent background.

--reink-from RRGGBB: IN is a file this script already wrote with --alpha. Every pixel printed in that ink is printed in --ink3 instead;
the amounts (alpha), the navy and the gold stay as they are. This is how the pink is changed when the upscaled source is no longer at hand.

The maquilishuat of Dec 30, 2026 (illustrations/sun-series/MAQUILISHUAT_up_alpha.png) was finished with:
  python3 mirror_subject.py UPSCALED.png MIRRORED.png --scale 1 --ink3 E4689B        (only the hue of --ink3 is used there)
  python3 snap_three_inks.py MIRRORED.png MAQUILISHUAT_up_alpha.png --ink3 E03C70 --alpha"""
import argparse, colorsys
import numpy as np
import cv2
from PIL import Image


def hex_rgb(h):
    h = h.lstrip('#'); return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], dtype=float)


def snap(src, dst, ink3, navy='101A3C', gold='F9AE00', alpha=False, hue_width=42.0):
    im = Image.open(src).convert('RGBA'); W, H = im.size
    bg = Image.new('RGBA', (W, H), (255, 255, 255, 255)); a = np.asarray(Image.alpha_composite(bg, im).convert('RGB')).astype(float)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    mx = a.max(2); mn = a.min(2); d = mx - mn + 1e-9
    sat = np.where(mx > 0, (mx - mn) / np.maximum(mx, 1e-6), 0)
    hue = np.where(mx == r, ((g - b) / d) % 6, np.where(mx == g, (b - r) / d + 2, (r - g) / d + 4)) * 60
    lum = 0.299 * r + 0.587 * g + 0.114 * b
    N = hex_rgb(navy); G = hex_rgb(gold); T = hex_rgb(ink3)
    is_gold = (sat > 0.25) & (hue > 20) & (hue < 75) & (mx > 90)                       # as in snap.py
    h3 = colorsys.rgb_to_hsv(*(T / 255))[0] * 360
    dh = np.abs((hue - h3 + 180) % 360 - 180)
    is_3 = (dh < hue_width) & (sat > 0.18) & (mx > 120) & ~is_gold
    # stray specks of the third ink, away from every larger piece of it
    n, lab, st, ce = cv2.connectedComponentsWithStats(is_3.astype(np.uint8), connectivity=8)
    areas = st[:, cv2.CC_STAT_AREA]; mass = np.isin(lab, [i for i in range(1, n) if areas[i] >= 400]).astype(np.uint8)
    near = cv2.dilate(mass, np.ones((161, 161), np.uint8)) > 0
    stray_ids = [i for i in range(1, n) if not near[int(ce[i][1]), int(ce[i][0])]]
    stray = np.isin(lab, stray_ids) if stray_ids else np.zeros(is_3.shape, bool)
    is_3 &= ~stray
    gold_around = cv2.blur(is_gold.astype(np.float32), (9, 9)) > 0.4
    to_gold = stray & gold_around; to_paper = stray & ~gold_around
    is_gold = is_gold | to_gold
    # navy: as in snap.py, measured on the dark pixels that are neither gold nor the third ink
    core = (lum < 0.35 * 255) & ~is_gold & ~is_3
    src_navy_lum = np.median(lum[core]) if core.sum() > 100 else 40.0
    k_navy = np.clip((255 - lum) / max(255 - src_navy_lum, 1), 0, 1)
    k_navy = np.clip((k_navy - 0.06) / 0.86, 0, 1)
    k_navy = np.where(to_paper, 0.0, k_navy)
    # gold: as in snap.py
    gcore = is_gold & (sat > 0.5)
    src_gold_sat = np.median(sat[gcore]) if gcore.sum() > 50 else 0.9
    k_gold = np.clip(sat / max(src_gold_sat, 0.2), 0, 1)
    k_gold = np.where(to_gold, 1.0, k_gold)
    # third ink: darkness against the source's own deep pink (the darkest fifth of its clearly coloured pixels)
    strong = is_3 & (sat > 0.45)
    src_3_lum = float(np.percentile(lum[strong], 20)) if strong.sum() > 100 else 130.0
    k_3 = np.clip((255 - lum) / max(255 - src_3_lum, 1), 0, 1)
    which = np.where(is_gold, 1, np.where(is_3, 2, 0))
    k = np.where(which == 1, k_gold, np.where(which == 2, k_3, k_navy))
    ink = np.empty(a.shape, dtype=float)
    for c in range(3):
        ink[..., c] = np.where(which == 1, G[c], np.where(which == 2, T[c], N[c]))
    if alpha:
        rgba = np.dstack([ink, 255 * k])
        Image.fromarray(np.clip(rgba, 0, 255).astype(np.uint8), 'RGBA').save(dst)
    else:
        out = 255 * (1 - k[..., None]) + ink * k[..., None]
        Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).save(dst)
    return dict(src_navy_lum=round(float(src_navy_lum), 1), src_gold_sat=round(float(src_gold_sat), 2), src_ink3_lum=round(src_3_lum, 1),
                gold_px=int(is_gold.sum()), ink3_px=int(is_3.sum()), ink3_hue=round(float(h3), 1),
                stray_pieces=len(stray_ids), stray_px=int(stray.sum()), stray_to_gold=int(to_gold.sum()))


def reink(src, dst, was, ink3):
    im = np.array(Image.open(src).convert('RGBA')); W = hex_rgb(was).astype(np.uint8); T = hex_rgb(ink3).astype(np.uint8)
    m = (im[..., :3] == W).all(2)
    im[m, :3] = T
    Image.fromarray(im, 'RGBA').save(dst)
    return dict(reinked_px=int(m.sum()), printed_px=int((m & (im[..., 3] > 0)).sum()))


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('src'); p.add_argument('out'); p.add_argument('--ink3', required=True, help='the third ink, RRGGBB')
    p.add_argument('--navy', default='101A3C'); p.add_argument('--gold', default='F9AE00')
    p.add_argument('--alpha', action='store_true', help='write RGBA: ink colour with the ink amount as alpha, transparent background')
    p.add_argument('--hue-width', type=float, default=42.0, help='how far, in degrees of hue, a pixel may lie from the third ink and still be it')
    p.add_argument('--reink-from', default=None, help='SRC is an already snapped RGBA file: print this ink (RRGGBB) in --ink3 instead, change nothing else')
    q = p.parse_args()
    print(reink(q.src, q.out, q.reink_from, q.ink3) if q.reink_from else snap(q.src, q.out, q.ink3, q.navy, q.gold, q.alpha, q.hue_width))
