"""Where does each drawing sit between the element above it and the element below it?

Standing decision since build 835 (Jeff, Dec 27, 2026: "The illustration is not optically centered ... please review and fix"):
a drawing is centred by its visual weight, not by its picture box. The reflection under a drawing fades and weighs little, so a
drawing centred by its box sits high.

usage:  cd prototype && node render.js <shots.json> <folder> && python3 illus/centre.py <folder> [<folder> ...]
        (shots_centring.json holds the states the all-rows lists do not reach: outage, expired ID, Android, verified)

Per screenshot with an img[data-illus] box (render.js writes them into index.json), in CSS px (screenshots are 2x):
  above        last inked row of the element above the drawing
  top          first inked row of the drawing
  solid        last row that still carries at least 12% of the heaviest row's ink: where the reflection has faded
  end          last faint dot of the reflection
  below        first inked row of the element below, or the bottom edge of the screen (marked *)
  weight       how far the darkness-weighted centre of the ink is from the middle of the free band; HIGH = above the middle
Aim: weight within about 5px where there is room; the last faint dot at least 8px above a button; where the band is short the
drawing gets smaller instead of crowding the text. A light subject (a white card) weighs less than the eye gives it: check
the gaps above and below the solid part too."""
import json, sys
import numpy as np
from PIL import Image
def measure(folder):
    idx = json.load(open(folder + '/index.json')); it = idx if isinstance(idx, list) else list(idx.values())
    out = []
    for e in it:
        for il in e.get('illus', []):
            im = np.asarray(Image.open('%s/%s.png' % (folder, e['name'])).convert('RGB')).astype(np.int32)
            H, W, _ = im.shape
            dark = (765 - im.sum(axis=2)) / 765.0                      # 0 = white, 1 = black
            x0, x1 = max(0, int(il['x'] * 2)), min(W, int((il['x'] + il['w']) * 2)); y0, y1 = int(il['y'] * 2), min(H, int((il['y'] + il['h']) * 2))
            rows = dark[y0:y1, x0:x1].sum(axis=1)                       # ink per row inside the picture box
            anyink = dark[y0:y1, x0:x1].max(axis=1) > 0.02
            nz = np.where(anyink)[0]
            if not len(nz): continue
            top, bot = y0 + nz[0], y0 + nz[-1]
            ys = np.arange(y0, y1); cen = float((ys * rows).sum() / rows.sum())
            strong = np.where(rows >= 0.12 * rows.max())[0]; solid = y0 + strong[-1]     # where the drawing stops being substantial (the reflection has faded)
            band = dark[:, 40:W - 40].max(axis=1) > 0.02               # any ink in a row of the panel's content width
            a = min(top, y0) - 1
            while a > 0 and not band[a]: a -= 1                        # last inked row of the element above
            b = max(bot + 1, y1)
            while b < H and not band[b]: b += 1                        # first inked row of the element below (H = bottom edge of the screen)
            mid = (a + 1 + b) / 2.0
            out.append(dict(name=e['name'], illus=il['illus'], box=(il['x'], il['y'], il['w'], il['h']), above=(a + 1) / 2, ink_top=top / 2, ink_bot=(bot + 1) / 2, below=b / 2,
                            gap_top=(top - a - 1) / 2, gap_bot=(b - bot - 1) / 2, band=(b - a - 1) / 2, ink_h=(bot + 1 - top) / 2, c=(cen - top) / max(1, bot - top),
                            off=(cen - mid) / 2, solid=(solid + 1) / 2, gap_solid=(b - solid - 1) / 2, to_edge=(b >= H)))
    return out
if __name__ == '__main__':
    for folder in sys.argv[1:]:
        print('== %s' % folder)
        print('%-24s %-21s above  top solid  end below | gap above | below: from solid part / from last faint dot | weight vs middle of band' % ('shot', 'illustration'))
        for r in measure(folder):
            print('%-24s %-21s %5.0f %4.0f %5.0f %4.0f %5.0f | %9.0f | %14.0f %14.0f%s           | %+6.1f px %s' % (r['name'], r['illus'], r['above'], r['ink_top'], r['solid'], r['ink_bot'], r['below'], r['gap_top'], r['gap_solid'], r['gap_bot'], '*' if r['to_edge'] else ' ', r['off'], 'low' if r['off'] > 0 else 'HIGH'))
