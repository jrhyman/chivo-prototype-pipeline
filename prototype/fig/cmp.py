# Compare a prototype render (p797/all802_<lang>/<id>.png, 2x) with a Figma screenshot (fig/cmp/<id>_fig.png, 1x).
# Writes fig/cmp/<id>_pair.png (prototype | figma | diff) and prints the share of differing pixels and the rows that differ most.
import sys
from PIL import Image, ImageChops, ImageOps
id, lang = sys.argv[1], (sys.argv[2] if len(sys.argv) > 2 else 'en')
a = Image.open(f'p797/all802_{lang}/{id}.png').convert('RGB').resize((390, 844), Image.LANCZOS)
b = Image.open(f'fig/cmp/{id}_fig.png').convert('RGB').resize((390, 844), Image.LANCZOS)
d = ImageChops.difference(a, b).convert('L').point(lambda v: 255 if v > 40 else 0)
px = d.load(); rows = [sum(1 for x in range(390) if px[x, y]) for y in range(844)]
share = sum(rows) / (390 * 844)
bands = []; y = 0
while y < 844:
    if rows[y] > 8:
        y0 = y
        while y < 844 and rows[y] > 8: y += 1
        bands.append((y0, y - 1, max(rows[y0:y])))
    else: y += 1
s = Image.new('RGB', (390 * 3 + 40, 844), 'white'); s.paste(a, (0, 0)); s.paste(b, (410, 0)); s.paste(ImageOps.colorize(d, 'white', 'red'), (820, 0)); s.save(f'fig/cmp/{id}_pair.png')
print(f'{id} {lang}: differing pixels {share*100:.2f}%  bands(y0,y1,maxw): {bands[:14]}')
