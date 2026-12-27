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
# a whole print: two broken outer ovals, two loops whose legs run down and close at the bottom, a core line
FINGER = ['M41.5 73.300A20.500 25 0 0 1 33.200 35.700', 'M36.800 31.200A20.500 25 0 0 1 69.900 44.200', 'M70.500 49.500A20.500 25 0 0 1 47.500 74.900',
          'M44.200 67.800A15.900 20.300 0 0 1 34.200 47.400C35 37.400 41.800 29.800 50 29.700A15.900 20.300 0 0 1 60.300 34.600', 'M63.900 39.900A15.900 20.300 0 0 1 58.900 66.800',
          'M39.300 58.500C38.700 56 38.700 53 38.700 48.500A11.300 13.500 0 0 1 61.300 48.500C61.300 55.500 60.200 61.500 55.500 68.200',
          'M43.700 61.800C43.300 57.500 43.300 53 43.300 49.300A6.700 8.500 0 0 1 56.700 49.300C56.700 56.500 55.600 63.500 50.200 69.700',
          'M50 48.800C50.200 54.500 49.800 59.500 47.200 64.800']

def glyph(name, c):
    if name == 'alert': return ln(c, 7.9, 'M50 33.6V55.6') + '<circle cx="50" cy="68.2" r="4.7" fill="%s"></circle>' % c
    if name == 'review': return '<circle cx="50" cy="50" r="18.5" stroke="%s" stroke-width="5"></circle>' % c + ln(c, 5, 'M50 40V50.5L57 55')
    if name == 'success': return ln(c, 7.4, 'M36 51.5L46 61.5L65 40')
    if name == 'progress': return '<circle cx="50" cy="50" r="17.5" stroke="%s" stroke-opacity="0.22" stroke-width="5.6"></circle>' % c + '<g class="chivo-spin" style="transform-box: view-box; transform-origin: 50px 50px">' + ln(c, 5.6, 'M50 32.5A17.5 17.5 0 0 1 67.5 50') + '</g>'
    if name == 'idcheck': return '<circle cx="47" cy="47" r="15.5" stroke="%s" stroke-width="4.6"></circle>' % c + ln(c, 6, 'M58.5 58.5L67.5 67.5') + '<circle cx="47" cy="42.8" r="4.3" fill="%s"></circle><path d="M39 54.5c0-4.3 3.5-6.800 8-6.800s8 2.500 8 6.800z" fill="%s"></path>' % (c, c)
    if name == 'faceid': return g24(c, FACE, 1.8, 44)
    if name == 'fingerprint': return ''.join(ln(c, 2.5, d) for d in FINGER)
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
