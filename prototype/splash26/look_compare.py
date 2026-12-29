"""Compare two runs of look_viewer.py, picture by picture, inside the phone screen.

  python3 prototype/splash26/look_compare.py <run of the previous build> <run of the new build> [x0,y0,x1,y1 ...]

Prints, per picture, how many pixels differ inside the phone screen: in the build line (the grey line under the logo that
names the build, which differs between any two builds), in each box given on the command line (phone coordinates: what
the build changed on purpose, for example 0,40,390,50 for the underline under Point of Sale), and everywhere else.
"Elsewhere" must be 0 in every picture except replay_mid.png, which is taken in real time and is not comparable.
"""
import os, sys
from PIL import Image, ImageChops

PHONE = (355, 122, 745, 966)        # the phone screen in look_viewer.py's 1100 x 1040 window
BUILD_LINE = (0, 466, 390, 484)     # phone coordinates

if len(sys.argv) < 3:
    sys.exit(__doc__)
A, B = sys.argv[1], sys.argv[2]
boxes = [tuple(int(v) for v in arg.split(',')) for arg in sys.argv[3:]]
bad = 0
for name in sorted(n for n in os.listdir(B) if n.endswith('.png')):
    if not os.path.exists(os.path.join(A, name)):
        print('%-16s only in %s' % (name, B)); bad += 1; continue
    a = Image.open(os.path.join(A, name)).convert('RGB').crop(PHONE)
    b = Image.open(os.path.join(B, name)).convert('RGB').crop(PHONE)
    d = ImageChops.difference(a, b).convert('L').point(lambda v: 255 if v else 0)
    count = lambda: d.histogram()[255]
    total, parts = count(), []
    for label, box in [('build line', BUILD_LINE)] + [('box %d' % (i + 1), bx) for i, bx in enumerate(boxes)]:
        before = count(); d.paste(0, box); parts.append('%s %d' % (label, before - count()))
    rest = count()
    note = '' if not rest else ('   (real time, not comparable)' if name == 'replay_mid.png' else '   <-- look at this: %s' % (d.getbbox(),))
    if rest and name != 'replay_mid.png':
        bad += 1
    print('%-16s %6d differ: %s, elsewhere %d%s' % (name, total, ', '.join(parts), rest, note))
print('pictures that differ outside the build line and the given boxes: %d' % bad)
sys.exit(1 if bad else 0)
