#!/usr/bin/env python3
"""Chivo 'Añil y Oro' screen: one halftone for every illustration.

Usage: python3 screen.py IN.png OUT.png [--rows 165] [--gamma 1.25] [--no-reflection]

What it does, the same way every time:
  1. Reads the source (any rendering: a generated halftone, a stipple, a continuous-tone drawing).
  2. Finds the horizon line (the long thin dark line) and keeps only what stands above it; the source's own
     reflection is discarded.
  3. Separates the gold object (hue 20–75°, saturated) from the navy subject.
  4. Builds a tone map (local darkness), stretches it so the subject uses the full range, lifts local contrast
     so edges survive the screen, applies one dot-gain curve (gamma).
  5. Screens it on a square dot grid whose pitch follows the subject: about ROWS dot rows across the subject's
     height, with a floor of 2 px per dot. Navy dots #101A3C, gold dots #F9AE00, on white. Dots are clipped by
     the subject's silhouette so edges are crisp.
  6. Redraws the horizon as a 3 px navy line (at 1024 wide) and generates the reflection itself: the subject's
     tone mirrored below the line, navy only, fading out over a third of the subject's height.
  7. Writes a PNG at the source size (white background). Export at 3x the slot from this.
"""
import sys, argparse
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

NAVY = (16, 26, 60); GOLD = (249, 174, 0)

def blur(arr, rad):
    im = Image.fromarray((np.clip(arr, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(rad))
    return np.asarray(im).astype(float) / 255.0

def stretch(t, mask, lo_p=3, hi_p=99.5, floor=0.04):
    vals = t[mask & (t > floor)]
    if vals.size < 50: return np.clip(t, 0, 1)
    lo, hi = np.percentile(vals, lo_p), np.percentile(vals, hi_p)
    return np.clip((t - lo) / max(hi - lo, 1e-6), 0, 1)

def screen(src_path, out_path, rows=165, gamma=1.25, reflection=True, line_w=None, lo_p=3, hi_p=99.5, unsharp=0.8, usr=1.5, tblur=0.5, gold_solid=True, cmax=1.0, pitch_px=None):
    im = Image.open(src_path).convert('RGBA'); W, H = im.size
    bg = Image.new('RGBA', (W, H), (255, 255, 255, 255)); src = Image.alpha_composite(bg, im).convert('RGB')  # transparent pixels become white
    a = np.asarray(src).astype(float) / 255.0
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    lum = 0.299 * r + 0.587 * g + 0.114 * b
    mx = a.max(axis=2); mn = a.min(axis=2); d = mx - mn + 1e-9
    sat = np.where(mx > 0, (mx - mn) / np.maximum(mx, 1e-6), 0)
    hue = np.where(mx == r, ((g - b) / d) % 6, np.where(mx == g, (b - r) / d + 2, (r - g) / d + 4)) * 60
    gold = (sat > 0.22) & (hue > 20) & (hue < 75) & (mx > 0.3)
    darkpx = (lum < 0.5) & ~gold

    # horizon: a THIN band (at most 10 rows) of rows whose longest dark run spans at least 45% of the width, the lowest such band.
    # (A tall band is the subject itself, e.g. a figure touching a counter.)
    def longest_run(row):
        run = best = 0
        for v in row:
            run = run + 1 if v else 0
            if run > best: best = run
        return best
    runs = np.array([longest_run(darkpx[y]) if darkpx[y].sum() >= W * 0.45 else 0 for y in range(H)])
    cand = runs >= W * 0.45
    y_line = None; y = int(H * 0.3)
    while y < H:
        if cand[y]:
            y2 = y
            while y2 + 1 < H and cand[y2 + 1]: y2 += 1
            if y2 - y + 1 <= 10: y_line = (y + y2) // 2
            y = y2 + 1
        else: y += 1
    if y_line is None: y_line = H - 1
    xs = np.where(darkpx[y_line])[0]; x0, x1 = (int(xs.min()), int(xs.max())) if xs.size else (int(W * 0.07), int(W * 0.93))

    # subject = ink above the horizon
    ink = ((lum < 0.85) | gold).astype(float)
    ink[y_line - 6:, :] = 0
    sil = blur(ink, 3.0) > 0.35
    ys = np.where(sil.any(axis=1))[0]
    sub_top, sub_bot = (int(ys.min()), int(ys.max())) if ys.size else (0, y_line - 7)
    h_s = max(sub_bot - sub_top, 1)
    pitch = (pitch_px * W / 1024.0) if pitch_px else max(h_s / rows, 2.0)

    darkness = 1 - lum
    gmask = blur(gold.astype(float), pitch * 0.7)
    tn = blur(darkness * (~gold), pitch * tblur); tg = blur(darkness * gold, pitch * tblur)
    tn[y_line - 6:, :] = 0; tg[y_line - 6:, :] = 0
    tn_s = stretch(tn, (tn > 0.04) & sil, lo_p, hi_p); tn_u = np.clip(tn_s + unsharp * (tn_s - blur(tn_s, pitch * usr)), 0, 1) ** gamma
    tg_s = stretch(tg, gmask > 0.3, 3, 99); tg_u = np.clip(tg_s + 0.8 * (tg_s - blur(tg_s, pitch * 1.5)), 0, 1)

    # reflection: the subject's tone mirrored about the horizon, navy only, fading over a third of the subject's height
    tone_all = np.maximum(tn_u, np.where(gmask > 0.45, 0.35 + 0.65 * tg_u, 0))
    refl = np.zeros_like(tn_u); refl_sil = np.zeros_like(sil)
    if reflection:
        depth = int(h_s * 0.36)
        for dy in range(1, depth + 1):
            ys_ = y_line + dy; yr = y_line - dy
            if ys_ >= H or yr < 0: break
            fade = (1 - dy / depth) ** 1.3 * 0.85
            refl[ys_] = tone_all[yr] * fade; refl_sil[ys_] = sil[yr]
    sil_soft = blur(sil.astype(float), 1.2); refl_soft = blur(refl_sil.astype(float), 1.2)

    S = 4
    out = Image.new('RGB', (W * S, H * S), (255, 255, 255)); dr = ImageDraw.Draw(out)
    if gold_solid:
        gsol = (blur(gold.astype(float), 1.0) > 0.5)
        gsol[y_line - 6:, :] = False
        gimg = Image.fromarray((gsol * 255).astype(np.uint8)).resize((W * S, H * S), Image.NEAREST)
        out.paste(Image.new('RGB', (W * S, H * S), GOLD), (0, 0), gimg)
    ny = int(H / pitch) + 1; nx = int(W / pitch) + 1
    for j in range(ny):
        cy = (j + 0.5) * pitch; y0, y1 = int(max(0, cy - pitch / 2)), int(min(H, cy + pitch / 2))
        if y1 <= y0: continue
        above = cy < y_line
        for i in range(nx):
            cx = (i + 0.5) * pitch; xa, xb = int(max(0, cx - pitch / 2)), int(min(W, cx + pitch / 2))
            if xb <= xa: continue
            if above:
                if sil[y0:y1, xa:xb].mean() < 0.05: continue
                if gmask[y0:y1, xa:xb].mean() > 0.45:
                    if gold_solid:
                        # shading of the gold object as navy dots over the solid gold spot (drawn after the loop)
                        c = max(0.0, (tg_u[y0:y1, xa:xb].mean() - 0.72) / 0.28) * 0.7; col = NAVY
                    else: c = 0.35 + 0.65 * tg_u[y0:y1, xa:xb].mean(); col = GOLD
                else: c = tn_u[y0:y1, xa:xb].mean(); col = NAVY
            else:
                if refl_sil[y0:y1, xa:xb].mean() < 0.05: continue
                c = refl[y0:y1, xa:xb].mean(); col = NAVY
            if c < 0.02: continue
            rad = (pitch / 2) * np.sqrt(min(c * cmax, 1.0)) * 1.06
            if rad < 0.45: continue
            dr.ellipse([(cx - rad) * S, (cy - rad) * S, (cx + rad) * S, (cy + rad) * S], fill=col)
    lw = line_w if line_w else max(1.5, 3.0 * W / 1024) / 2
    dr.rectangle([x0 * S, (y_line - lw) * S, x1 * S, (y_line + lw) * S], fill=NAVY)
    img = out.resize((W, H), Image.LANCZOS)
    # crisp silhouette clip above and below the line
    arr = np.asarray(img).astype(float)
    m = np.where(np.arange(H)[:, None] < y_line, sil_soft, refl_soft)
    m = np.maximum(m, (np.abs(np.arange(H)[:, None] - y_line) <= lw + 1) * 1.0)[..., None]
    arr = arr * m + 255 * (1 - m)
    Image.fromarray(arr.astype(np.uint8)).save(out_path)
    return dict(size=(W, H), horizon=y_line, subject=(sub_top, sub_bot, h_s), pitch=round(pitch, 2))

if __name__ == '__main__':
    p = argparse.ArgumentParser(); p.add_argument('src'); p.add_argument('out'); p.add_argument('--rows', type=int, default=165)
    p.add_argument('--gamma', type=float, default=1.25); p.add_argument('--no-reflection', action='store_true')
    p.add_argument('--pitch', type=float, default=None); p.add_argument('--tblur', type=float, default=0.5); p.add_argument('--cmax', type=float, default=1.0); p.add_argument('--gold-dots', action='store_true'); p.add_argument('--lo', type=float, default=3); p.add_argument('--hi', type=float, default=99.5); p.add_argument('--unsharp', type=float, default=0.8); p.add_argument('--usr', type=float, default=1.5)
    a = p.parse_args(); print(screen(a.src, a.out, rows=a.rows, gamma=a.gamma, reflection=not a.no_reflection, lo_p=a.lo, hi_p=a.hi, unsharp=a.unsharp, usr=a.usr, tblur=a.tblur, gold_solid=not a.gold_dots, cmax=a.cmax, pitch_px=a.pitch))
