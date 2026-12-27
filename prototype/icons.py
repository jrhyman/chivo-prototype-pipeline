"""The large icons of the prototype (Jeff, Dec 27, 2026). One construction, 100 x 100 box: a soft ring (r 50), a disc (r 35) with a dark edge
inside its top and a light one under its bottom, and a glyph. Red = an error (the app's own error red, #B3261E), green = success, gold = everything
else. ring=False is the small checklist size. No ids and no filters, so any number of them can sit on one page."""
N = '#101A3C'
KIND = {'gold': ('#F9AE00', '#FDEBC4', '#B97F00', N), 'green': ('#11BB6F', '#D5F3E4', '#0B8F54', '#FFFFFF'), 'red': ('#B3261E', '#F6DBD9', '#7D1510', '#FFFFFF')}

def ln(c, w, d, more=''):
    return '<path d="%s" stroke="%s" stroke-width="%g" stroke-linecap="round" stroke-linejoin="round"%s></path>' % (d, c, w, more)

def g24(c, paths, w, size):
    k = size / 24
    return '<g transform="translate(%g %g) scale(%g)">%s</g>' % (50 - size / 2, 50 - size / 2, k, ''.join(ln(c, w, d) for d in paths))

FACE = ['M3 8V5.5A2.5 2.5 0 0 1 5.5 3H8', 'M16 3h2.5A2.5 2.5 0 0 1 21 5.5V8', 'M21 16v2.5a2.5 2.5 0 0 1-2.5 2.5H16', 'M8 21H5.5A2.5 2.5 0 0 1 3 18.5V16', 'M8.5 9.5v1.5', 'M15.5 9.5v1.5', 'M12 9.5v3.2a0.8 0.8 0 0 1-0.9 0.8', 'M8.6 16a4.8 4.8 0 0 0 6.8 0']
# a whole print: four even arches with breaks and a core line (the form Jeff picked, Dec 27, 2026)
FINGER = ['M30.8 51V47A19.2 19.2 0 0 1 62.85 32.73', 'M66.28 36.83A19.2 19.2 0 0 1 69.2 47V51', 'M35.6 58.5V47A14.4 14.4 0 0 1 50.75 32.62', 'M55.16 33.56A14.4 14.4 0 0 1 64.4 47V58.5', 'M40.4 62.7V47A9.6 9.6 0 0 1 59.6 47V62.7', 'M45.2 63.8V47A4.8 4.8 0 0 1 54.8 47V53.6', 'M54.8 58.6V64.6', 'M50 47.6V57.6', 'M50 62.6V69.2']

def glyph(name, c):
    if name == 'alert': return ln(c, 7.9, 'M50 33.6V55.6') + '<circle cx="50" cy="68.2" r="4.7" fill="%s"></circle>' % c
    if name == 'review': return '<circle cx="50" cy="50" r="18.5" stroke="%s" stroke-width="5"></circle>' % c + ln(c, 5, 'M50 40V50.5L57 55')
    if name == 'success': return ln(c, 7.4, 'M36 51.5L46 61.5L65 40')
    if name == 'progress': return '<circle cx="50" cy="50" r="17.5" stroke="%s" stroke-opacity="0.22" stroke-width="5.6"></circle>' % c + '<g class="chivo-spin" style="transform-box: view-box; transform-origin: 50px 50px">' + ln(c, 5.6, 'M50 32.5A17.5 17.5 0 0 1 67.5 50') + '</g>'
    if name == 'idcheck': return '<circle cx="47" cy="47" r="15.5" stroke="%s" stroke-width="4.6"></circle>' % c + ln(c, 6, 'M58.5 58.5L67.5 67.5') + '<circle cx="47" cy="42.57" r="3.65" stroke="%s" stroke-width="2.5"></circle>' % c + ln(c, 2.5, 'M39.9 54.28c0.48-3.84 3.36-6.05 7.1-6.05s6.62 2.21 7.1 6.05')  # build 833 (Jeff, Dec 27): the person in the lens is the Personal account icon of the account lists (outlined head, open shoulders; that icon's 24 grid at 0.96, a 2.5 stroke to hold against the 4.6 ring); it was a filled head and shoulders
    if name == 'faceid': return g24(c, FACE, 1.8, 44)
    if name == 'fingerprint': return ''.join(ln(c, 2.7, d) for d in FINGER)
    if name == 'phone': return '<rect x="38.5" y="29.5" width="23" height="41" rx="5" stroke="%s" stroke-width="4.6"></rect>' % c + ln(c, 3.8, 'M47.5 63h5')
    raise KeyError(name)

COLOR = {'alert': 'red', 'success': 'green'}
def icon(name, size=84, ring=True):
    f, p, e, g = KIND[COLOR.get(name, 'gold')]
    vb = '0 0 100 100' if ring else '14 14 72 74'
    return ('<svg width="%d" height="%d" viewBox="%s" fill="none" aria-hidden="true" data-icon="%s" style="display: block; flex: none">' % (size, size, vb, name)
            + ('<circle cx="50" cy="50" r="50" fill="%s"></circle>' % p if ring else '')
            + '<circle cx="50" cy="51.6" r="35" fill="#FFFFFF" fill-opacity="0.9"></circle><circle cx="50" cy="50" r="35" fill="%s"></circle><circle cx="50" cy="51" r="34.2" fill="%s"></circle>' % (e, f)
            + glyph(name, g) + '</svg>')
NAMES = ['alert', 'review', 'success', 'progress', 'idcheck', 'faceid', 'fingerprint', 'phone']
