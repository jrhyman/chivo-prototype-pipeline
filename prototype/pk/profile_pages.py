"""The Profile section of the post-KYC standalone: Profile's rows and every page under them.

Jeff, Dec 29, 2026, 10:09 PM ET: "i think it is now time for you to attempt to add to this post KYC prototype all the profile
section and all of the pages from there." A reskin of the app's own screens (Miro board "AFTER KYC - IN APP UX", build 112;
inventory in the Project, claude/chivo-postkyc-inventory.md) in the master's patterns: same behaviour, new look.

How it is built. The pages are layers of the Profile board, not boards of their own: Profile shows the page named by its
prop `page`, and tells the flow player through `onPage` when a row or a back arrow changes it, so JUMP rows A2 to A9, the
SCREEN NAME pill and the back arrows all work on one state (Main's `profilePage`). Opened on its own, the board keeps the
page itself. When the section is merged into the master, each page becomes a board; the markup here is written per page so
that it can be lifted out.

Decided by Jeff on Dec 29 (plan and inventory): no sky and no Follow El Salvador time; no row Profile in Settings; Change PIN
and Change Number open the master's flows at their identity check; biometrics ask for the PIN to turn on and nothing to turn
off; the top-up page is the website, opened from its row.

The layout (post-KYC build 11). Jeff, Dec 29, 11:04 PM ET, of build 10: "all of the light blue buttons does feel very heavy
and crowded"; he asked for alternatives in the master's patterns, saw three on the real screen, and chose the third on Dec 30,
9:51 AM ET: "i think card short is the right way since eveyrthing else is a tap away too." So: Profile is white cards on the
light page, as Home is. The account card holds who, the phone number and the email, the email as one row that opens the page
Email Address, where Edit and Resend Link are; the photo is the way to change it. A menu is plain rows (a line icon, the
label, a chevron, a hairline between rows), in a card on Profile and on the white panel on the pages under it. The grey row
with the icon in a circle stays where the master uses it, a choice between a few things: the Support numbers. In Settings the
switch is a row and Language is the ES / EN switch of Welcome.

Not captured on the board, so drawn as far as the captures go and named in the DEV notes: where the five rows of More
Information lead, Add a Contact, a contact's own screen and Send, what follows the ATM scan, Receive BTC behind the top-up
tray, and Support (drawn here as the Chivo Support numbers, which is Claude's proposal)."""
import re

import sys
import money_pages as MP   # Receive Bitcoin (a first draft, post-KYC build 17): a layer of this board for now. Send Dollars was one until post-KYC build 26 (the board Send)

PAGES = ['email', 'settings', 'auto', 'more', 'atm', 'atmWithdraw', 'atmScan', 'contacts', 'support', 'bioPin'] + MP.PAGES

def ico(d, size=20):
    return ('<svg aria-hidden="true" width="%d" height="%d" viewBox="0 0 24 24" fill="none" stroke="{{navy}}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" style="display: block; flex: none">%s</svg>' % (size, size, d))

ICONS = {
    'camera': '<path d="M4 8h3l1.5-2h7L17 8h3a1 1 0 0 1 1 1v9a1 1 0 0 1-1 1H4a1 1 0 0 1-1-1V9a1 1 0 0 1 1-1z"></path><circle cx="12" cy="13" r="3.5"></circle>',
    'cash': '<rect x="3" y="6" width="18" height="12" rx="2"></rect><circle cx="12" cy="12" r="2.5"></circle><path d="M6.5 10v4M17.5 10v4"></path>',
    'plus': '<circle cx="12" cy="12" r="9"></circle><path d="M12 8v8M8 12h8"></path>',
    'swap': '<path d="M4 9h15l-3.5-3.5M20 15H5l3.5 3.5"></path>',
    'sliders': '<path d="M4 7h9M17 7h3M4 17h3M11 17h9"></path><circle cx="15" cy="7" r="2"></circle><circle cx="9" cy="17" r="2"></circle>',
    'info': '<circle cx="12" cy="12" r="9"></circle><path d="M12 11v6M12 7.5v.5"></path>',
    'headset': '<path d="M5 14v-2a7 7 0 0 1 14 0v2"></path><rect x="3.5" y="13" width="3.5" height="6" rx="1.5"></rect><rect x="17" y="13" width="3.5" height="6" rx="1.5"></rect>',
    'lock': '<rect x="5" y="11" width="14" height="9" rx="2"></rect><path d="M8 11V8a4 4 0 0 1 8 0v3"></path>',
    'phone': '<rect x="7" y="3" width="10" height="18" rx="2.5"></rect><path d="M11 17.5h2"></path>',
    'people': '<circle cx="9" cy="8" r="3.5"></circle><path d="M2.5 20a6.5 6.5 0 0 1 13 0"></path><path d="M16 5a3.5 3.5 0 0 1 0 6.5M18.5 14.5a6 6 0 0 1 3 5.5"></path>',
    'bank': '<path d="M3 10l9-6 9 6"></path><path d="M5 10v8M9.5 10v8M14.5 10v8M19 10v8M3 20h18"></path>',
    'question': '<circle cx="12" cy="12" r="9"></circle><path d="M9.5 9.5a2.5 2.5 0 1 1 3.5 2.3c-.7.4-1 .9-1 1.7M12 17v.5"></path>',
    'shield': '<path d="M12 3l7 3v6c0 4.2-2.9 7.4-7 9-4.1-1.6-7-4.8-7-9V6l7-3z"></path>',
    'doc': '<path d="M7 3h7l5 5v13H7z"></path><path d="M14 3v5h5M10 13h6M10 17h6"></path>',
    'down': '<path d="M12 4v11M7 11l5 5 5-5M5 20h14"></path>',
    'up': '<path d="M12 16V5M7 9l5-5 5 5M5 20h14"></path>',
    'globe': '<circle cx="12" cy="12" r="9"></circle><path d="M3 12h18M12 3c2.6 2.6 4 5.7 4 9s-1.4 6.4-4 9c-2.6-2.6-4-5.7-4-9s1.4-6.4 4-9z"></path>',
    'face': '<path d="M4 8V6a2 2 0 0 1 2-2h2M16 4h2a2 2 0 0 1 2 2v2M20 16v2a2 2 0 0 1-2 2h-2M8 20H6a2 2 0 0 1-2-2v-2"></path><path d="M9 9.5v1.5M15 9.5v1.5M12 9.5v3.5h-1M9 15.5c1.8 1.4 4.2 1.4 6 0"></path>',
}
ROW = ('display: flex; align-items: center; gap: 12px; width: 100%; min-height: 72px; box-sizing: border-box; padding: 12px 16px; border-radius: 12px; '
       'background: linear-gradient(180deg, #F2F3F7 0%, #DCDFEA 100%); border: 0; box-shadow: 0 1px 1px rgba(16,39,95,0.25); text-align: left; text-decoration: none; '
       'color: {{navy}}; font-family: inherit; cursor: pointer')
CIRCLE = ('<span aria-hidden="true" style="width: 40px; height: 40px; flex: none; border-radius: 999px; background: rgba(255,255,255,0.92); '
          'box-shadow: inset 0 1px 1px rgba(16,40,95,0.28), 0 1px 1px rgba(255,255,255,0.8); display: flex; align-items: center; justify-content: center">%s</span>')
GOLD = ('flex: none; height: 60px; border-radius: 12px; border: 0; background: #F9AE00; color: #121A3A; font-size: 18px; font-weight: 600; letter-spacing: 0.01em; cursor: pointer; '
        'box-shadow: 0 1px 1px rgba(0,0,0,0.25), inset 0.5px 1px 0 rgba(255,255,255,0.75); text-shadow: 0 1px 0 rgba(255,255,255,0.5)')
WHITE = ('flex: none; height: 60px; box-sizing: border-box; border-radius: 12px; border: 1.5px solid rgba(18,26,58,0.5); background: #FFFFFF; color: #121A3A; font-size: 18px; '
         'font-weight: 600; letter-spacing: 0.01em; cursor: pointer; box-shadow: 0 1px 1px rgba(0,0,0,0.16)')
LINK = ('align-self: center; height: 44px; margin: 8px 0 -8px; padding: 0 14px; border: 0; background: transparent; font-size: 15px; font-weight: 600; color: #121A3A; '
        'text-decoration: underline; text-decoration-thickness: 1.5px; text-underline-offset: 3px; cursor: pointer')
BODY = 'margin: 0; font-size: 14px; line-height: 18px; letter-spacing: 0.02em; color: {{navy}}'
H2 = 'margin: 0 0 14px; font-size: 24px; line-height: 28px; font-weight: 600; color: {{navy}}'
BOX = 'border-radius: 12px; background: #EAECF5; padding: 14px 16px'

def row(icon, label, click=None, href=None, chev=''):
    inner = (CIRCLE % ico(ICONS[icon])) + '<span style="flex: 1; min-width: 0; font-size: 16px; line-height: 20px; font-weight: 600">{{t.%s}}</span>' % label + chev
    if href:
        return '<a href="%s" target="_blank" rel="noopener" data-pk-row="%s" style="%s">%s</a>' % (href, label, ROW, inner)
    return '<button type="button"%s data-pk-row="%s" style="%s">%s</button>' % ((' onClick="{{%s}}"' % click) if click else '', label, ROW, inner)

def rows(items, chev):
    return '<div style="flex: none; display: flex; flex-direction: column; gap: 16px">\n' + '\n'.join(row(*i, chev=chev) for i in items) + '\n</div>'

# ---- Since post-KYC build 11: the plain row of a menu, and the white card of Home. ----
CARD = 'flex: none; border-radius: 12px; background: #FFFFFF; box-shadow: 0 1px 1px rgba(27,39,87,0.25); padding: 0 14px; display: flex; flex-direction: column'
HAIR = '<div aria-hidden="true" style="flex: none; height: 1px; background: #EAECF5"></div>'
LROW = ('display: flex; align-items: center; gap: 14px; width: 100%; min-height: 56px; box-sizing: border-box; padding: 0; border: 0; background: transparent; '
        'text-align: left; text-decoration: none; color: {{navy}}; font-family: inherit; cursor: pointer')
LLABEL = 'flex: 1; min-width: 0; font-size: 16px; line-height: 20px; font-weight: 500'

# A row that leaves the app (post-KYC build 21). Jeff, Dec 30, of Top Up Your Chivo: "takes you to a different page / broswer do you ahve any
# idea how that could be more easily communicated?"; of the two ways shown: "lets go with A". The arrow leaving a box stands where the chevron
# is, and a second line names the site. Rows that stay in the app keep the chevron.
EXT = ('<svg aria-hidden="true" data-pk-ext="1" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="{{navy}}" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" style="flex: none">'
       '<path d="M14 4h6v6"></path><path d="M20 4l-9 9"></path><path d="M18 14v4a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h4"></path></svg>')

def lrow(icon, label, click=None, href=None, chev=''):
    """A row of a menu: a 22px line icon with no circle, the label, a chevron; 56px tall. Rows are parted by a hairline.
    A row with an address opens it outside the app: the arrow leaving a box in place of the chevron, a second line that names the site, 64px tall."""
    if href:
        assert href.startswith('https://www.chivowallet.com/'), 'a row that opens another site needs a second line of its own: ' + href
        inner = (ico(ICONS[icon], 22) + '<span style="flex: 1; min-width: 0; display: flex; flex-direction: column; gap: 2px"><span style="font-size: 16px; line-height: 20px; font-weight: 500">{{t.%s}}</span>' % label
                 + '<span data-pk-opens="1" style="font-size: 13px; line-height: 16px; color: #5C6279">{{t.opens}}</span></span>' + EXT)
        return '<a href="%s" target="_blank" rel="noopener" data-pk-row="%s" style="%s">%s</a>' % (href, label, LROW.replace('min-height: 56px', 'min-height: 64px'), inner)
    inner = ico(ICONS[icon], 22) + '<span style="%s">{{t.%s}}</span>' % (LLABEL, label) + chev
    return '<button type="button"%s data-pk-row="%s" style="%s">%s</button>' % ((' onClick="{{%s}}"' % click) if click else '', label, LROW, inner)

def lrows(items, chev, close=False, extra=''):
    """Rows with hairlines between them. On the white panel the list is closed by one more hairline; in a card the card's edge closes it."""
    return ('<div data-pk-list="1" style="flex: none; display: flex; flex-direction: column">\n' + ('\n' + HAIR + '\n').join(lrow(*i, chev=chev) for i in items)
            + extra + ('\n' + HAIR if close else '') + '\n</div>')

def page(flag, title, body, back='pgBack'):
    """One page of the section: the navy bar with the back arrow, the white panel from y 144 to the bottom edge."""
    return ('<sc-if value="{{%s}}" hint-placeholder-val="{{ false }}">\n'
            '<div data-pk-page="%s" style="position: absolute; left: 0; top: 0; width: 390px; height: 844px; z-index: 6; background: #EAECF5">\n'
            '<div style="position: absolute; top: 0; left: 0; right: 0; height: 125px; background: {{navy}}">\n'
            '<div style="position: relative; display: flex; align-items: center; gap: 12px; padding: 51px 20px 0">\n'
            '<button type="button" aria-label="{{t.back}}" onClick="{{%s}}" style="width: 45px; height: 45px; flex: none; border-radius: 12px; border: 0; background: rgba(255,255,255,0.12); box-shadow: 0 1px 1px rgba(27,39,87,0.25); display: flex; align-items: center; justify-content: center; cursor: pointer; padding: 0">'
            '<svg aria-hidden="true" width="27" height="27" viewBox="0 0 27 27" fill="none" stroke="#FFFFFF" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"><path d="M16.3125 7.3125L10.125 13.5L16.3125 19.6875"></path></svg></button>\n'
            '<h1 style="flex: 1; margin: 0; padding-right: 57px; text-align: center; color: #FFFFFF; font-size: 20px; line-height: 44px; font-weight: 400; letter-spacing: 0.01em; white-space: nowrap">{{t.%s}}</h1>\n'
            '</div>\n</div>\n'
            '<div data-pk-profile="1" style="position: absolute; top: 144px; left: 0; right: 0; bottom: 0; background: #FFFFFF; border-radius: 30px 30px 0 0; box-sizing: border-box; padding: 35px 20px 20px; display: flex; flex-direction: column; overflow-y: auto">\n'
            '%s\n</div>\n</div>\n</sc-if>') % (flag, flag, back, title, body)

def tray(flag, title_id, title, body, close):
    """A tray in the master's pattern since build 869: white, 30px top corners, no handle, the title 35px down."""
    return ('<sc-if value="{{%s}}" hint-placeholder-val="{{ false }}">\n'
            '<button type="button" aria-label="{{t.close}}" onClick="{{%s}}" style="position: absolute; left: 0; top: 0; width: 390px; height: 844px; z-index: 20; border: 0; padding: 0; background: rgba(12, 11, 48, 0.5); cursor: default"></button>\n'
            '<div role="dialog" aria-modal="true" aria-labelledby="%s" style="position: absolute; left: 0; right: 0; bottom: 0; z-index: 21; box-sizing: border-box; background: #FFFFFF; border-radius: 30px 30px 0 0; padding: 35px 20px 20px; display: flex; flex-direction: column">\n'
            '<h2 id="%s" style="%s">{{t.%s}}</h2>\n%s\n</div>\n</sc-if>') % (flag, close, title_id, title_id, H2, title, body)

# The two legal pages, as the master links to them (PrivacyRegister, PrivacyLogin, AbroadWeb and the updated terms in Main).
PRIVACY_URL = 'https://www.chivowallet.com/politica-de-privacidad.html'
TERMS_URL = 'https://www.chivowallet.com/terminos-y-condiciones.html'
# The two help pages of More Information, which the app opens on its website (the captures of Dec 31, 2026; post-KYC build 30). The addresses
# are the ones the second Miro board gives for the two rows, written with www as the other addresses of the site are.
FAQ_URL = 'https://www.chivowallet.com/preguntas-frecuentes.html'
TOPUP_WAYS_URL = 'https://www.chivowallet.com/como-recargar.html'
# The surfer on Support: pk/illus/surfer_illus_alpha_tight@3x.png, made by pk/make_illus.py from illustrations/sun-series/SURFER_up_alpha.png
# (N3 on the illustration sheet). The key is the file's md5: it stands in for a master asset id, render.js draws it from the file, and
# pk/ids.json maps it to the standalone's own asset.
ILLUS_SURFER = '80c3305803061d11c083ad14fa53d371'
# Post-KYC build 21: a drawing on three more pages that leave room (Jeff, Dec 30, of Email Address, ATMs and Settings: "We can add illustrations
# here", "we can add illustrations here too", "and here too"). One drawing to a page and none twice after log in: the Maquilishuat (N117) on
# Settings, the Izalco volcano (N1) on ATMs, the palm (N19) on Email Address ("why not use the palm so we dont repeat the bird"). Automatic
# Conversion has none ("ok dont use it"), and More Information none yet. key: (the md5 of the placed file, its slot at 1x).
# Since post-KYC build 22 the Maquilishuat is the tree with the pink blossom, the master file since Dec 30 (`main` at e574f08; Jeff, in the
# illustrations chat: "lets update it everywhere including the master prototype and the POST KYC porotype where it appears").
# Since post-KYC build 23 the palm is on More Information and the torogoz on Email Address, where the first proposal had them (Jeff, Dec 30,
# told why the bird had been proposed there: "Ok leave the bird"). The torogoz is the master's own placed file, the drawing of Submitting
# Your Registration (R20): its key is the master's asset id, which render.js and pk/ids.json already know, so nothing new is uploaded. It is
# the one drawing that shows before log in too; after log in no drawing shows twice.
# Since post-KYC build 24 the National Palace (N2, the Centro Histórico drawing) is on Settings and the Maquilishuat on Home, while there are no
# transactions: the two changed places (Jeff, Dec 31, 10:17 AM ET, in the illustrations chat, told that the palace, which master build 876 had
# just put on Politically Exposed Person, would show there and again on Home minutes later: "for no transactions lets swap out the tree"). That
# Settings takes the palace in return was that chat's reading, so that no drawing shows twice after log in, and is Jeff's decision since
# Dec 31, 4:15 PM ET (asked whether Settings keeps it: "correct"); Home's DEV row Draft says so since post-KYC build 30. The palace's key is the md5 of
# pk/illus/centro_historico_illus_alpha_tight@3x.png, the file Home placed from build 6 to build 23; the tree's entry stays here because
# postkyc.py reads it for Home. After log in each of the six drawings shows once; the torogoz and the palace also show before it.
ILLUS = {'surfer': (ILLUS_SURFER, 300, 267), 'maquilishuat': ('969683725b36056c410293bd7ed1f9dd', 300, 263),
         'izalco': ('f544cda540120da261f8b317507b9645', 300, 271), 'palm': ('2e6345047aaec29a9e2a7814320b802b', 292, 300),
         'torogoz': ('6d28eb9ef10b440bbcbd095072dc6d22', 279, 300), 'centro-historico': ('601d0da895539558fa92afc46c7469a2', 300, 273)}

def illus(key):
    """A drawing in the room a page leaves, placed as the master places one: transparent, at 3x, a flex item that shrinks with the room that is left."""
    md5, w, h = ILLUS[key]
    return ('<div aria-hidden="true" style="flex: 1; min-height: 0; margin-top: 24px; display: flex; align-items: center; justify-content: center">\n'
            '<img src="/_blob/%s" alt="" aria-hidden="true" data-illus="%s" style="display: block; width: 100%%; max-width: %dpx; height: 100%%; max-height: %dpx; object-fit: contain; object-position: center center; pointer-events: none">\n</div>' % (md5, key, w, h))

# A numbered step is a row (post-KYC build 21; Jeff, Dec 30, of three ways shown: "new wording", the third): the number in its circle, centred on
# the step's text however many lines it takes (build 19: "the numbers and circles shoudl be centered with the text to the right"), the text at
# 16 / 22, a hairline under every step but the last. Since post-KYC build 31 that is the tray Top Up at an ATM alone (steps); Withdraw Cash at
# an ATM is the timeline further down.
STEP_NUM = 'flex: none; width: 32px; height: 32px; border-radius: 999px; background: #EAECF5; font-size: 15px; line-height: 32px; font-weight: 600; text-align: center'
STEP_TXT = 'flex: 1; min-width: 0; font-size: 16px; line-height: 22px'

def step(n, key, last):
    return ('<li style="display: flex; gap: 14px; align-items: center; padding: 14px 0%s"><span aria-hidden="true" data-pk-step="%d" style="%s">%d</span><span data-pk-step-text="%d" style="%s">{{t.%s}}</span></li>'
            % ('' if last else '; border-bottom: 1px solid #EAECF5', n, STEP_NUM, n, n, STEP_TXT, key))

def steps(keys):
    # One list. The first row's own padding is taken back, so the list starts where a paragraph would.
    return ('<ol data-pk-steps="1" style="margin: -14px 0 0; padding: 0; list-style: none; display: flex; flex-direction: column">\n'
            + '\n'.join(step(n + 1, k, n == len(keys) - 1) for n, k in enumerate(keys)) + '\n</ol>')

# Withdraw Cash at an ATM is a timeline since post-KYC build 31 (Jeff, Dec 31, of four alternatives shown on one sheet beside the page as it
# was: "I agree let’s implement the timeline pattern."). A rail, a 2px line, links the five numbers from the first to the last; each place is a
# chip on the rail, with its icon, so no step repeats the place; the part that happens in the app (On your phone) is navy with white letters,
# the part at the machine is light. No hairlines: the rail ties the steps together. Until build 30 the two places were grey headings over rows
# with hairlines (steps_places, builds 21 to 30). The places stay headings and the two lists stay lists, the second going on at 4, for a
# screen reader; the rail and the numbers are passed over.
TL_RAIL = '<span aria-hidden="true" data-pk-rail="1" style="position: absolute; left: 15px; top: %s; bottom: %s; width: 2px; background: #D7DAE6"></span>'
TL_ON, TL_OFF = 'background: #243374; color: #FFFFFF', 'background: #EAECF5; color: {{navy}}'

def tl_step(n, key, on, first, last):
    # The rail runs through the whole row, from the middle of the first number and to the middle of the last; the number sits on it.
    return ('<li style="position: relative; display: flex; gap: 14px; align-items: center; padding: 10px 0">' + TL_RAIL % ('50%' if first else '0', '50%' if last else '0')
            + '<span aria-hidden="true" data-pk-step="%d" style="position: relative; flex: none; width: 32px; height: 32px; border-radius: 999px; %s; font-size: 15px; line-height: 32px; font-weight: 600; text-align: center">%d</span>'
              '<span data-pk-step-text="%d" style="%s">{{t.%s}}</span></li>' % (n, TL_ON if on else TL_OFF, n, n, STEP_TXT, key))

def tl_place(icon, head, on, rail):
    i = ico(ICONS[icon], 15).replace('{{navy}}', '#FFFFFF' if on else '{{navy}}')
    return ('<h2 data-pk-place="%s" style="position: relative; margin: 0; display: flex; align-items: center; padding: %s 0 4px 46px; font-size: 12px; line-height: 16px; font-weight: 600">' % (head, '14px' if rail else '0')
            + (TL_RAIL % ('0', '0') if rail else '')
            + '<span data-pk-chip="%s" style="display: inline-flex; align-items: center; gap: 6px; height: 26px; padding: 0 12px 0 9px; border-radius: 999px; %s; font-size: 12px; line-height: 16px; font-weight: 600; letter-spacing: 0.06em; text-transform: uppercase">%s{{t.%s}}</span></h2>'
              % ('on' if on else 'off', TL_ON if on else TL_OFF, i, head))

def steps_timeline(groups):
    # groups: (icon, the heading's key, the keys of its steps, whether this part happens in the app). The numbers run on across the groups.
    out, n, total = [], 0, sum(len(g[2]) for g in groups)
    for icon, head, keys, on in groups:
        out.append(tl_place(icon, head, on, n > 0))
        out.append('<ol%s style="margin: 0; padding: 0; list-style: none; display: flex; flex-direction: column">\n' % (' start="%d"' % (n + 1) if n else '')
                   + '\n'.join(tl_step(n + i + 1, k, on, n + i == 0, n + i == total - 1) for i, k in enumerate(keys)) + '\n</ol>')
        n += len(keys)
    return '<div data-pk-steps="1" data-pk-timeline="1" style="flex: none; display: flex; flex-direction: column">\n' + '\n'.join(out) + '\n</div>'

def radio(label, checked, click):
    # The master's radio control (the Yes / No of the PEP questions), one to a line.
    return ('<button type="button" role="radio" aria-checked="{{%s}}" onClick="{{%s}}" style="display: flex; align-items: center; justify-content: space-between; gap: 10px; width: 100%%; box-sizing: border-box; height: 56px; padding: 0 18px; border-radius: 16px; background: #FFFFFF; border: {{%sBorder}}; font-family: inherit; font-size: 16px; font-weight: 600; color: {{navy}}; cursor: pointer">'
            '<span>{{%s}}</span><span aria-hidden="true" style="width: 22px; height: 22px; flex: none; border-radius: 999px; border: 2px solid {{%sDot}}; background: {{%sFill}}"></span></button>') % (checked, click, checked, label, checked, checked)

def radio2(label, sub, checked, click):
    # A choice that says what it does (post-KYC build 21): the master's radio control with a second line under its label, so nothing has to be
    # tapped to read what a choice means.
    return ('<button type="button" role="radio" aria-checked="{{%s}}" onClick="{{%s}}" data-pk-radio2="1" style="display: flex; align-items: center; justify-content: space-between; gap: 14px; width: 100%%; box-sizing: border-box; min-height: 76px; padding: 14px 18px; border-radius: 16px; background: #FFFFFF; border: {{%sBorder}}; font-family: inherit; color: {{navy}}; text-align: left; cursor: pointer">'
            '<span style="min-width: 0; display: flex; flex-direction: column; gap: 3px"><span style="font-size: 16px; line-height: 20px; font-weight: 600">{{%s}}</span><span data-pk-radio-sub="1" style="font-size: 14px; line-height: 18px; font-weight: 400; letter-spacing: 0.02em; color: #5C6279">{{%s}}</span></span>'
            '<span aria-hidden="true" style="width: 22px; height: 22px; flex: none; border-radius: 999px; border: 2px solid {{%sDot}}; background: {{%sFill}}"></span></button>') % (checked, click, checked, label, sub, checked, checked)

STATUS = '<p role="status" style="flex: none; margin: 0 0 16px; padding: 10px 14px; border-radius: 12px; background: rgba(17,187,111,0.17); color: #1E5E23; font-size: 14px; line-height: 18px; font-weight: 600">{{%s}}</p>'

# A stand-in for the person's photo: a drawn figure, never a real face.
PHOTO = ('<svg aria-hidden="true" viewBox="0 0 52 52" style="display: block; width: 100%; height: 100%"><rect width="52" height="52" fill="#C9D3F0"></rect><circle cx="26" cy="21" r="9" fill="#243374"></circle><path d="M8 52c0-11 8-17 18-17s18 6 18 17z" fill="#243374"></path></svg>')

def template(chev, support, phone_svg, email_cards, logout, coin):
    P = {}
    SWITCH = ('<button type="button" role="switch" aria-checked="{{bioOn}}" aria-label="{{t.bio}}" onClick="{{toggleBio}}" style="flex: none; width: 52px; height: 44px; border: 0; padding: 0; background: transparent; display: flex; align-items: center; cursor: pointer">'
              '<span aria-hidden="true" style="position: relative; display: block; width: 52px; height: 32px; border-radius: 999px; background: {{bioTrack}}; box-shadow: inset 0 1px 1px rgba(16,40,95,0.28); outline: {{bioRing}}; outline-offset: 1px">'
              '<span style="position: absolute; top: 3px; left: {{bioKnob}}; width: 26px; height: 26px; border-radius: 999px; background: #FFFFFF; box-shadow: 0 1px 2px rgba(16,39,95,0.35)"></span></span></button>')
    def seg(pressed, code, name, click, fill, ink):
        # One half of the language switch: the size of Welcome's control (46px wide, 44px to the finger, 38px to the eye). Since post-KYC build 13
        # the chosen language is navy with white letters, the fill of a ticked box and of the switch above it (Jeff, Dec 30: "agreed"): on a white
        # panel with no main action a gold half was the loudest thing on the screen. Welcome keeps gold, because there the switch sits on navy.
        return ('<button type="button" aria-label="%s" lang="%s" aria-pressed="{{%s}}" onClick="{{%s}}" data-pk-lang="%s" style="width: 46px; height: 44px; margin: -3px 0; padding: 0; border: 0; background: transparent; display: flex; align-items: center; justify-content: center; cursor: pointer">'
                '<span style="width: 46px; height: 38px; box-sizing: border-box; border-radius: 9px; background: {{%s}}; color: {{%s}}; font-size: 13px; font-weight: 600; letter-spacing: 0.06em; display: flex; align-items: center; justify-content: center">%s</span></button>') % (name, code, pressed, click, code, fill, ink, code.upper())
    P['settings'] = page('pgSettings', 'settings', '\n'.join([
        '<p style="%s">{{t.setIntro}}</p>' % BODY,
        '<div style="flex: none; height: 12px"></div>',
        lrows([('lock', 'changePin', 'goChangePin'), ('phone', 'changePhone', 'goChangePhone'), ('people', 'contacts', 'goContacts')], chev, close=True, extra='\n' + HAIR + '\n'
              '<!-- The switch (a control the master did not have): navy with the gold ring when on, as a ticked box is; 44px tall to the finger, 32px to the eye. On asks for the PIN and then the phone\'s own check; off asks nothing (Jeff, Dec 29). -->\n'
              '<div data-pk-row="bio" style="flex: none; display: flex; align-items: center; gap: 14px; min-height: 56px">' + ico(ICONS['face'], 22) + '<span id="bioLbl" style="%s">{{t.bio}}</span>' % LLABEL + SWITCH + '</div>\n' + HAIR + '\n'
              '<!-- Language: the ES / EN switch, on a light track, the chosen language in navy; the app\'s own setting. -->\n'
              '<div data-pk-row="language" style="flex: none; display: flex; align-items: center; gap: 14px; min-height: 56px">' + ico(ICONS['globe'], 22) + '<span id="langLbl" style="%s">{{t.language}}</span>' % LLABEL
              + '<div role="group" aria-labelledby="langLbl" style="flex: none; display: flex; align-items: center; gap: 2px; padding: 3px; border-radius: 12px; background: #EAECF5; box-shadow: inset 0 1px 1px rgba(16,40,95,0.18)">'
              + seg('langIsEs', 'es', 'Español', 'pickEs', 'esSeg', 'esInk') + seg('langIsEn', 'en', 'English', 'pickEn', 'enSeg', 'enInk') + '</div></div>'),
        # The National Palace, the Centro Histórico drawing, in the room under the five rows (post-KYC build 24). Builds 21 to 23 had the
        # Maquilishuat here, which is on Home since, while there are no transactions.
        illus('centro-historico'),
    ]))
    P['auto'] = page('pgAuto', 'auto', '\n'.join([
        # Since post-KYC build 30 the line "Preference saved." is on Profile, under the row Automatic Conversion: Done stores the choice and
        # returns there (Jeff, Dec 31: "I think tapping done should take you back to home", then "agreed" to Profile and not Home).
        # Post-KYC build 21 (Jeff, Dec 30: "I don't thing the information and help text shoudl be a the bottom, shoudl be in a blue box nor is it
        # written clearly"; of the option shown: "yes agree proposed"). One line on top says what the page is for, and each choice carries its own
        # line. Builds 10 to 20 had one box under the choices, whose sentence changed with the choice, so it said what a choice does only after a tap.
        '<p data-pk-auto-intro="1" style="flex: none; margin: 0 0 20px; font-size: 14px; line-height: 18px; letter-spacing: 0.02em; color: {{navy}}">{{t.autoIntro}}</p>',
        '<div role="radiogroup" aria-label="{{t.auto}}" style="flex: none; display: flex; flex-direction: column; gap: 12px">\n' + radio2('t.autoNone', 't.autoInfoNone', 'autoIsNone', 'autoNone') + '\n' + radio2('t.autoUsd', 't.autoInfoUsd', 'autoIsUsd', 'autoUsd') + '\n' + radio2('t.autoBtc', 't.autoInfoBtc', 'autoIsBtc', 'autoBtc') + '\n</div>',
        '<div style="flex: 1; min-height: 20px"></div>',
        '<button type="button" onClick="{{autoDone}}" data-btn="primary" style="%s">{{t.done}}</button>' % GOLD,
    ]))
    # Privacy Policy and Terms & Conditions open the two pages the master links to, on the privacy notice (R1, L1), on the updated terms (L15)
    # and on the page for people abroad (Jeff, Dec 30: "you can add the links to T&C and Privacy Policy that the master prototype uses").
    # postkyc.py checks at every build that the master still links to these two addresses. Frequently Asked Questions and Other Ways to Top Up
    # Chivo open the website too since post-KYC build 30, as the app does (the captures of Dec 31). Bank Withdrawal gets its handler from
    # pk/bank_board.py (profile), which runs after this module.
    P['more'] = page('pgMore', 'more', '\n'.join([
        lrows([('bank', 'moreBank'), ('question', 'moreFaq', None, FAQ_URL), ('plus', 'moreTopUp', None, TOPUP_WAYS_URL), ('shield', 'morePrivacy', None, PRIVACY_URL), ('doc', 'moreTerms', None, TERMS_URL)], chev, close=True),
        # The palm, in the room under the five rows (post-KYC build 23; builds 21 and 22 had it on Email Address).
        illus('palm'),
    ]))
    P['atm'] = page('pgAtm', 'atmBar', '\n'.join([
        # No link More Information under the two rows since post-KYC build 19 (Jeff, Dec 30: "lets remove more information from teh atm page").
        # It opened the page More Information; where it led in the app was never captured.
        lrows([('down', 'atmTopUp', 'atmTopUpOpen'), ('up', 'atmWithdraw', 'goAtmWithdraw')], chev, close=True),
        # The Izalco volcano, in the room under the two rows (post-KYC build 21).
        illus('izalco'),
    ]))
    P['atmWithdraw'] = page('pgAtmWithdraw', 'atmWdBar', '\n'.join([
        # Two places since post-KYC build 21: what happens at the machine, then what happens on the phone. A timeline since build 31.
        steps_timeline([('cash', 'atAtm', ['wd1', 'wd2', 'wd3'], False), ('phone', 'onPhone', ['wd4', 'wd5'], True)]),
        '<div style="flex: 1; min-height: 20px"></div>',
        '<button type="button" onClick="{{goAtmScan}}" data-btn="primary" style="%s">{{t.scanAtm}}</button>' % GOLD,
    ]), back='goAtm')
    P['atmScan'] = page('pgAtmScan', 'scanBar', '\n'.join([
        '<button type="button" onClick="{{goAtmWithdraw}}" style="%s">{{t.viewSteps}}</button>' % WHITE,
        '<!-- The camera frame: a stand-in, no camera is opened in the prototype. -->',
        '<div aria-hidden="true" style="flex: none; margin-top: 20px; height: 300px; border-radius: 12px; background: #1B2448; position: relative; overflow: hidden"><span style="position: absolute; left: 50%; top: 50%; width: 190px; height: 190px; margin: -95px 0 0 -95px; border-radius: 16px; border: 2px solid rgba(255,255,255,0.9); box-shadow: 0 0 0 400px rgba(8,6,40,0.45)"></span></div>',
        '<p style="flex: none; margin: 14px 0 0; text-align: center; font-size: 13px; line-height: 1.45; color: #5C6279">{{t.scanHint}}</p>',
        '<div style="flex: 1; min-height: 12px"></div>',
        '<button type="button" style="%s">{{t.scanAgain}}</button>' % WHITE,
    ]), back='goAtmWithdraw')
    P['contacts'] = page('pgContacts', 'contactsBar', '\n'.join([
        '<button type="button" style="%s">{{t.addContact}}</button>' % WHITE,
        '<input id="pkContactSearch" type="search" aria-label="{{t.searchContacts}}" placeholder="{{t.searchContacts}}" value="{{contactQuery}}" onChange="{{onContactQuery}}" style="flex: none; margin-top: 16px; height: 56px; box-sizing: border-box; border-radius: 999px; border: 1px solid rgba(18,26,58,0.12); background: #EDEEF4; padding: 0 24px; font-size: 18px; color: #121A3A; box-shadow: inset 0 1px 1px rgba(16,40,95,0.22), 0 1px 1px #FFFFFF">',
        '<!-- The saved contacts. Since post-KYC build 17 a row is a button: a tap opens Send Dollars to that contact, as in the app (since build 26 the amount page of the board Send, through the flow player). -->\n'
        '<ul aria-label="{{t.contactsBar}}" style="flex: none; margin: 12px 0 0; padding: 0; list-style: none; display: flex; flex-direction: column">\n<sc-for list="{{contactList}}" as="c" hint-placeholder-count="5">\n'
        + MP.contact_row(sys.modules[__name__], chev) + '\n</sc-for>\n</ul>',
        '<sc-if value="{{noContacts}}" hint-placeholder-val="{{ false }}">\n<p style="flex: none; margin: 20px 0 0; font-size: 14px; line-height: 18px; color: #5C6279">{{t.noContacts}}</p>\n</sc-if>',
        '<!-- Find and manage contacts: a box that opens and closes. -->',
        '<div style="flex: none; margin-top: 32px; %s; display: flex; flex-direction: column"><button type="button" aria-expanded="{{findOpen}}" onClick="{{toggleFind}}" style="display: flex; align-items: center; gap: 10px; min-height: 44px; margin: -8px 0; padding: 0; border: 0; background: transparent; color: {{navy}}; font-family: inherit; font-size: 16px; line-height: 20px; font-weight: 600; text-align: left; cursor: pointer"><span style="flex: 1">{{t.findHead}}</span><svg aria-hidden="true" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="{{navy}}" stroke-width="2.5" stroke-linecap="round" style="flex: none; display: block"><path d="M5 12h14"></path><path d="M12 5v14" style="display: {{findPlus}}"></path></svg></button>' % BOX
        + '<sc-if value="{{findOpen}}" hint-placeholder-val="{{ true }}"><div style="display: flex; flex-direction: column; margin-top: 14px">'
        + '<p style="%s">{{t.findBody}}</p>' % BODY
        + '<button type="button" style="%s; margin-top: 16px">{{t.findBtn}}</button>' % WHITE
        + '<p style="margin: 12px 0 0; font-size: 13px; line-height: 1.45; color: #5C6279">{{t.findCount}}</p><p style="margin: 4px 0 0; font-size: 13px; line-height: 1.45; color: #5C6279">{{t.findDone}}</p>'
        + '<button type="button" style="%s; margin-top: 16px">{{t.findRefresh}}</button>' % WHITE
        + '</div></sc-if></div>',
    ]), back='goSettings')
    P['support'] = page('pgSupport', 'support', '\n'.join([
        '<h2 style="%s">{{t.supportTitle}}</h2>' % H2,
        '<p style="%s">{{t.supportBody}}</p>' % BODY,
        '<div style="flex: none; margin-top: 20px">\n' + support + '\n</div>',
        # The surfer, in the room under the three numbers (Jeff, Dec 30: "Lets' go ahed and add the surfing illustration here.").
        illus('surfer'),
    ]))
    # Receive Bitcoin (a first draft, post-KYC build 17).
    P.update(MP.template(sys.modules[__name__], coin))
    # The PIN that turns biometrics on is typed on the master's own PIN screen.
    P['bioPin'] = ('<sc-if value="{{pgBioPin}}" hint-placeholder-val="{{ false }}">\n<div data-pk-page="pgBioPin" style="position: absolute; left: 0; top: 0; width: 390px; height: 844px; z-index: 6">\n'
                   '<dc-import name="PinEnter" lang="{{lang}}" langPill="{{noPill}}" navy="{{navy}}" purpose="bio" next="{{bioPinNext}}" back="{{goSettings}}" forgot="{{goChangePin}}" hint-size="390px,844px">\n</dc-import>\n</div>\n</sc-if>')
    T = {}
    T['photo'] = tray('photoPick', 'photoTitle', 'photoTitle', '\n'.join([
        '<button type="button" onClick="{{photoTake}}" data-btn="primary" style="%s">{{t.photoTake}}</button>' % GOLD,
        '<button type="button" onClick="{{photoTake}}" style="%s; margin-top: 16px">{{t.photoChoose}}</button>' % WHITE,
        '<button type="button" onClick="{{photoClose}}" style="%s">{{t.cancel}}</button>' % LINK,
    ]), 'photoClose')
    T['photo2'] = tray('photoConfirm', 'photoTitle2', 'photoTitle', '\n'.join([
        '<div aria-hidden="true" style="align-self: center; width: 140px; height: 140px; border-radius: 999px; overflow: hidden; margin: 2px 0 24px">%s</div>' % PHOTO,
        '<button type="button" onClick="{{photoUse}}" data-btn="primary" style="%s">{{t.photoUse}}</button>' % GOLD,
        '<button type="button" onClick="{{photoOpen}}" style="%s; margin-top: 16px">{{t.photoOther}}</button>' % WHITE,
        '<button type="button" onClick="{{photoClose}}" style="%s">{{t.cancel}}</button>' % LINK,
    ]), 'photoClose')
    T['atm'] = tray('atmTray', 'atmTrayTitle', 'atmTrayTitle', '\n'.join([
        steps(['tu1', 'tu2', 'tu3']),
        '<button type="button" onClick="{{atmTopUpClose}}" data-btn="primary" style="%s; margin-top: 10px">{{t.done}}</button>' % GOLD,   # 10px and the last row's own 14px
    ]), 'atmTopUpClose')
    # Email Address: the master's email card, view and edit, as it is, on a page of its own (it was on Profile until post-KYC build 10).
    # The torogoz, in the room under the card, while the address is shown (post-KYC build 23; the palm in builds 21 and 22). Not while it is
    # edited: the keyboard takes that room.
    P['email'] = page('pgEmail', 'emailBar', email_cards + '\n<sc-if value="{{viewMode}}" hint-placeholder-val="{{ true }}">\n' + illus('torogoz') + '\n</sc-if>', back='emailBack')

    # ---- Profile itself: white cards on the light page, as Home (Jeff, Dec 30: "card short"). ----
    CHIP = '<span style="flex: none; height: 20px; padding: 0 8px; border-radius: 999px; background: {{chipBg}}; color: {{chipInk}}; display: flex; align-items: center; font-size: 11px; font-weight: 600">{{chipText}}</span>'
    account = '\n'.join([
        '<!-- The account: who, the phone number, the email. -->',
        '<div data-pk-card="account" style="%s">' % CARD,
        '<div style="flex: none; display: flex; align-items: center; gap: 14px; padding: 16px 0">',
        '<!-- The photo is the way to change it: the circle is the button, marked with a small camera. Initials until a photo is chosen; the prototype shows a drawn figure, never a real face. -->',
        '<button type="button" aria-label="{{t.rowPhoto}}" onClick="{{photoOpen}}" data-pk-row="rowPhoto" style="position: relative; width: 52px; height: 52px; flex: none; padding: 0; border: 0; border-radius: 999px; background: transparent; color: {{navy}}; font-family: inherit; cursor: pointer">'
        '<sc-if value="{{noPhoto}}" hint-placeholder-val="{{ true }}"><span aria-hidden="true" style="display: flex; width: 52px; height: 52px; border-radius: 999px; background: #EAECF5; align-items: center; justify-content: center; font-size: 18px; font-weight: 700">{{initials}}</span></sc-if>'
        '<sc-if value="{{hasPhoto}}" hint-placeholder-val="{{ false }}"><span aria-hidden="true" style="display: block; width: 52px; height: 52px; border-radius: 999px; overflow: hidden">' + PHOTO + '</span></sc-if>'
        '<span aria-hidden="true" style="position: absolute; right: -4px; bottom: -4px; width: 24px; height: 24px; border-radius: 999px; background: #FFFFFF; box-shadow: 0 1px 2px rgba(16,39,95,0.35); display: flex; align-items: center; justify-content: center">' + ico(ICONS['camera'], 14) + '</span></button>',
        '<div style="min-width: 0; display: flex; flex-direction: column; gap: 2px"><span style="font-size: 20px; line-height: 24px; font-weight: 700; overflow-wrap: anywhere">{{name}}</span><span style="font-size: 13px; line-height: 16px; color: #5C6279">{{typeLine}}</span></div>',
        '</div>',
        '<sc-if value="{{photoSaved}}" hint-placeholder-val="{{ false }}">\n' + (STATUS % 't.photoSaved').replace('margin: 0 0 16px', 'margin: 0 0 14px') + '\n</sc-if>',
        HAIR,
        '<!-- The phone number: read-only. -->',
        '<div data-pk-row="phone" style="flex: none; display: flex; flex-direction: column; justify-content: center; gap: 3px; min-height: 64px; padding: 8px 0; box-sizing: border-box"><span style="font-size: 13px; line-height: 16px; color: #5C6279">{{t.phoneLabel}}</span><span style="font-size: 15px; line-height: 20px; font-weight: 600">{{phoneValue}}</span></div>',
        HAIR,
        '<!-- The email: one row, with its state; Edit and Resend Link are on its page. A long address is cut with an ellipsis here and shown whole on its page. -->',
        '<button type="button" onClick="{{goEmail}}" data-pk-row="email" style="%s">' % LROW.replace('min-height: 56px', 'min-height: 64px').replace('padding: 0;', 'padding: 8px 0;')
        + '<span style="flex: 1; min-width: 0; display: flex; flex-direction: column; gap: 3px"><span style="display: flex; align-items: center; gap: 8px"><span style="font-size: 13px; line-height: 16px; color: #5C6279">{{t.emailLabel}}</span>'
        + '<sc-if value="{{hasEmail}}" hint-placeholder-val="{{ true }}">' + CHIP + '</sc-if></span>'
        + '<span style="font-size: 15px; line-height: 20px; font-weight: 600; white-space: nowrap; overflow: hidden; text-overflow: ellipsis">{{addrText}}</span></span>' + chev + '</button>',
        '</div>'])
    # "Preference saved." sits under the row Automatic Conversion after Done on that page (post-KYC build 30), as "Profile photo updated." sits
    # under the photo. Only one of the two lines shows: the newer one.
    AUTO_SAVED = '\n<sc-if value="{{autoSaved}}" hint-placeholder-val="{{ false }}">\n' + (STATUS % 't.autoSaved').replace('margin: 0 0 16px', 'margin: 0 0 14px') + '\n</sc-if>'
    money = '<!-- Money. Top Up Your Chivo opens the website. -->\n<div data-pk-card="money" style="%s">\n' % CARD + lrows([('cash', 'rowAtm', 'goAtm'), ('plus', 'rowTopUp', None, 'https://www.chivowallet.com/recarga.html'), ('swap', 'auto', 'goAuto')], chev, extra=AUTO_SAVED) + '\n</div>'
    helpc = '<!-- Settings and help. -->\n<div data-pk-card="help" style="%s">\n' % CARD + lrows([('sliders', 'settings', 'goSettings'), ('info', 'more', 'goMore'), ('headset', 'support', 'goSupport')], chev) + '\n</div>'
    # 12px more above Log Out: with the menu at its shortest the button starts just under the fold, so no sliver of it shows above the tab bar.
    # Post-KYC build 18 (Jeff, Dec 30: "we can remove T&C from profile since people already accepted it"): no Terms & Conditions link under
    # Log Out. The terms stay a row of More Information, so they can still be read. The version line sits 16px under Log Out.
    foot = ('<div style="flex: none; display: flex; flex-direction: column; margin-top: 12px">\n' + logout + '\n'
            '<p style="margin: 16px 0 0; text-align: center; font-size: 11px; line-height: 14px; color: #5C6279">{{t.version}}</p>\n</div>')
    main = ('<!-- Profile (post-KYC build 11): white cards on the light page, as Home; it scrolls above the tab bar. -->\n'
            '<div data-pk-profile="1" data-pk-main="1" style="position: absolute; top: 125px; left: 0; right: 0; bottom: 95px; box-sizing: border-box; overflow-y: auto; padding: 16px 20px 20px; display: flex; flex-direction: column; gap: 16px">\n'
            + account + '\n\n' + money + '\n\n' + helpc + '\n\n' + foot + '\n</div>')
    return P, T, main

STR_EN = ("back: 'Back', close: 'Close', done: 'Done', photoSaved: 'Profile photo updated.', emailBar: 'Email Address',\n"
          "    rowPhoto: 'Change Photo', rowAtm: 'ATM', rowTopUp: 'Top Up Your Chivo', opens: 'Opens chivowallet.com', auto: 'Automatic Conversion', settings: 'Settings', more: 'More Information', support: 'Support', version: 'v4.00 Build ###',\n"
          "    photoTitle: 'Profile Photo', photoTake: 'Take Photo', photoChoose: 'Choose From Photos', photoUse: 'Use This Photo', photoOther: 'Choose Another Photo',\n"
          "    setIntro: 'Preferences, security and account', changePin: 'Change PIN', changePhone: 'Change Number', contacts: 'Contacts', bio: 'Face ID / Fingerprint Unlock', language: 'Language', langEs: 'Español', langEn: 'English',\n"
          "    autoNone: 'Do not convert', autoUsd: 'Convert to dollars', autoBtc: 'Convert to Bitcoin', autoIntro: 'Choose what happens to the money you receive.', autoInfoNone: 'Dollars stay dollars. Bitcoin stays Bitcoin.', autoInfoUsd: 'Bitcoin you receive becomes dollars.', autoInfoBtc: 'Dollars you receive become Bitcoin.', autoSaved: 'Preference saved.',\n"
          "    moreBank: 'Bank Withdrawal', moreFaq: 'Frequently Asked Questions', moreTopUp: 'Other Ways to Top Up Chivo', morePrivacy: 'Privacy Policy', moreTerms: 'Terms & Conditions',\n"
          "    atmBar: 'ATMs', atmTopUp: 'Top Up at an ATM', atmWithdraw: 'Withdraw at an ATM', atmTrayTitle: 'Top Up at an ATM', tu1: 'Go to a Chivo ATM.', tu2: 'Insert the cash into the ATM.', tu3: 'Present your QR code on the ATM screen.',\n"
          "    atmWdBar: 'Withdraw Cash at an ATM', atAtm: 'At the ATM', onPhone: 'On your phone', wd1: 'Select the amount you want to withdraw.', wd2: 'Enter your phone number.', wd3: 'Enter the verification code you receive by SMS.', wd4: 'Tap “Scan ATM QR” and scan the code on the ATM’s screen.', wd5: 'Review the withdrawal details and confirm. Then follow the ATM’s instructions to collect your cash.', scanAtm: 'Scan ATM QR',\n"
          "    scanBar: 'Scan ATM', viewSteps: 'View Withdrawal Instructions', scanHint: 'Place the entire QR code inside the frame. Avoid glare and adjust the distance.', scanAgain: 'Scan Again',\n"
          "    contactsBar: 'Chivo Contacts', addContact: 'Add a Contact', searchContacts: 'Search saved contacts', noContacts: 'No saved contact matches.', findHead: 'Find and Manage Contacts', findBody: 'Use phone numbers from the contacts you allow to find Chivo users and save matches to your Chivo account. Contact names and photos are not uploaded. You can also enter a recipient manually.', findBtn: 'Find Chivo Contacts', findCount: 'Phone numbers checked: 240 · Remaining: 0', findDone: 'Matching complete. Saved contacts are shown above.', findRefresh: 'Refresh Saved Contacts',\n"
          "    supportTitle: 'Chivo Support', supportBody: 'If you have questions, contact Chivo Support:', sv: 'El Salvador', us: 'United States', intl: 'International',\n    ")
STR_ES = ("back: 'Atrás', close: 'Cerrar', done: 'Listo', photoSaved: 'Foto de perfil actualizada.', emailBar: 'Correo electrónico',\n"
          "    rowPhoto: 'Cambiar foto', rowAtm: 'Cajero', rowTopUp: 'Recarga tu Chivo', opens: 'Abre chivowallet.com', auto: 'Conversión automática', settings: 'Configuración', more: 'Más información', support: 'Soporte', version: 'v4.00 Compilación ###',\n"
          "    photoTitle: 'Foto de perfil', photoTake: 'Tomar foto', photoChoose: 'Elegir de tus fotos', photoUse: 'Usar esta foto', photoOther: 'Elegir otra foto',\n"
          "    setIntro: 'Preferencias, seguridad y cuenta', changePin: 'Cambiar PIN', changePhone: 'Cambiar número', contacts: 'Contactos', bio: 'Desbloqueo con Face ID o huella', language: 'Idioma', langEs: 'Español', langEn: 'English',\n"
          "    autoNone: 'No convertir', autoUsd: 'Convertir a dólares', autoBtc: 'Convertir a Bitcoin', autoIntro: 'Elige qué pasa con el dinero que recibes.', autoInfoNone: 'Los dólares se quedan en dólares. El Bitcoin se queda en Bitcoin.', autoInfoUsd: 'El Bitcoin que recibas se convierte a dólares.', autoInfoBtc: 'Los dólares que recibas se convierten a Bitcoin.', autoSaved: 'Preferencia guardada.',\n"
          "    moreBank: 'Retiro bancario', moreFaq: 'Preguntas frecuentes', moreTopUp: 'Otras formas de recargar Chivo', morePrivacy: 'Política de Privacidad', moreTerms: 'Términos y Condiciones',\n"
          "    atmBar: 'Cajeros', atmTopUp: 'Recargar en un cajero', atmWithdraw: 'Retirar en un cajero', atmTrayTitle: 'Recarga en un cajero', tu1: 'Ve a un cajero Chivo.', tu2: 'Inserta el efectivo en el cajero.', tu3: 'Presenta tu código QR en la pantalla del cajero.',\n"
          "    atmWdBar: 'Retira efectivo en un cajero', atAtm: 'En el cajero', onPhone: 'En tu teléfono', wd1: 'Selecciona el monto que quieres retirar.', wd2: 'Ingresa tu número de celular.', wd3: 'Ingresa el código de verificación que recibas por SMS.', wd4: 'Toca “Escanear QR del cajero” y escanea el código que muestra el cajero.', wd5: 'Revisa los detalles del retiro y confirma. Luego sigue las instrucciones del cajero para recoger tu efectivo.', scanAtm: 'Escanear QR del cajero',\n"
          "    scanBar: 'Escanear cajero', viewSteps: 'Ver instrucciones de retiro', scanHint: 'Coloca todo el código QR dentro del marco. Evita reflejos y ajusta la distancia.', scanAgain: 'Escanear de nuevo',\n"
          "    contactsBar: 'Contactos Chivo', addContact: 'Agregar un contacto', searchContacts: 'Buscar contactos guardados', noContacts: 'Ningún contacto guardado coincide.', findHead: 'Buscar y administrar contactos', findBody: 'Usa los números de teléfono de los contactos que permitas para encontrar usuarios de Chivo y guardar las coincidencias en tu cuenta Chivo. Los nombres y las fotos de los contactos no se suben. También puedes ingresar un destinatario manualmente.', findBtn: 'Buscar contactos Chivo', findCount: 'Números revisados: 240 · Restantes: 0', findDone: 'Búsqueda completa. Los contactos guardados se muestran arriba.', findRefresh: 'Actualizar contactos guardados',\n"
          "    supportTitle: 'Soporte Chivo', supportBody: 'Si tienes preguntas, contacta a Soporte Chivo:', sv: 'El Salvador', us: 'Estados Unidos', intl: 'Internacional',\n    ")

LOCALS = '''    // ---- The Profile section (post-KYC): which page shows, and the state of each. ----
    var pg = this.pg(), go = function (p) { return function () { self.go(p); }; };
    // The stored choice is the flow player's (props auto, onAuto), as the photo is: it is still there after a visit to Home (post-KYC build 30).
    var auto = (typeof this.props.onAuto === 'function' ? this.props.auto : s.auto) || 'none', autoDraft = s.autoDraft || auto;
    var rad = function (on) { return { is: on ? 'true' : 'false', border: on ? '2px solid ' + navy : '1px solid #E2DDD1', dot: on ? navy : '#C9C3B5', fill: on ? navy : 'transparent' }; };
    var rNone = rad(autoDraft === 'none'), rUsd = rad(autoDraft === 'usd'), rBtc = rad(autoDraft === 'btc');
    var bioOn = typeof this.props.onBio === 'function' ? this.props.bio === 'on' : !!s.bioOn;
    var hasPhoto = typeof this.props.onPhoto === 'function' ? this.props.photo === 'on' : !!s.photo;
    var CONTACTS = ['Ana Sofía Rivas', 'Carlos Menjívar', 'Elena Portillo', 'Jorge Alvarenga', 'Rosa Campos'];
    var q = (s.contactQuery || '').trim().toLowerCase();
    var shown = CONTACTS.filter(function (n) { return !q || n.toLowerCase().indexOf(q) >= 0; });
    var setLang = function (l) { if (typeof self.props.onLang === 'function') self.props.onLang(l); else self.setState({ langOverride: l }); };
'''
VALUES = '''      // ---- The Profile section (post-KYC) ----
      noPill: false, pgNone: pg === '',
      pgEmail: pg === 'email', pgSettings: pg === 'settings', pgAuto: pg === 'auto', pgMore: pg === 'more', pgAtm: pg === 'atm', pgAtmWithdraw: pg === 'atmWithdraw', pgAtmScan: pg === 'atmScan', pgContacts: pg === 'contacts', pgSupport: pg === 'support', pgBioPin: pg === 'bioPin',
      pgBack: go(''), goSettings: go('settings'),
      // The email has a page of its own; it opens in view, and leaving it drops an edit that was not saved. Change Email on the reminder of Home opens it in edit (prop startEdit).
      goEmail: function () { self.setState({ editing: false, draft: undefined, touched: false }); self.go('email'); }, emailBack: function () { self.setState({ editing: false, draft: undefined, touched: false }); self.go(''); },
      goAuto: function () { self.setState({ autoDraft: undefined, autoSaved: false }); self.go('auto'); }, goMore: go('more'), goAtm: go('atm'), goAtmWithdraw: go('atmWithdraw'), goAtmScan: go('atmScan'), goContacts: go('contacts'), goSupport: go('support'),
      // Change PIN and Change Number leave Profile for the master's flows, at their identity check (Jeff, Dec 29).
      goChangePin: function () { if (typeof self.props.changePin === 'function') self.props.changePin(); },
      goChangePhone: function () { if (typeof self.props.changePhone === 'function') self.props.changePhone(); },
      // The photo: initials until one is chosen; the prototype shows a drawn figure, never a real face.
      hasPhoto: hasPhoto, noPhoto: !hasPhoto, photoPick: s.photoTray === 'pick', photoConfirm: s.photoTray === 'confirm', photoSaved: !!s.photoSaved,
      photoOpen: function () { self.setState({ photoTray: 'pick', photoSaved: false }); }, photoTake: function () { self.setState({ photoTray: 'confirm' }); },
      photoUse: function () { self.setState({ photoTray: null, photoSaved: true, autoSaved: false }); self.setPhoto(true); }, photoClose: function () { self.setState({ photoTray: null }); },
      // Automatic conversion: the choice is saved by Done. Each choice carries its own line (post-KYC build 21), so no text changes with the choice.
      autoIsNone: rNone.is, autoIsNoneBorder: rNone.border, autoIsNoneDot: rNone.dot, autoIsNoneFill: rNone.fill, autoNone: function () { self.setState({ autoDraft: 'none', autoSaved: false }); },
      autoIsUsd: rUsd.is, autoIsUsdBorder: rUsd.border, autoIsUsdDot: rUsd.dot, autoIsUsdFill: rUsd.fill, autoUsd: function () { self.setState({ autoDraft: 'usd', autoSaved: false }); },
      autoIsBtc: rBtc.is, autoIsBtcBorder: rBtc.border, autoIsBtcDot: rBtc.dot, autoIsBtcFill: rBtc.fill, autoBtc: function () { self.setState({ autoDraft: 'btc', autoSaved: false }); },
      autoSaved: !!s.autoSaved,
      // Done stores the choice and returns to Profile, which shows "Preference saved." under the row (post-KYC build 30; Jeff, Dec 31).
      autoDone: function () { self.setAuto(autoDraft); self.setState({ autoDraft: undefined, autoSaved: true, photoSaved: false }); self.go(''); },
      // Biometrics: on asks for the PIN (the master's PIN screen), then the phone's own check; off asks nothing.
      bioOn: bioOn ? 'true' : 'false', bioTrack: bioOn ? '#243374' : '#C9CDDB', bioRing: bioOn ? '2px solid #F9AE00' : '0', bioKnob: bioOn ? '23px' : '3px',
      toggleBio: function () { if (bioOn) self.setBio(false); else self.go('bioPin'); },
      bioPinNext: function () { self.go('settings'); self.bioCheck(); },
      // The phone's own check (the simulation of the biometric offer, L5): shown over Settings only.
      bioOsOpen: !!s.bioDialog && pg === 'settings', showIosAlert: s.bioDialog === 'iosAlert', showIosScan: s.bioDialog === 'iosScan', showAndroidSheet: s.bioDialog === 'androidSheet',
      iosAllow: function () { self.setState({ bioPerm: 'allowed' }); self.bioScan(); }, iosDeny: function () { self.setState({ bioDialog: null }); },
      androidScan: function () { self.setState({ bioDialog: null }); self.setBio(true); }, androidCancel: function () { self.setState({ bioDialog: null }); },
      // Language: the app's own setting, the same one the switch on Welcome sets, and drawn as that switch: the chosen language in gold.
      langIsEs: lang === 'es' ? 'true' : 'false', esSeg: lang === 'es' ? '#243374' : 'transparent', esInk: lang === 'es' ? '#FFFFFF' : '#121A3A', pickEs: function () { setLang('es'); },
      langIsEn: lang !== 'es' ? 'true' : 'false', enSeg: lang !== 'es' ? '#243374' : 'transparent', enInk: lang !== 'es' ? '#FFFFFF' : '#121A3A', pickEn: function () { setLang('en'); },
      // ATM: Top Up at an ATM opens Receive Bitcoin with the three steps as a tray over it, as the app does (post-KYC build 17; builds 10 to 16 had the
      // tray over ATMs, because Receive was not drawn). Done, or a tap outside, leaves the person on their code; the back arrow there returns to ATMs.
      atmTray: !!s.atmTray && pg === 'receive', atmTopUpOpen: function () { self.setState({ atmTray: true, recvVia: 'atm', recvCopied: false }); self.go('receive'); }, atmTopUpClose: function () { self.setState({ atmTray: false }); },
      // Contacts: sample names; the search filters them. A tap on one opens Send Dollars to that contact (post-KYC build 17): since build 26 the amount page of the
      // board Send, which the flow player opens (prop send).
      contactQuery: s.contactQuery || '', onContactQuery: function (e) { self.setState({ contactQuery: e.target.value || '' }); },
      contactList: shown.map(function (n) { return { name: n, initials: initials(n), open: function () { if (typeof self.props.send === 'function') self.props.send(n); } }; }), noContacts: shown.length === 0,
      findOpen: s.findOpen !== false, findPlus: s.findOpen !== false ? 'none' : 'inline', toggleFind: function () { self.setState({ findOpen: s.findOpen === false }); },
'''
METHODS = '''  // The page of the Profile section that shows: '' is Profile itself. In the flow the flow player holds it (props page and onPage), so that JUMP,
  // SCREEN NAME and the back arrows agree; opened on its own, the board holds it.
  pg() { return typeof this.props.onPage === 'function' ? (this.props.page || '') : ((this.state && this.state.pg) || this.props.page || ''); }
  go(p) { if (typeof this.props.onPage === 'function') this.props.onPage(p || ''); else this.setState({ pg: p || '' }); }
  // Biometric login is the flow's own setting (the offer of L5 sets it, the unlock screen reads it); opened on its own, the board keeps it.
  setBio(on) { if (typeof this.props.onBio === 'function') this.props.onBio(!!on); else this.setState({ bioOn: !!on }); }
  // The profile photo is the flow's own too, so that the profile circle of Home shows it (post-KYC build 16); opened on its own, the board keeps it.
  setPhoto(on) { if (typeof this.props.onPhoto === 'function') this.props.onPhoto(!!on); else this.setState({ photo: !!on }); }
  setAuto(v) { if (typeof this.props.onAuto === 'function') this.props.onAuto(v); else this.setState({ auto: v }); }
  // After the PIN the phone runs its own check: on iOS the one-time permission alert and then the Face ID scan, on Android the fingerprint sheet.
  bioCheck() { var st = this.state || {}; if ((this.props.platform || 'ios') === 'android') { this.setState({ bioDialog: 'androidSheet' }); return; } if ((st.bioPerm || 'ask') === 'ask') { this.setState({ bioDialog: 'iosAlert' }); return; } this.bioScan(); }
  bioScan() { var self = this; if (this.bioTimer) clearTimeout(this.bioTimer); this.setState({ bioDialog: 'iosScan' }); this.bioTimer = setTimeout(function () { self.bioTimer = null; self.setState({ bioDialog: null }); self.setBio(true); }, 1100); }
  componentWillUnmount() { if (this.bioTimer) clearTimeout(this.bioTimer); if (this.copyTimer) clearTimeout(this.copyTimer); }
'''
PAGE_NAMES = ("{ '': L('Profile', 'Perfil'), email: L('Email Address', 'Correo electrónico'), settings: L('Settings', 'Configuración'), auto: L('Automatic Conversion', 'Conversión automática'), more: L('More Information', 'Más información'), atm: L('ATMs', 'Cajeros'), "
              "atmWithdraw: L('Withdraw Cash at an ATM', 'Retira efectivo en un cajero'), atmScan: L('Scan ATM', 'Escanear cajero'), contacts: L('Chivo Contacts', 'Contactos Chivo'), support: L('Support', 'Soporte'), bioPin: L('PIN for biometrics', 'PIN para biometría'), " + MP.PAGE_NAMES + " }")
DEV_ROWS = ("      { k: L('Section', 'Sección'), v: L('Page: ', 'Página: ') + (" + PAGE_NAMES + ")[this.pg()] + L('\\nProfile → the photo (Change Photo, a tray), the email row (the page Email Address: Edit, Resend Link), ATM, Top Up Your Chivo (opens chivowallet.com/recarga.html), Automatic Conversion, Settings, More Information, Support, Log Out. Terms & Conditions is not on Profile: people accepted the terms at registration, and they stay a row of More Information (Jeff, Dec 30)\\nSettings → Change PIN, Change Number, Contacts, the biometric switch, Language\\nATM → Top Up at an ATM (its three steps, a tray over Receive Bitcoin), Withdraw Cash at an ATM → Scan ATM\\nMore Information → Frequently Asked Questions and Other Ways to Top Up Chivo open chivowallet.com/preguntas-frecuentes.html and chivowallet.com/como-recargar.html, as the app does; Privacy Policy and Terms & Conditions open chivowallet.com/politica-de-privacidad.html and chivowallet.com/terminos-y-condiciones.html, the pages the registration’s privacy notice links to; its other row, Bank Withdrawal, was not captured\\nChivo Contacts → a saved contact → Send Dollars, the amount · Send.dc.html (page amount)\\nReceive Bitcoin is a first draft with DEV rows of its own (JUMP M1)', "
            "'\\nPerfil → la foto (Cambiar foto, una bandeja), la fila del correo (la página Correo electrónico: Editar, Reenviar enlace), Cajero, Recarga tu Chivo (abre chivowallet.com/recarga.html), Conversión automática, Configuración, Más información, Soporte, Cerrar sesión. Términos y Condiciones no está en Perfil: las personas aceptaron los términos al registrarse, y siguen como una fila de Más información (Jeff, 30 dic)\\nConfiguración → Cambiar PIN, Cambiar número, Contactos, el interruptor de biometría, Idioma\\nCajero → Recargar en un cajero (sus tres pasos, una bandeja sobre Recibir Bitcoin), Retira efectivo en un cajero → Escanear cajero\\nMás información → Preguntas frecuentes y Otras formas de recargar Chivo abren chivowallet.com/preguntas-frecuentes.html y chivowallet.com/como-recargar.html, como en la app; Política de Privacidad y Términos y Condiciones abren chivowallet.com/politica-de-privacidad.html y chivowallet.com/terminos-y-condiciones.html, las páginas a las que enlaza el aviso de privacidad del registro; su otra fila, Retiro bancario, no tiene capturas\\nContactos Chivo → un contacto guardado → Enviar dólares, el monto · Send.dc.html (página amount)\\nRecibir Bitcoin es un primer borrador con sus propias filas DEV (IR A M1)') },\n"
            "      { k: L('Section rules', 'Reglas de la sección'), v: L('Layout: Profile is white cards on the light page, as Home. A menu is plain rows: a line icon, the label, a chevron, a hairline between rows. The grey row with the icon in a circle is for a choice between a few things, the Support numbers\\nA row that opens a website shows the arrow leaving a box where the chevron is, and a second line that names the site (Opens chivowallet.com): Top Up Your Chivo on Profile, and on More Information Frequently Asked Questions, Other Ways to Top Up Chivo, Privacy Policy and Terms & Conditions. Today’s app opens each of these pages in its in-app browser, and the pages exist in Spanish only. A row that stays in the app keeps the chevron\\nA numbered step is a row: the number’s circle is centred on its step’s text, however many lines the text takes, and a hairline parts the steps (the tray Top Up at an ATM). Withdraw Cash at an ATM is a timeline (Jeff, Dec 31): its five steps stand on one rail, a 2px line that links the numbers from the first to the last, with no hairlines; each place is a chip on the rail, At the ATM and On your phone, so the place is said once and not in every step; the chip and the numbers of the part that happens in the app, On your phone, are navy with white letters, and the part at the machine is light\\nA page that is a short menu or one card carries one drawing in the room it leaves, and no drawing shows twice after log in: the surfer on Support, the National Palace on Settings, the Izalco volcano on ATMs, the palm on More Information, the torogoz on Email Address (while the address is shown, not while it is edited); Home has the Maquilishuat with its pink blossom while there are no transactions. Two drawings also show before log in: the torogoz on Submitting Your Registration and the National Palace on Politically Exposed Person (master build 876). The drawing shrinks with the room, as the master’s drawings do. Automatic Conversion has none, because it holds a decision and a main button\\nThe photo is the control that changes it; once set it also shows in the profile circle of Home\\nThe email is one row on Profile, with its state; Edit and Resend Link are on its page, Email Address, and Change Email on the reminder of Home opens that page in edit\\nOn the page Email Address a long address breaks after the @ and before a dot, and inside a word only when one part is longer than the line by itself; on Profile’s row it stays on one line and is cut with an ellipsis. The break is for the eye only: the address is stored, copied and read out as it was typed\\nChange PIN and Change Number open the identity check of Reset Your PIN and of Change Number: a PIN or a number changes only after a full ID check\\nBiometrics: turning it on asks for the PIN and then the phone’s own Face ID or fingerprint check, and only a passed check turns it on; turning it off asks nothing; it is the same setting the biometric offer sets and the unlock screen reads\\nAutomatic Conversion: one line says what the page is for and each choice says what it does on a second line, so nothing has to be tapped to read it. Done stores the choice and returns to Profile, where “Preference saved.” shows under the row Automatic Conversion (Jeff, Dec 31); the back arrow leaves without storing. Today’s app stays on the page after Done and shows the line there\\nThe switch is navy when on and grey when off. The phone’s own switch tinted navy does it; the gold ring drawn here when it is on is not required\\nLanguage changes the language of the whole app. In Settings the chosen language is navy with white letters; on Welcome it is gold, because there the switch sits on navy\\nSupport shows the three Chivo Support numbers, on a page of the app (Jeff, Dec 30). Today’s app has no such page: its row Support opens chivowallet.com/index.html#contacto in its in-app browser\\nLog Out logs out at once, with no question first, and opens Welcome, as today’s app does\\nThe app has no sky and no “Follow El Salvador time” setting in 4.0, and Settings has no row Profile', "
            "'Diseño: Perfil son tarjetas blancas sobre la página clara, como Inicio. Un menú son filas simples: un ícono de línea, la etiqueta, una flecha, una línea fina entre filas. La fila gris con el ícono en un círculo es para elegir entre pocas cosas, los números de Soporte\\nUna fila que abre un sitio web muestra la flecha que sale de un cuadro donde va la flecha de avance, y una segunda línea que nombra el sitio (Abre chivowallet.com): Recarga tu Chivo en Perfil y, en Más información, Preguntas frecuentes, Otras formas de recargar Chivo, Política de Privacidad y Términos y Condiciones. La app de hoy abre cada una de estas páginas en su navegador dentro de la app, y las páginas existen solo en español. Una fila que se queda en la app conserva la flecha de avance\\nUn paso numerado es una fila: el círculo del número va centrado con el texto de su paso, por muchas líneas que ocupe, y una línea fina separa los pasos (la bandeja Recargar en un cajero). Retira efectivo en un cajero es una línea de tiempo (Jeff, 31 dic): sus cinco pasos van sobre un riel, una línea de 2px que une los números del primero al último, sin líneas finas; cada lugar es una etiqueta sobre el riel, En el cajero y En tu teléfono, así el lugar se dice una vez y no en cada paso; la etiqueta y los números de la parte que ocurre en la app, En tu teléfono, son azul marino con letras blancas, y la parte en el cajero es clara\\nUna página que es un menú corto o una sola tarjeta lleva una ilustración en el espacio que deja, y ninguna ilustración se repite después de iniciar sesión: el surfista en Soporte, el Palacio Nacional en Configuración, el volcán de Izalco en Cajeros, la palmera en Más información, el torogoz en Correo electrónico (mientras se muestra la dirección, no mientras se edita); Inicio lleva el maquilishuat con su flor rosada mientras no hay transacciones. Dos ilustraciones también aparecen antes de iniciar sesión: el torogoz en Enviando tu registro y el Palacio Nacional en Persona expuesta políticamente (compilación 876 del maestro). La ilustración se encoge con el espacio, como las del maestro. Conversión automática no lleva ninguna, porque tiene una decisión y un botón principal\\nLa foto es el control que la cambia; una vez elegida también se muestra en el círculo de perfil de Inicio\\nEl correo es una fila en Perfil, con su estado; Editar y Reenviar enlace están en su página, Correo electrónico, y Cambiar correo en el aviso de Inicio abre esa página en edición\\nEn la página Correo electrónico una dirección larga se corta después de la @ y antes de un punto, y dentro de una palabra solo cuando una parte es más larga que la línea; en la fila de Perfil queda en una sola línea y se recorta con puntos suspensivos. El corte es solo para la vista: la dirección se guarda, se copia y se lee tal como se escribió\\nCambiar PIN y Cambiar número abren la verificación de identidad de Restablece tu PIN y de Cambia tu número: un PIN o un número solo cambia tras una verificación completa de identidad\\nBiometría: activarla pide el PIN y luego la verificación de Face ID o huella del propio teléfono, y solo una verificación aprobada la activa; desactivarla no pide nada; es el mismo ajuste que fija la oferta de biometría y que lee la pantalla de desbloqueo\\nConversión automática: una línea dice para qué es la página y cada opción dice lo que hace en una segunda línea, así no hay que tocar nada para leerlo. Listo guarda la elección y vuelve a Perfil, donde “Preferencia guardada.” aparece bajo la fila Conversión automática (Jeff, 31 dic); la flecha de atrás sale sin guardar. La app de hoy se queda en la página después de Listo y muestra la línea ahí\\nEl interruptor es azul marino encendido y gris apagado. Sirve el interruptor del propio teléfono teñido de azul marino; el anillo dorado que se dibuja aquí cuando está encendido no es obligatorio\\nIdioma cambia el idioma de toda la app. En Configuración el idioma elegido va en azul marino con letras blancas; en Bienvenida va en dorado, porque ahí el interruptor está sobre azul marino\\nSoporte muestra los tres números de Soporte Chivo, en una página de la app (Jeff, 30 dic). La app de hoy no tiene esa página: su fila Soporte abre chivowallet.com/index.html#contacto en su navegador dentro de la app\\nCerrar sesión cierra la sesión de inmediato, sin preguntar antes, y abre Bienvenida, como la app de hoy\\nLa app no tiene cielo ni el ajuste “Seguir la hora de El Salvador” en 4.0, y Configuración no tiene la fila Perfil') },\n"
            "      { k: L('Section: not captured', 'Sección: sin capturas'), v: L('Drawn as far as the app’s captures go, so these do nothing here: one row of More Information (Bank Withdrawal); Add a Contact; Find Chivo Contacts and Refresh Saved Contacts; what follows the ATM scan\\nNot confirmed by a capture: what each choice of Automatic Conversion converts. The lines under the choices are written from the app’s one sentence (“Money you receive will automatically be converted to dollars.”): whether Convert to dollars covers all Bitcoin received, and Convert to Bitcoin every dollar that arrives, top-ups included, is to be confirmed\\nDemo: the photo is a drawn figure; any six digits pass as the PIN; the contacts are sample names; the phone’s own check after the PIN is the simulation of the biometric offer (L5): on iOS the permission alert the first time and then the Face ID scan, on Android the fingerprint sheet (board property platform)', "
            "'Dibujado hasta donde llegan las capturas de la app, así que aquí no hacen nada: una fila de Más información (Retiro bancario); Agregar un contacto; Buscar contactos Chivo y Actualizar contactos guardados; lo que sigue al escaneo del cajero\\nSin confirmar con una captura: qué convierte cada opción de Conversión automática. Las líneas bajo las opciones están escritas a partir de la única frase de la app (“Money you receive will automatically be converted to dollars.”): falta confirmar si Convertir a dólares cubre todo el Bitcoin recibido, y Convertir a Bitcoin cada dólar que llega, incluidas las recargas\\nDemo: la foto es una figura dibujada; seis dígitos cualesquiera pasan como PIN; los contactos son nombres de ejemplo; la verificación del propio teléfono tras el PIN es la simulación de la oferta de biometría (L5): en iOS la alerta de permiso la primera vez y luego el escaneo de Face ID, en Android la hoja de huella (propiedad platform del tablero)') },\n")

def bio_dialogs(offer):
    """The phone's own Face ID and fingerprint dialogs and their words, taken as they are from the master's biometric offer (L5),
    so that the check that follows the PIN in Settings is the same simulation and stays the master's own."""
    a = offer.index('<!-- Simulated iOS Face ID permission alert')
    b = offer.index('<!-- Prototype only: language pill for a board opened on its own')
    blk = offer[a:b].rstrip()
    assert blk.count('<sc-if') == 3 and blk.count('</sc-if>') == 3, 'bio dialogs'
    blk = blk.replace("Don't Allow falls back to the PIN with nothing enabled.", "Don't Allow leaves the switch off.").replace('and continues with biometric login enabled.', 'and turns the switch on.').replace('the user stays on the offer.', 'the switch stays off.')
    strs = {}
    for k in ['iosTitle', 'iosBody', 'iosDeny', 'iosAllow', 'andSubtitle', 'andHint', 'andCancel']:
        v = re.findall(k + r": ('(?:[^'\\]|\\.)*')", offer)
        assert len(v) == 2, ('bio dialogs: ' + k, v)
        strs[k] = v
    wrap = ('<!-- The phone\'s own check after the PIN (Settings, the biometric switch): the simulated dialogs of the biometric offer (L5), as they are. Only a passed check turns the switch on. -->\n'
            '<sc-if value="{{bioOsOpen}}" hint-placeholder-val="{{ false }}">\n<div data-pk-os="1" style="position: absolute; left: 0; top: 0; width: 390px; height: 844px; z-index: 30">\n' + blk + '\n</div>\n</sc-if>')
    return wrap, ''.join("%s: %s, " % (k, strs[k][0]) for k in strs), ''.join("%s: %s, " % (k, strs[k][1]) for k in strs)

ADDR_SPAN = '<span style="font-size: 16px; line-height: 22px; font-weight: 600; overflow-wrap: anywhere">{{addrText}}</span>'
# Where a long address may break: a zero-width space after the @ and before each dot. It is written as a JavaScript escape, so no board holds
# the invisible character itself. It is how the prototype shows the rule; the address itself never changes (see the DEV row Section rules).
ADDR_BREAK_JS = r"String(%s).replace(/@/g, '@\u200B').replace(/\./g, '\u200B.')"

def apply(t, rep, support, offer, coin, build):
    """Profile board in, Profile board with the section out. `rep(t, a, b, what, n=1)` is postkyc's exact-count replace."""
    svgs = re.findall(r'<svg.*?</svg>', support, re.S)
    chev = svgs[1]
    os_blk, os_en, os_es = bio_dialogs(offer)
    # Helmet: children of a scrolling panel keep their height; the thin scrollbar of Home's list.
    t = rep(t, 'input:focus{outline:2px solid #F9AE00;outline-offset:1px}\n',
            'input:focus{outline:2px solid #F9AE00;outline-offset:1px}\n'
            '/* Profile section (post-KYC): a panel that scrolls keeps its children at their height; the thin scrollbar of Home. */\n'
            '[data-pk-profile]>*{flex-shrink:0}\n[data-pk-profile]{scrollbar-gutter:auto}\n'
            '@supports not selector(::-webkit-scrollbar){[data-pk-profile]{scrollbar-width:thin;scrollbar-color:#C9CDDB transparent}}\n'
            '[data-pk-profile]::-webkit-scrollbar{width:4px}[data-pk-profile]::-webkit-scrollbar-thumb{background:#C9CDDB;border-radius:999px}[data-pk-profile]::-webkit-scrollbar-button{display:none}\n', 'Profile: helmet')
    # The master's email card, view and edit, is lifted out as it is: it goes onto the page Email Address.
    a = t.index('<!-- Email card: view mode. -->')
    e = t.index('<!-- Email card: edit mode.', a)
    e = t.index('</sc-if>', t.index('</sc-if>', t.index('{{t.remove}}', e)) + 8) + len('</sc-if>')
    email_cards = t[a:e]
    assert email_cards.count('<sc-if') == email_cards.count('</sc-if>') == 7 and 'value="{{viewMode}}"' in email_cards and 'value="{{editMode}}"' in email_cards, 'Profile: the email cards'
    # Post-KYC build 12 (Jeff, Dec 30: "yes lets do this"): on its page a long address breaks after the @ and before a dot, not in the
    # middle of a word. The card's own overflow-wrap stays for a part that is longer than the line by itself. ADDR_SPAN is the master's span.
    assert email_cards.count(ADDR_SPAN) == 1, 'Profile: the address in the email card'
    email_cards = email_cards.replace(ADDR_SPAN, ADDR_SPAN.replace('{{addrText}}', '{{addrBreak}}'))
    m = re.search(r'<button type="button" onClick="\{\{logout\}\}"[^>]*>\{\{t\.logout\}\}</button>', t)
    assert m and 'border: 1.5px solid rgba(18,26,58,0.5)' in m.group(0), 'Profile: Log Out, the white button with the outline'
    P, T, main = template(chev, support, svgs[0], email_cards, m.group(0), coin)
    # Profile's panel is replaced whole: the cards. While a page of the section shows, Profile itself and the tab bar are not drawn under it
    # (nothing behind a page takes the focus).
    a = t.index('<div style="position: absolute; top: 144px; left: 0; right: 0; bottom: 95px; background: #FFFFFF;')
    b = t.index('<!-- Tab bar (post-KYC draft', a)
    assert t[a:b].rstrip().endswith('</div>') and t[a:b].count('{{t.logout}}') == 1, 'Profile: the panel'
    n = t.index('</nav>', b) + len('</nav>')
    t = t[:a] + '<sc-if value="{{pgNone}}" hint-placeholder-val="{{ true }}">\n' + main + '\n\n' + t[b:n] + '\n</sc-if>' + t[n:]
    # The pages and the trays, over the screen, before the language pill.
    anchor = '<!-- Prototype only: language pill for a board opened on its own; hidden in the flow. -->'
    assert t.count(anchor) == 1
    t = t.replace(anchor, '<!-- ===== The pages of the Profile section (post-KYC): layers of this board; see pk/profile_pages.py. ===== -->\n'
                  + '\n\n'.join(P[k] for k in PAGES)
                  + '\n\n<!-- Trays: Change Photo (two steps) and the ATM top-up steps (since post-KYC build 17 over Receive Bitcoin, as in the app). -->\n' + '\n\n'.join(T[k] for k in ['photo', 'photo2', 'atm']) + '\n\n' + os_blk + '\n\n' + anchor)
    # The test pill for the state of the email shows where that state shows: on Profile and on Email Address.
    t = rep(t, '      showEmailPill: true,\n', "      showEmailPill: pg === '' || pg === 'email',\n", 'Profile: email pill')
    # It sits in the navy bar, clear of the account card, and above the page layers so that it shows on Email Address too.
    t = rep(t, 'data-tip-at="side" style="position: absolute; right: 12px; top: 133px; z-index: 5; height: 28px;', 'data-tip-at="side" style="position: absolute; right: 12px; top: 90px; z-index: 7; height: 28px;', 'Profile: email pill place')
    # A page title stays on one line (post-KYC build 31). Its style says white-space: nowrap, but the viewer puts a text that comes from the
    # copy table into a span of its own (.sc-interp), and the shared rule *{text-wrap:pretty} lets that span wrap again. Every title fits but
    # one: in Spanish "Retira efectivo en un cajero" took two lines in the real viewer and ran down to the lower edge of the bar. The renderer
    # draws no such span, so its pictures never showed it; the real viewer does.
    t = rep(t, '</style>\n</helmet>', '[data-pk-page] h1 .sc-interp{text-wrap:nowrap}\n</style>\n</helmet>', 'Profile: page titles on one line')
    # Script.
    t = rep(t, "data-props='{", "data-props='{\"page\":{\"editor\":\"enum\",\"options\":[\"\",\"email\",\"settings\",\"auto\",\"more\",\"atm\",\"atmWithdraw\",\"atmScan\",\"contacts\",\"support\",\"bioPin\",\"receive\"],\"default\":\"\",\"section\":\"Flow\"},\"onPage\":{\"editor\":null},\"send\":{\"editor\":null},\"changePin\":{\"editor\":null},\"changePhone\":{\"editor\":null},\"onLang\":{\"editor\":null},\"bio\":{\"editor\":null},\"onBio\":{\"editor\":null},\"photo\":{\"editor\":null},\"onPhoto\":{\"editor\":null},\"auto\":{\"editor\":null},\"onAuto\":{\"editor\":null},\"platform\":{\"editor\":\"enum\",\"options\":[\"ios\",\"android\"],\"default\":\"ios\",\"section\":\"Flow\"},", 'Profile: props')
    t = rep(t, "  en: { bar: 'Profile', ", "  en: { bar: 'Profile', " + STR_EN + MP.STR_EN + os_en + '\n    ', 'Profile: STR en')
    t = rep(t, "  es: { bar: 'Perfil', ", "  es: { bar: 'Perfil', " + STR_ES + MP.STR_ES + os_es + '\n    ', 'Profile: STR es')
    t = rep(t, "  editing() { var e = this.state && this.state.editing;", METHODS + MP.methods_js(build) + "  editing() { var e = this.state && this.state.editing;", 'Profile: methods')
    t = rep(t, "    var canSave = draftOk && (changed || !has);\n    return {\n      navy: navy,\n", "    var canSave = draftOk && (changed || !has);\n" + LOCALS + MP.locals_js() + "    return {\n      navy: navy,\n" + VALUES + MP.VALUES
            + "      // Email Address: where a long address may break (after the @, before a dot). Profile's row keeps addrText, on one line.\n"
            + "      addrBreak: has ? " + ADDR_BREAK_JS % 'c.addr' + " : T.none,\n", 'Profile: values')
    t = rep(t, "      { k: L('Rule', 'Regla'), v: L('The account’s email: view, add, change.", DEV_ROWS + "      { k: L('Rule', 'Regla'), v: L('The account’s email: view, add, change.", 'Profile: DEV rows')
    # Receive Bitcoin (post-KYC build 17): its own DEV rows while it shows; and what belongs to one visit is dropped when the page is left.
    t = rep(t, "    var key = JSON.stringify(rows);\n    if (key === this.lastReport) return;\n",
            "    var mpg = this.pg(); if (mpg === 'receive') rows = this.moneyRows(mpg, L);   // Receive Bitcoin speaks for itself\n"
            "    var key = JSON.stringify(rows);\n    if (key === this.lastReport) return;\n", 'Profile: DEV rows of the money pages')
    t = rep(t, '  componentDidMount() { this.report(); this.focusEdit(); }\n  componentDidUpdate() { this.report(); this.focusEdit(); }\n',
            '  componentDidMount() { this.report(); this.focusEdit(); this.moneySync(); }\n  componentDidUpdate() { this.report(); this.focusEdit(); this.moneySync(); }\n', 'Profile: money pages, state of one visit')
    return t

def pinenter(t, rep):
    """The master's PIN screen, with one more purpose: the PIN that turns biometrics on, asked from Settings."""
    t = rep(t, '"options":["login","rekyc","add"]', '"options":["login","rekyc","add","bio"]', 'PinEnter: purpose bio')
    t = rep(t, "      barTitle: this.rekyc() ? ", "      barTitle: this.props.purpose === 'bio' ? T.barBio : this.rekyc() ? ", 'PinEnter: bar')
    t = rep(t, "      intro: (this.rekyc() ? ", "      intro: this.props.purpose === 'bio' ? T.introBio : (this.rekyc() ? ", 'PinEnter: intro')
    t = rep(t, "h2: 'Enter Your PIN', intro: 'Enter the 6-digit PIN you use to open Chivo.',", "h2: 'Enter Your PIN', barBio: 'Settings', introBio: 'Enter your PIN to turn on Face ID or fingerprint unlock.', intro: 'Enter the 6-digit PIN you use to open Chivo.',", 'PinEnter: STR en')
    t = rep(t, "h2: 'Ingresa tu PIN', intro: 'Ingresa el PIN de 6 dígitos con el que abres Chivo.',", "h2: 'Ingresa tu PIN', barBio: 'Configuración', introBio: 'Ingresa tu PIN para activar el desbloqueo con Face ID o huella.', intro: 'Ingresa el PIN de 6 dígitos con el que abres Chivo.',", 'PinEnter: STR es')
    return t

# JUMP rows of the section: key, page, English label and row, Spanish label and row.
JROWS_10 = 8   # the rows that post-KYC build 10 added (A2 to A9); Email Address (A10) came with build 11
JROWS = [('profSettings', 'settings', 'Profile: Settings', 'Settings', 'Perfil: Configuración', 'Configuración'),
         ('profAuto', 'auto', 'Profile: Automatic Conversion', 'Automatic Conversion', 'Perfil: Conversión automática', 'Conversión automática'),
         ('profMore', 'more', 'Profile: More Information', 'More Information', 'Perfil: Más información', 'Más información'),
         ('profAtm', 'atm', 'Profile: ATMs', 'ATMs', 'Perfil: Cajeros', 'Cajeros'),
         ('profAtmWd', 'atmWithdraw', 'Profile: Withdraw Cash at an ATM', 'ATM: withdraw', 'Perfil: Retira efectivo en un cajero', 'Cajero: retirar'),
         ('profAtmScan', 'atmScan', 'Profile: Scan ATM', 'ATM: scan', 'Perfil: Escanear cajero', 'Cajero: escanear'),
         ('profContacts', 'contacts', 'Profile: Chivo Contacts', 'Contacts', 'Perfil: Contactos Chivo', 'Contactos'),
         ('profSupport', 'support', 'Profile: Support', 'Support', 'Perfil: Soporte', 'Soporte'),
         ('profEmail', 'email', 'Profile: Email Address (edit, resend)', 'Email Address', 'Perfil: Correo electrónico (editar, reenviar)', 'Correo electrónico')]

def main(t, rep, build):
    """The flow player: it holds the page of the Profile section, lists the pages in the JUMP menu, and starts the two flows that leave Profile."""
    t = rep(t, 'save="{{profileSave}}" logout="{{doLogout}}" back="{{profileBack}}"',
            'save="{{profileSave}}" logout="{{doLogout}}" back="{{profileBack}}" page="{{profilePage}}" onPage="{{profileSetPage}}" changePin="{{profileChangePin}}" changePhone="{{profileChangePhone}}" onLang="{{profileSetLang}}" bio="{{profileBio}}" onBio="{{profileSetBio}}" photo="{{profilePhoto}}" onPhoto="{{profileSetPhoto}}" auto="{{profileAuto}}" onAuto="{{profileSetAuto}}" send="{{profileSend}}"', 'Main: Profile props')
    # The profile photo set on Profile shows in the profile circle of Home too (post-KYC build 16).
    # ...and Receive on Home opens Receive Bitcoin (post-KYC build 17).
    t = rep(t, 'displayName="{{homeName}}" usd="{{homeUsd}}" profile="{{homeProfile}}"', 'displayName="{{homeName}}" usd="{{homeUsd}}" photo="{{profilePhoto}}" profile="{{homeProfile}}" receive="{{homeReceive}}"', 'Main: Home photo and receive props')
    t = rep(t, "      profileBack: function () { self.setState({ screen: 'home', profileEdit: false, childRows: null }); },\n",
            "      profileBack: function () { self.setState({ screen: 'home', profileEdit: false, profilePage: '', childRows: null }); },\n"
            "      // Profile section (post-KYC): the page that shows, and the two flows that leave Profile for the identity check.\n"
            "      profilePage: s.profilePage || '',\n"
            "      profileSetPage: function (p) { self.setState({ profilePage: p || '', childRows: null }); },\n"
            "      profileChangePin: function () { self.setState(Object.assign({ profilePage: '', profileEdit: false, childRows: null }, JUMPS.pinKycIntro.st)); },\n"
            "      profileChangePhone: function () { self.setState(Object.assign({ profilePage: '', profileEdit: false, childRows: null, pcGoal: null, auth: null }, JUMPS.pcIntro.st)); },\n"
            "      profileSetLang: function (l) { self.setState({ lang: l === 'es' ? 'es' : 'en' }); },\n"
            "      // The biometric switch of Settings is the same setting the offer (L5) sets and the unlock screen (L6) reads.\n"
            "      profileBio: s.bioOn ? 'on' : '', profileSetBio: function (on) { self.setState({ bioOn: !!on }); },\n"
            "      // The profile photo: set on Profile, shown there and in the profile circle of Home.\n"
            "      profilePhoto: s.photoSet ? 'on' : '', profileSetPhoto: function (on) { self.setState({ photoSet: !!on }); },\n"
            "      // Automatic Conversion: the choice that Done stored on that page (post-KYC build 30).\n"
            "      profileAuto: s.autoConv || 'none', profileSetAuto: function (v) { self.setState({ autoConv: v === 'usd' || v === 'btc' ? v : 'none' }); },\n", 'Main: Profile handlers')
    t = rep(t, "      homeProfile: function () { self.setState({ screen: 'profile', profileEdit: false, childRows: null }); },", "      homeProfile: function () { self.setState({ screen: 'profile', profileEdit: false, profilePage: '', childRows: null }); },\n"
            "      // Receive on Home opens Receive Bitcoin, a layer of the Profile board for now (post-KYC build 17); its back arrow returns to Home.\n"
            "      homeReceive: function () { self.setState({ screen: 'profile', profileEdit: false, profilePage: 'receive', childRows: null }); },", 'Main: homeProfile and homeReceive')
    t = rep(t, "      homeEditEmail: function () { self.setState({ screen: 'profile', profileEdit: true, childRows: null }); },", "      homeEditEmail: function () { self.setState({ screen: 'profile', profileEdit: true, profilePage: 'email', childRows: null }); },", 'Main: homeEditEmail')
    t = rep(t, "  profile: { label: 'Profile: email (edit, resend) and log out', row: 'Profile: email and log out', st: { screen: 'profile', kyc: 'post' } },\n",
            "  profile: { label: 'Profile: the account, the menu and log out', row: 'Profile', st: { screen: 'profile', kyc: 'post', profilePage: '' } },\n"
            + ''.join("  %s: { label: '%s', row: '%s', st: { screen: 'profile', kyc: 'post', profilePage: '%s' } },\n" % (k, en, enr, p) for k, p, en, enr, es, esr in JROWS + MP.JROWS), 'Main: JUMPS')
    t = rep(t, "  profile: ['Perfil: correo (editar, reenviar) y cerrar sesión', 'Perfil: correo y cerrar sesión'],\n",
            "  profile: ['Perfil: la cuenta, el menú y cerrar sesión', 'Perfil'],\n" + ''.join("  %s: ['%s', '%s'],\n" % (k, es, esr) for k, p, en, enr, es, esr in JROWS + MP.JROWS), 'Main: JUMPS_ES')
    t = rep(t, "letter: 'A', ids: ['profile'] }", "letter: 'A', ids: ['profile'," + ','.join("'%s'" % r[0] for r in JROWS) + "] }", 'Main: JMENU')
    # The money pages have a section of their own in the menu, M · MONEY, between LOG IN (Home is L7) and ACCOUNT.
    t = rep(t, "  { key: 'acct', head: 'ACCOUNT', headEs: 'CUENTA', letter: 'A', ids: [", "  " + MP.JSECTION + ",\n  { key: 'acct', head: 'ACCOUNT', headEs: 'CUENTA', letter: 'A', ids: [", 'Main: JMENU, the section MONEY')
    t = rep(t, "  for (var k in JUMPS) if (JUMPS[k].st.screen === s.screen) return k;\n",
            "  if (s.screen === 'profile') { for (var pk in JUMPS) if (JUMPS[pk].st.screen === 'profile' && (JUMPS[pk].st.profilePage || '') === (s.profilePage || '')) return pk; return 'profile'; }\n"
            "  for (var k in JUMPS) if (JUMPS[k].st.screen === s.screen) return k;\n", 'Main: where')
    m = re.search(r"(var CHANGED_IN = \{[^\n]*?)\bprofile: \d+", t)
    assert m, 'Main: CHANGED_IN'
    t = t.replace(m.group(0), m.group(1) + ''.join('%s: %d, ' % (r[0], build) for r in JROWS + MP.JROWS) + 'profile: %d' % build, 1)
    return t
