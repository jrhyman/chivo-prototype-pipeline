#!/usr/bin/env python3
"""Build 793: apply the designer's visual system (Figma "Chivo Visual Design", page V05 Jeff Claude Test)
to every board of the prototype. Copy, behavior and DEV notes stay as they are.

src/ = build 792 boards (byte-identical to the live master). out/ = build 793 boards. outeng/ = engineering copy.
Run: python3 build.py            (writes out/ and outeng/)
"""
import re, os, sys, json, shutil, subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
SRC, OUT, OUTENG = HERE + '/src', HERE + '/out', HERE + '/outeng'

# ---- theme -----------------------------------------------------------------------------------
NAVY, NAVY90, NAVY80, BLUE50, BLUE30 = '#121A3A', '#1B2757', '#243374', '#A7AEC7', '#EAECF5'
GOLD, GOLD_DIS, TXT_DIS = '#F7AD29', '#FCE2B4', '#717689'
GREEN, GREEN_PALE = '#11BB6F', 'rgba(17,187,111,0.17)'
MUTED = '#5C6279'          # secondary text: navy at ~70% on white
FIELD_BG = '#EDEEF4'       # pill text field (design: #C8CCDC at 34% on white)
PLACEHOLDER = '#5C6279'     # text-field placeholders: the secondary navy, clearly lighter than a typed value but not a disabled grey
FONTS = {400: 'eadd4342fbcc5a0f52847ac8069b27a9', 500: '328bbdf7e3073f672966f9cd6d0c9be0',
         600: 'f5f6552d327d9b6a3561fd185958db83', 700: 'b35c0b504106c56e922ca006f87dd9be'}
FACE = ''.join("@font-face{font-family:'Articulat CF';font-weight:%d;font-style:normal;font-display:swap;src:url(/_blob/%s) format('woff2')}" % (w, i) for w, i in FONTS.items())
CHECK_URL = "data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 17 17' fill='none'><path d='M2.38 8.585L6.46 12.665L14.62 3.485' stroke='white' stroke-width='3' stroke-linecap='round'/></svg>"
# Theme CSS added to every board's helmet (after the font faces).
THEME_CSS = (
    "[data-btn=\"primary\"]:disabled{opacity:1 !important;background:%s !important;color:%s !important;box-shadow:none !important;text-shadow:none !important;cursor:default}"
    "input::placeholder,textarea::placeholder{color:%s;opacity:1}"
    # Build 797 (Jeff): the placeholder goes when the field is tapped into; it comes back if the field is left empty.
    "input:focus::placeholder,textarea:focus::placeholder{color:transparent}"
    "select option{color:%s}"
    # Build 802 (Jeff): no widowed words. Headings balance their lines; everything else wraps with text-wrap: pretty, which keeps a lone word off the last line where the browser supports it (Chrome 117+, Safari 26+, Firefox 141+); older browsers wrap as before.
    "*{text-wrap:pretty}h1,h2,h3{text-wrap:balance}"
    # Checkbox: a 24px rounded square; navy with a white check when ticked (Netki's own checkbox keeps the SDK look).
    "input[type=checkbox]:not([style*='3B6CF6']){appearance:none !important;-webkit-appearance:none !important;width:24px !important;height:24px !important;border-radius:7px !important;border:0 !important;background:rgba(255,255,255,0.92) !important;box-shadow:inset 0 1px 1px rgba(16,40,95,0.28), 0 1px 1px rgba(255,255,255,0.8) !important;cursor:pointer}"
    "input[type=checkbox]:not([style*='3B6CF6']):checked{background:%s url(\"%s\") center/15px 15px no-repeat !important;box-shadow:inset 0 1px 1px %s, 0 1px 0.5px #FFFFFF !important}"
    # Consent cards: light gradient; the card keeps it when ticked (build 800, Jeff: a gold fill reads as a button). The checkbox carries the state.
    "[data-check-card]{background:linear-gradient(180deg,#F2F3F7 0%%,#DCDFEA 100%%);box-shadow:0 1px 1px rgba(16,39,95,0.25)}"
    # Option buttons (Yes / No, For myself ...): the selection-card look; the dot becomes the 29px radio, which alone shows the choice (build 800, same reason).
    "button[role=radio]{border-radius:12px !important;border:0 !important;background:linear-gradient(180deg,#F2F3F7 0%%,#DCDFEA 100%%) !important;box-shadow:0 1px 1px rgba(16,39,95,0.25) !important}"
    "button[role=radio] > span[aria-hidden]{width:29px !important;height:29px !important;border:0 !important;background:rgba(167,174,199,0.51) !important;box-shadow:inset 0 1px 0 rgba(17,42,102,0.6), 0 1px 1px #FFFFFF !important}"
    "button[role=radio][aria-checked=\"true\"] > span[aria-hidden]{background:%s url(\"%s\") center/17px 17px no-repeat !important;box-shadow:inset 0 1px 1px %s, 0 1px 0.5px #FFFFFF !important}"
) % (GOLD_DIS, TXT_DIS, PLACEHOLDER, NAVY, NAVY80, CHECK_URL, NAVY, NAVY80, CHECK_URL, NAVY)

BTN_PRIMARY = ('height: 60px; border-radius: 12px; border: 0; background: %s; color: %s; font-size: 18px; font-weight: 600; letter-spacing: 0.01em; cursor: pointer; '
               'box-shadow: 0 1px 1px rgba(0,0,0,0.25), inset 0.5px 1px 0 rgba(255,255,255,0.75); text-shadow: 0 1px 0 rgba(255,255,255,0.5)') % (GOLD, NAVY)
BTN_SECONDARY = ('height: 60px; border-radius: 12px; border: 1px solid rgba(18,26,58,0.10); background: #FFFFFF; color: %s; font-size: 18px; font-weight: 600; letter-spacing: 0.01em; cursor: pointer; '
                 'box-shadow: 0 1px 1px rgba(0,0,0,0.16)') % NAVY
SELECT_STYLE = ('height: 56px; box-sizing: border-box; appearance: none; -webkit-appearance: none; border-radius: 12px; border: 1px solid %s; '
                'background: linear-gradient(180deg, #F3F4F8 0%%, #DCDFEA 100%%); padding: 0 %s 0 20px; font-size: 16px; font-weight: 500; letter-spacing: 0.02em; color: %s; cursor: pointer; '
                'box-shadow: 0 1px 0.5px rgba(16,39,95,0.25)')
INPUT_STYLE = ('height: 56px; box-sizing: border-box; border-radius: 999px; border: 1px solid %s; background: ' + FIELD_BG + '; padding: 0 24px; font-size: 20px; color: ' + NAVY + '; '
               'box-shadow: inset 0 1px 1px rgba(16,40,95,0.22), 0 1px 1px #FFFFFF')
CHEVRON = ('<svg aria-hidden="true" width="14" height="9" viewBox="0 0 14 9" fill="none" stroke="%s" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" '
           'style="position: absolute; right: %s; top: 24px; pointer-events: none"><path d="M1 1l5.68 6.19L12.35 1"></path></svg>')

# Boards whose body sits straight on the screen background (result and offer screens); the rest get the white panel.
NO_PANEL = {'Verifying', 'Outcome', 'PinDone', 'PhoneChangeResult', 'ReviewStatus', 'BiometricOffer'}

log = []
def note(board, what, n): log.append('%-20s %-60s %s' % (board, what, n))

def rep(t, a, b, board='', what='', n=None, atleast=None):
    c = t.count(a)
    if n is not None and c != n:
        raise SystemExit('%s: expected %d of %r, found %d' % (board, n, (what or a)[:70], c))
    if atleast is not None and c < atleast:
        raise SystemExit('%s: expected at least %d of %r, found %d' % (board, atleast, (what or a)[:70], c))
    if c: note(board, what or a[:58], c)
    return t.replace(a, b)

def rx(t, pat, repl, board='', what='', n=None, atleast=None, flags=0):
    new, c = re.subn(pat, repl, t, flags=flags)
    if n is not None and c != n:
        raise SystemExit('%s: expected %d of %r, found %d' % (board, n, (what or pat)[:70], c))
    if atleast is not None and c < atleast:
        raise SystemExit('%s: expected at least %d of %r, found %d' % (board, atleast, (what or pat)[:70], c))
    if c: note(board, what or pat[:58], c)
    return new

# ---- shared pass: every board --------------------------------------------------------------------
def shared(t, b):
    has_header = 'height: 84px; background: {{navy}}' in t
    # Fonts: the Google Fonts link goes, the four uploaded Articulat CF faces come in, plus the theme rules.
    t = rx(t, r'(?:<link rel="preconnect" href="https://fonts.googleapis.com">\n)?<link (?:href="https://fonts.googleapis.com/css2[^"]*" rel="stylesheet"|rel="stylesheet" href="https://fonts.googleapis.com/css2[^"]*")>\n', '', b, 'Google Fonts link removed', atleast=0)
    t = rep(t, 'body{margin:0}', 'body{margin:0}' + FACE + THEME_CSS, b, 'font faces + theme css', n=1)
    t = rep(t, "'Lato'", "'Articulat CF'", b, 'font family', atleast=1)
    # Build 797: the four boards with their own grey placeholder rule (Declaration, Funds x2, PEP) drop it, so the theme's secondary navy holds there too;
    # the phone field's own rule (an id selector, so it outranks the theme) takes the same colour and the same disappear-on-focus.
    t = rep(t, 'input::placeholder{color:#8A879A;opacity:1}\n', '', b, 'old grey placeholder rule', atleast=0)
    t = rep(t, '#phone::placeholder{color:#0A0658;opacity:1}', '#phone::placeholder{color:#5C6279;opacity:1}#phone:focus::placeholder{color:transparent}', b, 'phone placeholder', atleast=0)
    # Colors.
    t = rep(t, '#0A0658', NAVY, b, 'navy', atleast=0)
    t = rep(t, '#2B2985', NAVY80, b, 'link hover', atleast=0)
    t = rep(t, '#F9AE00', GOLD, b, 'gold', atleast=0)
    for cream in ('#F4F1EA', '#F7F4EC', '#F8F4EC', '#F6F1E8'):
        t = rep(t, cream, BLUE30, b, 'cream -> screen background', atleast=0)
    panel = b not in NO_PANEL
    fade = '255, 255, 255' if panel else '234, 236, 245'
    t = rep(t, 'rgba(244, 241, 234, 0)', 'rgba(%s, 0)' % fade, b, 'scroll fade', atleast=0)
    t = rep(t, 'rgba(244, 241, 234, 0.85)', 'rgba(%s, 0.85)' % fade, b, 'scroll fade', atleast=0)
    if not panel:
        # the fade's solid end must match the screen background, not the panel
        t = rep(t, '60%, ' + BLUE30 + ' 100%)', '60%, ' + BLUE30 + ' 100%)', b, '', atleast=0)
    t = rep(t, '#5F5C6B', MUTED, b, 'muted text', atleast=0)
    t = rep(t, '#6B6878', MUTED, b, 'muted text', atleast=0)
    t = rep(t, '#67688A', MUTED, b, 'muted text', atleast=0)
    # Weights: the design uses Demi Bold where the prototype used Bold, and Bold where it used Black.
    t = rep(t, 'font-weight: 700', 'font-weight: 600', b, 'weight 700 -> 600', atleast=0)
    t = rep(t, 'font-weight: 900', 'font-weight: 700', b, 'weight 900 -> 700', atleast=0)
    t = rep(t, "font-weight: '700'", "font-weight: '600'", b, 'weight 700 -> 600 (js)', atleast=0)
    if has_header:
        # Header: 125px navy, square translucent back button, 26px Regular title, 5px progress strip.
        t = rep(t, 'height: 84px; background: {{navy}}">', 'height: 125px; background: {{navy}}">', b, 'header height', n=1)
        t = rx(t, r'(<div style="position: relative; display: flex; align-items: center;(?: justify-content: center;)?(?: gap: 12px;)?) padding: (?:20px 16px 0|28px 20px 0)(; height: 44px)?">',
               lambda m: m.group(1) + ' padding: 51px 20px 0' + ('; height: 45px' if m.group(2) else '') + '">', b, 'header row', atleast=0)
        t = rep(t, 'style="width: 44px; height: 44px; flex: none; border-radius: 999px; border: 2px solid #FFFFFF; background: transparent; display: flex; align-items: center; justify-content: center; cursor: pointer; padding: 0">\n'
                   '<svg aria-hidden="true" width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="#FFFFFF" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><path d="M19 12H5"></path><path d="M11 6l-6 6 6 6"></path></svg>',
                'style="width: 45px; height: 45px; flex: none; border-radius: 12px; border: 0; background: rgba(255,255,255,0.12); box-shadow: 0 1px 1px rgba(27,39,87,0.25); display: flex; align-items: center; justify-content: center; cursor: pointer; padding: 0">\n'
                '<svg aria-hidden="true" width="27" height="27" viewBox="0 0 27 27" fill="none" stroke="#FFFFFF" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"><path d="M16.3125 7.3125L10.125 13.5L16.3125 19.6875"></path></svg>',
                b, 'back button', atleast=0)
        t = rx(t, r'<h1 style="flex: 1; margin: 0;(?: padding-right: ([^;]+);)? text-align: center;(?: padding-right: ([^;]+);)? color: #FFFFFF; font-size: 2[02]px; font-weight: 600(; pointer-events: none)?">',
               lambda m: '<h1 style="flex: 1; margin: 0;' + ((' padding-right: ' + (m.group(1) or m.group(2)).replace('56px', '57px') + ';') if (m.group(1) or m.group(2)) else '') + ' text-align: center; color: #FFFFFF; font-size: 26px; line-height: 44px; font-weight: 400; letter-spacing: 0.005em; white-space: nowrap' + (m.group(3) or '') + '">',
               b, 'header title', atleast=0)
        t = rep(t, '<h1 style="margin: 0; text-align: center; color: #FFFFFF; font-size: 20px; font-weight: 600">', '<h1 style="margin: 0; text-align: center; color: #FFFFFF; font-size: 26px; line-height: 44px; font-weight: 400; letter-spacing: 0.005em; white-space: nowrap">', b, 'header title (centered)', atleast=0)
        t = rep(t, "titlePad: '56px'", "titlePad: '57px'", b, 'titlePad', atleast=0)
        t = rep(t, "titlePad: hasBack ? '56px' : '0px'", "titlePad: hasBack ? '57px' : '0px'", b, 'titlePad', atleast=0)
        # Test pills hang below the header: move them down with it (84 -> 125).
        for a, c in (('92px', '133px'), ('126px', '167px'), ('160px', '201px'), ('194px', '235px')):
            t = rep(t, 'px; top: %s;' % a, 'px; top: %s;' % c, b, 'pill top ' + a, atleast=0)
            t = rep(t, "'%s'" % a, "'%s'" % c, b, 'pill top js ' + a, atleast=0)
        t = rep(t, '(92 + 34 * slots)', '(133 + 34 * slots)', b, 'pill slots', atleast=0)
        # Body: white panel with rounded top 19px below the header, or straight on the screen background.
        if panel:
            t = rx(t, r'top: 84px; left: 0; right: 0; bottom: 0; background: ' + BLUE30 + r'; display: flex; flex-direction: column',
                   'top: 144px; left: 0; right: 0; bottom: 0; background: #FFFFFF; border-radius: 30px 30px 0 0; display: flex; flex-direction: column', b, 'body panel', atleast=0)
        else:
            t = rx(t, r'top: 84px; left: 0; right: 0; bottom: 0; background: ' + BLUE30 + ';', 'top: 125px; left: 0; right: 0; bottom: 0; background: transparent;', b, 'body (no panel)', atleast=0)
        t = rep(t, 'top: 84px;', 'top: 125px;', b, 'other top 84', atleast=0)
        # Content column: 20px side margins, title text at y 179 and 32px between field groups (measured from the Figma R3/R4).
        t = rep(t, 'padding: 28px 24px 12px; display: flex; flex-direction: column; gap: 16px', 'padding: 35px 20px 12px; display: flex; flex-direction: column; gap: 32px', b, 'content padding', atleast=0)
        t = rep(t, 'padding: {{bodyPadTop}} 24px 12px; display: flex; flex-direction: column; gap: 16px', 'padding: {{bodyPadTop}} 20px 12px; display: flex; flex-direction: column; gap: 32px', b, 'content padding (var)', atleast=0)
        t = rep(t, "'48px' : '28px'", "'55px' : '35px'", b, 'bodyPadTop values', atleast=0)
        # Label 7-8px above its field (Figma: 24px label, field at +31).
        t = rx(t, r'(<div style="display: flex; flex-direction: column; gap: )10px(">\n(?:<label|<span id=|<span style="font-size: 16px; font-weight: 600|<legend|<fieldset))', r'\g<1>8px\2', b, 'field group gap', atleast=0)
        t = rep(t, '<div style="position: relative; padding: 12px 24px 24px; display: flex; flex-direction: column; gap: 14px">',
                '<div style="position: relative; padding: 12px 20px 20px; display: flex; flex-direction: column; gap: 12px">', b, 'button bar', atleast=0)
    # Buttons.
    t = rx(t, r'(<button (?:(?!<button)[^>])*?)style="([^"]*?)height: 56px;( margin-bottom: [^;]+;)? border-radius: 999px; border: 0; background: {{navy}}; color: #FFFFFF;(?: font-family: inherit;)? font-size: 18px; font-weight: 600; cursor: pointer',
           lambda m: m.group(1) + 'data-btn="primary" style="' + m.group(2) + BTN_PRIMARY.replace('height: 60px;', 'height: 60px;' + (m.group(3) or ''), 1), b, 'primary button', atleast=0)
    t = rx(t, r'height: 56px;( margin-bottom: [^;]+;)? border-radius: 999px; border: 2px solid {{navy}}; background: transparent; color: {{navy}};(?: font-family: inherit;)? font-size: 18px; font-weight: 600; cursor: pointer',
           lambda m: BTN_SECONDARY.replace('height: 60px;', 'height: 60px;' + (m.group(1) or ''), 1), b, 'secondary button', atleast=0)
    # Headings and intros.
    t = rep(t, '<h2 style="margin: 0; font-size: 26px; font-weight: 700">', '<h2 style="margin: 0; font-size: 24px; line-height: 28px; font-weight: 600; text-align: center">', b, 'h2', atleast=0)
    t = rep(t, '<h2 style="margin: 0 0 12px; font-size: 26px; font-weight: 700">', '<h2 style="margin: 0 0 12px; font-size: 24px; line-height: 28px; font-weight: 600; text-align: center">', b, 'h2', atleast=0)
    t = rep(t, '<h2 style="margin: 0; font-size: 26px; line-height: 1.2; font-weight: 700">', '<h2 style="margin: 0; font-size: 24px; line-height: 28px; font-weight: 600; text-align: center">', b, 'h2', atleast=0)
    t = rep(t, '<h2 style="margin: 0; font-size: 24px; line-height: 1.2; font-weight: 700">', '<h2 style="margin: 0; font-size: 24px; line-height: 28px; font-weight: 600; text-align: center">', b, 'h2', atleast=0)
    t = rep(t, '<h2 style="margin: 28px 0 0; font-size: 26px; line-height: 1.2; font-weight: 700">', '<h2 style="margin: 28px 0 0; font-size: 24px; line-height: 28px; font-weight: 600; text-align: center">', b, 'h2', atleast=0)
    t = rep(t, '<h2 style="margin: 24px 0 0; font-size: 24px; line-height: 1.2; font-weight: 700">', '<h2 style="margin: 24px 0 0; font-size: 24px; line-height: 28px; font-weight: 600; text-align: center">', b, 'h2', atleast=0)
    t = rep(t, '<h2 style="margin: 40px 0 0; font-size: 21px; font-weight: 600; text-align: center">', '<h2 style="margin: 40px 0 0; font-size: 24px; line-height: 28px; font-weight: 600; text-align: center">', b, 'h2', atleast=0)
    t = rep(t, '<p style="margin: 0; font-size: 14px; line-height: 1.45; color: ' + MUTED + '">', '<p style="margin: -22px 0 -5px; font-size: 14px; line-height: 18px; letter-spacing: 0.02em; text-align: center; color: ' + NAVY + '">', b, 'intro', atleast=0)
    # Fields.
    t = rx(t, r'height: 56px; box-sizing: border-box; appearance: none; -webkit-appearance: none; border-radius: 14px; border: 1px solid ([^;]+); background: #FFFFFF; padding: 0 44px 0 16px; font-size: 16px; color: ([^;]+); cursor: pointer',
           lambda m: SELECT_STYLE % (m.group(1), '44px', m.group(2)), b, 'select', atleast=0)
    t = rx(t, r'height: 56px; box-sizing: border-box; appearance: none; -webkit-appearance: none; border-radius: 14px; border: 1px solid ([^;]+); background: #FFFFFF; padding: 0 30px 0 14px; font-size: 16px; color: ([^;]+); cursor: pointer',
           lambda m: (SELECT_STYLE % (m.group(1), '30px', m.group(2))).replace('0 20px; font-size', '0 16px; font-size'), b, 'select (narrow)', atleast=0)
    t = rx(t, r'<svg aria-hidden="true" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="{{navy}}" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" style="position: absolute; right: 16px; top: 18px; pointer-events: none"><path d="M6 9l6 6 6-6"></path></svg>',
           CHEVRON % (NAVY90, '20px'), b, 'select chevron', atleast=0)
    t = rx(t, r'<svg aria-hidden="true" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="{{navy}}" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" style="position: absolute; right: 10px; top: 19px; pointer-events: none"><path d="M6 9l6 6 6-6"></path></svg>',
           CHEVRON % (NAVY90, '14px'), b, 'select chevron (narrow)', atleast=0)
    t = rx(t, r'height: 56px; box-sizing: border-box; border-radius: 14px; border: 1px solid ([^;]+); background: #FFFFFF; padding: 0 16px; font-size: 16px; color: {{navy}}',
           lambda m: INPUT_STYLE % m.group(1), b, 'text input', atleast=0)
    t = rep(t, "'#E2DDD1'", "'rgba(18,26,58,0.12)'", b, 'field border (js)', atleast=0)
    t = rx(t, r"\? navy : '" + MUTED + "'", "? navy : navy", b, 'empty dropdown label colour', atleast=0)
    t = rep(t, 'border: 1px solid #E2DDD1', 'border: 1px solid rgba(18,26,58,0.10)', b, 'light border', atleast=0)
    # Field labels: Demi Bold with a little tracking (design).
    t = rep(t, 'style="font-size: 16px; font-weight: 600">', 'style="font-size: 16px; line-height: 24px; font-weight: 600; letter-spacing: 0.02em">', b, 'field label', atleast=0)
    # Progress strip (every board that draws one).
    t = rep(t, 'left: 16px; right: 16px; bottom: 7px; display: flex; gap: 5px', 'left: 22px; right: 22px; bottom: 10px; display: flex; gap: 14px', b, 'progress strip', atleast=0)
    t = rep(t, 'flex: 1; height: 3px; border-radius: 999px;', 'flex: 1; height: 5px; border-radius: 999px;', b, 'strip segments', atleast=0)
    t = rep(t, 'rgba(255,255,255,0.28)', 'rgba(255,255,255,0.18)', b, 'strip dim segment', atleast=0)
    # Sheet and inline buttons (50px pills) -> the same primary / secondary buttons, 56px.
    t = rx(t, r'(<button (?:(?!<button)[^>])*?)style="([^"]*?)height: 50px; border-radius: 999px; border: 0; padding: 0; background: (?:{{navy}}|{{nextBg}}); color: #FFFFFF;(?: font-family: inherit;)? font-size: 17px; font-weight: 600; cursor: (?:pointer|{{nextCursor}})',
           lambda m: m.group(1) + 'data-btn="primary" style="' + m.group(2) + 'padding: 0; ' + BTN_PRIMARY.replace('height: 60px', 'height: 56px'), b, 'sheet primary button', atleast=0)
    t = rx(t, r'height: 50px; border-radius: 999px; border: 2px solid {{navy}}; padding: 0; background: transparent; color: {{navy}};(?: font-family: inherit;)? font-size: 17px; font-weight: 600; cursor: pointer',
           'padding: 0; ' + BTN_SECONDARY.replace('height: 60px', 'height: 56px'), b, 'sheet secondary button', atleast=0)
    t = rx(t, r'(<button (?:(?!<button)[^>])*?)style="height: 50px; border-radius: 999px; border: 0; background: {{navy}}; color: #FFFFFF; font-size: 17px; font-weight: 600; cursor: pointer; opacity: {{saveOpacity}}"',
           lambda m: m.group(1) + 'data-btn="primary" style="' + BTN_PRIMARY.replace('height: 60px', 'height: 56px') + '; opacity: {{saveOpacity}}"', b, 'profile save button', atleast=0)
    t = rep(t, 'height: 40px; padding: 0 16px; border-radius: 999px; border: 2px solid {{navy}}; background: transparent; color: {{navy}}; font-size: 14px; font-weight: 600; cursor: pointer',
            'height: 40px; padding: 0 16px; border-radius: 10px; border: 1px solid rgba(18,26,58,0.10); background: #FFFFFF; color: ' + NAVY + '; font-size: 14px; font-weight: 600; cursor: pointer; box-shadow: 0 1px 1px rgba(0,0,0,0.16)', b, 'small secondary button', atleast=0)
    t = rep(t, 'height: 50px; border-radius: 999px; background: {{navy}}; color: #FFFFFF; font-size: 17px; font-weight: 600; text-decoration: none; display: flex; align-items: center; justify-content: center',
            BTN_PRIMARY.replace('height: 60px', 'height: 56px') + '; text-decoration: none; display: flex; align-items: center; justify-content: center', b, 'link styled as primary', atleast=0)
    # Bottom sheets: 24px corners like the cards.
    t = rep(t, 'border-radius: 28px 28px 0 0; padding: 12px 24px 44px;', 'border-radius: 24px 24px 0 0; padding: 12px 20px 32px;', b, 'sheet container', atleast=0)
    t = rep(t, 'border-radius: 28px 28px 0 0; padding: 12px 24px 52px;', 'border-radius: 24px 24px 0 0; padding: 12px 20px 36px;', b, 'sheet container', atleast=0)
    t = rep(t, 'border-radius: 28px 28px 0 0; padding: 28px 24px 44px;', 'border-radius: 24px 24px 0 0; padding: 28px 20px 32px;', b, 'sheet container', atleast=0)
    t = rep(t, 'border-radius: 28px 28px 0 0; display: flex; flex-direction: column; padding: 12px 24px 0;', 'border-radius: 24px 24px 0 0; display: flex; flex-direction: column; padding: 12px 20px 0;', b, 'sheet container', atleast=0)
    # Remaining fields: any select / input / textarea still drawn as a white 14px box.
    def field(m):
        tag, pre, border, bg, post = m.group(1), m.group(2), m.group(3), m.group(4), m.group(5)
        if tag == 'select':
            new = 'border-radius: 12px; border: 1px solid %s; background: linear-gradient(180deg, #F3F4F8 0%%, #DCDFEA 100%%); box-shadow: 0 1px 0.5px rgba(16,39,95,0.25); font-weight: 500; letter-spacing: 0.02em;' % border
            post = post.replace('padding: 0 44px 0 16px', 'padding: 0 44px 0 20px')
        elif tag == 'textarea':
            new = 'border-radius: 16px; border: 1px solid %s; background: %s; box-shadow: inset 0 1px 1px rgba(16,40,95,0.22), 0 1px 1px #FFFFFF;' % (border, FIELD_BG)
            post = post.replace('padding: 14px 16px', 'padding: 16px 20px').replace('font-size: 16px', 'font-size: 17px')
        else:
            new = 'border-radius: 999px; border: 1px solid %s; background: %s; box-shadow: inset 0 1px 1px rgba(16,40,95,0.22), 0 1px 1px #FFFFFF;' % (border, FIELD_BG if bg == '#FFFFFF' else bg)
            post = post.replace('padding: 0 16px;', 'padding: 0 24px;').replace('padding: 0 48px 0 16px', 'padding: 0 48px 0 24px').replace('font-size: 16px', 'font-size: 18px')
        return '<%s%sstyle="%s%s' % (tag, pre, '', '') if False else '<' + tag + pre + new + post
    t = rx(t, r'<(select|input|textarea)((?:(?!<)[^>])*?style="[^"]*?)border-radius: 14px; border: 1px solid ([^;]+); background: (#FFFFFF|{{nitBg}});([^"]*")', field, b, 'remaining fields', atleast=0)
    t = rep(t, "nitBg: this.nitOnFile() ? '#EFEBE2' : '#FFFFFF'", "nitBg: this.nitOnFile() ? '#E3E5EE' : '" + FIELD_BG + "'", b, 'nit field background', atleast=0)
    # Chevrons on those selects.
    t = rx(t, r'<svg aria-hidden="true" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="{{navy}}" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" style="position: absolute; right: 16px; top: (?:18|20)px; pointer-events: none"><path d="M6 9l6 6 6-6"></path></svg>',
           CHEVRON % (NAVY90, '20px'), b, 'select chevron (other)', atleast=0)
    # Consent cards.
    t = rx(t, r'<div style="((?:margin-top: [^;]+; )?)background: #FFFFFF; border: 1.5px solid (#C9C3B6|{{oathBorder}}); border-radius: 12px; padding: 14px 16px; display: flex; align-items: flex-start; gap: 12px"',
           lambda m: '<div data-check-card style="' + m.group(1) + 'border: 1.5px solid ' + ('transparent' if m.group(2) == '#C9C3B6' else m.group(2)) + '; border-radius: 12px; padding: 14px 16px; display: flex; align-items: flex-start; gap: 12px"', b, 'consent cards', atleast=0)
    t = rep(t, "'#C9C3B6'", "'transparent'", b, 'consent card border (js)', atleast=0)
    # Support cards and other light-bordered white cards: a shadow instead of a cream border.
    t = rep(t, 'background: #FFFFFF; border: 1px solid #ECE8DF;', 'background: #FFFFFF; border: 0; box-shadow: 0 1px 1px rgba(27,39,87,0.25);', b, 'white cards', atleast=0)
    t = rep(t, 'border-radius: 16px; background: #FFFFFF; border: 0; box-shadow: 0 1px 1px rgba(27,39,87,0.25);', 'border-radius: 12px; background: #FFFFFF; border: 0; box-shadow: 0 1px 1px rgba(27,39,87,0.25);', b, 'white cards radius', atleast=0)
    # Focus and success colours in the PIN, code and phone fields.
    t = rep(t, "? navy : '#ECE8DF'", "? '" + GOLD + "' : 'rgba(18,26,58,0.12)'" if b == 'Phone' else "? '" + GOLD + "' : 'rgba(18,26,58,0)'", b, 'field focus border (js)', atleast=0)
    t = rep(t, "var GREEN = '#2E7D32';", "var GREEN = '" + GREEN + "';", b, 'green (js)', atleast=0)
    t = rep(t, '#2E7D32', GREEN, b, 'green', atleast=0)
    t = rep(t, '#E3F1E4', GREEN_PALE, b, 'pale green', atleast=0)
    t = rep(t, 'background: #FBE9C4;', 'background: rgba(217,142,0,0.17);', b, 'pale amber', atleast=0)
    t = rep(t, 'background: #E6E2F5;', 'background: rgba(18,26,58,0.08);', b, 'offer disc', atleast=0)
    # PIN and code boxes.
    t = rep(t, '<span style="width: 44px; height: 54px; box-sizing: border-box; border-radius: 12px; border: 2px solid {{b.border}}; background: #FFFFFF;',
            '<span style="width: 48px; height: 56px; box-sizing: border-box; border-radius: 12px; border: 2px solid {{b.border}}; background: ' + FIELD_BG + '; box-shadow: inset 0 1px 1px rgba(16,40,95,0.22), 0 1px 1px #FFFFFF;', b, 'pin boxes', atleast=0)
    t = rep(t, 'flex: 1; height: 56px; box-sizing: border-box; border-radius: 14px; background: #FFFFFF; border: 2px solid {{b.border}};',
            'flex: 1; height: 56px; box-sizing: border-box; border-radius: 12px; background: ' + FIELD_BG + '; border: 2px solid {{b.border}}; box-shadow: inset 0 1px 1px rgba(16,40,95,0.22), 0 1px 1px #FFFFFF;', b, 'pin boxes (unlock)', atleast=0)
    t = rx(t, r'<span style="width: 40px; height: 46px; box-sizing: border-box; border-radius: 10px; background: #FFFFFF; border: 1px solid ({{b\d}}); box-shadow: 0 1px 2px rgba\(10, 6, 88, 0.05\); display: flex; align-items: center; justify-content: center; font-size: 20px; font-weight: 600;',
           lambda m: '<span style="width: 46px; height: 56px; box-sizing: border-box; border-radius: 12px; background: ' + FIELD_BG + '; border: 2px solid ' + m.group(1) + '; box-shadow: inset 0 1px 1px rgba(16,40,95,0.22), 0 1px 1px #FFFFFF; display: flex; align-items: center; justify-content: center; font-size: 24px; font-weight: 500;', b, 'code boxes', atleast=0)
    # Headers drawn differently: the phone / code screens and the result screens with a back arrow.
    t = rep(t, 'style="position: absolute; left: 12px; top: 20px; width: 44px; height: 44px; padding: 0; border: 0; background: transparent; display: flex; align-items: center; justify-content: center; cursor: pointer">\n'
               '<span style="width: 30px; height: 30px; box-sizing: border-box; border: 2px solid #FFFFFF; border-radius: 999px; display: flex; align-items: center; justify-content: center">\n'
               '<svg aria-hidden="true" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="#FFFFFF" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"><path d="M19 12H6"></path><path d="M12 6l-6 6 6 6"></path></svg>\n</span>',
            'style="position: absolute; left: 20px; top: 51px; width: 45px; height: 45px; padding: 0; border: 0; border-radius: 12px; background: rgba(255,255,255,0.12); box-shadow: 0 1px 1px rgba(27,39,87,0.25); display: flex; align-items: center; justify-content: center; cursor: pointer">\n'
            '<svg aria-hidden="true" width="27" height="27" viewBox="0 0 27 27" fill="none" stroke="#FFFFFF" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"><path d="M16.3125 7.3125L10.125 13.5L16.3125 19.6875"></path></svg>', b, 'back button (phone)', atleast=0)
    t = rep(t, '<h1 style="position: absolute; left: 0; right: 0; top: 31px; margin: 0; text-align: center; color: #FFFFFF; font-size: 19px; line-height: 22px; font-weight: 600; pointer-events: none">',
            '<h1 style="position: absolute; left: 70px; right: 70px; top: 52px; margin: 0; text-align: center; color: #FFFFFF; font-size: 26px; line-height: 44px; font-weight: 400; letter-spacing: 0.005em; white-space: nowrap; pointer-events: none">', b, 'header title (phone)', atleast=0)
    t = rep(t, 'style="position: absolute; left: 16px; top: 20px; width: 44px; height: 44px; border-radius: 999px; border: 2px solid #FFFFFF; background: transparent; display: flex; align-items: center; justify-content: center; cursor: pointer; padding: 0">\n'
               '<svg aria-hidden="true" width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="#FFFFFF" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><path d="M19 12H5"></path><path d="M11 6l-6 6 6 6"></path></svg>',
            'style="position: absolute; left: 20px; top: 51px; width: 45px; height: 45px; border-radius: 12px; border: 0; background: rgba(255,255,255,0.12); box-shadow: 0 1px 1px rgba(27,39,87,0.25); display: flex; align-items: center; justify-content: center; cursor: pointer; padding: 0">\n'
            '<svg aria-hidden="true" width="27" height="27" viewBox="0 0 27 27" fill="none" stroke="#FFFFFF" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"><path d="M16.3125 7.3125L10.125 13.5L16.3125 19.6875"></path></svg>', b, 'back button (result)', atleast=0)
    # Phone / code body: the white panel.
    t = rx(t, r'top: 125px; left: 0; right: 0; bottom: 28px; box-sizing: border-box; background: ' + BLUE30 + r'; padding: 28px (?:39|22)px 28px; display: flex; flex-direction: column',
           'top: 144px; left: 0; right: 0; bottom: 0; box-sizing: border-box; background: #FFFFFF; border-radius: 30px 30px 0 0; padding: 32px 20px 20px; display: flex; flex-direction: column', b, 'phone body panel', atleast=0)
    t = rep(t, '<p style="margin: 0 0 24px; text-align: left; font-size: 14px; line-height: 21px; color: ' + MUTED + '">', '<p style="margin: -4px 0 28px; text-align: center; font-size: 14px; line-height: 18px; letter-spacing: 0.02em; color: ' + NAVY + '">', b, 'phone intro', atleast=0)
    t = rep(t, 'width: 92px; height: 56px; box-sizing: border-box; display: flex; align-items: center; gap: 5px; padding: 0 10px 0 12px; border-radius: 14px; background: #FFFFFF; border: 1px solid {{codeBorder}}; box-shadow: 0 1px 2px rgba(10, 6, 88, 0.05); cursor: text',
            'width: 104px; height: 56px; box-sizing: border-box; display: flex; align-items: center; gap: 6px; padding: 0 12px 0 18px; border-radius: 999px; background: ' + FIELD_BG + '; border: 1px solid {{codeBorder}}; box-shadow: inset 0 1px 1px rgba(16,40,95,0.22), 0 1px 1px #FFFFFF; cursor: text', b, 'country code field', atleast=0)
    t = rep(t, 'height: 56px; box-sizing: border-box; display: flex; align-items: center; border-radius: 14px; background: #FFFFFF; border: 1px solid {{numBorder}}; box-shadow: 0 1px 2px rgba(10, 6, 88, 0.05)',
            'height: 56px; box-sizing: border-box; display: flex; align-items: center; border-radius: 999px; background: ' + FIELD_BG + '; border: 1px solid {{numBorder}}; box-shadow: inset 0 1px 1px rgba(16,40,95,0.22), 0 1px 1px #FFFFFF', b, 'phone number field', atleast=0)
    t = rep(t, 'flex: 1; min-width: 0; height: 100%; border: 0; background: transparent; padding: 0 14px; font-size: 16px; color: {{navy}}', 'flex: 1; min-width: 0; height: 100%; border: 0; background: transparent; padding: 0 22px; font-size: 20px; color: {{navy}}', b, 'phone number input', atleast=0)
    t = rep(t, 'min-width: 12px; height: 24px; box-sizing: border-box; border: 0; padding: 0; margin: 0; background: transparent; font-size: 16px; color: {{navy}}', 'min-width: 12px; height: 24px; box-sizing: border-box; border: 0; padding: 0; margin: 0; background: transparent; font-size: 18px; color: {{navy}}', b, 'country code input', atleast=0)
    t = rep(t, '<span aria-hidden="true" style="font-size: 16px; color: {{navy}}">+</span>', '<span aria-hidden="true" style="font-size: 18px; color: {{navy}}">+</span>', b, 'plus sign', atleast=0)
    # The privacy-notice template (the two Privacy boards, their Spanish copies, and the updated-terms screen in Main).
    t = rep(t, "background: {{navy}}; font-family: 'Articulat CF', 'Helvetica Neue', Arial, sans-serif; color: #343852; display: flex; flex-direction: column; overflow: hidden",
            "background: " + BLUE30 + "; font-family: 'Articulat CF', 'Helvetica Neue', Arial, sans-serif; color: " + NAVY + "; display: flex; flex-direction: column; overflow: hidden", b, 'privacy root', atleast=0)
    t = rep(t, '<div style="position: relative; height: 84px; box-sizing: border-box; padding: 20px 16px 0; flex-shrink: 0; display: flex; align-items: flex-start">',
            '<div style="position: relative; height: 125px; box-sizing: border-box; padding: 51px 20px 0; flex-shrink: 0; display: flex; align-items: flex-start; background: {{navy}}">', b, 'privacy header', atleast=0)
    t = rep(t, '<div style="position: relative; width: 100%; height: 44px; display: flex; align-items: center; justify-content: center">', '<div style="position: relative; width: 100%; height: 45px; display: flex; align-items: center; justify-content: center">', b, 'privacy header row', atleast=0)
    circ = '<svg width="44" height="44" viewBox="0 0 36 36" fill="none" aria-hidden="true"><circle cx="18" cy="18" r="16" stroke="#FFFFFF" stroke-width="2"></circle><path d="M24 18H13M17 13l-5 5 5 5" stroke="#FFFFFF" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"></path></svg>'
    chev = '<svg aria-hidden="true" width="27" height="27" viewBox="0 0 27 27" fill="none" stroke="#FFFFFF" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"><path d="M16.3125 7.3125L10.125 13.5L16.3125 19.6875"></path></svg>'
    t = rep(t, 'style="position: absolute; left: 0; top: 0; width: 44px; height: 44px; padding: 0; border: 0; background: transparent; cursor: pointer; display: flex; align-items: center; justify-content: center">\n        ' + circ,
            'style="position: absolute; left: 0; top: 0; width: 45px; height: 45px; padding: 0; border: 0; border-radius: 12px; background: rgba(255,255,255,0.12); box-shadow: 0 1px 1px rgba(27,39,87,0.25); cursor: pointer; display: flex; align-items: center; justify-content: center">\n        ' + chev, b, 'privacy back button', atleast=0)
    t = rep(t, 'style="position: absolute; left: 0; top: 0; width: 44px; height: 44px; display: flex; align-items: center; justify-content: center; text-decoration: none">\n        ' + circ,
            'style="position: absolute; left: 0; top: 0; width: 45px; height: 45px; border-radius: 12px; background: rgba(255,255,255,0.12); box-shadow: 0 1px 1px rgba(27,39,87,0.25); display: flex; align-items: center; justify-content: center; text-decoration: none">\n        ' + chev, b, 'privacy back link', atleast=0)
    t = rep(t, '<div style="font-size: 20px; font-weight: 600; color: #FFFFFF; letter-spacing: 0.01em">', '<div style="font-size: 26px; line-height: 44px; font-weight: 400; color: #FFFFFF; letter-spacing: 0.005em; white-space: nowrap">', b, 'privacy title', atleast=0)
    t = rep(t, '<div style="flex: 1 1 auto; min-height: 0; background: ' + BLUE30 + '; box-sizing: border-box; padding: 32px 24px 24px; display: flex; flex-direction: column">',
            '<div style="flex: 1 1 auto; min-height: 0; margin-top: 19px; background: #FFFFFF; border-radius: 30px 30px 0 0; box-sizing: border-box; padding: 32px 20px 20px; display: flex; flex-direction: column">', b, 'privacy body', atleast=0)
    t = rep(t, '<div style="flex: 1 1 auto; min-height: 0; background: ' + BLUE30 + '; display: flex; flex-direction: column">',
            '<div style="flex: 1 1 auto; min-height: 0; margin-top: 19px; background: #FFFFFF; border-radius: 30px 30px 0 0; display: flex; flex-direction: column">', b, 'privacy body (scrolling)', atleast=0)
    t = rep(t, 'overflow-y: auto; box-sizing: border-box; padding: 32px 24px 0; display: flex; flex-direction: column">', 'overflow-y: auto; box-sizing: border-box; padding: 32px 20px 0; display: flex; flex-direction: column">', b, 'privacy scroll padding', atleast=0)
    t = rep(t, '<div style="flex: none; box-sizing: border-box; padding: 0 24px 24px; display: flex; flex-direction: column">', '<div style="flex: none; box-sizing: border-box; padding: 0 20px 20px; display: flex; flex-direction: column">', b, 'privacy button bar', atleast=0)
    t = rep(t, '<h1 style="margin: 0; font-size: 24px; line-height: 30px; font-weight: 600; color: {{navy}}">', '<h1 style="margin: 0; font-size: 24px; line-height: 28px; font-weight: 600; text-align: center; color: {{navy}}">', b, 'privacy h1', atleast=0)
    t = rx(t, r'font-size: 16px; line-height: 2[45]px; color: #343852', 'font-size: 16px; line-height: 24px; color: ' + NAVY, b, 'privacy body text', atleast=0)
    t = rep(t, 'font-size: 13px; line-height: 1.53; color: #343852', 'font-size: 13px; line-height: 1.53; color: ' + MUTED, b, 'privacy fine print', atleast=0)
    t = rx(t, r'(<button (?:(?!<button)[^>])*?)style="margin: 0 16px; height: 56px; flex-shrink: 0; border: 0; border-radius: 28px; background: {{navy}}; color: #FFFFFF; font-family: inherit; font-size: 17px; font-weight: 600; opacity: ({{[a-zA-Z]+}}); cursor: ({{[a-zA-Z]+}})"',
           lambda m: m.group(1) + 'data-btn="primary" style="margin: 0; flex-shrink: 0; ' + BTN_PRIMARY + '; opacity: ' + m.group(2) + '; cursor: ' + m.group(3) + '"', b, 'privacy continue', atleast=0)
    t = rep(t, 'style="margin: 14px 16px 0; height: 56px; flex-shrink: 0; border: 2px solid {{navy}}; border-radius: 28px; background: transparent; color: {{navy}}; font-family: inherit; font-size: 17px; font-weight: 600; cursor: pointer"',
            'style="margin: 12px 0 0; flex-shrink: 0; ' + BTN_SECONDARY + '"', b, 'privacy log out', atleast=0)
    t = form_left(t, b)
    return t

# Build 802 (Jeff, Dec 18): on every form screen the title and its intro are left-aligned (one rule, no line counting).
# Result screens (NO_PANEL: centered badge, title, short body), the Netki capture screens (the SDK's own look), Home and the abroad web page stay as they are.
LEFT_SKIP = NO_PANEL | {'Netki', 'Home', 'AbroadWeb'}
def form_left(t, b):
    if b in LEFT_SKIP: return t
    # the 24px screen title (h2 on the form boards, h1 on the privacy notices and the updated-terms screen; the 26px header-bar title is untouched)
    t = rep(t, 'font-size: 24px; line-height: 28px; font-weight: 600; text-align: center', 'font-size: 24px; line-height: 28px; font-weight: 600; text-align: left', b, 'form title left', atleast=0)
    # the intro under it
    t = rep(t, 'letter-spacing: 0.02em; text-align: center; color: ' + NAVY + '">', 'letter-spacing: 0.02em; text-align: left; color: ' + NAVY + '">', b, 'form intro left', atleast=0)
    t = rep(t, 'text-align: center; font-size: 14px; line-height: 18px; letter-spacing: 0.02em; color: ' + NAVY + '">', 'text-align: left; font-size: 14px; line-height: 18px; letter-spacing: 0.02em; color: ' + NAVY + '">', b, 'phone intro left', atleast=0)
    if b == 'Otp':
        t = rep(t, '<p style="margin: 0 0 6px; text-align: center; font-size: 14px; line-height: 21px; color: ' + MUTED + '">', '<p style="margin: 0 0 6px; text-align: left; font-size: 14px; line-height: 21px; color: ' + MUTED + '">', b, 'code sent-to left', n=1)
        t = rep(t, '<p style="margin: 0; text-align: center; font-size: 16px; line-height: 22px; font-weight: 600; color: {{navy}}">', '<p style="margin: 0; text-align: left; font-size: 16px; line-height: 22px; font-weight: 600; color: {{navy}}">', b, 'code number left', n=1)
    return t

# ---- per-board passes ----------------------------------------------------------------------------
def account_type(t, b):
    # Selection cards: light gradient, chosen or not (gold when chosen until build 800; Jeff, build 801: no gold fill on any selection); 28px Regular title, 14px description, 29px radio drawn by CSS.
    old_p = ('<label style="display: flex; align-items: center; gap: 12px; box-sizing: border-box; padding: 14px 18px; border-radius: 16px; background: #FFFFFF; border: {{personaBorder}}; cursor: {{personaCursor}}; opacity: {{personaOpacity}}">\n'
             '<span style="flex: 1; display: flex; flex-direction: column; gap: 4px"><span style="font-size: 17px; font-weight: 600">{{t.persona}}</span><span style="font-size: 13px; line-height: 1.4; color: ' + MUTED + '">{{personaHelpText}}</span></span>\n'
             '<input type="radio" name="tipo_cuenta" checked="{{isPersona}}" disabled="{{personaOff}}" onChange="{{pickPersona}}" style="width: 22px; height: 22px; margin: 0; flex: none; accent-color: {{navy}}">\n</label>')
    new_p = ('<label data-card="{{personaCard}}" style="display: flex; align-items: flex-start; gap: 12px; box-sizing: border-box; padding: 12px 15px 14px 19px; border-radius: 12px; background: {{personaBg}}; box-shadow: {{personaShadow}}; cursor: {{personaCursor}}; opacity: {{personaOpacity}}">\n'
             '<span style="flex: 1; min-width: 0; display: flex; flex-direction: column; gap: 4px"><span style="font-size: 28px; line-height: 38px; font-weight: 400; text-shadow: 0 1px 0 rgba(255,255,255,0.5)">{{t.persona}}</span><span style="font-size: 14px; line-height: 18px; letter-spacing: 0.02em">{{personaHelpText}}</span></span>\n'
             '<input type="radio" name="tipo_cuenta" checked="{{isPersona}}" disabled="{{personaOff}}" onChange="{{pickPersona}}" style="width: 29px; height: 29px; margin: 5px 0 0; flex: none; appearance: none; -webkit-appearance: none; border-radius: 999px; background: {{personaRadioBg}}; box-shadow: {{personaRadioShadow}}; cursor: inherit">\n</label>')
    t = rep(t, old_p, new_p, b, 'personal card', n=1)
    old_n = old_p.replace('persona', 'negocio').replace('isPersona', 'isNegocio').replace('pickPersona', 'pickNegocio').replace('Persona', 'Negocio')
    new_n = new_p.replace('persona', 'negocio').replace('isPersona', 'isNegocio').replace('pickPersona', 'pickNegocio').replace('Persona', 'Negocio')
    t = rep(t, old_n, new_n, b, 'business card', n=1)
    # Radio check mark on the chosen card (CSS, so the input stays a real radio).
    t = rep(t, 'body{margin:0}', 'body{margin:0}'
            'label[data-card="on"] input[type=radio]{background-image:url("data:image/svg+xml;utf8,<svg xmlns=%27http://www.w3.org/2000/svg%27 viewBox=%270 0 17 17%27 fill=%27none%27><path d=%27M2.38 8.585L6.46 12.665L14.62 3.485%27 stroke=%27white%27 stroke-width=%273%27 stroke-linecap=%27round%27/></svg>") !important;background-repeat:no-repeat !important;background-position:center !important;background-size:17px 17px !important}',
            b, 'card css', n=1)
    t = rep(t, "    var on = '2px solid ' + navy, off = '1px solid #E2DDD1';\n", '', b, 'old border vars', n=1)
    t = rep(t, "      personaBorder: tipo === 'persona' ? on : off,\n      negocioBorder: tipo === 'negocio' ? on : off,\n",
            "      personaCard: tipo === 'persona' ? 'on' : 'off', negocioCard: tipo === 'negocio' ? 'on' : 'off',\n"
            "      // Build 801 (Jeff): the chosen card keeps the gradient; the radio alone shows the choice (the Figma's gold selected card read as a button).\n"
            "      personaBg: 'linear-gradient(180deg, #F2F3F7 0%, #DCDFEA 100%)', negocioBg: 'linear-gradient(180deg, #F2F3F7 0%, #DCDFEA 100%)',\n"
            "      personaShadow: '0 1px 1px rgba(16,39,95,0.25)', negocioShadow: '0 1px 1px rgba(16,39,95,0.25)',\n"
            "      personaRadioBg: tipo === 'persona' ? '" + NAVY80 + "' : 'rgba(167,174,199,0.51)', negocioRadioBg: tipo === 'negocio' ? '" + NAVY80 + "' : 'rgba(167,174,199,0.51)',\n"
            "      personaRadioShadow: tipo === 'persona' ? 'inset 0 1px 1px " + NAVY + ", 0 1px 0.5px #FFFFFF' : 'inset 0 1px 0 rgba(17,42,102,0.6), 0 1px 1px #FFFFFF', negocioRadioShadow: tipo === 'negocio' ? 'inset 0 1px 1px " + NAVY + ", 0 1px 0.5px #FFFFFF' : 'inset 0 1px 0 rgba(17,42,102,0.6), 0 1px 1px #FFFFFF',\n",
            b, 'card vals', n=1)
    # The title sits 16px lower in the design than the column's top padding gives: add it to the heading.
    t = rep(t, '<h2 style="margin: 0; font-size: 24px; line-height: 28px; font-weight: 600; text-align: left">{{introText}}</h2>\n<fieldset style="border: 0; margin: 0; padding: 0; display: flex; flex-direction: column; gap: 12px">',
            '<h2 style="margin: 0 0 -16px; font-size: 24px; line-height: 28px; font-weight: 600; text-align: left">{{introText}}</h2>\n<fieldset style="border: 0; margin: 0; padding: 0; display: flex; flex-direction: column; gap: 20px">', b, 'title gap, card gap', n=1)  # left since 802
    t = rep(t, 'padding: 12px 15px 14px 19px; border-radius: 12px;', 'padding: 12px 15px 20px 19px; border-radius: 12px;', b, 'card bottom padding', n=2)
    return t

def document(t, b):
    # The DOB row: equal thirds like the design (Day / Month / Year), 10px gaps.
    t = rep(t, 'style="position: relative; flex: 1.2 1 0; min-width: 0">', 'style="position: relative; flex: 1 1 0; min-width: 0">', b, 'dob month width', atleast=0)
    t = rep(t, 'style="position: relative; flex: 1.25 1 0; min-width: 0">', 'style="position: relative; flex: 1 1 0; min-width: 0">', b, 'dob year width', atleast=0)
    return t

def verifying(t, b):
    # Result badges: green #11BB6F on a pale green disc (design), checklist card at 75% white with 24px radius.
    t = rep(t, '<div aria-hidden="true" style="margin-top: 60px; width: 180px; height: 180px; border-radius: 999px; background: #E3F1E8; display: flex; align-items: center; justify-content: center">\n'
               '<svg width="96" height="96" viewBox="0 0 24 24" fill="none" stroke="#2E8B57" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="9.5"></circle><path d="M7.5 12.5l3 3 6-6.5"></path></svg>\n</div>',
            '<div aria-hidden="true" style="margin-top: 49px; width: 152px; height: 152px; border-radius: 999px; background: ' + GREEN_PALE + '; display: flex; align-items: center; justify-content: center">\n'
            '<div style="width: 104px; height: 104px; border-radius: 999px; background: ' + GREEN + '; box-shadow: 0 1px 1px rgba(0,0,0,0.12); display: flex; align-items: center; justify-content: center">'
            '<svg width="62" height="62" viewBox="0 0 24 24" fill="none" stroke="#FFFFFF" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"><path d="M4.5 12.4l4.9 4.9L19.5 6.4"></path></svg></div>\n</div>', b, 'success badge', n=1)
    # Checking state: same geometry, navy magnifier on a pale navy disc.
    t = rep(t, '<div aria-hidden="true" style="margin-top: 60px; width: 180px; height: 180px; border-radius: 999px; background: #ECE8DE; display: flex; align-items: center; justify-content: center">',
            '<div aria-hidden="true" style="margin-top: 49px; width: 152px; height: 152px; border-radius: 999px; background: rgba(18,26,58,0.08); display: flex; align-items: center; justify-content: center">', b, 'checking disc', n=1)
    t = rep(t, '<svg width="118" height="118" viewBox="0 0 118 118" fill="none">', '<svg width="96" height="96" viewBox="0 0 118 118" fill="none">', b, 'checking icon', n=1)
    # Problem / expired: amber on the same geometry.
    t = rep(t, '<div aria-hidden="true" style="margin-top: 60px; width: 180px; height: 180px; border-radius: 999px; background: rgba(217,142,0,0.17); display: flex; align-items: center; justify-content: center">\n<div style="width: 120px; height: 120px; border-radius: 999px; background: #D98E00; display: flex; align-items: center; justify-content: center">\n<svg width="64" height="64"',
            '<div aria-hidden="true" style="margin-top: 49px; width: 152px; height: 152px; border-radius: 999px; background: rgba(217,142,0,0.17); display: flex; align-items: center; justify-content: center">\n<div style="width: 104px; height: 104px; border-radius: 999px; background: #D98E00; box-shadow: 0 1px 1px rgba(0,0,0,0.12); display: flex; align-items: center; justify-content: center">\n<svg width="56" height="56"', b, 'problem badge', n=2)
    # Headline and body spacing per the design (title 24px at y 364, body 14px under it).
    t = rep(t, '<h2 style="margin: 40px 0 0; font-size: 24px; line-height: 28px; font-weight: 600; text-align: center">', '<h2 style="margin: 38px 0 0; font-size: 24px; line-height: 28px; font-weight: 600; text-align: center">', b, 'result h2', n=4)
    t = rep(t, '<p style="margin: 20px 0 0; font-size: 17px; line-height: 1.45; text-align: center; color: ' + MUTED + '">', '<p style="margin: 10px 0 0; font-size: 14px; line-height: 18px; letter-spacing: 0.02em; text-align: center; color: ' + NAVY + '">', b, 'result body', n=4)
    # Checklist card.
    t = rep(t, '<div style="margin-top: 28px; width: 100%; box-sizing: border-box; background: #FFFFFF; border-radius: 22px; padding: 18px 28px; display: flex; flex-direction: column; gap: 26px">',
            '<div style="margin-top: 28px; width: 298px; box-sizing: border-box; background: rgba(255,255,255,0.75); border-radius: 24px; box-shadow: 0 1px 1px rgba(27,39,87,0.25); padding: 32px 30px 36px; display: flex; flex-direction: column; gap: 20px">', b, 'checklist card', n=3)
    t = rep(t, '<div style="display: flex; align-items: center; gap: 16px"><svg aria-hidden="true" width="26" height="26" viewBox="0 0 24 24" fill="none" stroke="#2E8B57" stroke-width="3" stroke-linecap="round" stroke-linejoin="round" style="flex: none"><path d="M4 12.5l5 5L20 7"></path></svg><span style="font-size: 17px">',
            '<div style="display: flex; align-items: center; gap: 12px"><span aria-hidden="true" style="flex: none; width: 29px; height: 29px; border-radius: 999px; background: ' + GREEN + '; box-shadow: 0 1px 1px rgba(0,0,0,0.12); display: flex; align-items: center; justify-content: center"><svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="#FFFFFF" stroke-width="3.2" stroke-linecap="round" stroke-linejoin="round"><path d="M4.5 12.4l4.9 4.9L19.5 6.4"></path></svg></span><span style="font-size: 18px; font-weight: 500; letter-spacing: 0.01em">', b, 'checklist rows (done)', n=7)
    t = rep(t, '<div style="display: flex; align-items: center; gap: 16px"><svg class="chivo-spin" aria-hidden="true" width="26" height="26" viewBox="0 0 24 24" fill="none" stroke="{{navy}}" stroke-width="3" stroke-linecap="round" style="flex: none"><path d="M12 3a9 9 0 0 1 9 9"></path></svg><span style="font-size: 17px">',
            '<div style="display: flex; align-items: center; gap: 12px"><span aria-hidden="true" style="flex: none; width: 29px; height: 29px; border-radius: 999px; background: rgba(18,26,58,0.08); display: flex; align-items: center; justify-content: center"><svg class="chivo-spin" width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="{{navy}}" stroke-width="3" stroke-linecap="round"><path d="M12 3a9 9 0 0 1 9 9"></path></svg></span><span style="font-size: 18px; font-weight: 500; letter-spacing: 0.01em">', b, 'checklist row (in progress)', n=1)
    t = rep(t, '<div style="display: flex; align-items: center; gap: 16px"><svg aria-hidden="true" width="26" height="26" viewBox="0 0 24 24" fill="none" stroke="#D98E00" stroke-width="3" stroke-linecap="round" stroke-linejoin="round" style="flex: none"><circle cx="12" cy="12" r="9.5"></circle><path d="M12 11v5"></path><path d="M12 7.5v.1"></path></svg><span style="font-size: 17px">',
            '<div style="display: flex; align-items: center; gap: 12px"><span aria-hidden="true" style="flex: none; width: 29px; height: 29px; border-radius: 999px; background: #D98E00; box-shadow: 0 1px 1px rgba(0,0,0,0.12); display: flex; align-items: center; justify-content: center"><svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="#FFFFFF" stroke-width="3.2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 7v6"></path><path d="M12 16.5v.1"></path></svg></span><span style="font-size: 18px; font-weight: 500; letter-spacing: 0.01em">', b, 'checklist row (pending)', n=1)
    # Footer and buttons: 20px from the bottom like every other screen.
    t = rep(t, 'height: 60px; margin-bottom: 40px; border-radius: 12px;', 'height: 60px; margin-bottom: 20px; border-radius: 12px;', b, 'result button bottom', atleast=1)
    t = rep(t, "expGap: rec ? '40px' : '14px',", "expGap: rec ? '20px' : '12px',", b, 'expired button gap', n=1)
    t = rep(t, '<p style="margin: 0 0 40px; font-size: 16px; line-height: 1.45; text-align: center; color: ' + MUTED + '">', '<p style="margin: 0 0 28px; font-size: 14px; line-height: 18px; letter-spacing: 0.02em; text-align: center; color: ' + MUTED + '">', b, 'checking footer', n=1)
    t = rep(t, 'display: flex; flex-direction: column; align-items: center; padding: 0 24px; box-sizing: border-box">', 'display: flex; flex-direction: column; align-items: center; padding: 0 20px; box-sizing: border-box">', b, 'result column padding', n=1)
    return t

def outcome(t, b):
    # Approved / review badges: design geometry (84px disc, 58px badge).
    t = rep(t, '<div aria-hidden="true" style="width: 84px; height: 84px; border-radius: 999px; background: ' + GREEN_PALE + '; display: flex; align-items: center; justify-content: center">\n<div style="width: 60px; height: 60px; border-radius: 999px; background: ' + GREEN + '; display: flex; align-items: center; justify-content: center">\n<svg width="32" height="32"',
            '<div aria-hidden="true" style="width: 84px; height: 84px; border-radius: 999px; background: ' + GREEN_PALE + '; display: flex; align-items: center; justify-content: center">\n<div style="width: 58px; height: 58px; border-radius: 999px; background: ' + GREEN + '; box-shadow: 0 1px 1px rgba(0,0,0,0.12); display: flex; align-items: center; justify-content: center">\n<svg width="32" height="32"', b, 'approved badge', n=1)
    t = rep(t, '<div aria-hidden="true" style="width: 84px; height: 84px; border-radius: 999px; background: rgba(217,142,0,0.17); display: flex; align-items: center; justify-content: center">\n<div style="width: 60px; height: 60px; border-radius: 999px; background: #D98E00; display: flex; align-items: center; justify-content: center">',
            '<div aria-hidden="true" style="width: 84px; height: 84px; border-radius: 999px; background: rgba(217,142,0,0.17); display: flex; align-items: center; justify-content: center">\n<div style="width: 58px; height: 58px; border-radius: 999px; background: #D98E00; box-shadow: 0 1px 1px rgba(0,0,0,0.12); display: flex; align-items: center; justify-content: center">', b, 'review badge', n=1)
    t = rep(t, '<div aria-hidden="true" style="width: 84px; height: 84px; border-radius: 999px; background: #ECE8DE; display: flex; align-items: center; justify-content: center">',
            '<div aria-hidden="true" style="width: 84px; height: 84px; border-radius: 999px; background: rgba(18,26,58,0.08); display: flex; align-items: center; justify-content: center">', b, 'sending disc', n=1)
    t = rep(t, '<p style="margin: 12px 0 0; font-size: 15px; line-height: 1.5; color: ' + MUTED + '">', '<p style="margin: 10px 0 0; font-size: 14px; line-height: 18px; letter-spacing: 0.02em; color: ' + NAVY + '">', b, 'result body', n=3)
    t = rep(t, 'padding: 32px 24px 12px; display: flex; flex-direction: column; align-items: center; text-align: center', 'padding: 36px 20px 12px; display: flex; flex-direction: column; align-items: center; text-align: center', b, 'column padding', n=1)
    # Support cards.
    t = rep(t, 'min-height: 64px; box-sizing: border-box; padding: 12px 18px; border-radius: 16px; background: #FFFFFF; border: 1px solid #ECE8DF;', 'min-height: 64px; box-sizing: border-box; padding: 12px 18px; border-radius: 12px; background: #FFFFFF; border: 0; box-shadow: 0 1px 1px rgba(27,39,87,0.25);', b, 'support cards', atleast=0)
    return t

def main_board(t, b):
    # Welcome: navy ground with the designer's dot pattern, the logotype, a translucent panel holding the two buttons.
    t = rep(t, 'background: {{navy}}; color: #FFFFFF">\n<!-- PILLS switch', 'background: {{navy}}; color: #FFFFFF">\n<!-- PILLS switch', b, 'root', n=1)
    old_logo = '<img src="/_blob/5a99ecce35b1e2e129a9ca838c8c6c8a" alt="Chivo" style="position: absolute; left: 80px; top: 351px; width: 230px; height: 85px; display: block">'
    new_logo = ('<img src="/_blob/1f18c26276d643b5bdffeb27dfb67688" alt="" aria-hidden="true" style="position: absolute; left: 15px; top: 77px; width: 375px; height: 373px; display: block; pointer-events: none">\n'
                '<img src="/_blob/6c03ff43e622ec0d674b7aa0e916436c" alt="" aria-hidden="true" style="position: absolute; left: 0; top: 421px; width: 375px; height: 373px; display: block; pointer-events: none">\n'
                '<div aria-hidden="true" style="position: absolute; left: 0; right: 0; top: 620px; height: 224px; border-radius: 24px 24px 0 0; background: rgba(36,51,116,0.25)"></div>\n'
                '<img src="/_blob/dba2d46a80c6c54bbecd336d65111c4b" alt="Chivo" style="position: absolute; left: 70px; top: 337px; width: 250px; height: 87px; display: block">')
    t = rep(t, old_logo, new_logo, b, 'welcome art', n=1)
    # Master label and build line: under the logotype.
    t = rep(t, 'top: 454px; margin: 0; text-align: center; color: #FFFFFF; font-size: 13px; line-height: 18px; font-weight: 600; letter-spacing: 0.14em; text-transform: uppercase">{{masterLabel}}',
            'top: 446px; margin: 0; text-align: center; color: #FFFFFF; font-size: 12px; line-height: 18px; font-weight: 600; letter-spacing: 0.14em; text-transform: uppercase">{{masterLabel}}', b, 'master label', n=1)
    t = rep(t, 'top: 476px; margin: 0; text-align: center; color: #C9CBF0;', 'top: 468px; margin: 0; text-align: center; color: #A7AEC7;', b, 'build line', n=1)
    # Buttons: white Register, gold Log In, both 350x60 with 12px corners (design), EN and ES.
    for reg_label, log_label in (('Register', 'Log In'), ('Registrarse', 'Iniciar sesión')):
        t = rep(t, '<button type="button" onClick="{{goRegister}}" style="position: absolute; left: 42px; right: 42px; top: 569px; height: 57px; padding: 0; box-sizing: border-box; border: 1.5px solid rgba(255,255,255,0.85); border-radius: 999px; background: rgba(0,0,0,0.35); color: #FFFFFF; font-size: 19px; font-weight: 600; cursor: pointer">' + reg_label + '</button>\n'
                   '<button type="button" onClick="{{goLogin}}" style="position: absolute; left: 42px; right: 42px; top: 649px; height: 58px; padding: 0; border: 0; border-radius: 999px; background: #FFFFFF; color: {{navy}}; font-size: 19px; font-weight: 600; cursor: pointer">' + log_label + '</button>',
                '<button type="button" onClick="{{goRegister}}" style="position: absolute; left: 20px; right: 20px; top: 645px; height: 60px; padding: 0; box-sizing: border-box; border: 0; border-radius: 12px; background: #FFFFFF; color: ' + NAVY + '; font-size: 18px; font-weight: 600; letter-spacing: 0.01em; cursor: pointer; box-shadow: 0 1px 1px rgba(0,0,0,0.25); text-shadow: 0 1px 0 rgba(255,255,255,0.34)">' + reg_label + '</button>\n'
                '<button type="button" onClick="{{goLogin}}" data-btn="primary" style="position: absolute; left: 20px; right: 20px; top: 718px; height: 60px; padding: 0; border: 0; border-radius: 12px; background: ' + GOLD + '; color: ' + NAVY + '; font-size: 18px; font-weight: 600; letter-spacing: 0.01em; cursor: pointer; box-shadow: 0 1px 1px rgba(0,0,0,0.25), inset 0.5px 1px 0 rgba(255,255,255,0.75); text-shadow: 0 1px 0 rgba(255,255,255,0.5)">' + log_label + '</button>', b, 'welcome buttons ' + reg_label, n=1)
    # Point of Sale: 14px Medium white text link at the top right (the designer's link style).
    for lab in ('Point of Sale', 'Punto de venta'):
        t = rep(t, 'style="position: absolute; right: 21px; top: 12px; height: 44px; padding: 0 12px; border: 0; background: transparent; color: #FFFFFF; font-size: 12px; font-weight: 600; cursor: pointer">' + lab + '</button>',
                'style="position: absolute; right: 8px; top: 16px; height: 44px; padding: 0 12px; border: 0; background: transparent; color: #FFFFFF; font-size: 14px; font-weight: 500; letter-spacing: 0.01em; text-shadow: 0 1px 0 rgba(0,0,0,0.2); cursor: pointer">' + lab + '</button>', b, 'point of sale ' + lab, n=1)
    # Language switch: a two-segment pill in the designer's translucent control style; the active language in gold.
    t = rep(t, '<div role="group" aria-label="Language" style="position: absolute; left: 17px; top: 12px; display: flex; align-items: center; gap: 1px">\n'
               '<button type="button" aria-pressed="{{esPressed}}" onClick="{{pickEs}}" style="width: 44px; height: 44px; padding: 0; border: 0; border-radius: 999px; background: {{esBg}}; color: #FFFFFF; font-size: 12px; font-weight: 600; cursor: pointer">ES</button>\n'
               '<button type="button" aria-pressed="{{enPressed}}" onClick="{{pickEn}}" style="width: 44px; height: 44px; padding: 0; border: 0; border-radius: 999px; background: {{enBg}}; color: #FFFFFF; font-size: 12px; font-weight: 600; cursor: pointer">EN</button>\n</div>',
            '<div role="group" aria-label="Language" style="position: absolute; left: 20px; top: 16px; display: flex; align-items: center; gap: 2px; padding: 3px; border-radius: 12px; background: rgba(255,255,255,0.12); box-shadow: 0 1px 1px rgba(27,39,87,0.25)">\n'
            '<button type="button" aria-pressed="{{esPressed}}" onClick="{{pickEs}}" style="width: 46px; height: 38px; padding: 0; border: 0; border-radius: 9px; background: {{esBg}}; color: {{esColor}}; font-size: 13px; font-weight: 600; letter-spacing: 0.06em; cursor: pointer">ES</button>\n'
            '<button type="button" aria-pressed="{{enPressed}}" onClick="{{pickEn}}" style="width: 46px; height: 38px; padding: 0; border: 0; border-radius: 9px; background: {{enBg}}; color: {{enColor}}; font-size: 13px; font-weight: 600; letter-spacing: 0.06em; cursor: pointer">EN</button>\n</div>', b, 'language switch', n=1)
    t = rep(t, "      enBg: en ? '#3948A6' : 'transparent',\n      esBg: en ? 'transparent' : '#3948A6',",
            "      enBg: en ? '" + GOLD + "' : 'transparent', enColor: en ? '" + NAVY + "' : '#FFFFFF',\n      esBg: en ? 'transparent' : '" + GOLD + "', esColor: en ? '#FFFFFF' : '" + NAVY + "',", b, 'language switch colors', n=1)
    t = pills_all(t, b)
    if SPLASH: t = splash(t, b)  # build 803; off since 805 (Jeff, Dec 20: it did not play correctly in the live viewer; removed for now)
    t = footer_line(t, b)
    if SPLASH26:  # the opening animation of the designer's 00D26, on a canvas (motion approved by Jeff, Dec 27)
        sys.path.insert(0, HERE + '/splash26'); import apply as splash26; t = splash26.apply(t)
    return t

def pills_all(t, b):
    """Build 797 (Jeff, Dec 18: a control that hides all the test pills). PILLS: OFF now hides every pill, the bottom row
    (JUMP, SCREEN NAME, PILLS, CHANGE LOG, DEV) included. Two transparent hotspots in the bottom-right corner bring the
    pills back (right edge 20x72 and bottom edge 120x10: clear of the 350px buttons, which end 20px from the right edge
    and at least 12px above the bottom); a toast says so for three seconds. The state is not stored, so a reload also
    brings the pills back."""
    # The hide rule no longer needs exceptions for the bottom row: that row is not rendered while the pills are off.
    t = rep(t, '<style>button[style*="rgba(8, 6, 40, 0.9)"]:not([aria-label="Jump to a section of the flow"]):not([aria-label="Show developer overlay"]):not([aria-label="Show the change log"]):not([aria-label^="Demo: copy the current screen"]):not([aria-label^="Test pills"]){display:none !important}</style>',
            '<style>button[style*="rgba(8, 6, 40, 0.9)"]{display:none !important}</style>', b, 'pills-off rule', n=1)
    t = rep(t, '<!-- PILLS switch: with it off, every yellow test pill on every screen is hidden for a clean view. The pills share one inline style, so one rule finds them; the flow player\'s own controls are excluded by their aria-labels. -->',
            '<!-- PILLS switch: with it off, every yellow test pill on every screen is hidden for a clean view, the bottom row (JUMP, SCREEN NAME, PILLS, CHANGE LOG, DEV) included. The pills share one inline style, so one rule finds them. Two transparent hotspots in the bottom-right corner bring the pills back (see "pills back" below). -->', b, 'pills-off comment', n=1)
    t = rep(t, 'data-tip="Hides or shows every yellow test pill, for a clean view of the screen." data-tip-es="Oculta o muestra todas las píldoras amarillas de prueba, para ver la pantalla limpia."',
            'data-tip="Hides every yellow test pill, this row included, for a clean view of the screen. Tap the bottom-right corner of the screen to bring them back." data-tip-es="Oculta todas las píldoras amarillas de prueba, esta fila incluida, para ver la pantalla limpia. Toca la esquina inferior derecha de la pantalla para verlas de nuevo."', b, 'PILLS tooltip', n=1)
    # Build 798 (Jeff: "add this as a step on the onboarding funnel"): card 7 keeps its original PILLS sentence; a new card 8 of the
    # first-open walkthrough explains PILLS: OFF and the way back. Build 799 (Jeff: "do it"): a new TOUR_KEY, so every viewer sees the guide once more.
    t = rep(t, "var TOUR_KEY = 'chivoTourSeen2';", "var TOUR_KEY = 'chivoTourSeen3';", b, 'tour seen-key', n=1)
    t = rep(t, "Reopen this guide anytime via the GUIDE link inside the CHANGE LOG button or pill.' }\n];",
            "Reopen this guide anytime via the GUIDE link inside the CHANGE LOG button or pill.' },\n"
            "  { t: 'PILLS: a clean view, and the way back', b: 'PILLS at the bottom hides every yellow pill, this row included, so you can look at or screenshot a screen exactly as the user would see it.\\n\\nTo bring the pills back, tap the bottom-right corner of the screen. Two invisible hotspots live there, one along the right edge and one along the bottom edge, both clear of the app’s buttons. On a computer the cursor changes and a tooltip appears when you are over them.\\n\\nA short message above the bottom button says this the first time you hide the pills. Reloading the page also brings them back.' }\n];", b, 'guide card 8 EN', n=1)
    t = rep(t, "Puedes volver a abrir esta guía cuando quieras con el enlace GUÍA dentro de CAMBIOS.' }\n];",
            "Puedes volver a abrir esta guía cuando quieras con el enlace GUÍA dentro de CAMBIOS.' },\n"
            "  { t: 'PÍLDORAS: una vista limpia, y cómo volver', b: 'PÍLDORAS, abajo, oculta todas las píldoras amarillas, esta fila incluida, para ver o capturar una pantalla tal como la vería el usuario.\\n\\nPara que vuelvan, toca la esquina inferior derecha de la pantalla. Ahí hay dos zonas invisibles, una a lo largo del borde derecho y otra a lo largo del borde inferior, lejos de los botones de la app. En una computadora, el cursor cambia y aparece una descripción al pasar por encima.\\n\\nUn mensaje breve sobre el botón inferior lo indica la primera vez que ocultas las píldoras. Recargar la página también las devuelve.' }\n];", b, 'guide card 8 ES', n=1)
    t = rep(t, 'hlKyc: hlTour(6), hlPills: hlTour(6),', 'hlKyc: hlTour(6), hlPills: hlTour(6) || hlTour(7),', b, 'card 8 highlights PILLS', n=1)
    t = rep(t, "(card 2 JUMP, 3 and 4 SCREEN NAME, 5 DEV, 6 CHANGE LOG, 7 RE-KYC'D and PILLS)", "(card 2 JUMP, 3 and 4 SCREEN NAME, 5 DEV, 6 CHANGE LOG, 7 RE-KYC'D and PILLS, 8 PILLS)", b, 'hlTour comment', n=1)
    # Markup: hotspots and toast, placed with the other flow-player controls.
    t = rep(t, '<!-- Developer overlay (tweak "devOverlay")',
            '<!-- Pills back: while the pills are off, two transparent hotspots in the bottom-right corner (right edge and bottom edge, clear of the 350px buttons) bring every pill back, and a toast says so for three seconds after they were hidden. Prototype only. -->\n'
            '<sc-if value="{{pillsOff}}" hint-placeholder-val="{{ false }}">\n'
            '<button type="button" onClick="{{showPills}}" aria-label="{{showPillsLabel}}" title="{{showPillsLabel}}" style="position: absolute; right: 0; bottom: 0; width: 20px; height: 72px; z-index: 45; border: 0; padding: 0; margin: 0; background: transparent; cursor: pointer"></button>\n'
            '<button type="button" onClick="{{showPills}}" aria-label="{{showPillsLabel}}" title="{{showPillsLabel}}" style="position: absolute; right: 0; bottom: 0; width: 120px; height: 10px; z-index: 45; border: 0; padding: 0; margin: 0; background: transparent; cursor: pointer"></button>\n'
            '</sc-if>\n'
            '<sc-if value="{{pillsToast}}" hint-placeholder-val="{{ false }}">\n'
            '<div role="status" style="position: absolute; left: 30px; right: 30px; bottom: {{pillsToastBottom}}; z-index: 46; padding: 9px 12px; border-radius: 10px; background: rgba(8, 6, 40, 0.92); color: #F7AD29; font-size: 11px; line-height: 15px; font-weight: 600; letter-spacing: 0.03em; text-align: center; pointer-events: none">{{pillsToastText}}</div>\n'
            '</sc-if>\n\n'
            '<!-- Developer overlay (tweak "devOverlay")', b, 'pills-back markup', n=1)
    # State and bindings.
    t = rep(t, 'pillsOff: false,', 'pillsOff: false, pillsToast: false,', b, 'pillsToast state', n=1)
    t = rep(t, 'jumpClosed: !s.jumpOpen && !s.devOpen && !s.logOpen,', 'jumpClosed: !s.jumpOpen && !s.devOpen && !s.logOpen && !s.pillsOff,', b, 'jumpClosed gate', n=1)
    t = rep(t, 'devClosed: devOn && !s.devOpen && !s.logOpen,', 'devClosed: devOn && !s.devOpen && !s.logOpen && !s.pillsOff,', b, 'devClosed gate', n=1)
    t = rep(t, 'logClosed: devOn && !s.devOpen && !s.jumpOpen && !s.logOpen,', 'logClosed: devOn && !s.devOpen && !s.jumpOpen && !s.logOpen && !s.pillsOff,', b, 'logClosed gate', n=1)
    t = rep(t, 'togglePills: function () { self.setState({ pillsOff: !s.pillsOff }); },',
            '// PILLS: OFF closes the panels and hides the bottom row with the pills; the toast shows for three seconds, the first time per page load, above the bottom button (above the panel on Welcome). The corner hotspots (showPills) bring everything back.\n'
            '      togglePills: function () { var off = !s.pillsOff, toast = off && !self.toastShown; if (toast) { self.toastShown = true; if (self.toastTimer) clearTimeout(self.toastTimer); self.toastTimer = setTimeout(function () { self.setState({ pillsToast: false }); }, 3200); } self.setState({ pillsOff: off, pillsToast: toast, jumpOpen: false, devOpen: false, logOpen: false }); },\n'
            '      showPills: function () { if (self.toastTimer) clearTimeout(self.toastTimer); self.setState({ pillsOff: false, pillsToast: false }); },\n'
            '      pillsToast: !!(s.pillsOff && s.pillsToast),\n'
            "      pillsToastBottom: s.screen === 'welcome' ? '236px' : '84px',\n"
            "      pillsToastText: L('Pills hidden. Tap the bottom-right corner of the screen to bring them back.', 'Píldoras ocultas. Toca la esquina inferior derecha de la pantalla para verlas de nuevo.'),\n"
            "      showPillsLabel: L('Show the test pills again', 'Volver a mostrar las píldoras de prueba'),", b, 'togglePills / showPills', n=1)
    return t

def splash(t, b):
    """Build 803 (Jeff, Dec 18: "agree with your recomendations" on the designer's 00D23_Splash · 2x Duration). The opening
    animation plays once per prototype open on Welcome, in both languages: the dot patterns pop in white dot by dot (the
    designer's per-dot timing from the Figma keyframes, mapped by position onto the approved patterns' own dots), settle to
    their resting colour by 1.46 s, the logotype fades in from 1.36 s to 2.43 s together with the language switch, Point of
    Sale, the Master Prototype label and the build line, and the panel with its two buttons rises from below the screen with
    the designer's overshoot (1.36 → 2.06 → 2.43 s). The test pills appear after the animation (3.05 s). Welcome's layout,
    sizes and colours are the approved ones; the pattern images become inline SVG circles so each dot can move. A SPLASH pill
    (right-edge stack) turns the animation off, and on again with a replay. The testing guide, when it opens first, holds the
    animation until it is closed."""
    import json as _json
    svgs = _json.load(open(HERE + '/splash/welcome_svgs.json', encoding='utf-8'))
    # 1. The two pattern images become inline SVGs made of circles (one per dot), same place, same size, same fill.
    t = rep(t, '<img src="/_blob/1f18c26276d643b5bdffeb27dfb67688" alt="" aria-hidden="true" style="position: absolute; left: 15px; top: 77px; width: 375px; height: 373px; display: block; pointer-events: none">',
            '<!-- Dot patterns: one circle per dot, so the opening animation can pop them in one by one (build 803). At rest they are the approved patterns. -->\n' + svgs['pattern_topright'], b, 'splash: pattern top image -> circles', n=1)
    t = rep(t, '<img src="/_blob/6c03ff43e622ec0d674b7aa0e916436c" alt="" aria-hidden="true" style="position: absolute; left: 0; top: 421px; width: 375px; height: 373px; display: block; pointer-events: none">',
            svgs['pattern_bottomleft'], b, 'splash: pattern bottom image -> circles', n=1)
    # 2. Hooks on the elements the animation moves (attributes only; nothing changes at rest).
    t = rep(t, '<div aria-hidden="true" style="position: absolute; left: 0; right: 0; top: 620px; height: 224px; border-radius: 24px 24px 0 0; background: rgba(36,51,116,0.25)"></div>',
            '<div aria-hidden="true" data-splash="tray" style="position: absolute; left: 0; right: 0; top: 620px; height: 224px; border-radius: 24px 24px 0 0; background: rgba(36,51,116,0.25)"></div>', b, 'splash: tray hook', n=1)
    t = rep(t, '<img src="/_blob/dba2d46a80c6c54bbecd336d65111c4b" alt="Chivo" style="position: absolute; left: 70px; top: 337px; width: 250px; height: 87px; display: block">',
            '<img src="/_blob/dba2d46a80c6c54bbecd336d65111c4b" alt="Chivo" data-splash="fade" style="position: absolute; left: 70px; top: 337px; width: 250px; height: 87px; display: block">', b, 'splash: logotype hook', n=1)
    t = rep(t, '<p aria-hidden="true" style="position: absolute; left: 0; right: 0; top: 446px; margin: 0; text-align: center; color: #FFFFFF; font-size: 12px;',
            '<p aria-hidden="true" data-splash="fade" style="position: absolute; left: 0; right: 0; top: 446px; margin: 0; text-align: center; color: #FFFFFF; font-size: 12px;', b, 'splash: master label hook', n=1)
    t = rep(t, '<p aria-hidden="true" style="position: absolute; left: 0; right: 0; top: 468px; margin: 0; text-align: center; color: #A7AEC7; font-size: {{buildFont}}; line-height: 16px; white-space: nowrap">{{buildLine}}</p>',
            '<p aria-hidden="true" data-splash="fade" style="position: absolute; left: 0; right: 0; top: 468px; margin: 0; text-align: center; color: #A7AEC7; font-size: {{buildFont}}; line-height: 16px; white-space: nowrap">{{buildLine}}</p>', b, 'splash: build line hook', n=1)
    t = rep(t, '<div role="group" aria-label="Language" style="position: absolute; left: 20px; top: 16px;', '<div role="group" aria-label="Language" data-splash="fade" style="position: absolute; left: 20px; top: 16px;', b, 'splash: language hook', n=1)
    t = rep(t, '<button type="button" style="position: absolute; right: 8px; top: 16px; height: 44px; padding: 0 12px; border: 0; background: transparent; color: #FFFFFF; font-size: 14px; font-weight: 500;',
            '<button type="button" data-splash="fade" style="position: absolute; right: 8px; top: 16px; height: 44px; padding: 0 12px; border: 0; background: transparent; color: #FFFFFF; font-size: 14px; font-weight: 500;', b, 'splash: point of sale hooks', n=2)
    t = rep(t, '<button type="button" onClick="{{goRegister}}" style="position: absolute; left: 20px; right: 20px; top: 645px;', '<button type="button" onClick="{{goRegister}}" data-splash="btn" style="position: absolute; left: 20px; right: 20px; top: 645px;', b, 'splash: register hooks', n=2)
    t = rep(t, '<button type="button" onClick="{{goLogin}}" data-btn="primary" style="position: absolute; left: 20px; right: 20px; top: 718px;', '<button type="button" onClick="{{goLogin}}" data-btn="primary" data-splash="btn" style="position: absolute; left: 20px; right: 20px; top: 718px;', b, 'splash: log in hooks', n=2)
    # 3. The animation itself: one style block while the guide holds it (start state), one while it plays. Both only on Welcome.
    armed = ('<!-- Opening animation (build 803). While the testing guide is open on first visit, Welcome waits in the animation\'s start state; when it plays, the dots pop in with the designer\'s per-dot timing (--d start, --p pop length, --k peak, --f fade start, from the Figma keyframes), the logotype and the top controls fade in from 1.36 s, and the panel and buttons rise with the designer\'s overshoot. The pills follow at 3.05 s. SPLASH: OFF skips all of it. -->\n'
             '<sc-if value="{{splashArmed}}" hint-placeholder-val="{{ false }}">\n'
             '<style>[data-splash="dots"],[data-splash="fade"]{opacity:0}[data-splash="tray"],[data-splash="btn"]{transform:translateY(224px)}</style>\n'
             '</sc-if>\n'
             '<sc-if value="{{splashPlaying}}" hint-placeholder-val="{{ false }}">\n'
             '<style>@keyframes chivoPop{from{transform:scale(.001)}to{transform:scale(var(--k,1))}}@keyframes chivoSettle{from{transform:scale(var(--k,1))}to{transform:scale(1)}}@keyframes chivoDotFade{from{fill:#FFFFFF;fill-opacity:1}to{fill:#505D8F;fill-opacity:.34}}@keyframes chivoIn{from{opacity:0}to{opacity:1}}'
             '@keyframes chivoRise{0%{transform:translateY(224px);animation-timing-function:cubic-bezier(.23,.09,.3,1)}65.4%{transform:translateY(-4.5px);animation-timing-function:cubic-bezier(.206,0,.42,1)}100%{transform:translateY(0)}}'
             '@keyframes chivoRiseTray{0%{transform:translateY(224px) scaleY(1);animation-timing-function:cubic-bezier(.23,.09,.3,1)}65.4%{transform:translateY(-4.5px) scaleY(1.0227);animation-timing-function:cubic-bezier(.206,0,.42,1)}100%{transform:translateY(0) scaleY(1)}}'
             '[data-splash="dots"] circle{transform-box:fill-box;transform-origin:center;animation:chivoPop var(--p) cubic-bezier(.23,.04,.17,1) var(--d) both,chivoSettle calc(1.46s - var(--d) - var(--p)) cubic-bezier(.34,0,.68,1) calc(var(--d) + var(--p)) forwards,chivoDotFade calc(1.46s - var(--f)) cubic-bezier(.41,0,.72,1) var(--f) both}'
             '[data-splash="fade"]{animation:chivoIn 1.07s cubic-bezier(.4,0,.55,1) 1.36s both}[data-splash="tray"]{transform-origin:top;animation:chivoRiseTray 1.07s linear 1.36s both}[data-splash="btn"]{animation:chivoRise 1.07s linear 1.36s both}'
             'button[style*="rgba(8, 6, 40, 0.9)"]{animation:chivoIn .3s ease 3.05s both}</style>\n'
             '</sc-if>\n')
    t = rep(t, '<sc-if value="{{screenWelcome}}" hint-placeholder-val="{{ true }}">\n', '<sc-if value="{{screenWelcome}}" hint-placeholder-val="{{ true }}">\n' + armed, b, 'splash: style blocks', n=1)
    # 4. The SPLASH pill, under the right-edge stack.
    pill = ('<!-- Prototype only. SPLASH: whether the opening animation plays. It plays once per open; ON → OFF stops it, OFF → ON plays it again. -->\n'
            '<button type="button" onClick="{{toggleSplash}}" aria-label="Demo: opening animation on or off" data-tip="Plays the designer’s 3-second opening animation once each time the prototype is opened: the dots pop in, then the logo and the buttons rise.&#10;ON: it plays when the prototype opens.&#10;Tap to turn it OFF; tap again to turn it ON and play it once more." data-tip-es="Reproduce la animación de apertura del diseñador (3 segundos) una vez cada vez que se abre el prototipo: los puntos aparecen y luego suben el logo y los botones.&#10;SÍ: se reproduce al abrir el prototipo.&#10;Toca para ponerla en NO; toca de nuevo para ponerla en SÍ y verla otra vez." data-tip-at="side" style="position: absolute; right: 12px; top: 162px; z-index: 5; height: 28px; padding: 0 10px; border-radius: 999px; border: 1px solid #F7AD29; background: rgba(8, 6, 40, 0.9); color: #F7AD29; font-size: 10px; font-weight: 600; letter-spacing: 0.08em; cursor: pointer">{{splashLabel}}</button>\n')
    t = rep(t, '{{acctCountLabel}}</button>\n</sc-if>\n', '{{acctCountLabel}}</button>\n</sc-if>\n' + pill, b, 'splash: pill', n=1)
    # 5. State, the once-per-open timer, the guide hold, the bindings.
    t = rep(t, "  componentDidUpdate() {\n    if (this.state.blank) this.setState({ blank: false });",
            "  // Opening animation (build 803): plays once per open. 'armed' while the testing guide covers Welcome on a first visit, 'playing' for 3.4 s, then 'done'. The SPLASH pill can stop it or play it again.\n"
            "  playSplash() { var self = this; if (this.splashTimer) clearTimeout(this.splashTimer); this.splashTimer = setTimeout(function () { self.setState({ splash: 'done' }); }, 3400); }\n"
            "  componentDidUpdate() {\n"
            "    if (this.state.splash === 'armed' && !this.state.tourOpen && this.state.screen === 'welcome' && this.state.splashOn) { this.setState({ splash: 'playing' }); this.playSplash(); }\n"
            "    if (this.state.blank) this.setState({ blank: false });", b, 'splash: lifecycle', n=1)
    t = rep(t, "push: 'ask', homeAsked: false };\n", "push: 'ask', homeAsked: false };\n"
            "    // splash / splashOn: the opening animation (see playSplash). It starts with the first paint unless the testing guide is about to open, in which case it waits for the guide to close.\n"
            "    this.state.splashOn = true; this.state.splash = this.state.tourOpen ? 'armed' : 'playing'; if (this.state.splash === 'playing') this.playSplash();\n", b, 'splash: state', n=1)
    t = rep(t, "      pillsOff: !!s.pillsOff,\n",
            "      pillsOff: !!s.pillsOff,\n"
            "      splashArmed: s.screen === 'welcome' && s.splash === 'armed' && !!s.splashOn, splashPlaying: s.screen === 'welcome' && s.splash === 'playing' && !!s.splashOn,\n"
            "      splashLabel: L('SPLASH: ', 'ANIMACIÓN: ') + (s.splashOn ? L('ON', 'SÍ') : L('OFF', 'NO')),\n"
            "      toggleSplash: function () { if (s.splashOn) { if (self.splashTimer) clearTimeout(self.splashTimer); self.setState({ splashOn: false, splash: 'done' }); } else { self.setState({ splashOn: true, splash: 'playing' }); self.playSplash(); } },\n", b, 'splash: bindings', n=1)
    return t

def footer_line(t, b):
    """Build 804 (Jeff, Dec 20: "Add the line CHIVO, S.A. de C.V. in the footer of the app's Welcome screen, in English and
    Spanish. Name only, no rights line, and that's the only app screen it goes on. Small font size with a slight opacity.").
    One line under Log In, the same text in both languages: 11px Medium, white at 70%, centred. Top 800 with the test pills
    off (the clean view: 22px under the button, 30px above the bottom edge; the app's own position), top 786 with the pills on
    (8px under the button, 4px above the pill row, so the row never covers it). It rises with the panel and the buttons in
    the opening animation (data-splash="btn")."""
    t = rep(t, 'Iniciar sesión</button>\n</sc-if>\n\n</sc-if>\n\n<!-- Register: the privacy notice for a new user.',
            'Iniciar sesión</button>\n</sc-if>\n\n'
            '<!-- Footer: the company name, Welcome only, the same in both languages (Jeff, Dec 20, 2026). Name only, no rights line. -->\n'
            '<p ' + ('data-splash="btn" ' if SPLASH else '') + 'style="position: absolute; left: 20px; right: 20px; top: {{footerTop}}; margin: 0; text-align: center; color: #FFFFFF; opacity: 0.7; font-size: 11px; line-height: 14px; font-weight: 500; letter-spacing: 0.02em; white-space: nowrap">CHIVO, S.A. de C.V.</p>\n\n'
            '</sc-if>\n\n<!-- Register: the privacy notice for a new user.', b, 'footer: company name on Welcome', n=1)
    # With the test pills off (the clean view, and what the app itself shows) the line sits at the footer position, 30px above the bottom edge; with the pills on it moves up so the pill row never covers it.
    t = rep(t, "      pillsToastBottom: s.screen === 'welcome' ? '236px' : '84px',\n",
            "      pillsToastBottom: s.screen === 'welcome' ? '236px' : '84px',\n"
            "      footerTop: s.pillsOff ? '800px' : '786px',\n", b, 'footer: position by pills state', n=1)
    return t

def bar_titles(t, b):
    """Build 805 (Jeff, Dec 20: "yes lets do that"). Three header-bar titles were wider than the 236px the 26px bar offers
    beside a back button, so the prototype pushed them off-centre (77/70/60/80px from the left depending on the board; on
    C6 touching the back button). Shorter bar labels, the same on every screen of each section; each screen keeps its own
    full title in the panel below. Dev notes that name the screens keep the old words."""
    t = rep(t, "'Change Phone Number'", "'Change Number'", b, 'bar: Change Number')                      # C1–C6 and the account-type step of that flow
    t = rep(t, "'Validating Your Identity'", "'Identity Check'", b, 'bar: Identity Check')               # R9–R15 (document, Netki capture, verifying)
    for key in ('bar', 'outBar', 'title'):
        t = rep(t, key + ": 'Validando tu identidad'", key + ": 'Verificación'", b, 'bar: Verificación (' + key + ')')
    return t

def expiry_notes(t, b):
    """Build 806 (Jeff, Dec 20, from the El Salvador ops team): the expiry date of every document on record is already in
    Chivo's database, DUIs and passports, as the document's own expiry; every record has a date; no extra Netki call is
    needed. Decision kept as on Dec 14: one check, at Continue on the Declaration. DEV notes only."""
    if b == 'Declaration':
        t = rep(t, "Chivo receives the document’s expiry date with the ID check result, for a DUI and for a passport, and stores it for the account. Store it with the registration in progress as well, so it is on hand when the user comes back",
                "The expiry date of every document on record is already in Chivo’s database, for a DUI and for a passport, and it is the document’s own expiry date (the El Salvador ops team, Dec 20, 2026). The check is a database read; no Netki call. A new ID check stores the date read from the scanned document, for the account and with the registration in progress, and replaces the date on record for that document", b, 'expiry: source EN', n=1)
        t = rep(t, "Chivo recibe la fecha de vencimiento del documento con el resultado de la verificación de identidad, para un DUI y para un pasaporte, y la guarda para la cuenta. Guardarla también con el registro en curso, para tenerla cuando la persona vuelve",
                "La fecha de vencimiento de cada documento registrado ya está en la base de datos de Chivo, para DUI y para pasaporte, y es la fecha de vencimiento del propio documento (equipo de operaciones de El Salvador, 20 dic 2026). La comprobación es una lectura de la base de datos; no hay llamada a Netki. Una verificación de identidad nueva guarda la fecha leída del documento escaneado, para la cuenta y con el registro en curso, y reemplaza la fecha registrada de ese documento", b, 'expiry: source ES', n=1)
        t = rep(t, "A date is expected every time, so this is a safeguard and not a normal path", "Every document on record has a date (the El Salvador ops team, Dec 20, 2026), so this is a safeguard and not a normal path", b, 'expiry: safeguard EN', n=1)
        t = rep(t, "Se espera una fecha siempre, así que esto es un resguardo y no una ruta normal", "Todos los documentos registrados tienen fecha (equipo de operaciones de El Salvador, 20 dic 2026), así que esto es un resguardo y no una ruta normal", b, 'expiry: safeguard ES', n=1)
        t = rep(t, "The check at Continue and the no-date rule are confirmed", "The check at Continue and the no-date rule are confirmed. Confirmed Dec 20, 2026 (the El Salvador ops team): the date is in the database for every document on record, DUIs and passports, as the document’s own expiry, and every record has one; no extra Netki call", b, 'expiry: confirmed EN', n=1)
        t = rep(t, "La comprobación al tocar Continuar y la regla de la falta de fecha están confirmadas", "La comprobación al tocar Continuar y la regla de la falta de fecha están confirmadas. Confirmado el 20 dic 2026 (equipo de operaciones de El Salvador): la fecha está en la base de datos para cada documento registrado, DUI y pasaportes, como vencimiento del propio documento, y todos los registros la tienen; sin llamada adicional a Netki", b, 'expiry: confirmed ES', n=1)
    if b == 'Outcome':
        t = rep(t, "Chivo expects a date every time, so this is a safeguard", "Every document on record has a date (the El Salvador ops team, Dec 20, 2026), so this is a safeguard", b, 'expiry: case 6 EN', n=1)
        t = rep(t, "Chivo espera una fecha siempre, así que esto es un resguardo", "Todos los documentos registrados tienen fecha (equipo de operaciones de El Salvador, 20 dic 2026), así que esto es un resguardo", b, 'expiry: case 6 ES', n=1)
    if b == 'Verifying':
        t = rep(t, "With an approved result, store the expiry date received with it, for the account and with the registration in progress. The ID expiry row of the Declaration uses it",
                "With an approved result, store the expiry date read from the scanned document, for the account and with the registration in progress; it replaces the date on record for that document (every document on record already has its date in Chivo’s database: the El Salvador ops team, Dec 20, 2026). The ID expiry row of the Declaration uses it", b, 'expiry: result row EN', n=1)
        t = rep(t, "Con un resultado aprobado, guardar la fecha de vencimiento recibida con él, para la cuenta y con el registro en curso. La fila Vigencia del documento de la Declaración la usa",
                "Con un resultado aprobado, guardar la fecha de vencimiento leída del documento escaneado, para la cuenta y con el registro en curso; reemplaza la fecha registrada de ese documento (cada documento registrado ya tiene su fecha en la base de datos de Chivo: equipo de operaciones de El Salvador, 20 dic 2026). La fila Vigencia del documento de la Declaración la usa", b, 'expiry: result row ES', n=1)
    return t

def passport_dui_notes(t, b):
    """Build 807 (Jeff, Dec 20, from a meeting with the Chivo ops team): a production test tried to open a second account
    with a passport on a different phone number and was refused with "the document already exists". Jeff: take it as
    validation that the system finds the DUI tied to a passport. DEV notes only: the "asked, not yet confirmed" lines
    about the DUI number of a passport become the production validation; engineering still traces which call makes the link."""
    V = 'validated in production (the Chivo ops team’s test, Dec 20, 2026)'
    VES = 'validado en producción (prueba del equipo de operaciones de Chivo, 20 dic 2026)'
    if b == 'Verifying':
        t = rep(t, "Not confirmed: whether today’s app already links a passport to its DUI. A Support test in production could not open a second account with the other document; whether it used a different phone number is being checked",
                "Confirmed in production (the Chivo ops team, Dec 20, 2026): a test tried to open a second account with a passport on a different phone number and was refused with “the document already exists”, so today’s system already finds the DUI tied to a passport. Engineering: trace which call makes that link (the likely chain is the DUI number in Netki’s passport result, then AlphaPoint’s 102 on that number) and reuse it in 4.0", b, 'passport DUI: who runs the check EN', n=1)
        t = rep(t, "Sin confirmar: si la app actual ya relaciona un pasaporte con su DUI. Una prueba de Soporte en producción no pudo abrir una segunda cuenta con el otro documento; se está verificando si usó otro número de celular",
                "Confirmado en producción (equipo de operaciones de Chivo, 20 dic 2026): una prueba intentó abrir una segunda cuenta con pasaporte y otro número de celular y fue rechazada con “el documento ya existe”, así que el sistema actual ya encuentra el DUI vinculado a un pasaporte. Ingeniería: rastrear qué llamada hace ese vínculo (lo más probable: el número de DUI en el resultado de pasaporte de Netki y luego el 102 de AlphaPoint sobre ese número) y reutilizarla en 4.0", b, 'passport DUI: who runs the check ES', n=1)
        t = rep(t, "Depends on Netki returning the DUI number in the passport result (asked, not yet confirmed). If Netki never returns it, every passport registration goes to review",
                "That the system can get the DUI tied to a passport is " + V + "; see Who runs the check. A result that carries no DUI number still goes to review (case 7 on Results)", b, 'passport DUI: duplicate row EN', n=1)
        t = rep(t, "Depende de que Netki devuelva el número de DUI en el resultado de pasaporte (preguntado, sin confirmar). Si Netki nunca lo devuelve, todo registro con pasaporte pasa a revisión",
                "Que el sistema pueda obtener el DUI vinculado a un pasaporte está " + VES + "; ver Quién hace la comprobación. Un resultado sin número de DUI sigue pasando a revisión (caso 7 en Resultados)", b, 'passport DUI: duplicate row ES', n=1)
        t = rep(t, "Depends on Netki returning it (asked, not yet confirmed)", "The system finds the DUI tied to a passport: " + V, b, 'passport DUI: result row EN', n=1)
        t = rep(t, "Depende de que Netki lo devuelva (preguntado, sin confirmar)", "El sistema encuentra el DUI vinculado a un pasaporte: " + VES, b, 'passport DUI: result row ES', n=1)
    if b == 'Document':
        t = rep(t, "Depends on Netki returning the DUI number in the passport result (asked, not yet confirmed)", "That the system can get the DUI tied to a passport is " + V + " (see Who runs the check on the ID check outcome)", b, 'passport DUI: renewed row EN', n=1)
        t = rep(t, "Depende de que Netki devuelva el número de DUI en el resultado de pasaporte (preguntado, sin confirmar)", "Que el sistema pueda obtener el DUI vinculado a un pasaporte está " + VES + " (ver Quién hace la comprobación en Resultados de la verificación de ID)", b, 'passport DUI: renewed row ES', n=1)
        t = rep(t, "Depends on Netki returning the DUI number (asked, not yet confirmed)", "The system finds the DUI tied to a passport: " + V, b, 'passport DUI: repeat scan row EN', n=1)
        t = rep(t, "Depende de que Netki devuelva el número de DUI (preguntado, sin confirmar)", "El sistema encuentra el DUI vinculado a un pasaporte: " + VES, b, 'passport DUI: repeat scan row ES', n=1)
    return t

def passport_qa_notes(t, b):
    """Build 808 (Jeff, Dec 20: a Slack answer from Chivo ops/QA, Patricia Penate). QA tested both directions: a user
    registered with a DUI cannot open a second account with the passport, and a user registered with a passport cannot open
    one with the DUI. Reason given: the passport API returns the holder's DUI number when one exists, so the app ties both
    documents to one identity; a DUI obtained after a passport-only registration is linked to the existing account (described,
    not among the listed test results). DEV notes only."""
    QA = 'Chivo ops/QA, Dec 20, 2026'; QAES = 'operaciones/QA de Chivo, 20 dic 2026'
    if b == 'Verifying':
        t = rep(t, "Confirmed in production (the Chivo ops team, Dec 20, 2026): a test tried to open a second account with a passport on a different phone number and was refused with “the document already exists”, so today’s system already finds the DUI tied to a passport. Engineering: trace which call makes that link (the likely chain is the DUI number in Netki’s passport result, then AlphaPoint’s 102 on that number) and reuse it in 4.0",
                "Confirmed in production (" + QA + "): QA tested both directions. A user registered with a DUI cannot create a second account with their passport, and a user registered with a passport cannot create one with their DUI; a test with a passport on a different phone number was refused with “the document already exists”. The reason given by ops: the passport API returns the holder’s DUI number when one exists, so the app ties both documents to the same identity. 4.0 keeps that: the DUI number in the passport result is what this lookup compares. Engineering: confirm whether AlphaPoint’s 102 is what raised that message, so that in 4.0 Chivo’s own lookup runs first and shows “You already have a Chivo account”", b, 'passport QA: who runs the check EN', n=1)
        t = rep(t, "Confirmado en producción (equipo de operaciones de Chivo, 20 dic 2026): una prueba intentó abrir una segunda cuenta con pasaporte y otro número de celular y fue rechazada con “el documento ya existe”, así que el sistema actual ya encuentra el DUI vinculado a un pasaporte. Ingeniería: rastrear qué llamada hace ese vínculo (lo más probable: el número de DUI en el resultado de pasaporte de Netki y luego el 102 de AlphaPoint sobre ese número) y reutilizarla en 4.0",
                "Confirmado en producción (" + QAES + "): QA probó en los dos sentidos. Una persona registrada con DUI no puede crear una segunda cuenta con su pasaporte, y una registrada con pasaporte no puede crearla con su DUI; una prueba con pasaporte y otro número de celular fue rechazada con “el documento ya existe”. La razón que da operaciones: la API de pasaportes devuelve el número de DUI del titular cuando existe, así que la app vincula los dos documentos a la misma identidad. 4.0 lo conserva: el número de DUI del resultado de pasaporte es lo que compara esta búsqueda. Ingeniería: confirmar si fue el 102 de AlphaPoint el que mostró ese mensaje, para que en 4.0 la búsqueda propia de Chivo corra primero y muestre “Ya tienes una cuenta Chivo”", b, 'passport QA: who runs the check ES', n=1)
        t = rep(t, "That the system can get the DUI tied to a passport is validated in production (the Chivo ops team’s test, Dec 20, 2026); see Who runs the check. A result that carries no DUI number still goes to review (case 7 on Results)",
                "Confirmed: the passport API returns the holder’s DUI number when one exists (" + QA + "; see Who runs the check). A result that carries no DUI number, a holder who has none, still goes to review (case 7 on Results)", b, 'passport QA: duplicate line EN', n=1)
        t = rep(t, "Que el sistema pueda obtener el DUI vinculado a un pasaporte está validado en producción (prueba del equipo de operaciones de Chivo, 20 dic 2026); ver Quién hace la comprobación. Un resultado sin número de DUI sigue pasando a revisión (caso 7 en Resultados)",
                "Confirmado: la API de pasaportes devuelve el número de DUI del titular cuando existe (" + QAES + "; ver Quién hace la comprobación). Un resultado sin número de DUI, un titular que no tiene, sigue pasando a revisión (caso 7 en Resultados)", b, 'passport QA: duplicate line ES', n=1)
        t = rep(t, "Not covered, open with Compliance: a person whose passport was issued without a DUI and who gets a DUI later can register again with that DUI on another number",
                "A person whose passport was issued without a DUI and who gets a DUI later: ops says the system links the new DUI to the existing account instead of opening a second one, and the same the other way round (" + QA + "). That case is not among the listed QA results, so QA is asked to run it (register with a passport that has no DUI, then try a DUI registration on another number) before the Compliance question is closed. 4.0 needs the same link: when a DUI is registered, the lookup must also find a passport account with no DUI number on record; how today’s app does it is for engineering to trace (the DUI check may return the linked passport number)", b, 'passport QA: later DUI EN', n=1)
        t = rep(t, "No cubierto, pendiente con Cumplimiento: una persona cuyo pasaporte se emitió sin DUI y que obtiene un DUI después puede registrarse otra vez con ese DUI en otro número",
                "Una persona cuyo pasaporte se emitió sin DUI y que obtiene un DUI después: operaciones dice que el sistema vincula el DUI nuevo a la cuenta existente en lugar de abrir una segunda, y lo mismo en el otro sentido (" + QAES + "). Ese caso no está entre los resultados de QA listados, así que se pide a QA probarlo (registrarse con un pasaporte sin DUI y luego intentar un registro con DUI en otro número) antes de cerrar la pregunta con Cumplimiento. 4.0 necesita el mismo vínculo: al registrar un DUI, la búsqueda también debe encontrar una cuenta de pasaporte sin número de DUI registrado; cómo lo hace la app actual lo debe rastrear ingeniería (la verificación del DUI podría devolver el número de pasaporte vinculado)", b, 'passport QA: later DUI ES', n=1)
    if b == 'Document':
        t = rep(t, "Both are Chivo’s own lookups. Neither Netki nor AlphaPoint matches a person across documents, and AlphaPoint’s error 102 must not block flows we allow (see Who runs the check on Verifying your identity)",
                "Both are Chivo’s own lookups on the DUI number that the passport API returns with a passport when the holder has one (" + QA + "). AlphaPoint’s error 102 must not block flows we allow (see Who runs the check on Verifying your identity)", b, 'passport QA: ID details EN', n=1)
        t = rep(t, "Las dos son búsquedas propias de Chivo. Ni Netki ni AlphaPoint identifican a una persona con documentos distintos, y el error 102 de AlphaPoint no debe bloquear los flujos que permitimos (ver Quién hace la comprobación en Validando tu identidad)",
                "Las dos son búsquedas propias de Chivo sobre el número de DUI que la API de pasaportes devuelve con un pasaporte cuando el titular lo tiene (" + QAES + "). El error 102 de AlphaPoint no debe bloquear los flujos que permitimos (ver Quién hace la comprobación en Validando tu identidad)", b, 'passport QA: ID details ES', n=1)
    if b == 'Outcome':
        t = rep(t, "so the check for a second Personal account cannot run (decided by Jeff, Dec 15, 2026; not yet confirmed by Compliance, which also sets what the reviewer checks)",
                "so the check for a second Personal account cannot run (decided by Jeff, Dec 15, 2026; not yet confirmed by Compliance, which also sets what the reviewer checks). Ops says a DUI obtained later is linked to the existing passport account by the system (" + QA + "); QA is asked to confirm that exact case, and this review stays until then", b, 'passport QA: case 7 EN', n=1)
        t = rep(t, "así que la comprobación de una segunda cuenta Personal no se puede hacer (decidido por Jeff, 15 dic 2026; sin confirmar por Cumplimiento, que también define qué revisa la persona revisora)",
                "así que la comprobación de una segunda cuenta Personal no se puede hacer (decidido por Jeff, 15 dic 2026; sin confirmar por Cumplimiento, que también define qué revisa la persona revisora). Operaciones dice que un DUI obtenido después se vincula a la cuenta de pasaporte existente (" + QAES + "); se pide a QA confirmar ese caso exacto, y esta revisión se mantiene hasta entonces", b, 'passport QA: case 7 ES', n=1)
    return t

def later_dui_notes(t, b):
    """Build 809 (Jeff, Dec 20: "we are not going to do this" on the QA run of the later-DUI case). Ops' statement is taken as
    the answer: a DUI obtained after a passport-only registration is linked to the existing account; no QA run, no condition
    on it. DEV notes only."""
    if b == 'Verifying':
        t = rep(t, "That case is not among the listed QA results, so QA is asked to run it (register with a passport that has no DUI, then try a DUI registration on another number) before the Compliance question is closed. 4.0 needs the same link: when a DUI is registered, the lookup must also find a passport account with no DUI number on record; how today’s app does it is for engineering to trace (the DUI check may return the linked passport number)",
                "Taken as the answer (Jeff, Dec 20, 2026; no further QA run): the Compliance question on this case is closed. 4.0 keeps the link today’s app makes: a DUI registered later must find the passport account that has no DUI number on record, the way the current app does", b, 'later DUI: EN', n=1)
        t = rep(t, "Ese caso no está entre los resultados de QA listados, así que se pide a QA probarlo (registrarse con un pasaporte sin DUI y luego intentar un registro con DUI en otro número) antes de cerrar la pregunta con Cumplimiento. 4.0 necesita el mismo vínculo: al registrar un DUI, la búsqueda también debe encontrar una cuenta de pasaporte sin número de DUI registrado; cómo lo hace la app actual lo debe rastrear ingeniería (la verificación del DUI podría devolver el número de pasaporte vinculado)",
                "Se toma como respuesta (Jeff, 20 dic 2026; sin más pruebas de QA): la pregunta a Cumplimiento sobre este caso queda cerrada. 4.0 conserva el vínculo que hace la app actual: un DUI registrado después debe encontrar la cuenta de pasaporte sin número de DUI registrado, como lo hace la app de hoy", b, 'later DUI: ES', n=1)
    if b == 'Outcome':
        t = rep(t, "Ops says a DUI obtained later is linked to the existing passport account by the system (Chivo ops/QA, Dec 20, 2026); QA is asked to confirm that exact case, and this review stays until then",
                "Ops says a DUI obtained later is linked to the existing passport account by the system (Chivo ops/QA, Dec 20, 2026), taken as the answer without a further QA run (Jeff, Dec 20, 2026)", b, 'later DUI: case 7 EN', n=1)
        t = rep(t, "Operaciones dice que un DUI obtenido después se vincula a la cuenta de pasaporte existente (operaciones/QA de Chivo, 20 dic 2026); se pide a QA confirmar ese caso exacto, y esta revisión se mantiene hasta entonces",
                "Operaciones dice que un DUI obtenido después se vincula a la cuenta de pasaporte existente (operaciones/QA de Chivo, 20 dic 2026); se toma como respuesta sin más pruebas de QA (Jeff, 20 dic 2026)", b, 'later DUI: case 7 ES', n=1)
    return t

def ops_102_notes(t, b):
    """Build 810 (Jeff, Dec 20, from Chivo ops): error 102 will not prevent the lookups needed at later stages, and passport
    accounts opened before 4.0 need no handling ("we are told to not worry about this"). DEV notes only."""
    if b == 'Verifying':
        t = rep(t, "AlphaPoint’s error 102 must not block those flows, nor a declined applicant who applies again. How 102 behaves there is not confirmed (asked Dec 15, 2026)",
                "AlphaPoint’s error 102 must not block those flows, nor a declined applicant who applies again. Confirmed by Chivo ops (Dec 20, 2026): 102 does not prevent the lookups needed at those later stages", b, '102: who runs the check EN', n=1)
        t = rep(t, "El error 102 de AlphaPoint no debe bloquear esos flujos, ni a una persona rechazada que vuelve a solicitar. Cómo se comporta el 102 ahí no está confirmado (preguntado el 15 dic 2026)",
                "El error 102 de AlphaPoint no debe bloquear esos flujos, ni a una persona rechazada que vuelve a solicitar. Confirmado por operaciones de Chivo (20 dic 2026): el 102 no impide las búsquedas necesarias en esas etapas posteriores", b, '102: who runs the check ES', n=1)
        t = rep(t, "Engineering: confirm whether AlphaPoint’s 102 is what raised that message, so that in 4.0 Chivo’s own lookup runs first and shows “You already have a Chivo account”",
                "In 4.0 Chivo’s own lookup runs before any provider error, so the user sees “You already have a Chivo account”", b, '102: message EN', n=1)
        t = rep(t, "Ingeniería: confirmar si fue el 102 de AlphaPoint el que mostró ese mensaje, para que en 4.0 la búsqueda propia de Chivo corra primero y muestre “Ya tienes una cuenta Chivo”",
                "En 4.0 la búsqueda propia de Chivo corre antes que cualquier error del proveedor, así que la persona ve “Ya tienes una cuenta Chivo”", b, '102: message ES', n=1)
        t = rep(t, "Accounts opened with a passport before 4.0 have no DUI number on record until their first 4.0 log in. A holder who registers again with their DUI before that is caught at that first log in, which goes to review (see Duplicate on the ID check of the first 4.0 log in)",
                "Accounts opened with a passport before 4.0: Chivo ops says this needs no handling (Dec 20, 2026). Case 8 on Results (first 4.0 log in with a passport whose DUI number is on another Personal account) stays as a safety net until decided otherwise", b, 'pre-4.0 passport accounts EN', n=1)
        t = rep(t, "Las cuentas abiertas con pasaporte antes de 4.0 no tienen número de DUI registrado hasta su primer inicio en 4.0. Si su titular se registra otra vez con su DUI antes de eso, se detecta en ese primer inicio, que pasa a revisión (ver Duplicados en la verificación de identidad del primer inicio en 4.0)",
                "Cuentas abiertas con pasaporte antes de 4.0: operaciones de Chivo dice que no requieren manejo (20 dic 2026). El caso 8 de Resultados (primer inicio en 4.0 con un pasaporte cuyo número de DUI está en otra cuenta Personal) se mantiene como resguardo hasta que se decida otra cosa", b, 'pre-4.0 passport accounts ES', n=1)
    if b == 'DocumentBusiness':
        t = rep(t, "(how 102 behaves here is not confirmed, asked Dec 15, 2026)", "(confirmed by Chivo ops, Dec 20, 2026: 102 does not block it)", b, '102: representative EN', n=1)
        t = rep(t, "(cómo se comporta el 102 aquí no está confirmado, preguntado el 15 dic 2026)", "(confirmado por operaciones de Chivo, 20 dic 2026: el 102 no lo bloquea)", b, '102: representative ES', n=1)
    return t

def drop_cases_7_8(t, b):
    """Build 811 (Jeff, Dec 20: "agreed"). Review cases 7 and 8 (decisions 250 and 251, Dec 15) are dropped: the passport API
    returns the holder's DUI number whenever one exists, so a result without one means the holder has no DUI and there is no
    DUI account to find (case 7); Chivo ops says passport accounts opened before 4.0 need no handling (case 8 was their safety
    net). DEV notes only; the prototype never played either case."""
    if b == 'Outcome':
        t = rep(t, "\\n7. The registration used a passport and Netki’s result carries no DUI number, so the check for a second Personal account cannot run (decided by Jeff, Dec 15, 2026; not yet confirmed by Compliance, which also sets what the reviewer checks). Ops says a DUI obtained later is linked to the existing passport account by the system (Chivo ops/QA, Dec 20, 2026), taken as the answer without a further QA run (Jeff, Dec 20, 2026)\\n8. First 4.0 log in with a passport: the DUI number in Netki’s result is on a different Personal account (decided by Jeff, Dec 15, 2026; not yet confirmed by Compliance)\\n",
                "\\nDropped Dec 20, 2026 (Jeff): the two cases added Dec 15, a passport result with no DUI number (the passport API returns the holder’s DUI number whenever one exists, so no number means the holder has no DUI and there is no DUI account to find) and a first 4.0 log in with a passport whose DUI number is on another Personal account (Chivo ops: accounts from before 4.0 need no handling)\\n", b, 'cases 7 and 8 EN', n=1)
        t = rep(t, "\\n7. El registro usó un pasaporte y el resultado de Netki no trae número de DUI, así que la comprobación de una segunda cuenta Personal no se puede hacer (decidido por Jeff, 15 dic 2026; sin confirmar por Cumplimiento, que también define qué revisa la persona revisora). Operaciones dice que un DUI obtenido después se vincula a la cuenta de pasaporte existente (operaciones/QA de Chivo, 20 dic 2026); se toma como respuesta sin más pruebas de QA (Jeff, 20 dic 2026)\\n8. Primer inicio en 4.0 con pasaporte: el número de DUI en el resultado de Netki está en otra cuenta Personal (decidido por Jeff, 15 dic 2026; sin confirmar por Cumplimiento)\\n",
                "\\nRetirados el 20 dic 2026 (Jeff): los dos casos agregados el 15 dic, un resultado de pasaporte sin número de DUI (la API de pasaportes devuelve el número de DUI del titular siempre que existe, así que sin número el titular no tiene DUI y no hay cuenta de DUI que encontrar) y un primer inicio en 4.0 con un pasaporte cuyo número de DUI está en otra cuenta Personal (operaciones de Chivo: las cuentas anteriores a 4.0 no requieren manejo)\\n", b, 'cases 7 and 8 ES', n=1)
        t = rep(t, "For the other four (the list check, no expiry date, a passport with no DUI number, a passport’s DUI number on another Personal account), use the RESULT pill", "For the other two (the list check, no expiry date), use the RESULT pill", b, 'other four → two EN', n=1)
        t = rep(t, "Para los otros cuatro (la verificación de listas, sin fecha de vencimiento, un pasaporte sin número de DUI, el número de DUI de un pasaporte en otra cuenta Personal), usa la píldora RESULTADO", "Para los otros dos (la verificación de listas, sin fecha de vencimiento), usa la píldora RESULTADO", b, 'other four → two ES', n=1)
    if b == 'Verifying':
        t = rep(t, "A passport result with no DUI number → the application goes to review (decided Dec 15, 2026; see Goes to review on Results). What the reviewer checks is for Compliance to set",
                "A passport result with no DUI number means the holder has no DUI (the passport API returns it whenever one exists), so there is no DUI account to find and the registration continues normally (decided Dec 20, 2026; the review case of Dec 15 is dropped)", b, 'case 7 duplicate EN', n=1)
        t = rep(t, "Un resultado de pasaporte sin número de DUI → la solicitud pasa a revisión (decidido el 15 dic 2026; ver Pasa a revisión en Resultados). Qué revisa la persona revisora lo define Cumplimiento",
                "Un resultado de pasaporte sin número de DUI significa que el titular no tiene DUI (la API de pasaportes lo devuelve siempre que existe), así que no hay cuenta de DUI que encontrar y el registro sigue con normalidad (decidido el 20 dic 2026; el caso de revisión del 15 dic se retira)", b, 'case 7 duplicate ES', n=1)
        t = rep(t, "A result that carries no DUI number, a holder who has none, still goes to review (case 7 on Results)", "A result that carries no DUI number means a holder who has none", b, 'case 7 confirmed line EN', n=1)
        t = rep(t, "Un resultado sin número de DUI, un titular que no tiene, sigue pasando a revisión (caso 7 en Resultados)", "Un resultado sin número de DUI es un titular que no lo tiene", b, 'case 7 confirmed line ES', n=1)
        t = rep(t, "Case 8 on Results (first 4.0 log in with a passport whose DUI number is on another Personal account) stays as a safety net until decided otherwise", "The review case of Dec 15 for a first 4.0 log in with a passport whose DUI number is on another Personal account is dropped (Jeff, Dec 20, 2026)", b, 'case 8 pre-4.0 line EN', n=1)
        t = rep(t, "El caso 8 de Resultados (primer inicio en 4.0 con un pasaporte cuyo número de DUI está en otra cuenta Personal) se mantiene como resguardo hasta que se decida otra cosa", "El caso de revisión del 15 dic para un primer inicio en 4.0 con un pasaporte cuyo número de DUI está en otra cuenta Personal se retira (Jeff, 20 dic 2026)", b, 'case 8 pre-4.0 line ES', n=1)
        t = rep(t, "First 4.0 log in with a passport: if the DUI number in Netki’s result is on a different Personal account, the old account’s verification goes to review instead of automatic approval (decided Dec 15, 2026; not yet confirmed by Compliance). The user is not stopped and sees no duplicate message: the flow continues to Results. This catches a person who registered a new account with their DUI before verifying their old passport account",
                "First 4.0 log in with a passport: no second-account check on the old account and no review for it (decided Dec 20, 2026, replacing the Dec 15 review case). Today’s system already keeps one person from holding a Personal account under each document, and Chivo ops says accounts from before 4.0 need no handling. The flow continues to Results as for any other first 4.0 log in", b, 'case 8 login paragraph EN', n=1)
        t = rep(t, "Primer inicio en 4.0 con pasaporte: si el número de DUI en el resultado de Netki está en otra cuenta Personal, la verificación de la cuenta antigua pasa a revisión en lugar de la aprobación automática (decidido el 15 dic 2026; sin confirmar por Cumplimiento). La persona no se detiene y no ve ningún mensaje de duplicado: el flujo sigue hasta Resultados. Así se detecta a quien registró una cuenta nueva con su DUI antes de verificar su cuenta antigua de pasaporte",
                "Primer inicio en 4.0 con pasaporte: no hay comprobación de segunda cuenta sobre la cuenta antigua ni revisión por ello (decidido el 20 dic 2026, en lugar del caso de revisión del 15 dic). El sistema actual ya impide que una persona tenga una cuenta Personal con cada documento, y operaciones de Chivo dice que las cuentas anteriores a 4.0 no requieren manejo. El flujo sigue hasta Resultados como en cualquier otro primer inicio en 4.0", b, 'case 8 login paragraph ES', n=1)
    return t

def pin_intro_es(t, b):
    """Build 812 (Jeff, Dec 22, 2026, from the copy review): Spanish intro of Create a new PIN (PIN reset, P5):
    "Elige 6 dígitos que recuerdes." becomes "Elige 6 dígitos que puedas recordar." Rest of the sentence and the English unchanged."""
    if b == 'PinNew':
        t = rep(t, "introNew: 'Elige 6 dígitos que recuerdes. Evita tu fecha de nacimiento, dígitos repetidos o una secuencia como 123456.'",
                "introNew: 'Elige 6 dígitos que puedas recordar. Evita tu fecha de nacimiento, dígitos repetidos o una secuencia como 123456.'", b, 'new PIN intro ES', n=1)
    return t

def p16_notes(t, b):
    """Build 813 (Jeff, Dec 22, 2026): P-16 closed. Change phone done (C5), row Old number: the "Check with AlphaPoint" line
    becomes the confirmation (one number can hold a Personal and a Business account; one account's number can be changed on
    its own). What AlphaPoint has not said, that the old number can be registered again the moment its last account leaves
    it, is kept as one line and tracked under P-02 with the release of held numbers."""
    if b == 'PhoneChangeResult':
        t = rep(t, "\\nCheck with AlphaPoint: one person’s accounts on two numbers at once, and a number freed the moment its last account leaves'",
                "\\nConfirmed with AlphaPoint (Dec 22, 2026): one phone number can hold a Personal and a Business account, and one account’s number can be changed on its own, so a person’s accounts can sit on two numbers at once. Still to confirm with AlphaPoint: that the old number can be registered again the moment its last account leaves it (tracked under P-02 with the release of numbers held by an unfinished registration)'", b, 'P-16 line EN', n=1)
        t = rep(t, "\\nVerificar con AlphaPoint: cuentas de una persona en dos números a la vez, y un número liberado en el momento en que sale su última cuenta'",
                "\\nConfirmado con AlphaPoint (22 dic 2026): un número de celular puede tener una cuenta Personal y una de Negocio, y el número de una cuenta se puede cambiar por separado, así que las cuentas de una persona pueden estar en dos números a la vez. Falta confirmar con AlphaPoint que el número anterior se pueda registrar de nuevo en cuanto salga su última cuenta (se sigue en P-02 junto con la liberación de los números reservados por un registro sin terminar)'", b, 'P-16 line ES', n=1)
    return t

def middleware_notes(t, b):
    """Build 813 (Jeff, Dec 22, 2026: "i agree"). Create your PIN (R6), row Registration: the registration in progress is Chivo's
    record in the middleware, not AlphaPoint's; the APEX user is created at approval if AlphaPoint allows it (open with AlphaPoint,
    ClickUp P-02)."""
    if b == 'PinNew':
        t = rep(t, "\\nA declined application is not cancelled: its data, including the document images and the selfie, must be kept for 15 years', ",
                "\\nA declined application is not cancelled: its data, including the document images and the selfie, must be kept for 15 years\\nThe record is Chivo’s, kept in the middleware (the side service keyed to the AlphaPoint session, as the KYC answers already are), not in AlphaPoint’s APEX: APEX sets no first PIN at registration, holds no images or selfie, and has no documented call to cancel, expire or release a user or its phone number (engineering, Dec 15, 2026; direction set Dec 22, 2026, ClickUp P-02). New state goes in the middleware; what APEX does today for verified accounts stays there\\nThe APEX user is created as late as possible, at approval, if AlphaPoint can create and confirm a user without its own SMS step; then a cancelled or abandoned registration never reaches APEX and the number is free by definition. If not, the user is created at the start as today and the middleware reuses that unverified user when the same number registers again (open with AlphaPoint)\\nOn decline, Chivo pulls the document images and the selfie from Netki into its own archive for the 15 years; on cancel they are deleted at Netki (Netki’s retention and retrieval: open)', ", b, 'middleware line EN', n=1)
        t = rep(t, "\\nUna solicitud rechazada no se cancela: sus datos, incluidas las imágenes del documento y la selfie, deben conservarse durante 15 años') } : null,",
                "\\nUna solicitud rechazada no se cancela: sus datos, incluidas las imágenes del documento y la selfie, deben conservarse durante 15 años\\nEl registro es de Chivo y se guarda en el middleware (el servicio auxiliar ligado a la sesión de AlphaPoint, como ya se guardan las respuestas de KYC), no en APEX de AlphaPoint: APEX no fija un primer PIN en el registro, no guarda imágenes ni selfie y no tiene una llamada documentada para cancelar, vencer o liberar un usuario o su número (ingeniería, 15 dic 2026; dirección fijada el 22 dic 2026, ticket P-02). Lo nuevo va en el middleware; lo que APEX hace hoy con las cuentas verificadas se queda ahí\\nEl usuario de APEX se crea lo más tarde posible, al aprobarse, si AlphaPoint permite crear y confirmar un usuario sin su propio paso de SMS; así un registro cancelado o abandonado nunca llega a APEX y el número queda libre por definición. Si no, el usuario se crea al inicio como hoy y el middleware reutiliza ese usuario sin verificar cuando el mismo número se registra de nuevo (pendiente con AlphaPoint)\\nAl rechazarse, Chivo trae las imágenes del documento y la selfie desde Netki a su propio archivo por los 15 años; al cancelarse se eliminan en Netki (retención y recuperación en Netki: pendiente)') } : null,", b, 'middleware line ES', n=1)
    return t

ILLUS_ACCOUNTS = '8eb02897db1b04e33a7bc31e8db489b7'  # build 815: accounts_illustration_tight_3x_alpha.png, 1074 × 738, the drawing cropped to its own bounds (3% padding), transparent; uploaded to the master Dec 26, 2026. Earlier uploads 4bf848d5… (white background) and 6f80528d… (358 × 340 slot framing, build 814) are unused
def accounts_illus(t, b):
    """Build 814 (Jeff, Dec 26, 2026: "I like Accounts · D4b can you drop that into the prototype so we can see how it looks and works").
    The Accounts illustration of the agency brief (slot 358 × 340, the same image on L3, L13, L9 and R3): direction 4b, the tienda
    and the house with the gold sign and the gold door, in the Añil y Oro halftone. Placed where the brief puts it: at the bottom of
    the open band on the three Choose-an-account screens (the Accounts board: after the account list, 24px under it at least) and
    above the button on Registration type (the AccountType board: at the bottom of the scrolling body, above the Next button).
    The image is a flex item that shrinks to the room left (min-height 0, object-fit contain, anchored to the bottom), so it never
    covers the list or the cards; where the band is shorter than 340px it simply shows smaller. No text in the image, nothing new
    for the NEW COPY list."""
    img = ('<img src="/_blob/%s" alt="" aria-hidden="true" data-illus="accounts" style="display: block; flex: 0 1 auto; min-height: 0; '
           'width: calc(100%% + 16px); max-width: 358px; height: auto; max-height: 340px; margin: %s -8px 0; align-self: center; '
           'object-fit: contain; object-position: center bottom; pointer-events: none">')
    if b == 'Accounts':
        t = rep(t, '<div style="flex: 1; min-height: 24px"></div>\n</div>',
                '<div style="flex: 1; min-height: 24px"></div>\n<!-- Build 814: the Accounts illustration (agency brief, slot 1), at the bottom of the open band; shrinks when the list leaves less room. -->\n' + (img % (ILLUS_ACCOUNTS, '0')) + '\n</div>', b, 'accounts illustration', n=1)
    if b == 'AccountType':
        t = rep(t, '</fieldset>\n</div>',
                '</fieldset>\n<!-- Build 814: the Accounts illustration (agency brief, slot 1), between the cards and the Next button; shrinks when the cards leave less room. Build 816 (Jeff): centred in that space (32px gap above from the body, 8px margin + 12px body padding + 12px button padding below). -->\n' + (img % (ILLUS_ACCOUNTS, 'auto')).replace('margin: auto -8px 0;', 'margin: 0 -8px 8px;').replace('object-position: center bottom', 'object-position: center center') + '\n</div>', b, 'accounts illustration', n=1)
    return t

ILLUS_PHONE = '5d40c2f9f1116303b80fa2caa7c16059'  # build 817: phone_illus_alpha_tight@3x.png, 1074 × 1000, the drawing cropped to its own bounds (3% padding), transparent; uploaded to the master Dec 27, 2026
def phone_illus(t, b):
    """Build 817 (Jeff, Dec 27, 2026: "Lets use G2"). The Phone number illustration of the agency brief (slot 4): production candidate G2 of
    direction 1c, the businessman, the young woman, the mother and her son, and the tienda owner, each adult with a gold phone. Centred in the
    space between the number field and the Next button (as R3 since build 816), 24px clear of both; it shrinks when an error line or a longer
    text leaves less room. No text in the image.
    Build 819 (Jeff, Dec 27, 2026: "Let's implement them there too"): on every path of the board, so also on PIN reset (P1) and Change phone
    (C4), not only on Register (R2) and Log in (L2) as in 817 and in the brief. The switch that hid it there (showIllus, the illus prop, Main's
    authPhoneIllus) is gone."""
    if b == 'Phone':
        spacer = '<div style="flex: 1"></div>\n\n<button type="button" disabled="{{nextDisabled}}" onClick="{{goOtp}}"'
        t = rep(t, spacer,
                '<!-- Builds 817 and 819: the Phone number illustration (agency brief, slot 4) on Register, Log in, PIN reset and Change phone; centred between the field and the button, shrinks when there is less room. -->\n'
                '<div style="flex: 1 1 0; min-height: 0; box-sizing: border-box; margin: 0 -4px; padding: 24px 0; display: flex; align-items: center; justify-content: center"><img src="/_blob/' + ILLUS_PHONE + '" alt="" aria-hidden="true" data-illus="phone" style="display: block; width: 100%; max-width: 358px; height: 100%; max-height: 340px; object-fit: contain; object-position: center center; pointer-events: none"></div>\n\n' + spacer.split('\n\n')[1], b, 'phone illustration', n=1)
    return t

ILLUS_COAST = 'c42500cfed54a086c9c38caf28f42a4e'  # coast_illus_alpha_tight@3x.png, 1074 × 677, the drawing cropped to its own bounds (1.5% padding), transparent; uploaded to the master Dec 27, 2026
def coast_illus(t, b):
    """Jeff, Dec 27, 2026: "i actually like 2c better since there is more depth in the illustration with the boat closer in the foreground. lets go
    ahead and ready that image for use and get that into the prototype as well." The General illustration of the agency brief (slot 2, screens
    R18 and L15): candidate 2C, the Pacific coast with a gold fishing boat, a surfboard and palms. Centred in the open space above the buttons;
    it shrinks when the text above leaves less room and never covers content. On R18 it shows only until the first question is answered
    (Jeff, Dec 27, 2026: hide it after any answer, Yes or No): a Yes opens the PEP details and a No the second question, which need the room; it also hides while the PEP definition is open, where only a small one would fit. No text in the image."""
    img = ('<img src="/_blob/' + ILLUS_COAST + '" alt="" aria-hidden="true" data-illus="coast" style="display: block; width: 100%; max-width: 358px; height: 100%; '
           'max-height: 226px; object-fit: contain; object-position: center center; pointer-events: none">')
    if b == 'Pep':
        t = rep(t, '</sc-if>\n</sc-if>\n</div>\n<!-- Fade over content that scrolls under the buttons',
                '</sc-if>\n</sc-if>\n<!-- The General illustration (agency brief, slot 2): only until the first answer, and not while the definition is open; shrinks when there is less room. -->\n<sc-if value="{{showScene}}" hint-placeholder-val="{{ true }}">\n'
                '<div style="flex: 1 1 0; min-height: 0; box-sizing: border-box; margin: 0 -8px; display: flex; align-items: center; justify-content: center">' + img + '</div>\n</sc-if>\n'
                '</div>\n<!-- Fade over content that scrolls under the buttons', b, 'coast illustration', n=1)
        t = rep(t, 'askQ2: v.askQ2, anyYes: v.anyYes,', 'askQ2: v.askQ2, anyYes: v.anyYes, showScene: !s.q1 && !s.infoOpen,', b, 'coast illustration: shown until the first answer', n=1)
    if b == 'Main':
        s = '<div style="flex: 1 1 0; min-height: 24px"></div>\n</div>\n<div style="flex: none; box-sizing: border-box; padding: 0 20px 20px; display: flex; flex-direction: column">\n<button type="button" disabled="{{duDisabled}}"'
        t = rep(t, s, '<!-- The General illustration (agency brief, slot 2); shrinks when there is less room. -->\n<div style="flex: 1 1 0; min-height: 24px; box-sizing: border-box; margin: 0 -4px; padding: 12px 0 4px; display: flex; align-items: center; justify-content: center">' + img + '</div>'
                + s[len('<div style="flex: 1 1 0; min-height: 24px"></div>'):], b, 'coast illustration', n=1)
        # Jeff, Dec 27, 2026: "in spanash on updated terms lets go ahead and make the illustration larger. it looks bad at that size." The Spanish title and the
        # links line each take a second line, so the gaps on this screen are tighter (36 to 24 above the boxes, 32 to 20 above the links line), in both languages.
        t = rep(t, '<sc-if value="{{duShowPriv}}" hint-placeholder-val="{{ true }}">\n<div data-check-card style="margin-top: 36px;', '<sc-if value="{{duShowPriv}}" hint-placeholder-val="{{ true }}">\n<div data-check-card style="margin-top: 24px;', b, 'updated terms: gap above the boxes', n=1)
        t = rep(t, '<p style="margin: 32px 0 0; font-size: 13px; line-height: 1.53; color: #5C6279"><span>{{duRead}}</span>', '<p style="margin: 20px 0 0; font-size: 13px; line-height: 1.53; color: #5C6279"><span>{{duRead}}</span>', b, 'updated terms: gap above the links line', n=1)
        t = rep(t, "duTosTop: duP ? '16px' : '36px',", "duTosTop: duP ? '16px' : '24px',", b, 'updated terms: gap above the boxes (terms only)', n=1)
    return t

ILLUS_ERROR = '88267c5336f5df165145e5dfae4c03a6'  # error_illus_alpha_tight@3x.png, 1027 × 840, transparent; uploaded to the master Dec 27, 2026
def icon_set(t, b):
    """Jeff, Dec 27, 2026: "I like the gold disc soft ring. lets use that for this icon and every other icon we need to create", then "error needs to
    be red. it can not be the same. keep success in gree", "they should all be a uniform size", a fingerprint that looks "like an entire finger
    print", and the soft edge between the ring and the disc of the old badges "everywhere". The set is icons.py. Every large icon is 84 px (they
    were 84, 112 and 152). Under review has its own icon, a clock; it shared the error badge. The small checklist rows keep the green checks and
    their pending row takes the gold clock. Netki's own screens and the phone's own prompts are not touched."""
    from icons import icon
    def big(name, size, bg, inner, n, what):
        nonlocal t
        t = rx(t, r'<div aria-hidden="true" style="(margin-top: 35px; )?width: %d(?:px; height: %d)px; (?:flex: none; )?border-radius: 999px; background: %s; display: flex; align-items: center; justify-content: center">\n%s\n</div>' % (size, size, re.escape(bg), inner),
               lambda m: '<div aria-hidden="true" style="%swidth: 84px; height: 84px; flex: none">%s</div>' % (m.group(1) or '', name if name.startswith('<') else icon(name)), b, what, n=n)
    SVG, AMB, GRN, NVY = r'<svg(?:(?!</svg>)[\s\S])*</svg>', 'rgba(217,142,0,0.17)', 'rgba(17,187,111,0.17)', 'rgba(18,26,58,0.08)'
    if b == 'Verifying':
        big('idcheck', 152, NVY, SVG, 1, 'icon: ID check'); big('success', 152, GRN, SVG, 1, 'icon: success'); big('alert', 152, AMB, SVG, 2, 'icon: alert')
        t = rep(t, '<h2 style="margin: 38px 0 0; font-size: 24px;', '<h2 style="margin: 24px 0 0; font-size: 24px;', b, 'title gap under the 84 px icon', n=4)
        t = rx(t, r'<span aria-hidden="true" style="flex: none; width: 31px; height: 31px; margin: -1px; display: flex"><svg(?:(?!</svg>)[\s\S])*chivoBadgeSA-c(?:(?!</svg>)[\s\S])*</svg></span>',
               lambda m: '<span aria-hidden="true" style="flex: none; width: 31px; height: 31px; margin: -1px; display: flex">' + icon('review', 31, ring=False) + '</span>', b, 'icon: pending checklist row', n=1)
    if b == 'Netki': big('alert', 84, AMB, SVG, 1, 'icon: alert')
    if b == 'Netki': t = rep(t, 'centered amber badge', 'centered red alert icon', b, 'comment', n=1)
    if b == 'Outcome': big('progress', 84, NVY, SVG, 1, 'icon: in progress'); big('success', 84, GRN, SVG, 1, 'icon: success'); big('review', 84, AMB, SVG, 1, 'icon: under review')
    if b == 'PhoneChangeResult': big('success', 84, GRN, SVG, 1, 'icon: success'); big('alert', 84, AMB, SVG, 1, 'icon: alert')
    if b == 'PinDone': big('success', 84, GRN, SVG, 1, 'icon: success')
    if b == 'ReviewStatus':
        big('<sc-if value="{{isPend}}" hint-placeholder-val="{{ true }}">' + icon('review') + '</sc-if><sc-if value="{{isDec}}" hint-placeholder-val="{{ false }}">' + icon('alert') + '</sc-if>', 84, AMB, SVG, 1, 'icon: under review or alert')
        t = rep(t, 'h2: old ? T.oldH2 : (dec ? T.decH2 : T.pendH2),', 'isPend: !dec, isDec: dec, h2: old ? T.oldH2 : (dec ? T.decH2 : T.pendH2),', b, 'icon by status', n=1)
    if b == 'BiometricOffer':
        t = rx(t, r'<div aria-hidden="true" style="width: 112px; height: 112px; border-radius: 999px; background: rgba\(18,26,58,0\.08\); display: flex; align-items: center; justify-content: center">\n<div style="width: 80px; height: 80px;[^"]*">\n([\s\S]*?)</div>\n</div>',
               lambda m: '<div aria-hidden="true" style="width: 84px; height: 84px; flex: none">' + re.sub(r'<svg(?:(?!</svg>)[\s\S])*</svg>', lambda s, k=iter(('faceid', 'fingerprint')): icon(next(k)), m.group(1)) + '</div>', b, 'icons: Face ID and fingerprint', n=1)
    if b == 'AbroadWeb':
        t = rx(t, r'<svg aria-hidden="true" width="56" height="56"(?:(?!</svg>)[\s\S])*</svg>', lambda m: icon('phone'), b, 'icon: mobile phone', n=1)
    return t

def error_illus(t, b):
    """Jeff, Dec 27, 2026: "lets use the tighter crop of C1 but extend the horizon line". The Error illustration of the agency brief (slot 3): the man
    waiting out the rain under a gold umbrella. On R11 (both outage screens) and on the expired-ID screen of the Verifying board (P4, C3, R14, R15);
    centred in the open space above the buttons, shrinks with it. Not on the failed-check screen, where the checklist leaves no room."""
    s = '<div style="flex: 1"></div>\n<button type="button" onClick="{{%s}}"'
    k = {'Netki': 'outRetry', 'Verifying': 'expAgain'}.get(b)
    if k:
        t = rep(t, s % k, '<!-- The Error illustration (agency brief, slot 3); shrinks when there is less room. -->\n<div style="flex: 1 1 0; min-height: 0; width: 100%; box-sizing: border-box; padding: 16px 0 12px; display: flex; align-items: center; justify-content: center"><img src="/_blob/' + ILLUS_ERROR
                + '" alt="" aria-hidden="true" data-illus="error" style="display: block; width: 100%; max-width: 342px; height: 100%; max-height: 280px; object-fit: contain; object-position: center center; pointer-events: none"></div>\n' + (s % k).split('\n')[1], b, 'error illustration', n=1)
    return t

ILLUS_IDCHECK = '35095e9bd484924c46de3b2288965fae'  # idcheck_illus_alpha_tight@3x.png, 1026 × 533, transparent; uploaded to the master Dec 27, 2026
ILLUS_READY = '8bec8892c87a4b19f01db5ac3ec2e1a2'  # ready_illus_alpha_tight@3x.png, 1050 × 1188, transparent; uploaded to the master Dec 27, 2026
ILLUS_NEWNUMBER = 'fbf93d40747b0df14d3d7971741c485e'  # newnumber_illus_alpha_tight@3x.png, 1026 × 983, transparent; uploaded to the master Dec 27, 2026
ILLUS_PINRESET = 'c932375c14ae3a277bc77f21bed61fd5'  # pinreset_illus_alpha_tight@3x.png, 1026 × 1271, transparent; uploaded to the master Dec 27, 2026
ILLUS_BIOMETRIC = '1e76fd4b3b7c51d5d3e0ffcf780b675b'  # biometric_illus_alpha_tight@3x.png, 1026 × 855, transparent; uploaded to the master Dec 27, 2026
ILLUS_SUBMITTING = '7e0cf371f4b4ee771771802a898dc5b5'  # submitting_illus_alpha_tight@3x.png, 1050 × 1011, transparent; uploaded to the master Dec 27, 2026
def idcheck_ready_illus(t, b):
    """Two more slots of the agency brief, Jeff, Dec 27, 2026. Identity check (slot 7: P2 and C1, one board, PhoneChange): the gold ID card facing
    straight on with the magnifying glass, card A ("i agree"). Account ready (one-off, R20 approved): "lets go with first toast", the five people of
    the Phone number art raising their phones together, the boy on the businessman's shoulders. Both take the open space and shrink with it.
    Contact (R7) and R20 under review get no art ("drop them")."""
    def box(blob, name, w, h, pad):
        return ('<!-- The %s illustration (agency brief); shrinks when there is less room. -->\n<div style="flex: 1 1 0; min-height: 0; width: 100%%; box-sizing: border-box; padding: %s; display: flex; align-items: center; justify-content: center"><img src="/_blob/%s" alt="" aria-hidden="true" data-illus="%s" style="display: block; width: 100%%; max-width: %dpx; height: 100%%; max-height: %dpx; object-fit: contain; object-position: center center; pointer-events: none"></div>'
                % (name.replace('-', ' '), pad, blob, name, w, h))
    if b == 'PhoneChange':
        t = rep(t, '{{t.body4}}</p>\n<div style="flex: 1"></div>', '{{t.body4}}</p>\n' + box(ILLUS_IDCHECK, 'identity-check', 342, 178, '16px 0'), b, 'identity check illustration', n=1)
    if b == 'BiometricOffer':  # L5, build 830: "For biometrics letrs go with 3 one glance". The title moves up 4px, to the height of the other result screens
        t = rep(t, '{{bodyText}}</p>\n\n<div style="flex: 1"></div>', '{{bodyText}}</p>\n' + box(ILLUS_BIOMETRIC, 'biometric', 342, 285, '12px 0'), b, 'biometric illustration', n=1)
        t = rep(t, '<h2 style="margin: 28px 0 0; font-size: 24px;', '<h2 style="margin: 24px 0 0; font-size: 24px;', b, 'title height like the other result screens', n=1)
    if b == 'Outcome':  # R20 submitting, build 830: "lets go with across the sun", the torogoz
        t = rep(t, '{{t.sendBody}}</p>\n', '{{t.sendBody}}</p>\n' + box(ILLUS_SUBMITTING, 'submitting', 350, 337, '16px 0') + '\n', b, 'submitting illustration', n=1)
    if b == 'PinDone':  # P6: "i like the concept of leaning on the key", then "Lets go with a", the classic ring key
        t = rep(t, '{{body}}</p>\n<div style="flex: 1"></div>', '{{body}}</p>\n' + box(ILLUS_PINRESET, 'pin-reset', 342, 424, '12px 0'), b, 'PIN reset illustration', n=1)
    if b == 'PhoneChangeResult':  # C5, updated: "i like the man sitting on the phone. for that one". 999: the board's own spacer below takes nothing
        k = '{{t.okOther}}</p>\n</sc-if>\n'
        t = rep(t, k, k + box(ILLUS_NEWNUMBER, 'phone-number-updated', 342, 328, '16px 0').replace('flex: 1 1 0', 'flex: 999 1 0') + '\n', b, 'phone number updated illustration', n=1)
    if b == 'Outcome':
        t = rep(t, '{{t.okBody}}</p>\n', '{{t.okBody}}</p>\n' + box(ILLUS_READY, 'account-ready', 350, 396, '12px 0 0') + '\n', b, 'account ready illustration', n=1)
    return t

def bottom_strip(t, b):
    """Build 819 (Jeff, Dec 27, 2026: "Fix", on "the bottom 8 px of the Next button sits under the navy strip at the bottom of the screen").
    The Phone and Otp boards kept a 28px navy strip along the bottom edge from the old look, where their body panel ended above it
    (bottom: 28px). Since the new look (793) the white panel runs to the bottom edge with 20px padding, as on every other board and in the
    designer's frames (Panel 144 to 844, CTA at 764), so the strip lay over the panel's last 28px: it covered the lower 8px of the Next button
    (R2, C4), of the Changed Your Number? link (L2, P1) and of the keypad's last row on the SMS code screens. The strip is removed; nothing
    moves, and the screens end in white like the rest."""
    if b in ('Phone', 'Otp'):
        t = rep(t, '<div style="position: absolute; left: 0; right: 0; bottom: 0; height: 28px; background: #121A3A"></div>\n', '', b, 'bottom strip removed', n=1)
    return t

RADIO_OFF_BG = 'rgba(255,255,255,0.92)'  # build 816: the unselected radio takes the checkbox's unselected look (white, inset shadow) instead of the grey fill
RADIO_OFF_SHADOW = 'inset 0 1px 1px rgba(16,40,95,0.28), 0 1px 1px rgba(255,255,255,0.8)'
RADIO_DOT = 'radial-gradient(circle at center, #FFFFFF 0 5.75px, rgba(0,0,0,0) 6.4px)'  # an 11.5px white dot in the 29px navy circle
def radio_dot(t, b):
    """Build 816 (Jeff, Dec 26, 2026: "yes lets do that"). Shapes keep their meaning (square = an independent yes/no, circle = one of a set),
    but a chosen circle no longer shows the checkbox's check mark: it shows a filled dot, so a selected radio cannot be read as a ticked box.
    The unselected circle takes the checkbox's unselected treatment (white with the inset shadow) instead of the grey fill, so the two
    controls differ by shape and glyph only. Screens: R3 (the two cards, a styled <input type=radio>), R16 and R18 (button[role=radio]
    option buttons, the shared CSS). Departs from the designer's Figma radio component (check glyph, grey unselected): to tell the designer."""
    # the shared option-button rules (every board carries the shared CSS)
    t = rep(t, 'button[role=radio] > span[aria-hidden]{width:29px !important;height:29px !important;border:0 !important;background:rgba(167,174,199,0.51) !important;box-shadow:inset 0 1px 0 rgba(17,42,102,0.6), 0 1px 1px #FFFFFF !important}',
            'button[role=radio] > span[aria-hidden]{width:29px !important;height:29px !important;border:0 !important;background:%s !important;box-shadow:%s !important}' % (RADIO_OFF_BG, RADIO_OFF_SHADOW), b, 'radio off look', n=1)
    t = rx(t, r'button\[role=radio\]\[aria-checked="true"\] > span\[aria-hidden\]\{background:#243374 url\("data:image/svg\+xml;utf8,[^"]*"\) center/17px 17px no-repeat !important;',
           lambda m: 'button[role=radio][aria-checked="true"] > span[aria-hidden]{background:%s, #243374 !important;' % RADIO_DOT, b, 'radio dot', n=1)
    if b == 'AccountType':
        t = rx(t, r'label\[data-card="on"\] input\[type=radio\]\{background-image:url\("data:image/svg\+xml;utf8,[^"]*"\) !important;background-repeat:no-repeat !important;background-position:center !important;background-size:17px 17px !important\}',
               lambda m: 'label[data-card="on"] input[type=radio]{background-image:%s !important;background-repeat:no-repeat !important;background-position:center !important;background-size:100%% 100%% !important}' % RADIO_DOT, b, 'card radio dot', n=1)
        t = rep(t, "personaRadioBg: tipo === 'persona' ? '#243374' : 'rgba(167,174,199,0.51)', negocioRadioBg: tipo === 'negocio' ? '#243374' : 'rgba(167,174,199,0.51)',",
                "personaRadioBg: tipo === 'persona' ? '#243374' : '%s', negocioRadioBg: tipo === 'negocio' ? '#243374' : '%s'," % (RADIO_OFF_BG, RADIO_OFF_BG), b, 'card radio off bg', n=1)
        t = rep(t, "'inset 0 1px 0 rgba(17,42,102,0.6), 0 1px 1px #FFFFFF'", "'%s'" % RADIO_OFF_SHADOW, b, 'card radio off shadow', n=2)
    return t

GOLD_RING = 'outline:2px solid #F7AD29 !important;outline-offset:1px !important'  # build 818: the outline the form fields show on focus, kept on every ticked box and chosen circle
def gold_ring(t, b):
    """Build 818 (Jeff, Dec 27, 2026: "when you check a box or click a radio button they also keep that gold outline in the radio button or
    checkbox. That is a nice touch"). Until now the gold outline was a focus ring: it showed on the control tapped last, and only once a board
    with the form fields' input:focus rule had been opened. It is now part of the selected state: every ticked checkbox and every chosen circle
    keeps it (checkboxes on R1, L1, L15, R19; the card radios on R3; the option buttons on R16 and R18). The fill stays navy, so the Dec 18 rule
    holds: nothing selectable turns gold, the control alone shows the state. An unticked box with mouse focus shows no ring (keyboard focus
    still does). The Netki acknowledgement box keeps the SDK's own look. Departs from the designer's Figma checkbox and radio: to tell the designer."""
    t = rep(t, 'box-shadow:inset 0 1px 1px #121A3A, 0 1px 0.5px #FFFFFF !important}', 'box-shadow:inset 0 1px 1px #121A3A, 0 1px 0.5px #FFFFFF !important;' + GOLD_RING + '}', b, 'gold ring: ticked box and chosen circle', n=2)
    t = rep(t, "input[type=checkbox]:not([style*='3B6CF6']):checked{", "input[type=checkbox]:not([style*='3B6CF6']):not(:checked):focus:not(:focus-visible){outline:none !important}input[type=checkbox]:not([style*='3B6CF6']):checked{", b, 'gold ring: none on an unticked box', n=1)
    if b == 'AccountType':
        t = rep(t, 'background-size:100% 100% !important}', 'background-size:100% 100% !important;' + GOLD_RING + '}', b, 'gold ring: chosen card radio', n=1)
    return t

# ---- build 822 (Jeff, Dec 27, 2026): five review notes in one build ---------------------------------
# 1. "The results page does not follow the design direction of all the other pages." and "This design pattern which appears in multiple
#    places does not match the approved design pattern which appears on the create account page. Can you make these match and apply that
#    style on the other login pages that do not follow the approved design pattern?"
#    Until 819 two page templates existed: panel pages (forms) and ground pages, whose content sat straight on the Blue 30 screen ground:
#    the six NO_PANEL boards (the designer hid the Panel layer on her frames 03_Validating Your ID and 04_Congratulations), plus Accounts
#    and Unlock, which the 793 restyle never reached. All eight now use the Create Account pattern: the white panel from y 144 with the
#    30px top corners, 20px side margins, first element at y 179, primary button 350 x 60 at 20px from the bottom, body text 14/18 navy.
#    Anything tappable that was a white card on the grey ground becomes the gradient card of Registration type (R3); a static box that was
#    white on grey becomes Blue 30 on white. Profile (A1) and Home (L7, L8) keep their layout until the account area is designed.
PANEL_822 = 'top: 144px; left: 0; right: 0; bottom: 0; background: #FFFFFF; border-radius: 30px 30px 0 0;'
RESULT_BODY = 'margin: 10px 0 0; font-size: 14px; line-height: 18px; letter-spacing: 0.02em; color: ' + NAVY
CARD_GRADIENT = 'linear-gradient(180deg, #F2F3F7 0%, #DCDFEA 100%)'      # the selection card of R3, the option buttons and the consent cards
CARD_SHADOW = '0 1px 1px rgba(16,39,95,0.25)'
CALL_CARD_OLD = 'background: #FFFFFF; border: 0; box-shadow: 0 1px 1px rgba(27,39,87,0.25); text-decoration: none'
CALL_CARD_NEW = 'background: ' + CARD_GRADIENT + '; border: 0; box-shadow: ' + CARD_SHADOW + '; text-decoration: none'
OLD_BODY = '<p style="margin: 12px 0 0; font-size: 15px; line-height: 1.5; color: #5C6279">'
def panel_everywhere(t, b):
    if b == 'Outcome':
        t = rep(t, 'top: 125px; left: 0; right: 0; bottom: 0; background: transparent; display: flex; flex-direction: column; timeline-scope: --body', PANEL_822 + ' display: flex; flex-direction: column; timeline-scope: --body', b, 'panel', n=1)
        t = rep(t, 'scroll-timeline-axis: block; padding: 36px 20px 12px;', 'scroll-timeline-axis: block; padding: 35px 20px 12px;', b, 'panel: content top', n=1)
        t = rep(t, '<div style="position: relative; padding: 12px 24px 24px; display: flex; flex-direction: column">', '<div style="position: relative; padding: 12px 20px 20px; display: flex; flex-direction: column">', b, 'panel: button bar', n=1)
        t = rep(t, 'linear-gradient(180deg, rgba(234, 236, 245, 0) 0%, rgba(234, 236, 245, 0.85) 60%, #EAECF5 100%)', 'linear-gradient(180deg, rgba(255, 255, 255, 0) 0%, rgba(255, 255, 255, 0.85) 60%, #FFFFFF 100%)', b, 'panel: fade to white', n=1)
        t = rep(t, CALL_CARD_OLD, CALL_CARD_NEW, b, 'panel: support cards', n=3)
    if b == 'ReviewStatus':
        t = rep(t, 'top: 125px; left: 0; right: 0; bottom: 0; background: transparent; display: flex; flex-direction: column">', PANEL_822 + ' display: flex; flex-direction: column">', b, 'panel', n=1)
        t = rep(t, '<div style="flex: 1; overflow-y: auto; padding: 32px 24px 12px;', '<div style="flex: 1; overflow-y: auto; padding: 35px 20px 12px;', b, 'panel: content', n=1)
        t = rep(t, OLD_BODY + '{{body}}</p>', '<p style="' + RESULT_BODY + '">{{body}}</p>', b, 'panel: body text', n=1)
        t = rep(t, '<div style="padding: 12px 24px 24px; display: flex; flex-direction: column">', '<div style="padding: 12px 20px 20px; display: flex; flex-direction: column">', b, 'panel: button bar', n=1)
        t = rep(t, CALL_CARD_OLD, CALL_CARD_NEW, b, 'panel: support cards', n=3)
    if b == 'PhoneChangeResult':
        t = rep(t, 'top: 125px; left: 0; right: 0; bottom: 0; background: transparent; display: flex; flex-direction: column; align-items: center; padding: 56px 24px 24px;', PANEL_822 + ' display: flex; flex-direction: column; align-items: center; padding: 35px 20px 20px;', b, 'panel', n=1)
        t = rep(t, '<h2 style="margin: 28px 0 0; font-size: 24px;', '<h2 style="margin: 24px 0 0; font-size: 24px;', b, 'panel: title gap', n=2)
        t = rep(t, OLD_BODY, '<p style="' + RESULT_BODY + '">', b, 'panel: body text', n=3)
        t = rep(t, CALL_CARD_OLD, CALL_CARD_NEW, b, 'panel: support cards', n=3)
    if b == 'PinDone':
        t = rep(t, 'top: 125px; left: 0; right: 0; bottom: 0; background: transparent; display: flex; flex-direction: column; align-items: center; padding: 64px 32px 24px;', PANEL_822 + ' display: flex; flex-direction: column; align-items: center; padding: 35px 20px 20px;', b, 'panel', n=1)
        t = rep(t, '<h2 style="margin: 28px 0 0; font-size: 24px;', '<h2 style="margin: 24px 0 0; font-size: 24px;', b, 'panel: title gap', n=1)
        t = rep(t, OLD_BODY + '{{body}}</p>', '<p style="' + RESULT_BODY + '">{{body}}</p>', b, 'panel: body text', n=1)
    if b == 'BiometricOffer':
        t = rep(t, '<div style="position: absolute; top: 125px; left: 0; right: 0; bottom: 0; display: flex; flex-direction: column; align-items: center; padding: 56px 24px 24px;', '<div style="position: absolute; ' + PANEL_822 + ' display: flex; flex-direction: column; align-items: center; padding: 35px 20px 20px;', b, 'panel', n=1)
        t = rep(t, '<p style="margin: 14px 0 0; font-size: 15px; line-height: 1.5; color: #5C6279">{{bodyText}}</p>', '<p style="' + RESULT_BODY + '">{{bodyText}}</p>', b, 'panel: body text', n=1)
    if b == 'Verifying':
        t = rep(t, 'top: 125px; left: 0; right: 0; bottom: 0; background: transparent; display: flex; flex-direction: column; align-items: center; padding: 0 20px;', PANEL_822 + ' display: flex; flex-direction: column; align-items: center; padding: 0 20px;', b, 'panel', n=1)
        t = rep(t, '<div aria-hidden="true" style="margin-top: 49px; width: 152px; height: 152px;', '<div aria-hidden="true" style="margin-top: 35px; width: 152px; height: 152px;', b, 'panel: badge top', n=4)
        # the checklist: white at 75% on the grey ground becomes Blue 30 on the white panel; a static box, so no shadow
        t = rep(t, 'background: rgba(255,255,255,0.75); border-radius: 24px; box-shadow: 0 1px 1px rgba(27,39,87,0.25); padding: 32px 30px 36px;', 'background: ' + BLUE30 + '; border-radius: 24px; padding: 32px 30px 36px;', b, 'panel: checklist card', n=3)
    if b == 'Netki':
        # the identity-check-unavailable screen already had the panel; it takes the same measures as the other result screens
        t = rep(t, 'background: #FFFFFF; border-radius: 30px 30px 0 0; display: flex; flex-direction: column; align-items: center; padding: 56px 24px 24px;', 'background: #FFFFFF; border-radius: 30px 30px 0 0; display: flex; flex-direction: column; align-items: center; padding: 35px 20px 20px;', b, 'panel: content', n=1)
        t = rep(t, '<h2 style="margin: 28px 0 0; font-size: 24px; line-height: 28px; font-weight: 600; text-align: center">{{t.outH}}</h2>', '<h2 style="margin: 24px 0 0; font-size: 24px; line-height: 28px; font-weight: 600; text-align: center">{{t.outH}}</h2>', b, 'panel: title gap', n=1)
        t = rep(t, '<p role="alert" style="margin: 12px 0 0; font-size: 15px; line-height: 1.5; color: #5C6279">{{outText}}</p>', '<p role="alert" style="' + RESULT_BODY + '">{{outText}}</p>', b, 'panel: body text', n=1)
        t = rep(t, 'centered amber badge, heading, grey text, buttons at the bottom.', 'centered amber badge, heading, body text, buttons at the bottom, on the white panel.', b, 'panel: comment', n=1)
    if b == 'Accounts':
        t = rep(t, '<div style="position: absolute; top: 125px; left: 0; right: 0; bottom: 0; box-sizing: border-box; padding: 44px 24px 24px; display: flex; flex-direction: column; overflow-y: auto">',
                '<div style="position: absolute; ' + PANEL_822 + ' box-sizing: border-box; padding: 35px 20px 24px; display: flex; flex-direction: column; overflow-y: auto">', b, 'panel', n=1)
        t = rep(t, '<p style="margin: 10px 0 0; font-size: 14px; line-height: 1.45; color: #5C6279">', '<p style="' + RESULT_BODY + '">', b, 'panel: intro and note', n=2)
        t = rep(t, '<div style="display: flex; flex-direction: column; gap: 12px; margin-top: 20px">', '<div style="display: flex; flex-direction: column; gap: 16px; margin-top: 20px">', b, 'panel: row gap', n=1)
        for i in '123':
            # the account row: the gradient card of Registration type (12px corners, the card shadow); it stays a row that goes straight on (chevron), not a radio
            t = rep(t, 'padding: 12px 16px; border-radius: 16px; background: #FFFFFF; border: {{border%s}}; text-align: left;' % i, 'padding: 12px 16px; border-radius: 12px; background: ' + CARD_GRADIENT + '; border: 0; box-shadow: ' + CARD_SHADOW + '; text-align: left;', b, 'panel: account row ' + i, n=1)
        # the initials disc: the white circle of the unselected radio on those cards, in place of the old beige
        t = rep(t, 'border-radius: 999px; background: #E2DDD1; display: flex;', 'border-radius: 999px; background: ' + RADIO_OFF_BG + '; box-shadow: ' + RADIO_OFF_SHADOW + '; display: flex;', b, 'panel: initials disc', n=3)
    if b == 'Unlock':
        # the PIN screen of a known device takes the measures of the other PIN screen (PinEnter): panel, centred boxes, keypad columns
        t = rep(t, '<div style="position: absolute; top: 125px; left: 0; right: 0; bottom: 0; box-sizing: border-box; padding: 24px 24px 48px; display: flex; flex-direction: column">',
                '<div style="position: absolute; ' + PANEL_822 + ' box-sizing: border-box; padding: 28px 24px 48px; display: flex; flex-direction: column">', b, 'panel', n=1)
        t = rep(t, 'border-radius: 999px; background: #E2DDD1; display: flex;', 'border-radius: 999px; background: ' + BLUE30 + '; display: flex;', b, 'panel: initials disc', n=1)
        t = rep(t, '<div role="img" aria-label="{{boxesAria}}" style="display: flex; gap: 8px; margin-top: 18px">', '<div role="img" aria-label="{{boxesAria}}" style="display: flex; justify-content: center; gap: 12px; margin-top: 24px">', b, 'panel: PIN boxes row', n=1)
        t = rep(t, '<div style="flex: 1; height: 56px; box-sizing: border-box; border-radius: 12px; background: #EDEEF4; border: 2px solid {{b.border}};', '<div style="width: 48px; height: 56px; box-sizing: border-box; border-radius: 12px; background: #EDEEF4; border: 2px solid {{b.border}};', b, 'panel: PIN box', n=1)
        t = rep(t, '<span style="width: 12px; height: 12px; border-radius: 999px; background: {{b.dot}}"></span>', '<span style="width: 14px; height: 14px; border-radius: 999px; background: {{b.dot}}"></span>', b, 'panel: PIN dot', n=1)
        t = rep(t, '<div style="display: grid; grid-template-columns: repeat(3, 1fr); gap: 10px">', '<div style="display: grid; grid-template-columns: repeat(3, 1fr); gap: 10px 18px; padding: 0 12px">', b, 'panel: keypad', n=1)
    return t

# 2. "The top most header or section breadcrumb feels overly large and heavy handed do you agree? If so let's change if you agree."
#    Agreed: the bar title was 26px Regular (the designer's 28, cut to 26 in 793 so the Spanish titles fit) above a 24px Demi Bold screen
#    title, so the section label was the largest text on the screen. It is now 20px Regular with 0.01em tracking, in the same 44px row.
BAR_OLD_H1 = 'font-size: 26px; line-height: 44px; font-weight: 400; letter-spacing: 0.005em'
BAR_OLD_DIV = 'font-size: 26px; line-height: 44px; font-weight: 400; color: #FFFFFF; letter-spacing: 0.005em'
def bar_title_size(t, b):
    n = t.count(BAR_OLD_H1) + t.count(BAR_OLD_DIV)
    want = 0 if b in ('AbroadWeb', 'Home') else 1
    if n != want: raise SystemExit('%s: expected %d bar title, found %d' % (b, want, n))
    t = rep(t, BAR_OLD_H1, 'font-size: 20px; line-height: 44px; font-weight: 400; letter-spacing: 0.01em', b, 'bar title 20px', atleast=0)
    t = rep(t, BAR_OLD_DIV, 'font-size: 20px; line-height: 44px; font-weight: 400; color: #FFFFFF; letter-spacing: 0.01em', b, 'bar title 20px', atleast=0)
    return t

# 3. "the info dot here is oversized. lets reduce": the dot beside the PEP title was 30px next to 24px type. Now 20px; the tap area stays 44px.
def info_dot(t, b):
    if b == 'Pep':
        t = rep(t, 'style="flex: none; width: 44px; height: 44px; margin: -10px -10px -10px -8px; padding: 0; border: 0; background: transparent; display: flex; align-items: center; justify-content: center; cursor: pointer"><span aria-hidden="true" style="width: 26px; height: 26px; border-radius: 999px; border: 2px solid {{navy}}; background: {{infoFill}}; display: flex; align-items: center; justify-content: center"><svg width="26" height="26" viewBox="0 0 26 26">',
                'style="flex: none; width: 44px; height: 44px; margin: -10px -12px -10px -12px; padding: 0; border: 0; background: transparent; display: flex; align-items: center; justify-content: center; cursor: pointer"><span aria-hidden="true" style="width: 16px; height: 16px; border-radius: 999px; border: 2px solid {{navy}}; background: {{infoFill}}; display: flex; align-items: center; justify-content: center"><svg width="16" height="16" viewBox="3 3 20 20">', b, 'info dot 20px', n=1)
    return t

# 4. "For the headline on each page i.e. Your phone number let's standardize everything title case with no punctuation."
#    Every screen title (the 24px headline) and every sheet title (22px) follows one rule. English: title case, the style the bar titles and
#    buttons already use (capitalize every word except a, an, the, and, but, or, nor, for, at, by, in, of, on, to, as; always capitalize the
#    first and last word and the particle of a verb: Log In, Turn On). Spanish: sentence case, as its bar titles already are (Spanish does not
#    capitalize every word of a title). Both languages: no punctuation at the end, no question or exclamation marks, no comma.
#    Held for Jeff, unchanged: "Source & Use of Funds: Business / Personal" (the colon cannot go without rewording) and the sheet title
#    "Stop here?" (without its question mark it reads as an order). Not headlines, unchanged: the bar titles, JUMP rows, DEV Screen rows, the
#    in-page notice "Your ID has expired", the phone's own prompts, the Netki capture screens, Home, the testing guide.
HEAD_822 = [  # (board, key, old, new); key None = the whole old text is replaced as written
    ('AbroadWeb', 'h1', 'To use this website you must be on a mobile device.', 'To Use This Website You Must Be on a Mobile Device'),
    ('AbroadWeb', 'h1', 'Para usar este sitio web debes estar en un dispositivo móvil.', 'Para usar este sitio web debes estar en un dispositivo móvil'),
    ('AccountType', 'intro', 'Choose the account you want to register.', 'Choose the Account You Want to Register'),
    ('AccountType', 'intro', 'Elige el tipo de cuenta que quieres registrar.', 'Elige el tipo de cuenta que quieres registrar'),
    ('AccountType', 'lockH2Negocio', 'You’re verifying your Business account.', 'You’re Verifying Your Business Account'),
    ('AccountType', 'lockH2Negocio', 'Estás verificando tu cuenta de Negocio.', 'Estás verificando tu cuenta de Negocio'),
    ('AccountType', 'lockH2Persona', 'You’re verifying your Personal account.', 'You’re Verifying Your Personal Account'),
    ('AccountType', 'lockH2Persona', 'Estás verificando tu cuenta Personal.', 'Estás verificando tu cuenta Personal'),
    ('AccountType', None, "'What type of account do you have?'", "'What Type of Account Do You Have'"),
    ('AccountType', None, "'¿Qué tipo de cuenta tienes?'", "'Qué tipo de cuenta tienes'"),
    ('Accounts', 'h2Login', 'Choose an account', 'Choose an Account'),
    ('Accounts', 'h2Verify', 'Which account do you want to verify?', 'Which Account Do You Want to Verify'),
    ('Accounts', 'h2Verify', '¿Qué cuenta quieres verificar?', 'Qué cuenta quieres verificar'),
    ('Address', 'h2', 'Current address', 'Current Address'),
    ('BiometricOffer', 'title', 'Log in faster next time', 'Log In Faster Next Time'),
    ('Contact', 'h2', 'Contact and address', 'Contact and Address'),
    ('Contact', 'draftTitle', 'Your progress is saved', 'Your Progress Is Saved'),
    ('Declaration', 'h2', 'One last step.', 'One Last Step'),
    ('Declaration', 'h2', 'Un último paso.', 'Un último paso'),
    ('Declaration', 'draftTitle', 'Your progress is saved', 'Your Progress Is Saved'),
    ('Document', 'h2', 'Document verification', 'Document Verification'),
    ('Document', 'h2Details', 'Your ID document', 'Your ID Document'),
    ('Document', 'draftTitle', 'Your progress is saved', 'Your Progress Is Saved'),
    ('Document', 'dupTitle', 'This ID is already in use', 'This ID Is Already in Use'),
    ('Document', 'dupOtherTitle', 'You already have a Chivo account', 'You Already Have a Chivo Account'),
    ('Document', 'ownerTitle', 'This phone number belongs to someone else', 'This Phone Number Belongs to Someone Else'),
    ('Document', 'deniedTitle', 'Camera access is needed', 'Camera Access Is Needed'),
    ('DocumentBusiness', 'h2', 'Document verification', 'Document Verification'),
    ('DocumentBusiness', 'h2Details', 'Company details', 'Company Details'),
    ('DocumentBusiness', 'draftTitle', 'Your progress is saved', 'Your Progress Is Saved'),
    ('DocumentBusiness', 'nitDupTitle', 'This NIT is already in use', 'This NIT Is Already in Use'),
    ('DocumentBusiness', 'ownerTitle', 'This phone number belongs to someone else', 'This Phone Number Belongs to Someone Else'),
    ('DocumentBusiness', 'mismatchTitle', 'Your information does not match our records', 'Your Information Does Not Match Our Records'),
    ('DocumentBusiness', 'deniedTitle', 'Camera access is needed', 'Camera Access Is Needed'),
    ('FundsBusiness', 'draftTitle', 'Your progress is saved', 'Your Progress Is Saved'),
    ('FundsPersonal', 'draftTitle', 'Your progress is saved', 'Your Progress Is Saved'),
    ('Main', None, "duH1: L('We’ve updated our terms', ", "duH1: L('We’ve Updated Our Terms', "),
    ('Netki', 'outH', 'Identity check unavailable', 'Identity Check Unavailable'),
    ('Otp', 'title', 'Verification code', 'Verification Code'),
    ('Outcome', 'sendH2', 'Submitting your registration', 'Submitting Your Registration'),
    ('Outcome', 'okH2', 'Your account is ready', 'Your Account Is Ready'),
    ('Outcome', 'revH2', 'Your application is under review', 'Your Application Is Under Review'),
    ('Pep', 'h2', 'Politically exposed person', 'Politically Exposed Person'),
    ('Pep', 'draftTitle', 'Your progress is saved', 'Your Progress Is Saved'),
    ('Phone', 'title', 'Your phone number', 'Your Phone Number'),
    ('Phone', 'takenTitle', 'Phone number already in use', 'Phone Number Already in Use'),
    ('Phone', 'takenTitleAdd', 'This number already has a Chivo account', 'This Number Already Has a Chivo Account'),
    ('Phone', 'draftTitle', 'You have a registration in progress', 'You Have a Registration in Progress'),
    ('Phone', 'nfTitle', 'We couldn’t find a Chivo account with this number', 'We Couldn’t Find a Chivo Account With This Number'),
    ('PhoneChange', 'h2', 'First, let’s verify your identity', 'First Let’s Verify Your Identity'),
    ('PhoneChange', 'h2', 'Primero, verifiquemos tu identidad', 'Primero verifiquemos tu identidad'),
    ('PhoneChangeResult', 'okH2', 'Your phone number has been updated', 'Your Phone Number Has Been Updated'),
    ('PhoneChangeResult', 'failH2', 'We could not verify your identity', 'We Could Not Verify Your Identity'),
    ('PinDone', 'h2', 'Your PIN has been reset', 'Your PIN Has Been Reset'),
    ('PinEnter', 'h2', 'Enter your PIN', 'Enter Your PIN'),
    ('PinNew', 'h2Confirm', 'Confirm your new PIN', 'Confirm Your New PIN'),
    ('PinNew', 'h2ConfirmCreate', 'Confirm your PIN', 'Confirm Your PIN'),
    ('PinNew', 'h2Create', 'Create your PIN', 'Create Your PIN'),
    ('PinNew', 'h2New', 'Create a new PIN', 'Create a New PIN'),
    ('PrivacyLogin', None, '>Welcome back!</h1>', '>Welcome Back</h1>'),
    ('PrivacyLoginEs', None, '>¡Hola de nuevo!</h1>', '>Hola de nuevo</h1>'),
    ('PrivacyRegister', None, '>Hello!</h1>', '>Hello</h1>'),
    ('PrivacyRegisterEs', None, '>¡Hola!</h1>', '>Hola</h1>'),
    ('ReviewStatus', 'decH2', 'We cannot open your account at this time', 'We Cannot Open Your Account at This Time'),
    ('ReviewStatus', 'oldH2', 'There was a problem validating your account', 'There Was a Problem Validating Your Account'),
    ('ReviewStatus', 'pendH2', 'Your application is under review', 'Your Application Is Under Review'),
    ('Unlock', 'h2', 'Enter your PIN', 'Enter Your PIN'),
    ('Verifying', 'checkingH2', 'We’re verifying your identity', 'We’re Verifying Your Identity'),
    ('Verifying', 'checkingH2', 'We’re verifying the representative’s identity', 'We’re Verifying the Representative’s Identity'),
    ('Verifying', 'successH2', 'Your identity is verified', 'Your Identity Is Verified'),
    ('Verifying', 'successH2', 'The representative’s identity is verified', 'The Representative’s Identity Is Verified'),
    ('Verifying', 'problemH2', 'There was a problem verifying your documents', 'There Was a Problem Verifying Your Documents'),
    ('Verifying', 'expH2', 'Your ID has expired', 'Your ID Has Expired'),
    ('Verifying', 'expH2Biz', 'The representative’s DUI has expired', 'The Representative’s DUI Has Expired'),
    ('Verifying', None, "'We could not verify your identity'", "'We Could Not Verify Your Identity'"),
    ('Verifying', 'lkTitle', 'You already have a Chivo account', 'You Already Have a Chivo Account'),
]
# Notes and tooltips that quote a headline in curly quotes follow it; the change log keeps what each build said at the time.
# One text is both a headline (the ID check's expired result) and an in-page notice (the repeat scan): its quotes all mean the notice, so they stay.
HEAD_QUOTE_SKIP = {'Your ID has expired'}
# The country picker: its sheet title and the dropdown's empty label shared one text ("Select country"). The dropdown keeps it (sentence case,
# like "Select a department"); the sheet title gets its own key in title case.
PICKER_822 = [
    ('>{{t.selectCountry}}</h2>', '>{{t.selectCountryTitle}}</h2>'),
    ("selectCountry: 'Select country',", "selectCountry: 'Select country', selectCountryTitle: 'Select Country',"),
    ("selectCountry: 'Selecciona un país',", "selectCountry: 'Selecciona un país', selectCountryTitle: 'Selecciona un país',"),
]
def headline_case(t, b):
    if b in ('Contact', 'Pep'):
        for old, new in PICKER_822: t = rep(t, old, new, b, 'headline: picker title key', n=1)
    if b == 'Otp': t = rep(t, "// The bar is Title Case; the body heading keeps T.title's sentence case.", '// The bar and the body heading are both Title Case in English and sentence case in Spanish.', b, 'headline: comment', n=1)
    for board, key, old, new in HEAD_822:
        if board != b: continue
        if key is None: t = rep(t, old, new, b, 'headline: ' + new[:44], n=1)
        else: t = rx(t, r"(?<![A-Za-z0-9_])" + re.escape(key) + r": '" + re.escape(old) + r"'", lambda m, k=key, s=new: k + ": '" + s + "'", b, 'headline: ' + new[:44], n=1)
    # quoted mentions, outside the change log
    lo = hi = -1
    if b == 'Main':
        lo = t.index('var CHANGELOG = ['); hi = t.index('\n];', lo)
    head, mid, tail = (t[:lo], t[lo:hi], t[hi:]) if lo >= 0 else (t, '', '')
    for old, new in head_pairs():
        head = rep(head, '“' + old + '”', '“' + new + '”', b, 'headline quoted: ' + new[:36], atleast=0)
        tail = rep(tail, '“' + old + '”', '“' + new + '”', b, 'headline quoted: ' + new[:36], atleast=0)
    return head + mid + tail

def head_pairs():
    """The (old, new) texts of HEAD_822, without the code around the entries that have no key."""
    out = []
    for board, key, old, new in HEAD_822:
        if key is None:
            pat = r"^(?:duH1: L\()?'(.*)'(?:, )?$" if old.endswith(("'", "', ")) else r'^>(.*)</h1>$'
            old, new = re.match(pat, old).group(1), re.match(pat, new).group(1)
        if old not in HEAD_QUOTE_SKIP and (old, new) not in out: out.append((old, new))
    return out

# ---- build 825 (Jeff, Dec 27, 2026): his answers to the open items of build 822 --------------------------------------
# "Six screens off the button pattern: R16, R17, R18, R19, P2 and C1 have 342px buttons with 24px margins; everywhere else is 350px with 20px.
# I recommend fixing them in the next build." Jeff: "Fix".
# "Profile (A1): I left it on the old layout with Home, apart from the smaller header title. Say if you want it converted now." Jeff: "Lets convert".
# 'The sheet "Stop here?". I propose "Exit the Identity Check" (Spanish "Salir de la verificación de identidad").' Jeff: "Approved".
# '"To Use This Website You Must Be on a Mobile Device": I propose "Open Chivo on Your Phone". "Which Account Do You Want to Verify": I propose
# "Choose an Account to Verify".' Jeff: "Approved".
def pattern_825(t, b):
    """The six screens kept the measures of the 793 restyle: 24px side margins, title at y 172, button bar 12 / 24 / 24. They take the Create
    Account pattern like every other form: 20px side margins for content and buttons, title at y 179, primary button 350 x 60 with its bar
    ending 20px from the bottom. The gap between form sections (18px) is these forms' own rhythm and stays.
    Profile (A1) goes on the white panel: first element at y 179, 20px side margins, Log Out 350 x 60 at 20px above the tab bar. Its two
    info boxes were white on the grey ground; as static boxes they become Blue 30 on white (the rule of 822). The edit card keeps its
    white fill and navy outline. Home (L7, L8) keeps its layout until the account area is designed."""
    if b in ('FundsPersonal', 'FundsBusiness', 'Pep'):
        t = rep(t, 'padding: 28px 24px 12px; display: flex; flex-direction: column; gap: 18px', 'padding: 35px 20px 12px; display: flex; flex-direction: column; gap: 18px', b, '825 pattern: scroller margins', n=1)
    if b == 'Declaration':
        t = rep(t, 'padding: {{bodyPadTop}} 24px 12px; display: flex; flex-direction: column; gap: 18px', 'padding: {{bodyPadTop}} 20px 12px; display: flex; flex-direction: column; gap: 18px', b, '825 pattern: scroller margins', n=1)
    if b in ('FundsPersonal', 'FundsBusiness', 'Pep', 'Declaration'):
        t = rep(t, '<div style="position: relative; padding: 12px 24px 24px; display: flex; flex-direction: column; gap: 12px">', '<div style="position: relative; padding: 12px 20px 20px; display: flex; flex-direction: column; gap: 12px">', b, '825 pattern: button bar', n=1)
    if b == 'FundsBusiness':
        # Found while fixing R17: its intro was glued to the title. The intro's -22px top margin gives the pattern's 10px under the title only where the
        # sections are 32px apart; on this board they are 18px apart, so the gap was -4px. -8px gives the 10px.
        t = rep(t, '<p style="margin: -22px 0 -5px; font-size: 14px; line-height: 18px; letter-spacing: 0.02em; text-align: left; color: #121A3A">{{t.h2_ayuda}}</p>',
                '<p style="margin: -8px 0 -5px; font-size: 14px; line-height: 18px; letter-spacing: 0.02em; text-align: left; color: #121A3A">{{t.h2_ayuda}}</p>', b, '825 pattern: intro 10px under the title', n=1)
    if b == 'PhoneChange':
        t = rep(t, 'display: flex; flex-direction: column; padding: 28px 24px 24px; box-sizing: border-box">', 'display: flex; flex-direction: column; padding: 35px 20px 20px; box-sizing: border-box">', b, '825 pattern: panel margins', n=1)
        t = rep(t, '<button type="button" onClick="{{back}}" style="margin-top: 14px; height: 60px;', '<button type="button" onClick="{{back}}" style="margin-top: 12px; height: 60px;', b, '825 pattern: gap between the two buttons', n=1)
    if b == 'Profile':
        t = rep(t, 'position: absolute; top: 125px; left: 0; right: 0; bottom: 70px; box-sizing: border-box; padding: 44px 24px 20px; display: flex; flex-direction: column; gap: 16px; overflow-y: auto',
                'position: absolute; top: 144px; left: 0; right: 0; bottom: 70px; background: #FFFFFF; border-radius: 30px 30px 0 0; box-sizing: border-box; padding: 35px 20px 20px; display: flex; flex-direction: column; gap: 16px; overflow-y: auto', b, '825 profile: the white panel', n=1)
        t = rep(t, 'border-radius: 999px; background: #E2DDD1; display: flex; align-items: center; justify-content: center; font-size: 18px; font-weight: 700', 'border-radius: 999px; background: #EAECF5; display: flex; align-items: center; justify-content: center; font-size: 18px; font-weight: 700', b, '825 profile: initials disc', n=1)
        t = rep(t, 'border-radius: 12px; background: #FFFFFF; border: 0; box-shadow: 0 1px 1px rgba(27,39,87,0.25); padding: 4px 16px', 'border-radius: 12px; background: #EAECF5; border: 0; padding: 4px 16px', b, '825 profile: phone number box', n=1)
        t = rep(t, 'border-radius: 12px; background: #FFFFFF; border: 0; box-shadow: 0 1px 1px rgba(27,39,87,0.25); padding: 14px 16px; display: flex; flex-direction: column; gap: 6px', 'border-radius: 12px; background: #EAECF5; border: 0; padding: 14px 16px; display: flex; flex-direction: column; gap: 6px', b, '825 profile: email box', n=1)
    return t

TITLES_825 = [  # (board, key, the text since 822, the new text)
    ('AbroadWeb', 'h1', 'To Use This Website You Must Be on a Mobile Device', 'Open Chivo on Your Phone'),
    ('AbroadWeb', 'h1', 'Para usar este sitio web debes estar en un dispositivo móvil', 'Abre Chivo en tu teléfono'),
    ('Accounts', 'h2Verify', 'Which Account Do You Want to Verify', 'Choose an Account to Verify'),
    ('Accounts', 'h2Verify', 'Qué cuenta quieres verificar', 'Elige una cuenta para verificar'),
]
SHEET_825 = [('Stop here?', 'Exit the Identity Check'), ('¿Salir ahora?', 'Salir de la verificación de identidad')]
def titles_825(t, b):
    """Three titles reworded (approved by Jeff, Dec 27, 2026). As a title without punctuation a full sentence or a question read badly; the
    Spanish follows the English (a draft, like all Spanish). The sheet is the one on Cancel in the identity check of Change phone and PIN reset."""
    for board, key, old, new in TITLES_825:
        if board != b: continue
        t = rx(t, r"(?<![A-Za-z0-9_])" + re.escape(key) + r": '" + re.escape(old) + r"'", lambda m, k=key, s=new: k + ": '" + s + "'", b, '825 title: ' + new[:44], n=1)
    if b in ('Document', 'DocumentBusiness'):
        t = rep(t, "draftTitleText: isChange ? (lang === 'es' ? '¿Salir ahora?' : 'Stop here?') : T.draftTitle,",
                "draftTitleText: isChange ? (lang === 'es' ? 'Salir de la verificación de identidad' : 'Exit the Identity Check') : T.draftTitle,", b, '825 title: the Cancel sheet of the identity check', n=1)
    # The DEV notes name L9 by its title, in sentence case like the other screen names: the name follows the new wording.
    if b == 'Accounts':
        t = rep(t, "verify: L('Which account do you want to verify?', '¿Qué cuenta quieres verificar?'),", "verify: L('Choose an account to verify', 'Elige una cuenta para verificar'),", b, '825 title: DEV screen name of L9', n=1)
    if b == 'Main':
        t = rep(t, "L('Which account do you want to verify? · Accounts.dc.html', '¿Qué cuenta quieres verificar? · Accounts.dc.html')", "L('Choose an account to verify · Accounts.dc.html', 'Elige una cuenta para verificar · Accounts.dc.html')", b, '825 title: DEV next-screen name of L9', n=1)
        t = rep(t, '// Which account do you want to verify?: shown after the SMS code', '// Choose an account to verify: shown after the SMS code', b, '825 title: comment', n=1)
    # quoted mentions, outside the change log
    lo = hi = -1
    if b == 'Main':
        lo = t.index('var CHANGELOG = ['); hi = t.index('\n];', lo)
    head, mid, tail = (t[:lo], t[lo:hi], t[hi:]) if lo >= 0 else (t, '', '')
    for old, new in [(o, n) for _, _, o, n in TITLES_825] + SHEET_825:
        head = rep(head, '“' + old + '”', '“' + new + '”', b, '825 title quoted: ' + new[:36], atleast=0)
        tail = rep(tail, '“' + old + '”', '“' + new + '”', b, '825 title quoted: ' + new[:36], atleast=0)
    return head + mid + tail

# ---- build 826 (Jeff, Dec 27, 2026): his answers to the items found while checking build 825 ------------------------------
# "make sure they are all uniform" (titles and the Next button), "fix" (the fade), "please fix" (PIN screens, body text, R19),
# "Yes" (the title "Your Account Type"). One pass, look only, plus one title.
BODY_826 = 'font-size: 14px; line-height: 18px; letter-spacing: 0.02em; color: #121A3A'   # the pattern's body text (822)
def pattern_826(t, b):
    """Every screen with its title at the top of the panel has it at y 179 (the Create Account pattern): the screens that had it at 176
    (Privacy, updated terms, the phone number and SMS code screens), at 172 (the PIN screens) and at 199 (the Declaration, and Registration
    type while a test pill shows; the pill sits at y 133 to 161 and never needed the room). The PIN screens and the known-device log in take
    the 20px side margins and the pattern's intro text. Next on the phone number screens is 60px tall. Body text that was 15px is 14 / 18
    navy. The fade above the buttons of the nine scrolling forms ends in the panel's white (it still ended in the old ground, #EAECF5)."""
    if b in ('AccountType', 'Address', 'Contact', 'Declaration', 'Document', 'DocumentBusiness', 'FundsBusiness', 'FundsPersonal', 'Pep'):
        t = rep(t, 'background: linear-gradient(180deg, rgba(255, 255, 255, 0) 0%, rgba(255, 255, 255, 0.85) 60%, #EAECF5 100%);',
                'background: linear-gradient(180deg, rgba(255, 255, 255, 0) 0%, rgba(255, 255, 255, 0.85) 60%, #FFFFFF 100%);', b, '826 fade: ends in white', n=1)
    if b in ('PrivacyRegister', 'PrivacyRegisterEs'):
        t = rep(t, 'box-sizing: border-box; padding: 32px 20px 20px; display: flex; flex-direction: column">', 'box-sizing: border-box; padding: 35px 20px 20px; display: flex; flex-direction: column">', b, '826 title at y 179', n=1)
    if b in ('PrivacyLogin', 'PrivacyLoginEs'):   # the text scrolls inside the panel here, as on updated terms in Main
        t = rep(t, 'overflow-y: auto; box-sizing: border-box; padding: 32px 20px 0; display: flex; flex-direction: column">', 'overflow-y: auto; box-sizing: border-box; padding: 35px 20px 0; display: flex; flex-direction: column">', b, '826 title at y 179', n=1)
    if b in ('Phone', 'Otp'):
        t = rep(t, 'border-radius: 30px 30px 0 0; padding: 32px 20px 20px; display: flex; flex-direction: column">', 'border-radius: 30px 30px 0 0; padding: 35px 20px 20px; display: flex; flex-direction: column">', b, '826 title at y 179', n=1)
    if b == 'Phone':
        t = rep(t, 'onClick="{{goOtp}}" data-btn="primary" style="padding: 0; height: 56px;', 'onClick="{{goOtp}}" data-btn="primary" style="padding: 0; height: 60px;', b, '826 Next 60px tall', n=1)
    if b == 'Main':
        t = rep(t, 'overflow-y: auto; box-sizing: border-box; padding: 32px 20px 0; display: flex; flex-direction: column">', 'overflow-y: auto; box-sizing: border-box; padding: 35px 20px 0; display: flex; flex-direction: column">', b, '826 title at y 179 (updated terms)', n=1)
    if b == 'Declaration':
        t = rep(t, "bodyPadTop: typeof this.props.expired === 'function' ? '55px' : '35px',", "bodyPadTop: '35px',", b, '826 title at y 179 (no extra room for the test pill)', n=1)
        t = rep(t, '<p style="margin: 0; font-size: 15px; line-height: 1.45">{{t.intro}}</p>', '<p style="margin: 0; ' + BODY_826 + '">{{t.intro}}</p>', b, '826 body text 14 / 18', n=1)
    if b == 'AccountType':
        t = rep(t, "bodyPadTop: ((pur === 'register' && !!lock) || addPath) ? '55px' : '35px',", "bodyPadTop: '35px',", b, '826 title at y 179 (no extra room for the test pill)', n=1)
        t = rep(t, "(lang === 'es' ? 'Qué tipo de cuenta tienes' : 'What Type of Account Do You Have')", "(lang === 'es' ? 'Tu tipo de cuenta' : 'Your Account Type')", b, '826 title: Your Account Type', n=1)
    if b in ('PinNew', 'PinEnter'):
        t = rep(t, 'display: flex; flex-direction: column; padding: 28px 24px 48px; box-sizing: border-box">', 'display: flex; flex-direction: column; padding: 35px 20px 48px; box-sizing: border-box">', b, '826 PIN screen: pattern margins', n=1)
        t = rep(t, '<p style="margin: 8px 0 0; font-size: 14px; line-height: 1.45; color: #5C6279">{{intro}}</p>', '<p style="margin: 10px 0 0; ' + BODY_826 + '">{{intro}}</p>', b, '826 PIN screen: intro in the pattern', n=1)
    if b == 'Unlock':
        t = rep(t, 'box-sizing: border-box; padding: 28px 24px 48px; display: flex; flex-direction: column">', 'box-sizing: border-box; padding: 35px 20px 48px; display: flex; flex-direction: column">', b, '826 PIN screen: pattern margins', n=1)
        t = rep(t, '<p style="margin: 10px 0 0; font-size: 14px; line-height: 1.45; color: #5C6279">{{intro}}</p>', '<p style="margin: 10px 0 0; ' + BODY_826 + '">{{intro}}</p>', b, '826 PIN screen: intro in the pattern', n=1)
    if b == 'PhoneChange':
        t = rep(t, '<p style="margin: 14px 0 0; font-size: 15px; line-height: 1.5; font-weight: 600; color: {{navy}}">{{acctLine}}</p>', '<p style="margin: 10px 0 0; font-size: 14px; line-height: 18px; letter-spacing: 0.02em; font-weight: 600; color: {{navy}}">{{acctLine}}</p>', b, '826 body text 14 / 18', n=1)
        t = rep(t, '<p style="margin: 14px 0 0; font-size: 15px; line-height: 1.5; color: #343852">', '<p style="margin: 10px 0 0; ' + BODY_826 + '">', b, '826 body text 14 / 18', n=4)
    if b == 'Pep':
        t = rep(t, '<p style="margin: 0; font-size: 15px; line-height: 1.45">{{detailsIntro}}</p>', '<p style="margin: 0; ' + BODY_826 + '">{{detailsIntro}}</p>', b, '826 body text 14 / 18', n=1)
    return t

# ---- build 827 (Jeff, Dec 27, 2026: "do it", "go first"): Forgot Your PIN? left-aligned on L4 and L10, as on L6 and L11 ---------
def forgot_827(t, b):
    """The link on Enter your PIN (L4, L10) was centred, 14px, in a 33px box; on the known-device log in (L6, L11) it is left-aligned, 15px,
    44px tall. All four are now the L6 link. The status line under the PIN boxes follows: it was centred on PinEnter and PinNew and
    left-aligned on Unlock; a centred error above a left-aligned link would not line up, so it is left-aligned on all PIN screens."""
    if b == 'PinEnter':
        t = rep(t, '<button type="button" onClick="{{forgot}}" style="align-self: center; margin-top: 6px; padding: 8px 12px; border: 0; background: transparent; color: {{navy}}; font-size: 14px; font-weight: 600; text-decoration: underline; text-underline-offset: 3px; cursor: pointer">{{t.forgot}}</button>',
                '<button type="button" onClick="{{forgot}}" style="align-self: flex-start; height: 44px; padding: 0; border: 0; background: transparent; color: {{navy}}; font-size: 15px; font-weight: 600; text-decoration: underline; text-underline-offset: 3px; cursor: pointer">{{t.forgot}}</button>', b, '827 Forgot Your PIN?: left, as on L6', n=1)
    if b in ('PinEnter', 'PinNew'):
        t = rep(t, 'style="margin: 14px 0 0; min-height: 20px; text-align: center; font-size: 13px; line-height: 1.45; color: {{msgColor}}">{{msg}}</p>',
                'style="margin: 14px 0 0; min-height: 20px; font-size: 13px; line-height: 1.45; color: {{msgColor}}">{{msg}}</p>', b, '827 PIN status line: left', n=1)
    return t

# ---- build 828 (Jeff, Dec 27, 2026): "Agreed. Lets do it." (the Funds title), "agreed. make the change" (sheet buttons 60px), -------
# "Make it uniform." (the Privacy text at the pattern's 14px).
BTN56_828 = {'Contact': 2, 'Declaration': 2, 'Document': 9, 'DocumentBusiness': 10, 'FundsBusiness': 2, 'FundsPersonal': 2, 'Home': 2,
             'Outcome': 2, 'Pep': 2, 'Phone': 8, 'Profile': 1, 'Verifying': 4}   # main and second buttons that were 56px tall, per board
def pattern_828(t, b):
    """One title for the two Funds screens: a user sees only one of them, so the suffix said nothing; no colon, "and" as in Contact and
    Address. The team's names for the screens (DEV notes, JUMP, canvas) keep Personal / Business.
    Buttons in sheets (and Save in Profile's email card) were 56px against 60px on the screens: one height everywhere. Fields, PIN and
    code boxes and keypad keys are not buttons of that kind and keep their sizes; Netki's mock screens are left alone.
    The Privacy screens and updated terms had 16 / 24 text under the title: the pattern's 14 / 18, 10px under the title, 10px between
    the two paragraphs (the second paragraph was a span after an empty paragraph; it is a paragraph now)."""
    if b == 'FundsPersonal':
        t = rep(t, "h2: 'Source & Use of\xa0Funds: Personal'", "h2: 'Source and Use of Funds'", b, '828 title: Source and Use of Funds', n=1)
        t = rep(t, "h2: 'Origen y uso de\xa0fondos: Personal'", "h2: 'Origen y uso de fondos'", b, '828 title: Origen y uso de fondos', n=1)
    if b == 'FundsBusiness':
        t = rep(t, "h2: 'Source & Use of\xa0Funds: Business'", "h2: 'Source and Use of Funds'", b, '828 title: Source and Use of Funds', n=1)
        t = rep(t, "h2: 'Origen y uso de\xa0fondos: Negocio'", "h2: 'Origen y uso de fondos'", b, '828 title: Origen y uso de fondos', n=1)
    if b in BTN56_828:
        t = rx(t, r'(<button\b[^>]*\bstyle="[^"]*?)height: 56px;([^"]*?font-size: 18px; font-weight: 600)', lambda m: m.group(1) + 'height: 60px;' + m.group(2), b, '828 buttons 60px tall', n=BTN56_828[b])
    if b in ('PrivacyRegister', 'PrivacyLogin', 'PrivacyRegisterEs', 'PrivacyLoginEs'):
        t = rep(t, '<div style="margin: 14px 0 0; font-size: 16px; line-height: 24px; color: #121A3A"><p dir="ltr">', '<div style="margin: 10px 0 0; ' + BODY_826 + '"><p dir="ltr" style="margin: 0">', b, '828 Privacy text 14 / 18', n=1)
        t = rep(t, '</p>\n<p dir="ltr"></p><span>', '</p>\n<p dir="ltr" style="margin: 10px 0 0">', b, '828 Privacy text: second paragraph', n=1)
        t = rep(t, '</span></div>\n    <div data-check-card', '</p></div>\n    <div data-check-card', b, '828 Privacy text: second paragraph closes', n=1)
    if b == 'Main':
        t = rep(t, '<p style="margin: 14px 0 0; font-size: 16px; line-height: 24px; color: #121A3A">{{duBody}}</p>', '<p style="margin: 10px 0 0; ' + BODY_826 + '">{{duBody}}</p>', b, '828 updated terms text 14 / 18', n=1)
    return t

def declaration(t, b):
    # Build 800: the oath card no longer takes a navy border when ticked; the checkbox alone shows the state, as on every other consent card.
    t = rep(t, "oathBorder: s.oath ? navy : 'transparent',", "oathBorder: 'transparent',", b, 'oath card border', n=1)
    return t

def pep(t, b):
    # Build 802: the Spanish title sits beside the info button and cannot fit one line; balance still left 'políticamente' alone, so the last two words are tied (no-break space).
    t = rep(t, "h2: 'Persona expuesta políticamente',", "h2: 'Persona expuesta\u00a0políticamente',", b, 'pep title widow', n=1)
    return t

def funds(t, b):
    # Build 802: the balanced two-line title broke as 'Source & Use of / Funds: …'; tying 'of Funds' / 'de fondos' moves the break to 'Source & Use / of Funds: …'.
    t = rx(t, r"h2: 'Source & Use of Funds: (Personal|Business)'", lambda m: "h2: 'Source & Use of\u00a0Funds: %s'" % m.group(1), b, 'funds title tie EN', n=1)
    t = rx(t, r"h2: 'Origen y uso de fondos: (Personal|Negocio)'", lambda m: "h2: 'Origen y uso de\u00a0fondos: %s'" % m.group(1), b, 'funds title tie ES', n=1)
    return t

PER_BOARD = {'AccountType': account_type, 'Document': document, 'Verifying': verifying, 'Outcome': outcome, 'Main': main_board, 'Declaration': declaration, 'Pep': pep, 'FundsPersonal': funds, 'FundsBusiness': funds}

# ---- build 831: account lists (L3, L9, L13): the circle at the left of a row shows the account type as an icon --------------
# Jeff, Dec 27, 2026: the letters in the circles ("P", "PL", "DH") made no sense to him; of four mock-ups he chose A, a person for
# Personal and a storefront for Business, navy line icons in the existing white circle. The initials on the known-device log in,
# Home and Profile are not touched. Icons drawn for this build on a 24 grid, 2px stroke, shown at 22px (the row's chevron is 1.8px too).
ICO_831 = '<svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="{{navy}}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" style="display: block">%s</svg>'
ICO_831_PERSON = ICO_831 % '<circle cx="12" cy="7.8" r="3.8"></circle><path d="M4.6 20c.5-4 3.5-6.3 7.4-6.3s6.9 2.3 7.4 6.3"></path>'
ICO_831_STORE = ICO_831 % '<path d="M5.5 4.5h13l2 4.5a2.83 2.83 0 0 1-5.67 0 2.83 2.83 0 0 1-5.66 0A2.83 2.83 0 0 1 3.5 9z"></path><path d="M5.5 11.7v7.8h13v-7.8"></path><path d="M9.8 19.5v-4.6h4.4v4.6"></path>'
def account_icons_831(t, b):
    if b != 'Accounts':
        return t
    for i in '123':
        t = rep(t, '; font-size: 14px; font-weight: 700">{{badge%s}}</span>' % i,
                '"><span data-acct-icon="personal" style="display: {{icoP%s}}">%s</span><span data-acct-icon="business" style="display: {{icoB%s}}">%s</span></span>' % (i, ICO_831_PERSON, i, ICO_831_STORE),
                b, '831 account type icon in the circle, slot %s' % i, n=1)
    t = rep(t, "function initials(name) { return (name || '').trim().split(/\\s+/).slice(0, 2).map(function (w) { return w.charAt(0).toUpperCase(); }).join(''); }\n", '', b, '831 initials() is no longer used here', n=1)
    t = rep(t, "badge: biz ? (plain ? T.business.charAt(0) : initials(a.name)) : T.personal.charAt(0), ", "biz: biz, ", b, '831 a row carries its type, not letters', n=1)
    t = rep(t, "    var cell = function (i, k, d) { return rows[i] ? rows[i][k] : d; };\n",
            "    var cell = function (i, k, d) { return rows[i] ? rows[i][k] : d; };\n"
            "    // Build 831: the circle at the left of a row shows the account type as an icon, a person (Personal) or a storefront (Business). It showed letters.\n"
            "    var ico = function (i, b) { return (rows[i] && rows[i].biz === b) ? 'block' : 'none'; };\n", b, '831 ico()', n=1)
    t = rep(t, "badge1: cell(0, 'badge', ''), badge2: cell(1, 'badge', ''), badge3: cell(2, 'badge', ''),",
            "icoP1: ico(0, false), icoB1: ico(0, true), icoP2: ico(1, false), icoB2: ico(1, true), icoP3: ico(2, false), icoB3: ico(2, true),", b, '831 icon holes', n=1)
    return t

# ---- build 832: legal copy at 9px wherever it appears; the ID card on Hello (R1) ---------------------------------------------
LEGAL_832 = 'font-size: 9px; line-height: 13px; color: #5C6279'
def legal_832(t, b):
    """Jeff, Dec 27, 2026: "make sure that anywhere legal copy appears its 9pt" (a point on the phone is a px here). The data notice (R1, L1),
    the links line of updated terms (L15) and the authorization text of the selfie consent sheet (R9, R10, L12, P3, C2). The links get 8px
    of invisible padding above and below, so the tap area does not shrink with the text. On R1 the notice moves down to just above Continue
    and the gold ID card takes the room ("we could make the legal copy smaller and move it down"). "center the id car in the negative space between
    the second checkbox and the legal copy": the padding above equals the height of the faint reflection, so the card on its ground line is centred."""
    if b in ('PrivacyRegister', 'PrivacyRegisterEs', 'PrivacyLogin', 'PrivacyLoginEs'):
        reg = b.startswith('PrivacyRegister')
        old = '<p style="margin: %s 0 0; font-size: 13px; line-height: 1.53; color: #5C6279">' % ('28px' if reg else '32px')
        if reg:
            art = ('<!-- The identity check illustration; shrinks when there is less room. -->\n    <div style="flex: 1 1 0; min-height: 0; width: 100%; box-sizing: border-box; padding: 29px 0 0; display: flex; align-items: center; justify-content: center">'
                   '<img src="/_blob/' + ILLUS_IDCHECK + '" alt="" aria-hidden="true" data-illus="identity-check" style="display: block; width: 100%; max-width: 342px; height: 100%; max-height: 132px; object-fit: contain; object-position: center center; pointer-events: none"></div>\n    ')
            t = rep(t, old, art + '<p data-legal style="margin: 0 0 16px; flex-shrink: 0; ' + LEGAL_832 + '">', b, '832 legal copy 9px above Continue, ID card', n=1)
            t = rep(t, '</a>.</p><div style="flex: 1 1 0; min-height: 20px"></div>', '</a>.</p>', b, '832 the art takes the open space', n=1)
        else:
            t = rep(t, old, '<p data-legal style="margin: 32px 0 0; ' + LEGAL_832 + '">', b, '832 legal copy 9px', n=1)
        t = rep(t, '<br><br>', '<span style="display: block; height: 6px"></span>', b, '832 gap above the links', n=1)
        t = rep(t, 'text-underline-offset: 2px">', 'text-underline-offset: 2px; padding: 8px 0">', b, '832 link tap area', n=2)
    if b == 'Main':
        t = rep(t, '<p style="margin: 20px 0 0; font-size: 13px; line-height: 1.53; color: #5C6279"><span>{{duRead}}', '<p data-legal style="margin: 20px 0 0; ' + LEGAL_832 + '"><span>{{duRead}}', b, '832 updated terms links 9px', n=1)
        for h in ('duPrivName', 'duTosName'):
            t = rep(t, 'text-underline-offset: 2px">{{%s}}' % h, 'text-underline-offset: 2px; padding: 8px 0">{{%s}}' % h, b, '832 link tap area', n=1)
    if b in ('Document', 'DocumentBusiness'):
        t = rep(t, 'font-size: 12px; line-height: 1.45; color: #5C6279">{{t.consentLegal}}', LEGAL_832 + '">{{t.consentLegal}}', b, '832 consent legal copy 9px', n=1)
        t = rep(t, '<p style="margin: 12px 0 0; ' + LEGAL_832, '<p data-legal style="margin: 12px 0 0; ' + LEGAL_832, b, '832 legal marker', n=1)
    return t

# ---- build 834: the Identity verified illustration ---------------------------------------------------------------------------
ILLUS_VERIFIED = '9704200e7c8aa20e4639ab3a96d1cb24'  # verified_illus_alpha_tight@3x.png, 261 x 138 at 3x, transparent; uploaded to the master Dec 27, 2026
def verified_illus_834(t, b):
    """Jeff, Dec 27, 2026: "yes i think P4 acn C3 need one", "use B and but fix the person outline. and make the id white and the checkmark gold",
    "there is some blurring in the face profile fix that and get it into the protottype". A white ID card with a gold check mark and the rubber
    stamp, on the verified result of the identity check. One screen serves P4, C3, R14 and R15, so all four show it. The padding above equals the
    height of the faint reflection, so the card and stamp on their ground line are centred between the checklist and Continue."""
    if b == 'Verifying':
        i = t.index('<sc-if value="{{isSuccess}}"'); j = t.index('</sc-if>', i); part = t[i:j]
        part = rep(part, '</div>\n<div style="flex: 1"></div>\n<button', '</div>\n<!-- The identity verified illustration; shrinks when there is less room. -->\n'
                   '<div style="flex: 1 1 0; min-height: 0; width: 100%; box-sizing: border-box; padding: 43px 0 0; display: flex; align-items: center; justify-content: center">'
                   '<img src="/_blob/' + ILLUS_VERIFIED + '" alt="" aria-hidden="true" data-illus="identity-verified" style="display: block; width: 100%; max-width: 261px; height: 100%; '
                   'max-height: 138px; object-fit: contain; object-position: center center; pointer-events: none"></div>\n<button', b, '834 identity verified illustration', n=1)
        t = t[:i] + part + t[j:]
    return t

# ---- build 835 (Jeff, Dec 27, 2026; built as 834 until the illustrations chat took that number at 22:41 UTC): centring by weight, room in the ID forms, one headline, one icon family -------------------------
# 1. "The illustration is not optically centered between the bussiness module and the button. i feel like this is happening in a bunch of
#    places. please review and fix". Measured on every screen with an illustration, both languages (illus/centre.py): the element above, the
#    ink of the drawing, the element below. A drawing is centred by its weight (the darkness-weighted middle of its ink), not by its picture
#    box: the reflection under it fades and weighs little. Changed where weight and outline both said it sat high. Left alone: the people
#    groups and the toast (within 5px), the coast (weight and outline disagree), Hello (832, within 5px) and the screens with no button under
#    the drawing (the account lists, Submitting).
# 2. "I thought we shortened the headline copy here" (R3): "Choose an Account Type" / "Elige un tipo de cuenta" ("yes i agree make the change").
# 3. "This feels top heavy and we could open up some breathing room" (Your ID Document, Company Details): the room a short form leaves is
#    shared out; each gap between groups takes up to AIR_835 px more, the rest stays above the button. A form that fills the screen is unchanged.
# 4. "Don't you think the check mark icons shoudl be consistent i.e. the 3 icons below use the same design direction as the top?": the small
#    icons of the identity check's list are the icon set's, soft ring included; the disc keeps its size and place (the ring overhangs).
WRAP_835 = 'min-height: 0; width: 100%%; box-sizing: border-box; padding: %s; display: flex; align-items: center; justify-content: center">'
PAD_835 = {'PhoneChange': ('16px 0', '38px 0 16px'), 'BiometricOffer': ('12px 0', '16px 0 8px'), 'PhoneChangeResult': ('16px 0', '37px 0 8px'),
           'PinDone': ('12px 0', '68px 0 8px')}
# The Error drawing (outage on R11 to R13, expired ID on R14, R15, P4, C3) sits in bands of very different height: 405px with one button,
# 287 to 333 with two. A fixed offset shrank it 14 to 18% in the short ones. Here the offset is a share of the room instead:
# an empty block above the drawing takes D parts and the drawing M parts (its largest height), so the two shrink together; with room to
# spare the block stops at D + bottom gap and the drawing stays at its largest size. (old padding, D, M, bottom gap)
FLEX_835 = {'Netki': ('16px 0 12px', 58, 280, 8), 'Verifying': ('16px 0 12px', 58, 280, 8)}
AIR_835 = 20
SMALL_835 = '<span aria-hidden="true" style="flex: none; width: 40px; height: 40px; margin: -5.5px; display: flex">%s</span>'
def look_835(t, b):
    if b in PAD_835:
        a, z = PAD_835[b]
        t = rep(t, WRAP_835 % a, WRAP_835 % z, b, '835 illustration centred by its weight', n=1)
    if b in FLEX_835:
        pad, d, m, pb = FLEX_835[b]
        t = rx(t, r'<div style="flex: 1 1 0; ' + re.escape(WRAP_835 % pad) + r'(<img [^>]*data-illus="error"[^>]*>)</div>',
               lambda mm: ('<div style="flex: 1 1 0; min-height: 0; width: 100%%; box-sizing: border-box; padding: 0 0 %dpx; display: flex; flex-direction: column; align-items: center">' % pb)
                          + ('<div aria-hidden="true" style="flex: %d 1 %dpx; max-height: %dpx"></div>' % (d, pb, d + pb))
                          + ('<div style="flex: %d 1 0; min-height: 0; width: 100%%; display: flex; align-items: center; justify-content: center">' % m) + mm.group(1) + '</div></div>',
               b, '835 Error drawing: its offset is a share of the room, centred by its weight', n=1)
    if b == 'AccountType':
        t = rep(t, "intro: 'Choose the Account You Want to Register'", "intro: 'Choose an Account Type'", b, '835 title: Choose an Account Type', n=1)
        t = rep(t, "intro: 'Elige el tipo de cuenta que quieres registrar'", "intro: 'Elige un tipo de cuenta'", b, '835 title (ES)', n=1)
        t = rx(t, r'(<img [^>]*data-illus="accounts" style=")display: block; flex: 0 1 auto; min-height: 0; width: calc\(100% \+ 16px\); max-width: 358px; height: auto; max-height: 340px; margin: 0 -8px 8px; align-self: center; object-fit: contain; object-position: center center; pointer-events: none(">)',
               lambda m: '<div style="flex: 1 1 0; min-height: 0; box-sizing: border-box; margin: 0 -8px; padding: 21px 0 0; display: flex; align-items: center; justify-content: center">' + m.group(1)
               + 'display: block; width: 100%; max-width: 358px; height: 100%; max-height: 191px; object-fit: contain; object-position: center center; pointer-events: none' + m.group(2) + '</div>',
               b, '835 illustration in a flexible band, centred by its weight', n=1)
    if b == 'Verifying':
        from icons import icon
        old = '<span aria-hidden="true" style="flex: none; width: 31px; height: 31px; margin: -1px; display: flex">'
        t = rep(t, old + badge_svg('S') + '</span>', SMALL_835 % icon('success', 40), b, '835 checklist check: the icon set', n=7)
        t = rep(t, old + icon('review', 31, ring=False) + '</span>', SMALL_835 % icon('review', 40), b, '835 checklist clock: with the ring', n=1)
        t = rep(t, '<span aria-hidden="true" style="flex: none; width: 29px; height: 29px; border-radius: 999px; background: rgba(18,26,58,0.08); box-shadow: inset 0 -1px 1px rgba(18,26,58,0.12); display: flex; align-items: center; justify-content: center">'
                   '<svg class="chivo-spin" width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="{{navy}}" stroke-width="3" stroke-linecap="round"><path d="M12 3a9 9 0 0 1 9 9"></path></svg></span>',
                SMALL_835 % icon('progress', 40), b, '835 checklist spinner: the icon set', n=1)
    if b in ('Document', 'DocumentBusiness'):
        head = '<div style="flex: 1; overflow-y: auto; scroll-timeline-name: --body; scroll-timeline-axis: block; padding: 35px 20px 12px; display: flex; flex-direction: column; gap: 32px">'
        if t.count(head) != 1: raise SystemExit('%s: 835 form container: found %d' % (b, t.count(head)))
        a = t.index(head) + len(head); e = t.index('<!-- Fade over content that scrolls under the buttons', a)
        seg = t[a:e]
        group = '<div style="display: flex; flex-direction: column; gap: 8px">'
        depth, at = 0, []
        for m in re.finditer(r'<!--.*?-->|<(/?)([a-zA-Z][\w-]*)\b[^>]*?>', seg, flags=re.S):
            if m.group(0).startswith('<!--') or m.group(2) in ('input', 'img', 'br'): continue
            if m.group(1): depth -= 1
            else:
                if depth == 0 and m.group(0) == group: at.append(m.start())
                depth += 1
        if len(at) != 3 or depth != -1: raise SystemExit('%s: 835 form groups: found %d at depth 0 (depth ends %d)' % (b, len(at), depth))
        sp = lambda base: '<div data-air aria-hidden="true" style="flex: 1 0 %dpx; max-height: %dpx"></div>\n' % (base, base + AIR_835)
        # Company form: its two intro paragraphs now sit 10px apart (the page pattern) instead of 5. Where the screen has no room to
        # spare (R10 fitted with 1px left), the gap under the intro gives those 5px back, so nothing runs under the buttons.
        sp_first = (lambda: '<div data-air aria-hidden="true" style="flex: 1 1 27px; min-height: 22px; max-height: %dpx"></div>\n' % (27 + AIR_835)) if b == 'DocumentBusiness' else (lambda: sp(27))
        end = seg.rindex('</div>')
        seg = seg[:end] + '<div data-air aria-hidden="true" style="flex: 2 0 0px"></div>\n' + seg[end:]
        for i, pos in reversed(list(enumerate(at))):
            seg = seg[:pos] + (sp_first() if i == 0 else sp(32)) + seg[pos:]
        p_old = '<p style="margin: -22px 0 -5px; font-size: 14px; line-height: 18px; letter-spacing: 0.02em; text-align: left; color: #121A3A">'
        np_ = seg.count(p_old)
        if np_ != (2 if b == 'DocumentBusiness' else 1): raise SystemExit('%s: 835 intro paragraphs: found %d' % (b, np_))
        seg = seg.replace(p_old, p_old.replace('margin: -22px 0 -5px', 'margin: 10px 0 0'))
        seg, c = re.subn(r'(<sc-if value="\{\{showExpired\}\}" hint-placeholder-val="\{\{ false \}\}">\s*<div role="alert" style=")', r'\1margin-top: 32px; ', seg)
        if c != 1: raise SystemExit('%s: 835 expired notice: found %d' % (b, c))
        t = t[:a - len(head)] + head.replace('gap: 32px', 'gap: 0') + seg + t[e:]
        note(b, '835 form: flexible gaps between groups (up to +%dpx)' % AIR_835, 4)
    return t

# ---- build 836: Welcome Back (L1) as Hello (R1); the Identity verified drawing lifted -------------------------------------------
def welcome_back_836(t, b):
    """Jeff, Dec 27, 2026: "lets change the welcome back text so it has the same line count and we can use the same illustration at the same size",
    then "actually lets use the same second paragraph for welcome back as hellp it works well". L1 takes R1's second paragraph, check card
    spacing, art slot and legal copy position, so the two screens line up. The Identity verified drawing moves up (it read low by ink weight)
    and keeps 10px between the end of its reflection and Continue (on R15 it touched the button)."""
    if b in ('PrivacyLogin', 'PrivacyLoginEs'):
        es = b.endswith('Es')
        t = rep(t, 'Para seguir usando Chivo, confirmemos que eres tú. Si tu cuenta aún no ha sido verificada, necesitarás tu documento' if es else
                'To continue using Chivo, let’s confirm it’s you. If your account hasn’t been verified yet, you’ll need your identity',
                'Primero, confirmemos que eres tú. Necesitarás tu documento' if es else 'First, let’s confirm it’s you. You’ll need your identity', b, '836 second paragraph as Hello', n=1)
        t = rep(t, 'data-check-card style="margin-top: 36px', 'data-check-card style="margin-top: 32px', b, '836 check cards as Hello', n=1)
        t = rep(t, 'data-check-card style="margin-top: 16px', 'data-check-card style="margin-top: 14px', b, '836 check cards as Hello', n=1)
        t = rep(t, '<p data-legal style="margin: 32px 0 0;', '<!-- The identity check illustration; shrinks when there is less room. -->\n    '
                '<div style="flex: 1 1 0; min-height: 0; width: 100%; box-sizing: border-box; padding: 29px 0 0; display: flex; align-items: center; justify-content: center">'
                '<img src="/_blob/' + ILLUS_IDCHECK + '" alt="" aria-hidden="true" data-illus="identity-check" style="display: block; width: 100%; max-width: 342px; height: 100%; max-height: 132px; '
                'object-fit: contain; object-position: center center; pointer-events: none"></div>\n    <p data-legal style="flex-shrink: 0; margin: 0 0 16px;', b, '836 ID card, legal copy above Continue', n=1)
        t = rep(t, '</a>.</p><div style="flex: 1 1 0; min-height: 24px"></div>', '</a>.</p>', b, '836 the art takes the open space', n=1)
    if b == 'Verifying':
        i = t.index('data-illus="identity-verified"'); j = t.rindex('<div style="', 0, i)
        t = t[:j] + rep(t[j:i], 'padding: 43px 0 0;', 'padding: 35px 0 10px;', b, '836 identity verified lifted', n=1) + t[i:]
    return t

# ---- build 837: Welcome Back's second paragraph is conditional again -----------------------------------------------------------
def welcome_back_837(t, b):
    """Jeff, Dec 27, 2026: "Ok i was wrong on the change to the second paragraph. Let's change to "If your account isn't verified yet, you'll need your
    ID, good lighting about  three minutes."" ("and" added). L1 greets verified people too, who need no ID. Same line count as Hello (R1)."""
    if b == 'PrivacyLogin':
        t = rep(t, 'First, let’s confirm it’s you. You’ll need your identity document, good lighting', 'If your account isn’t verified yet, you’ll need your ID, good lighting', b, '837 second paragraph', n=1)
    if b == 'PrivacyLoginEs':
        t = rep(t, 'Primero, confirmemos que eres tú. Necesitarás tu documento', 'Si tu cuenta aún no está verificada, necesitarás tu documento', b, '837 second paragraph', n=1)
    return t

# ---- build 838: the verified result shows the businessman, no checklist -------------------------------------------------------
ILLUS_VERIFIED_MAN = '2fe8d38ea9242dfb2c01557612c2fb30'  # verified_businessman_illus_alpha_tight@3x.png, 330 x 335 at 3x, transparent; uploaded to the master Dec 27, 2026
def verified_man_838(t, b):
    """Jeff, Dec 27, 2026: "This illustration does not work. there are too many checkmarks on the page. What else should we do here.", then "lets take
    the man with id but make him the business man", then "lets go with 2". On the verified result (P4, C3, R14, R15) the checklist goes: it repeated
    the headline. The checklist stays on the waiting and problem results. The businessman takes the room between the text and Continue."""
    if b == 'Verifying':
        i = t.index('<sc-if value="{{isSuccess}}"'); j = t.index('</sc-if>', i); part = t[i:j]
        part = rx(part, r'(?s)<div style="margin-top: 28px; width: 298px;.*?(?=<button type="button")',
                  lambda m: '<!-- The identity verified illustration; shrinks when there is less room. -->\n'
                  '<div style="flex: 1 1 0; min-height: 0; width: 100%; box-sizing: border-box; padding: 20px 0; display: flex; align-items: center; justify-content: center">'
                  '<img src="/_blob/' + ILLUS_VERIFIED_MAN + '" alt="" aria-hidden="true" data-illus="identity-verified" style="display: block; width: 100%; max-width: 330px; height: 100%; '
                  'max-height: 335px; object-fit: contain; object-position: center center; pointer-events: none"></div>\n', b, '838 businessman, no checklist', n=1)
        t = t[:i] + part + t[j:]
        t = rx(t, r" identityVerified: '[^']*',", '', b, '838 unused text removed', n=2)
    return t

# ---- build 839: the ID card centred left to right by its visual weight -------------------------------------------------------
ILLUS_IDCHECK_CENTRED = '2c6288655c210692e13328f10802ffd0'  # idcheck_illus_centred_alpha_tight@3x.png, 1182 x 533, transparent; uploaded to the master Dec 27, 2026
def idcheck_centred_839(t, b):
    """Jeff, Dec 27, 2026, on R1: "this illustration does not feel optically centered". The picture was centred by its ground line, so the card sat
    19px right of the middle on R1. The new file (illustrations/idcheck-explorations/recentre.py) is wider on the right, with the line carried across, so the
    middle of the picture is the middle of the ink. R1 and L1: also 4px higher. P2 and C1: 358 wide, so the card is about 9% smaller there."""
    if b in ('PrivacyRegister', 'PrivacyRegisterEs', 'PrivacyLogin', 'PrivacyLoginEs', 'PhoneChange'):
        t = rep(t, '/_blob/' + ILLUS_IDCHECK, '/_blob/' + ILLUS_IDCHECK_CENTRED, b, '839 ID card centred by weight', n=1)
        i = t.index('data-illus="identity-check"'); j = t.rindex('<div style="', 0, i); k = t.index('</div>', i); part = t[j:k]
        if b == 'PhoneChange':
            part = rep(part, 'width: 100%; box-sizing: border-box; padding: 38px 0 16px;', 'width: calc(100% + 16px); margin: 0 -8px; box-sizing: border-box; padding: 38px 0 16px;', b, '839 wider slot', n=1)
            part = rep(part, 'max-width: 342px', 'max-width: 358px', b, '839 wider slot', n=1)
        else:
            part = rep(part, 'padding: 29px 0 0;', 'padding: 20px 0 0;', b, '839 4px higher', n=1)
        t = t[:j] + part + t[k:]
    if b == 'Outcome':   # R20: "i think we should move this illustration down slightly": 12px, same size
        t = rep(t, 'padding: 12px 0 0; display: flex; align-items: center; justify-content: center"><img src="/_blob/' + ILLUS_READY,
                'margin-bottom: -12px; padding: 24px 0 0; display: flex; align-items: center; justify-content: center"><img src="/_blob/' + ILLUS_READY, b, '839 account ready 12px lower', n=1)
    if b == 'AccountType':   # R3: "I feel like the illustration can be larger here": 191px to 246px tall at most, the size it has on the account lists
        t = rep(t, 'margin: 0 -8px; padding: 21px 0 0; display: flex; align-items: center; justify-content: center"><img src="/_blob/',
                'margin: -30px -8px -16px; padding: 36px 0 0; display: flex; align-items: center; justify-content: center"><img src="/_blob/', b, '839 accounts larger', n=1)
        t = rep(t, 'height: 100%; max-height: 191px', 'height: 100%; max-height: 246px', b, '839 accounts larger', n=1)
    return t

# ---- build 840 (Jeff, Dec 27, 2026). On Source and Use of Funds: "there needs to be more breathing space between the sections
# here. its too tight." On L5: "Do you tihnk this screen even needs the icon at the top?" And: "Are we consistent in our usage of
# text buttons / links being underlined throughout the entire app?"
# On P2: "Lets change the text here to: To keep your money and your information safe, we need to first verify your identity.
# You’ll need your DUI, good lighting and about 3 minutes."
# On C5: "THis illustration is too small. Lets also change the text to. We sent a notification of this change to your old phone
# number. Your other account still uses your old number. To change it, go to Log In and tap “Changed Your Number?"."
# A draft first: "let me see a draft of your improvements before you publish".
COPY_840_C5 = [  # Your Phone Number Has Been Updated (C5): (old, new)
    ("okBody: 'From now on, use this number to log in to Chivo. We have sent a notification of this change to your old phone number.', "
     "okBodyNum: 'From now on, use {n} to log in to Chivo. We have sent a notification of this change to your old phone number.', ",
     "okBody: 'We sent a notification of this change to your old phone number.', "),
    ("tap “Changed Your Number?” again.'", "tap “Changed Your Number?”.'"),
    ("okBody: 'Desde ahora, usa este número para entrar a Chivo. Enviamos una notificación de este cambio a tu número anterior.', "
     "okBodyNum: 'Desde ahora, usa el {n} para entrar a Chivo. Enviamos una notificación de este cambio a tu número anterior.', ",
     "okBody: 'Enviamos una notificación de este cambio a tu número anterior.', "),
    ("toca «¿Cambiaste de número?» otra vez.'", "toca «¿Cambiaste de número?».'"),
    # the sentence no longer names the new number, so the screen no longer takes it
    ("      // newPhone: set when the number was carried over from Log in, so the sentence names it.\n"
     "      okBody: this.props.newPhone ? T.okBodyNum.replace('{n}', this.props.newPhone) : T.okBody,\n",
     "      okBody: T.okBody,\n"),
    ('"newPhone":{"editor":"text","default":"","section":"Flow"},', ''),
]
# "lets change it everywhere to say about 5 minutes": Hello (R1) and Welcome Back (L1) said "three", P2 and C1 said "3".
# On Choose an Account to Verify (L9): "Change this copy ... To ... Please select the account you want to verify now. You can verify
# your other account after this." The line for three accounts follows it (accounts); Spanish drops "Si quieres" the same way.
PICK_840 = [
    ("verifyPick: 'Please select the account you want to verify now. If you want, you can verify your other account after this one.', "
     "verifyPick2: 'Please select the account you want to verify now. If you want, you can verify your other accounts after this one.',",
     "verifyPick: 'Please select the account you want to verify now. You can verify your other account after this.', "
     "verifyPick2: 'Please select the account you want to verify now. You can verify your other accounts after this.',"),
    ("verifyPick: 'Selecciona la cuenta que quieres verificar ahora. Si quieres, puedes verificar tu otra cuenta después de esta.', "
     "verifyPick2: 'Selecciona la cuenta que quieres verificar ahora. Si quieres, puedes verificar tus otras cuentas después de esta.',",
     "verifyPick: 'Selecciona la cuenta que quieres verificar ahora. Puedes verificar tu otra cuenta después de esta.', "
     "verifyPick2: 'Selecciona la cuenta que quieres verificar ahora. Puedes verificar tus otras cuentas después de esta.',"),
]
MIN_840 = {
    'PrivacyRegister': ('good lighting and about three minutes.', 'good lighting and about 5 minutes.'),
    'PrivacyLogin': ('good lighting and about three minutes.', 'good lighting and about 5 minutes.'),
    'PrivacyRegisterEs': ('buena iluminación y unos tres minutos.', 'buena iluminación y unos 5 minutos.'),
    'PrivacyLoginEs': ('buena iluminación y unos tres minutos.', 'buena iluminación y unos 5 minutos.'),
}
COPY_840 = [  # the identity check intro (P2, C1): the document line now carries the lighting and the time; (old, new) per language
    ("onlyDui: 'You’ll need your DUI.', onlyPassport: 'You’ll need your passport.',",
     "onlyDui: 'You’ll need your DUI, good lighting and about 5 minutes.', onlyPassport: 'You’ll need your passport, good lighting and about 5 minutes.',"),
    ("onlyBusiness: 'You’ll need the company NIT and the legal representative’s DUI.',",
     "onlyBusiness: 'You’ll need the company NIT, the legal representative’s DUI, good lighting and about 5 minutes.',"),
    ("body4: 'The process takes about 3 minutes.',", "body4: 'You’ll also need good lighting and about 5 minutes.',"),
    ("onlyDui: 'Necesitarás tu DUI.', onlyPassport: 'Necesitarás tu pasaporte.',",
     "onlyDui: 'Necesitarás tu DUI, buena iluminación y unos 5 minutos.', onlyPassport: 'Necesitarás tu pasaporte, buena iluminación y unos 5 minutos.',"),
    ("onlyBusiness: 'Necesitarás el NIT de la empresa y el DUI del representante legal.',",
     "onlyBusiness: 'Necesitarás el NIT de la empresa, el DUI del representante legal, buena iluminación y unos 5 minutos.',"),
    ("body4: 'El proceso toma unos 3 minutos.',", "body4: 'También necesitarás buena iluminación y unos 5 minutos.',"),
]
def notes_840(t, b):
    if b == 'Accounts':
        for old, new in PICK_840:
            t = rep(t, old, new, b, '840 L9: the other account can be verified after this', n=1)
    if b in MIN_840:
        t = rep(t, MIN_840[b][0], MIN_840[b][1], b, '840 about 5 minutes', n=1)
    if b == 'Main':
        t = rep(t, 'otherAccount="{{pcOtherAcct}}" newPhone="{{pcNewShown}}" next="{{pcFinish}}"', 'otherAccount="{{pcOtherAcct}}" next="{{pcFinish}}"',
                b, '840 C5 no longer takes the new number', n=1)
    if b in ('FundsPersonal', 'FundsBusiness'):
        # The other field forms (Contact, Address, the ID forms) keep 32px between sections; these two had 18px, so the
        # helper text under one field sat almost as close to the next question as to its own field.
        old = 'padding: 35px 20px 12px; display: flex; flex-direction: column; gap: 18px">'
        t = rep(t, old, old.replace('gap: 18px', 'gap: 32px'), b, '840 sections 32px apart, like the other field forms', n=1)
        # "Other, specify" is part of the question above it, not a section of its own: 16px under it.
        t = rx(t, r'(<sc-if value="\{\{\w+Otro\}\}"[^>]*>\s*<div style=")(display: flex; flex-direction: column; gap: 8px")', r'\1margin-top: -16px; \2',
               b, '840 the Other field stays with its question', n=1 if b == 'FundsBusiness' else 3)
    if b == 'FundsBusiness':
        t = rep(t, '<p style="margin: -8px 0 -5px; ', '<p style="margin: -22px 0 -5px; ', b, '840 intro: 10px under the title, 27px above the first question', n=1)
    if b == 'BiometricOffer':
        # The large icon states a status on result screens (done, problem, in progress). This screen only offers something and
        # its drawing already shows it, so the icon goes and the title starts where every screen's first element starts.
        t = rx(t, r'<div aria-hidden="true" style="width: 84px; height: 84px; flex: none">.*?</sc-if>\n</div>\n\n<h2 style="margin: 24px 0 0; ', '<h2 style="margin: 0; ',
               b, '840 no icon above the title', n=1, flags=re.S)
        # "now that we go rid of the icon in the log in faster screen, i think we should now left justify the text": without
        # a status icon this is an ordinary page, so its title and text start at the left margin like every other page.
        c = 'display: flex; flex-direction: column; align-items: center; padding: 35px 20px 20px; box-sizing: border-box; text-align: center">\n\n<h2 style="margin: 0; font-size: 24px; line-height: 28px; font-weight: 600; text-align: center">{{t.title}}'
        t = rep(t, c, c.replace('align-items: center; padding', 'padding').replace('box-sizing: border-box; text-align: center">', 'box-sizing: border-box">').replace('font-weight: 600; text-align: center">', 'font-weight: 600; text-align: left">'),
                b, '840 title and text left-aligned', n=1)
    if b == 'PhoneChange':
        for old, new in COPY_840:
            t = rep(t, old, new, b, '840 the document line carries the lighting and the time', n=1)
        # With the account known (P2) the time is in the document line, so the closing line shows only where the account type
        # is not known yet (C1), after the two lines for personal and business accounts.
        para = '<p style="margin: 10px 0 0; font-size: 14px; line-height: 18px; letter-spacing: 0.02em; color: #121A3A">{{t.body4}}</p>'
        t = rep(t, para, '<sc-if value="{{showB3}}" hint-placeholder-val="{{ true }}">\n' + para + '\n</sc-if>', b, '840 closing line only where the account type is not known', n=1)
    if b == 'PhoneChangeResult':
        for old, new in COPY_840_C5:
            t = rep(t, old, new, b, '840 C5 copy', n=1)
        # Size first. Build 835 centred this drawing with a fixed offset above it, which cost size where the text is long (two
        # paragraphs when another account stays on the old number). Now the offset gives way before the drawing does: an
        # empty block of 37px above it shrinks to 12px first, and only then does the drawing get smaller. With room to spare
        # nothing changes: 37px above, 8px below, centred by its weight.
        t = rx(t, r'<div style="flex: 999 1 0; ' + re.escape(WRAP_835 % '37px 0 8px') + r'(<img [^>]*data-illus="phone-number-updated"[^>]*>)</div>',
               lambda m: '<div style="flex: 999 1 0; min-height: 0; width: 100%; box-sizing: border-box; padding: 0 0 8px; display: flex; flex-direction: column; align-items: center">'
                         '<div aria-hidden="true" style="flex: 0 100 37px; min-height: 12px"></div>'
                         '<div style="flex: 1 1 328px; min-height: 0; width: 100%; display: flex; align-items: center; justify-content: center">' + m.group(1) + '</div></div>',
               b, '840 C5 drawing: the offset gives way before the drawing shrinks', n=1)
    if b == 'Profile':
        a = 'font-size: 15px; font-weight: 600; cursor: pointer">{{t.cancel}}'
        t = rep(t, a, a.replace('font-weight: 600; cursor', 'font-weight: 600; text-decoration: underline; text-underline-offset: 3px; cursor'), b, '840 Cancel underlined like Edit and Remove', n=1)
    if b == 'AbroadWeb':
        for hole in ('{{t.privacy}}', '{{t.terms}}'):
            t = rep(t, 'style="color: {{navy}}">' + hole, 'style="color: {{navy}}; font-weight: 600; text-decoration: underline; text-underline-offset: 2px">' + hole, b, '840 footer link underlined', n=1)
    return t

# ---- build 841 (Jeff, Dec 27, 2026, on Politically Exposed Person): "The additional copy weight and size should match the body
# copy that appears everywhere else." The two questions were 16px semibold, a label style of their own. They are body copy now
# and sit where body copy sits: 10px under the title. With the weight gone the spacing has to group each question with its
# answers, so the screen takes the rhythm Source and Use of Funds got in build 840: 32px between sections.
# One Last Step (R19) had the same 18px under its title; its first line sits 10px under it now, like 30 other screens.
BODY_841 = 'font-size: 14px; line-height: 18px; letter-spacing: 0.02em; color: #121A3A'
def pep_body_841(t, b):
    if b == 'Pep':
        for q in ('q1', 'q2'):
            t = rep(t, 'style="font-size: 16px; font-weight: 600; line-height: 1.35">{{t.%s}}' % q, 'style="%s">{{t.%s}}' % (BODY_841, q), b, '841 question in the body copy style', n=1)
        c = 'padding: 35px 20px 12px; display: flex; flex-direction: column; gap: 18px">'
        t = rep(t, c, c.replace('gap: 18px', 'gap: 32px'), b, '841 sections 32px apart, like Source and Use of Funds', n=1)
        q1 = '<!-- Q1 -->\n<div style="display: flex; flex-direction: column; gap: 12px">'
        t = rep(t, q1, q1.replace('<div style="', '<div style="margin-top: -22px; '), b, '841 first question 10px under the title', n=1)
        t = rep(t, '<div role="note" style="', '<div role="note" style="margin: -14px 0 8px; ', b, '841 the definition keeps 18px above and below', n=1)
        d = '<p style="margin: 0; %s">{{detailsIntro}}</p>' % BODY_841
        t = rep(t, d, d.replace('margin: 0; ', 'margin: 0 0 -5px; '), b, '841 details intro 27px above the first field', n=1)
    if b == 'Declaration':
        d = '<p style="margin: 0; %s">{{t.intro}}</p>' % BODY_841
        t = rep(t, d, d.replace('margin: 0; ', 'margin: -8px 0 0; '), b, '841 first line 10px under the title', n=1)
    return t

# ---- build 842 (Jeff, Dec 27, 2026, on "We Couldn't Find a Chivo Account With This Number"): "do you think this UI/UX tray design is correct and
# matches the overall design of the app?" ... "I like the house style. But i also like your idea and moving Close & Exit to an underline link and not
# a button." and "yes" to all 25 trays. A tray is a page panel that slides up: white, 30px corners, title at 35px from its top edge (24/28 semibold),
# body copy 14/18, last button 20px from the bottom. Close & Exit is an underlined link when a button stands above it, a button when it is the only
# action. No handle on a tray that a tap outside does not close; the others keep it, in the palette. Support numbers are the grey rows of the screens.
TRAYS_842 = {'Contact': 2, 'Declaration': 1, 'Document': 5, 'DocumentBusiness': 6, 'FundsBusiness': 1, 'FundsPersonal': 1, 'Home': 1, 'Outcome': 1, 'Pep': 2, 'Phone': 3, 'Verifying': 2}
LINK_842 = ('align-self: center; height: 44px; margin: 8px 0 -8px; padding: 0 14px; border: 0; background: transparent; font-size: 15px; font-weight: 600; color: #121A3A; '
            'text-decoration: underline; text-decoration-thickness: 1.5px; text-underline-offset: 3px; cursor: pointer')
ROW_842 = ('display: flex; align-items: center; gap: 12px; min-height: 64px; box-sizing: border-box; padding: 12px 18px; border-radius: 12px; '
           'background: linear-gradient(180deg, #F2F3F7 0%, #DCDFEA 100%); border: 0; box-shadow: 0 1px 1px rgba(16,39,95,0.25); text-decoration: none; color: {{navy}}')
def tray_842(s, dismiss, b):
    """One tray's markup in, the same tray in the house style out."""
    picker = 'height: 720px' in s
    s = rep(s, 'background: #EAECF5; border-radius: 24px 24px 0 0', 'background: #FFFFFF; border-radius: 30px 30px 0 0', b, '842 white tray', n=1)
    head = s.index('>') + 1; tag, rest = s[:head], s[head:]
    H = '\n<div aria-hidden="true" style="align-self: center; width: 40px; height: 5px; border-radius: 999px; background: #CFC9BB; margin-bottom: 12px"></div>'
    assert rest.count(H) in (0, 1), (b, 'handle')
    if picker:   # its title shares a 44px line with the close button
        assert not dismiss
        tag = rep(tag, 'padding: 12px 20px 0', 'padding: 27px 20px 0', b, '842 picker title at 35px', n=1); rest = rest.replace(H, '')
        rest = rep(rest, 'margin: 0; font-size: 22px; font-weight: 700"', 'margin: 0; font-size: 24px; line-height: 28px; font-weight: 600"', b, '842 tray title', n=1)
        rest = rep(rest, 'background: #E9E4D8', 'background: #EAECF5', b, '842 close button in the palette', n=1)
        rest = rep(rest, 'margin: 0 -24px; padding: 0 24px 24px', 'margin: 0 -20px; padding: 0 20px 24px', b, '842 list as wide as the tray', n=1)
        rest = rest.replace('border-bottom: 1px solid #E2DDD1', 'border-bottom: 1px solid #DFE2EC')
        return tag + rest
    tag = rx(tag, r'padding: (12|28)px 20px (32|36)px', 'padding: %s 20px 20px' % ('12px' if dismiss else '35px'), b, '842 tray padding', n=1)
    rest = rest.replace(H, H.replace('#CFC9BB', '#D3D6E2').replace('margin-bottom: 12px', 'margin-bottom: 18px') if dismiss else '')
    rest = rep(rest, 'margin: 0 0 10px; font-size: 22px; line-height: 1.2; font-weight: 700', 'margin: 0 0 10px; font-size: 24px; line-height: 28px; font-weight: 600', b, '842 tray title', n=1)
    rest = rx(rest, r'font-size: 15px; line-height: 1\.5(?=[;"])', 'font-size: 14px; line-height: 18px; letter-spacing: 0.02em', b, '842 tray body copy', atleast=1)
    rest = rest.replace('<p style="margin: 12px 0 0; font-size: 14px', '<p style="margin: 10px 0 0; font-size: 14px')
    if 'href="tel:192"' in rest:
        rest = rx(rest, r'(<a href="tel:[^"]*" target="_blank" rel="noopener" style=")[^"]*"', lambda m: m.group(1) + ROW_842 + '"', b, '842 support row as on the screens', n=3)
        rest = rx(rest, r'flex-direction: column; gap: [24]px"><span style="[^"]*">([^<]*)</span><span style="font-size: 1[34]px; color: #5C6279">',
                  lambda m: 'flex-direction: column; gap: 3px"><span style="font-size: 16px; line-height: 24px; font-weight: 600; letter-spacing: 0.02em">' + m.group(1) + '</span><span style="font-size: 14px; color: #5C6279">', b, '842 support row text', n=3)
        rest = rx(rest, r'<div style="(?:margin-top: 16px; )?display: flex; flex-direction: column; gap: (?:8|12)px">\n<a href="tel:192"', '<div style="margin-top: 20px; display: flex; flex-direction: column; gap: 10px">\n<a href="tel:192"', b, '842 support rows', n=1)
        rest = rest.replace('<p style="margin: 0 0 20px;', '<p style="margin: 0;')
    # Close & Exit: a link under a button
    m = re.search(r'<button type="button" onClick="\{\{(\w+)\}\}" style="[^"]*">\{\{t\.(closeExit|dupClose|lkClose)\}\}</button>', rest)
    if m:
        link = '<button type="button" onClick="{{%s}}" style="%s">{{t.%s}}</button>' % (m.group(1), LINK_842, m.group(2)); cond = {'dupExit': 'dupSelfServe', 'takenExit': 'takenCanLogin'}.get(m.group(1))
        if cond:
            only = m.group(0).replace('margin-top: 12px', 'margin-top: 20px').replace('margin-top: {{takenExitTop}}', 'margin-top: 20px')
            new = '<sc-if value="{{%s}}" hint-placeholder-val="{{ true }}">\n%s\n</sc-if>\n<sc-if value="{{exitOnly}}" hint-placeholder-val="{{ false }}">\n%s\n</sc-if>' % (cond, link, only)
        elif 'data-btn="primary"' in rest: new = link
        else: new = m.group(0)
        if new != m.group(0): note(b, '842 Close & Exit as a link', 1)
        rest = rest.replace(m.group(0), new)
    return tag + rest
def trays_842(t, b):
    if b == 'Otp':   # the iPhone number pad closes when a tray opens over the code screen, as on a phone; the shorter trays no longer cover it
        t = rep(t, '"platform":' if '"platform":' in t else 'data-props=\'{', ('"trayUp":{"editor":null},"platform":' if '"platform":' in t else 'data-props=\'{"trayUp":{"editor":null},'), b, '842 trayUp prop', n=1)
        return rep(t, "isIos: s.platform !== 'android',", "isIos: s.platform !== 'android' && !this.props.trayUp,", b, '842 number pad closed under a tray', n=1)
    if b not in TRAYS_842: return t
    out, pos, n = '', 0, 0
    for m in re.finditer(r'<div role="dialog"[^>]*border-radius: 24px 24px 0 0', t):
        a = m.start(); depth = 0
        for x in re.finditer(r'<div\b|</div>', t[a:]):
            depth += 1 if x.group() != '</div>' else -1
            if not depth: e = a + x.end(); break
        back = t[:a].rstrip().rsplit('\n', 1)[-1]   # the shade behind the tray: a button closes it, a div does not
        assert 'rgba(12, 11, 48, 0.5)' in back, (b, back[:120])
        out += t[pos:a] + tray_842(t[a:e], back.startswith('<button'), b); pos = e; n += 1
    assert n == TRAYS_842[b], (b, n)
    t = out + t[pos:]
    if b == 'Phone':
        t = rep(t, '<dc-import name="Otp" ', '<dc-import name="Otp" trayUp="{{trayUp}}" ', b, '842 number pad closed under a tray', n=1)
        t = rep(t, '      nfOpen: s.nfOpen,\n', '      nfOpen: s.nfOpen, trayUp: !!(s.nfOpen || s.takenOpen || s.draftOpen),\n', b, '842 number pad closed under a tray', n=1)
        t = rx(t, r"      takenExitTop: [^\n]*\n", "      exitOnly: (this.props.path ?? 'login') !== 'register',\n", b, '842 Close & Exit alone', n=1)
        t = rep(t, 'margin: 0 0 2px; font-size: 14px', 'margin: 0 0 4px; font-size: 14px', b, '842 link under the text', n=1)
        t = rep(t, 'align-self: flex-start; height: 44px; margin: 0 0 12px', 'align-self: flex-start; height: 44px; margin: 0 0 14px', b, '842 link under the text', n=1)
    if b == 'Document': t = rep(t, '      dupSelfServe: !loginPath,', '      dupSelfServe: !loginPath, exitOnly: loginPath,', b, '842 Close & Exit alone', n=1)
    if b == 'Contact': t = rep(t, "'2px solid #CFC9BB' : '1px solid #E2DDD1'", "'2px solid #C9CDDB' : '1px solid #DFE2EC'", b, '842 list lines in the palette', n=1)
    return t

# ---- build 843 (Jeff, Dec 27, 2026, on Exit for Now, Not Now and Verify Later): "I think they should all match since its not a choice we really want people
# to make". In a tray, the way out under the gold button is the underlined link that Close & Exit is since 842. Screens keep their second buttons.
OUTS_843 = {'Contact': 1, 'Declaration': 1, 'Document': 3, 'DocumentBusiness': 3, 'FundsBusiness': 1, 'FundsPersonal': 1, 'Home': 1, 'Outcome': 1, 'Pep': 1, 'Verifying': 1}
def tray_links_843(t, b):
    if b not in OUTS_843: return t
    return rx(t, r'<button type="button" onClick="\{\{(\w+)\}\}" style="margin-top: 12px; [^"]*">\{\{(t\.exitForNow|t\.notNow|exitLabel|laterLabel)\}\}</button>(?=\n</div>\n</sc-if>)',
              lambda m: '<button type="button" onClick="{{%s}}" style="%s">{{%s}}</button>' % (m.group(1), LINK_842, m.group(2)), b, '843 the way out of a tray is a link', n=OUTS_843[b])

# ---- build 844 (Jeff, Dec 27, 2026): "On every screen are we consistent in the whitespace or letting between the header and the
# next paragraph of copy? Some places it feels too tight." Measured on every row: 10px on 30 screens, 8px on Your Phone Number,
# 12px on the SMS code screen, 18px on PEP and One Last Step until 841. Shown at 10, 12, 14 and 16: "14px feels good to me."
# One value wherever a paragraph follows a screen title. Paragraph to paragraph stays 10px. Sheets keep their own spacing.
H2_LEFT_844 = r'(<h2 style="margin: 0; font-size: 24px; line-height: 28px; font-weight: 600; text-align: left">[^<]*</h2>\n<p style="margin: )10px( 0 0;)'
H2_STATUS_844 = r'(<h2 style="margin: 24px 0 0; font-size: 24px; line-height: 28px; font-weight: 600; text-align: center">[^<]*</h2>\n<p (?:role="alert" )?style="margin: )10px( 0 0;)'
GAP_844 = {  # board: (kind, count) or a list of exact (old, new, count)
    'Accounts': ('left', 1), 'BiometricOffer': ('left', 1), 'PinEnter': ('left', 1), 'PinNew': ('left', 1), 'Unlock': ('left', 1),
    'Outcome': ('status', 3), 'PhoneChangeResult': ('status', 2), 'PinDone': ('status', 1), 'ReviewStatus': ('status', 1), 'Verifying': ('status', 4), 'Netki': ('status', 1),
    # the intro follows the title, or the expired-ID notice when that shows
    'Document': [('</sc-if>\n<p style="margin: 10px 0 0; font-size: 14px; line-height: 18px; letter-spacing: 0.02em; text-align: left; color: #121A3A">{{introText}}</p>',
                  '</sc-if>\n<p style="margin: 14px 0 0; font-size: 14px; line-height: 18px; letter-spacing: 0.02em; text-align: left; color: #121A3A">{{introText}}</p>', 1),
                 # under the expired-ID notice the intro keeps its 10px: the notice gives the 4px back
                 ('<div role="alert" style="margin-top: 32px; display: flex; gap: 12px; padding: 14px 16px;', '<div role="alert" style="margin: 32px 0 -4px; display: flex; gap: 12px; padding: 14px 16px;', 1)],
    # updated Privacy Policy or Terms (L15) is drawn by Main
    'Main': [('<p style="margin: 10px 0 0; font-size: 14px; line-height: 18px; letter-spacing: 0.02em; color: #121A3A">{{duBody}}</p>',
              '<p style="margin: 14px 0 0; font-size: 14px; line-height: 18px; letter-spacing: 0.02em; color: #121A3A">{{duBody}}</p>', 1)],
    # the first paragraph is the account line or the body, so the title carries the 4px
    'PhoneChange': [('<h2 style="margin: 0; font-size: 24px; line-height: 28px; font-weight: 600; text-align: left">{{t.h2}}</h2>',
                     '<h2 style="margin: 0 0 4px; font-size: 24px; line-height: 28px; font-weight: 600; text-align: left">{{t.h2}}</h2>', 1)],
    'Phone': [('<p style="margin: -4px 0 28px; ', '<p style="margin: 2px 0 28px; ', 2)],          # was 8px under a title with 12px of its own
    'Otp': [('<h2 style="margin: 0 0 12px; ', '<h2 style="margin: 0 0 14px; ', 1)],               # was 12px
    'Pep': [('<div style="margin-top: -22px; display: flex; flex-direction: column; gap: 12px">', '<div style="margin-top: -18px; display: flex; flex-direction: column; gap: 12px">', 1)],
    'Declaration': [('<p style="margin: -8px 0 0; ', '<p style="margin: -4px 0 0; ', 1)],
    'FundsBusiness': [('<p style="margin: -22px 0 -5px; ', '<p style="margin: -18px 0 -5px; ', 1)],
    'Address': [('<p style="margin: -22px 0 -5px; ', '<p style="margin: -18px 0 -5px; ', 1)],
}
# The company form fills its screen on Document Verification (R10): 4px more under the title pushed the date fields under the
# buttons' fade. Its first gap gave back up to 5px since 835 (27px down to 22px); it gives back up to 9px now.
GAP_844['DocumentBusiness'] = GAP_844['Document'] + [('flex: 1 1 27px; min-height: 22px', 'flex: 1 1 27px; min-height: 18px', 1)]
for _b in ('PrivacyRegister', 'PrivacyRegisterEs', 'PrivacyLogin', 'PrivacyLoginEs'):
    GAP_844[_b] = [('<div style="margin: 10px 0 0; font-size: 14px; line-height: 18px; letter-spacing: 0.02em; color: #121A3A">',
                    '<div style="margin: 14px 0 0; font-size: 14px; line-height: 18px; letter-spacing: 0.02em; color: #121A3A">', 1)]
# The trays took the screens' title and body copy in build 842 (another chat, the same evening), with the 10px of that hour.
# A tray title followed by its text is the same pair, so it gets the same 14px: 23 trays on 11 boards.
TRAY_H2_844 = r'(<h2 id="\w+" style="margin: 0 0 )10px(; font-size: 24px; line-height: 28px)'
TRAYS_844 = {'Contact': 1, 'Declaration': 1, 'Document': 5, 'DocumentBusiness': 6, 'FundsBusiness': 1, 'FundsPersonal': 1, 'Home': 1, 'Outcome': 1, 'Pep': 1, 'Phone': 3, 'Verifying': 2}
def title_gap_844(t, b):
    if b in TRAYS_844:
        t = rx(t, TRAY_H2_844, r'\g<1>14px\2', b, '844 tray text 14px under the tray title', n=TRAYS_844[b])
    g = GAP_844.get(b)
    if g is None:
        return t
    if isinstance(g, tuple):
        t = rx(t, H2_LEFT_844 if g[0] == 'left' else H2_STATUS_844, r'\g<1>14px\2', b, '844 first paragraph 14px under the title', n=g[1])
    else:
        for old, new, n in g:
            t = rep(t, old, new, b, '844 first paragraph 14px under the title', n=n)
    return t

# Same build. Jeff on Choose an Account (L3) against Under Review (L14) and Could Not Verify (P7): "Notice in the login screen each
# of the buttons have a small icon in a circle some text and then a right angle bracket. I like this. I want to change the other two
# screens so it matches that style." The Support number rows on a screen take the account row's build: the white circle with a navy
# line icon (a phone), the text, the chevron; 72px tall, 16px apart, 20px under the text. The application result (R20, under review)
# lists the same numbers in the same rows, so it changes with them. The rows inside sheets are white sheet rows and are not touched.
UMBRELLA_845 = '04400cb4052d49a621e3937443e6e06b'  # error_illus_cloud_behind_alpha@3x.png, 1538 x 990; made by illus/umbrella_layers.py and umbrella_compose.py
def umbrella_845(t, b):
    """Build 845 (Jeff, Dec 27, 2026): "I want to make the image of the man with the umbrella larger", then "how about we lower the cloud to be behind
    his umbrella so we can gain additional space", then "approved". R11 to R13 and the expired-ID screen (R14, R15, P4, C3). The drawing fills the room from 12px
    under the text to 8px above the button, 330px tall at most; its ground line is wider than the screen, so the box spans the panel and cuts it at both edges."""
    if b not in ('Netki', 'Verifying'): return t
    return rep(t, '<div aria-hidden="true" style="flex: 58 1 8px; max-height: 66px"></div><div style="flex: 280 1 0; min-height: 0; width: 100%; display: flex; align-items: center; justify-content: center"><img src="/_blob/' + ILLUS_ERROR
               + '" alt="" aria-hidden="true" data-illus="error" style="display: block; width: 100%; max-width: 342px; height: 100%; max-height: 280px; object-fit: contain; object-position: center center; pointer-events: none"></div>',
               '<div aria-hidden="true" style="flex: 0 0 12px"></div><div style="flex: 1 1 0; min-height: 0; align-self: stretch; margin: 0 -20px; overflow: hidden; display: flex; align-items: center; justify-content: center"><img src="/_blob/' + UMBRELLA_845
               + '" alt="" aria-hidden="true" data-illus="error" style="display: block; flex: none; height: 100%; max-height: 330px; width: auto; max-width: none; aspect-ratio: 1538 / 990; pointer-events: none"></div>', b, '845 larger umbrella drawing', n=1)


PHONE_PATH_844 = 'M22 16.9v3a2 2 0 0 1-2.2 2 19.8 19.8 0 0 1-8.6-3.1 19.5 19.5 0 0 1-6-6A19.8 19.8 0 0 1 2.1 4.2 2 2 0 0 1 4.1 2h3a2 2 0 0 1 2 1.7c.1.9.4 1.8.7 2.7a2 2 0 0 1-.5 2.1L8 9.8a16 16 0 0 0 6 6l1.3-1.3a2 2 0 0 1 2.1-.5c.9.3 1.8.6 2.7.7a2 2 0 0 1 1.7 2z'
ROW_OLD_844 = (r'<a href="(tel:[^"]*)" target="_blank" rel="noopener" style="display: flex; align-items: center; gap: 12px; min-height: 64px; box-sizing: border-box; padding: 12px 18px; '
               r'border-radius: 12px; background: linear-gradient\(180deg, #F2F3F7 0%, #DCDFEA 100%\); border: 0; box-shadow: 0 1px 1px rgba\(16,39,95,0\.25\); text-decoration: none; color: \{\{navy\}\}">\n'
               r'<span style="flex: 1; display: flex; flex-direction: column; gap: 3px"><span style="font-size: 16px; line-height: 24px; font-weight: 600; letter-spacing: 0\.02em">(\{\{t\.\w+\}\}|[^<{]+)</span>'
               r'<span style="font-size: 14px; color: #5C6279">([^<]*)</span></span>\n<svg aria-hidden="true" width="2[02]" height="2[02]"[^>]*><path d="M22 16\.9[^"]*"></path></svg>\n</a>')
def row_844(m):
    return ('<a href="' + m.group(1) + '" target="_blank" rel="noopener" data-support-row style="display: flex; align-items: center; gap: 12px; min-height: 72px; box-sizing: border-box; padding: 12px 16px; '
            'border-radius: 12px; background: linear-gradient(180deg, #F2F3F7 0%, #DCDFEA 100%); border: 0; box-shadow: 0 1px 1px rgba(16,39,95,0.25); text-decoration: none; color: {{navy}}">\n'
            '<span aria-hidden="true" style="width: 40px; height: 40px; flex: none; border-radius: 999px; background: rgba(255,255,255,0.92); box-shadow: inset 0 1px 1px rgba(16,40,95,0.28), 0 1px 1px rgba(255,255,255,0.8); '
            'display: flex; align-items: center; justify-content: center"><svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="{{navy}}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" style="display: block">'
            '<path d="' + PHONE_PATH_844 + '"></path></svg></span>\n'
            '<span style="flex: 1; min-width: 0; display: flex; flex-direction: column; gap: 2px"><span style="font-size: 16px; line-height: 20px; font-weight: 600">' + m.group(2) + '</span>'
            '<span style="font-size: 14px; line-height: 18px; color: #5C6279">' + m.group(3) + '</span></span>\n'
            '<svg aria-hidden="true" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="{{navy}}" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" style="flex: none"><path d="M9 6l6 6-6 6"></path></svg>\n</a>')
TRAY_ROWS_844 = {'Document': (6, 2), 'DocumentBusiness': (6, 2), 'Verifying': (3, 1), 'Phone': (3, 1)}  # board: (rows, lists)
def support_rows_844(t, b):
    if b in ('ReviewStatus', 'PhoneChangeResult', 'Outcome'):
        t = rx(t, ROW_OLD_844, row_844, b, '844 Support number row in the account row style', n=3)
        w = '<div style="width: 100%; margin-top: 22px; text-align: left">\n<div style="display: flex; flex-direction: column; gap: 10px">'
        t = rep(t, w, w.replace('margin-top: 22px', 'margin-top: 20px').replace('gap: 10px', 'gap: 16px'), b, '844 Support rows 16px apart, 20px under the text', n=1)
    # Build 842 gave the trays "grey rows as on the screens". The screens' rows change here, so the trays' rows change with them:
    # the Support numbers look the same wherever they are listed.
    if b in TRAY_ROWS_844:
        rows, lists = TRAY_ROWS_844[b]
        t = rx(t, ROW_OLD_844, row_844, b, '844 Support number row in a tray, in the account row style', n=rows)
        w = '<div style="margin-top: 20px; display: flex; flex-direction: column; gap: 10px">'
        t = rep(t, w, w.replace('gap: 10px', 'gap: 16px'), b, '844 Support rows in a tray 16px apart', n=lists)
    return t

# ---- build 846: the businessman puts his ID away ---------------------------------------------------------------------------
ILLUS_VERIFIED_POCKET = '3a187590bceb924acf61277af85a8652'  # verified_pocket_illus_alpha_tight@3x.png, 330 x 334 at 3x, transparent; uploaded to the master Dec 27, 2026
def verified_pocket_846(t, b):
    """Jeff, Dec 27, 2026, on the businessman of build 838: "I think the oversized ID looks cheesy especially combined with his hand in the pocket and his
    head turned to the side." Of three new poses he took "Putting it away": "agree lets do it." Same place and size on P4, C3, R14 and R15. The ID card
    in it is redrawn by illustrations/verified-explorations/redraw_card.py."""
    if b == 'Verifying':
        t = rep(t, '/_blob/' + ILLUS_VERIFIED_MAN, '/_blob/' + ILLUS_VERIFIED_POCKET, b, '846 businessman puts his ID away', n=1)
    return t

# ---- build 847: a plain card in that drawing (Jeff, Dec 27, 2026: "i dont like the lines on the card lets remove them") ----
ILLUS_VERIFIED_PLAIN = '9ecedd055e109e498b9ce24d95e0e8c5'  # verified_pocket_illus_alpha_tight@3x.png as it is since 847, 330 x 334 at 3x
def verified_plain_847(t, b):
    if b == 'Verifying':
        t = rep(t, '/_blob/' + ILLUS_VERIFIED_POCKET, '/_blob/' + ILLUS_VERIFIED_PLAIN, b, '847 plain ID card', n=1)
    return t

# ---- build 848: the General illustration is a fisherman in his boat before the sun ----------------------------------------
ILLUS_FISHERMAN = 'cd37e0207ba5b87b93b6ac28aed560b3'  # fisherman_illus_alpha_tight@3x.png, 1074 x 935 (358 x 312 at 3x), transparent; uploaded to the master Dec 27, 2026
def fisherman_848(t, b):
    """Jeff, Dec 27, 2026: "I think the bird illustration with the sun is perfect. when i look at it next to the PEP illustration i think the PEP
    illustration is very weak." Of four subjects drawn in the bird's style he took the first: "lets go with the fisherman for now". It replaces the
    coast on R18 and L15. The drawing is taller than the coast, so its height limit goes from 226 to 320px; it still shrinks with the room.
    """
    if b in ('Pep', 'Main'):
        t = rep(t, '/_blob/' + ILLUS_COAST + '" alt="" aria-hidden="true" data-illus="coast" style="display: block; width: 100%; max-width: 358px; height: 100%; max-height: 226px;',
                '/_blob/' + ILLUS_FISHERMAN + '" alt="" aria-hidden="true" data-illus="fisherman" style="display: block; width: 100%; max-width: 358px; height: 100%; max-height: 320px;', b, '848 fisherman', n=1)
    if b == 'Main':
        # Jeff, Dec 27, 2026: "the legal text rule is to put it below the illustration": the links line of L15 goes under the drawing, 16px above Continue, as on R1 and L1.
        def under(m):
            legal = m.group(1).replace('margin: 20px 0 0;', 'margin: 0 0 16px; flex-shrink: 0;')
            assert legal != m.group(1)
            return m.group(2).replace('padding: 12px 0 4px', 'padding: 16px 0 8px') + legal
        t = rx(t, r'(<p data-legal style="[^"]*"><span>\{\{duRead\}\}</span>[^\n]*</p>\n)(<!-- The General illustration [^\n]*\n<div style="flex: 1 1 0; min-height: 24px;[^\n]*</div>\n)', under, b, '848 updated terms: legal line under the illustration', n=1)
    return t

# ---- build 849 (Jeff, Dec 27, 2026). On C5's English line "…tap “Changed Your Number?”." (the period after the quoted question
# mark, as he had typed it for build 840): "do it", to the recommendation to drop the period. The Spanish keeps its period, which is
# the rule in Spanish. And: "on build 844 the trays can you make sure the phone icons are centered with the text to the right".
# Measured on build 847: by its box everything in a Support row already sits on one centre line (circle, glyph, text block, chevron),
# in trays and on screens alike. By ink the handset glyph sits 0.6px low and 0.6px left of its circle's centre (its box is centred,
# its weight is not: the upper right of the glyph is empty), and the text's ink (cap top of the country to the baseline of the
# number) sits 0.5 to 1.2px above the circle's centre line. So the glyph moves 0.6px up and right and the text block 1px down.
# One row build, so all 27 rows get it: the trays and the screens.
ROW_GLYPH_849 = ('stroke-linejoin="round" style="display: block"><path d="M22 16.9v3a2',
                 'stroke-linejoin="round" style="display: block; transform: translate(0.6px, -0.6px)"><path d="M22 16.9v3a2')
ROW_TEXT_849 = ('<span style="flex: 1; min-width: 0; display: flex; flex-direction: column; gap: 2px"><span style="font-size: 16px; line-height: 20px; font-weight: 600">',
                '<span style="flex: 1; min-width: 0; display: flex; flex-direction: column; gap: 2px; position: relative; top: 1px"><span style="font-size: 16px; line-height: 20px; font-weight: 600">')
ROWS_PER_BOARD_849 = {'ReviewStatus': 3, 'PhoneChangeResult': 3, 'Outcome': 3, 'Document': 6, 'DocumentBusiness': 6, 'Verifying': 3, 'Phone': 3}

def row_optics_849(t, b):
    if b == 'PhoneChangeResult':
        t = rep(t, "tap “Changed Your Number?”.'", "tap “Changed Your Number?”'", b, '849 C5 no period after the quoted question mark', n=1)
    if b in ROWS_PER_BOARD_849:
        n = ROWS_PER_BOARD_849[b]
        t = rep(t, ROW_GLYPH_849[0], ROW_GLYPH_849[1], b, '849 phone glyph centred in its circle by its ink', n=n)
        t = rep(t, ROW_TEXT_849[0], ROW_TEXT_849[1], b, '849 Support row text 1px lower, its ink on the icon centre line', n=n)
    return t

# ---- build 850: the button bar of a scrolling form -------------------------------------------------------------
# Jeff, Dec 28, 2026, on Source and Use of Funds: "When the page is longer than it fits on a phone I think its difficult to see
# where the page needs to be scrolled down." Of the directions shown he chose C, the slim raised tray: "I agree C is the right
# direction implement it everywhere."
# 1. The white fade above the pinned buttons is gone (it hid the next question). In its place the bar's top edge shows while
#    there is more of the form below: a hairline with a 20px soft shadow above it, so the form reads as passing under the buttons.
#    Its strength follows the distance left to scroll: full at 32px or more, nothing at 8px or less (animation-range on the
#    scroll timeline --body), so a form that overflows by a few pixels shows no edge and a form that fits shows none either.
# 2. The second action under the gold button is a link in the trays' own style (LINK_842, the same string), not a white 60px
#    button: Save Draft on Contact, Declaration, FundsBusiness, FundsPersonal and Pep; Verify Later on Document and
#    DocumentBusiness, which reads Cancel in PIN reset and Change phone. The bar is 136px instead of 164px, so 28px more of the
#    form is in view. The bars' own padding is unchanged, so a screen with one button keeps its layout to the pixel.
# Exact counts per board: a later change to these bars updates the tables below.
FADE_850 = ('<div aria-hidden="true" style="position: absolute; left: 0; right: 0; top: -56px; height: 56px; pointer-events: none; opacity: 0; '
            'animation: chivoFade linear both; animation-timeline: --body; background: linear-gradient(180deg, rgba(255, 255, 255, 0) 0%, '
            'rgba(255, 255, 255, 0.85) 60%, #FFFFFF 100%); backdrop-filter: blur(3px); -webkit-backdrop-filter: blur(3px); '
            '-webkit-mask-image: linear-gradient(180deg, transparent, #000); mask-image: linear-gradient(180deg, transparent, #000)"></div>')
EDGE_850 = ('<div aria-hidden="true" data-bar-edge style="position: absolute; left: 0; right: 0; top: -20px; height: 20px; box-sizing: content-box; '
            'pointer-events: none; opacity: 0; animation: chivoEdge linear both; animation-timeline: --body; '
            'animation-range: calc(100% - 32px) calc(100% - 8px); background: linear-gradient(180deg, rgba(18,26,58,0) 0%, rgba(18,26,58,0.035) 45%, '
            'rgba(18,26,58,0.11) 100%); border-bottom: 1px solid rgba(18,26,58,0.13)"></div>')
KEYFRAMES_850 = ('@keyframes chivoFade{0%,92%{opacity:1}100%{opacity:0}}', '@keyframes chivoEdge{0%{opacity:1}100%{opacity:0}}')
BAR_850 = ('<div style="position: relative; padding: 12px 20px 20px; display: flex; flex-direction: column; gap: 12px">\n',
           '<div style="position: relative; padding: 12px 20px 20px; display: flex; flex-direction: column">\n')
BAR_NOTE_850 = ('<!-- Fade over content that scrolls under the buttons; shown only while the card can scroll further (scroll timeline). -->',
                '<!-- Button bar. While the form can scroll further its top edge shows, a hairline with a soft shadow above it, so the form reads as '
                'passing under the buttons; the edge fades out over the last 32px to 8px before the end of the form (scroll timeline --body). '
                'A form that fits shows no edge. -->')
WHITE_850 = ('style="height: 60px; border-radius: 12px; border: 1px solid rgba(18,26,58,0.10); background: #FFFFFF; color: #121A3A; font-size: 18px; '
             'font-weight: 600; letter-spacing: 0.01em; cursor: pointer; box-shadow: 0 1px 1px rgba(0,0,0,0.16)"')
BARS_850 = ('AccountType', 'Address', 'Contact', 'Declaration', 'Document', 'DocumentBusiness', 'FundsBusiness', 'FundsPersonal', 'Outcome', 'Pep')
BAR_LINK_850 = {'Contact': 'saveDraft', 'Declaration': 'saveDraft', 'FundsBusiness': 'saveDraft', 'FundsPersonal': 'saveDraft', 'Pep': 'saveDraft',
                'Document': 'verifyLater', 'DocumentBusiness': 'verifyLater'}   # board: the handler of the bar's second action

def button_bar_850(t, b):
    if b not in BARS_850: return t
    t = rep(t, KEYFRAMES_850[0], KEYFRAMES_850[1], b, '850 keyframes of the bar edge', n=1)
    if b == 'Outcome':   # its bar has no gap and its own note
        t = rep(t, FADE_850, EDGE_850, b, '850 the bar edge in place of the fade', n=1)
        t = rep(t, 'The fade above it shows only while there is more content below the fold. -->',
                'Its top edge, a hairline with a soft shadow above it, shows only while there is more content below the fold. -->', b, '850 bar note', n=1)
    else:
        t = rep(t, BAR_850[0] + FADE_850, BAR_850[1] + EDGE_850, b, '850 the bar edge in place of the fade, no gap in the bar', n=1)
        t = rep(t, BAR_NOTE_850[0], BAR_NOTE_850[1], b, '850 bar note', n=1)
    if b in BAR_LINK_850:
        h = BAR_LINK_850[b]
        t = rep(t, '<button type="button" onClick="{{%s}}" %s>' % (h, WHITE_850), '<button type="button" onClick="{{%s}}" data-bar-link style="%s">' % (h, LINK_842),
                b, '850 the second action of the bar is a link', n=1)
        if h == 'verifyLater':
            t = rep(t, 'its secondary button is Cancel.', 'its second action is Cancel.', b, '850 code note', n=1)
    if 'chivoFade' in t or WHITE_850 in t: raise SystemExit('%s: a fade or a white second button is left after button_bar_850' % b)
    return t

# ---- build 851: five fixes from the UI audit of build 849 ------------------------------------------------------
# Jeff, Dec 28, 2026, on the audit list (claude/chivo-ui-audit-2026-12-27.md), items 1, 5, 7, 8 and 10: "please fix".
# 1. Contact (R7), someone who lives abroad: the note under the country field ran into the field. The 793 look pass restyles
#    every paragraph written 'margin 0, 14px, 1.45, muted' as a screen intro (margin -22px 0 -5px, navy), and on Contact the
#    only such paragraph is this note, so it sat 22px too high, over the bottom of the field. It is helper text again, in the
#    style of the email help on the same screen (13px, 1.45, muted), 8px under the field, with a 16px icon. With the 28px that
#    build 850 gave the form, the state fits without scrolling in both languages (three lines of note in each).
# 5. AccountType (R3, and the account lists of L10 and C1): the form scrolled by 4px. The drawing's box ends 16px under the
#    form's content box (its -16px margin), 4px more than the form's 12px bottom padding. The form now has 16px of bottom
#    padding and reaches 4px under the bar (margin-bottom -4px), so its content box is the one it had: nothing moves, and
#    nothing is left to scroll.
# 7. Placeholders that were cut off at the end of their field. A pill field leaves 300px for its 20px text, the district
#    field 276px for its 18px text. Widths in Articulat CF, before -> after: Address, Spanish district 329 -> 243;
#    FundsBusiness Other 360 / 339 -> 252 / 261 (English / Spanish); FundsPersonal Other of the work sector 338 / 357 ->
#    226 / 258, Other of the business activity 371 / 366 -> 259 / 267.
# 8. Document, DocumentBusiness: a number that is not valid showed the stand-in 'Display error messages here.' Real messages
#    now, one per kind of number (DUI, passport, NIT), in the voice of the other field errors on these screens ('That date
#    doesn't exist.'). The trigger stays the prototype's own (a number of all 0s); the real rule is in the Validation note.
# 10. PhoneChangeResult (P7, C6): the back arrow's accessible name was 'Back' in both languages; it follows the language.
NOTE_851 = ('<sc-if value="{{hasCountry}}" hint-placeholder-val="{{ false }}">\n'
            '<div role="status" style="display: flex; gap: 10px; align-items: flex-start; padding: 2px 2px 0">\n'
            '<svg aria-hidden="true" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="' + MUTED + '" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" style="flex: none; margin-top: 2px"><circle cx="12" cy="12" r="9"></circle><path d="M12 11v5"></path><path d="M12 7.5v.5"></path></svg>\n'
            '<p style="margin: -22px 0 -5px; font-size: 14px; line-height: 18px; letter-spacing: 0.02em; text-align: left; color: ' + NAVY + '">{{t.abroadNote}}</p>',
            '<!-- Build 851: the note is helper text, in the style of the email help above (13px, 1.45, muted), 8px under the country field. -->\n'
            '<sc-if value="{{hasCountry}}" hint-placeholder-val="{{ false }}">\n'
            '<div role="status" style="display: flex; gap: 8px; align-items: flex-start; padding: 0 2px">\n'
            '<svg aria-hidden="true" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="' + MUTED + '" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" style="flex: none; margin-top: 1.5px"><circle cx="12" cy="12" r="9"></circle><path d="M12 11v5"></path><path d="M12 7.5v.5"></path></svg>\n'
            '<p style="margin: 0; font-size: 13px; line-height: 1.45; color: ' + MUTED + '">{{t.abroadNote}}</p>')
BODY_851 = ('padding: {{bodyPadTop}} 20px 12px; display: flex; flex-direction: column; gap: 32px">',
            'padding: {{bodyPadTop}} 20px 16px; margin-bottom: -4px; display: flex; flex-direction: column; gap: 32px">')
PH_851 = {   # board: [(old, new)], each found once
    'Address': [("distPh: 'Selecciona o empieza a escribir tu distrito'", "distPh: 'Selecciona o escribe tu distrito'")],
    'FundsBusiness': [("otro_ph: 'e.g. Describe the business in a few words'", "otro_ph: 'The business, in a few words'"),
                      ("otro_ph: 'Describe el negocio en pocas palabras'", "otro_ph: 'El negocio, en pocas palabras'")],
    'FundsPersonal': [("otro_ph_sector: 'e.g. Describe your work in a few words', otro_ph_negocio: 'e.g. Describe your business in a few words'",
                       "otro_ph_sector: 'Your work, in a few words', otro_ph_negocio: 'Your business, in a few words'"),
                      ("otro_ph_sector: 'Ej. Describe tu trabajo en pocas palabras', otro_ph_negocio: 'Ej. Describe tu negocio en pocas palabras'",
                       "otro_ph_sector: 'Tu trabajo, en pocas palabras', otro_ph_negocio: 'Tu negocio, en pocas palabras'")],
}
ERR_851 = {  # kind of number: (English, Spanish)
    'Dui': ('That DUI number isn’t valid. Check it and enter it again.', 'Ese número de DUI no es válido. Revísalo y corrígelo.'),
    'Passport': ('That passport number isn’t valid. Check it and enter it again.', 'Ese número de pasaporte no es válido. Revísalo y corrígelo.'),
    'Nit': ('That NIT isn’t valid. Check it and enter it again.', 'Ese NIT no es válido. Revísalo y corrígelo.'),
}

def audit_fixes_851(t, b):
    if b == 'Contact':
        t = rep(t, NOTE_851[0], NOTE_851[1], b, '851 the abroad note is helper text under the country field', n=1)
    if b == 'AccountType':
        t = rep(t, BODY_851[0], BODY_851[1], b, '851 the form no longer scrolls by 4px', n=1)
        t = rep(t, '8px margin + 12px body padding + 12px button padding below). -->',
                '8px margin + 12px body padding + 12px button padding below). Build 851: this box ends 16px under the form\'s content box, so the form has 16px of '
                'bottom padding and a -4px bottom margin; with 12px the form scrolled by 4px. The content box is unchanged. -->', b, '851 code note', n=1)
    for old, new in PH_851.get(b, []):
        t = rep(t, old, new, b, '851 placeholder that fits its field', n=1)
    if b in ('Document', 'DocumentBusiness'):
        kinds = ('Dui', 'Passport') if b == 'Document' else ('Nit', 'Dui')
        for lang, old in ((0, "demoError: 'Display error messages here.', "), (1, "demoError: 'Muestra los mensajes de error aquí.', ")):
            t = rep(t, old, ''.join("err%s: '%s', " % (k, ERR_851[k][lang]) for k in kinds), b, '851 messages for a number that is not valid', n=1)
        if b == 'Document':
            t = rep(t, "numError: v.noMatch ? T.noMatch : (v.numError ? T.demoError : ''),", "numError: v.noMatch ? T.noMatch : (v.numError ? (v.isDui ? T.errDui : T.errPassport) : ''),", b, '851 the message of the number field', n=1)
            t = rep(t, "Date of birth: a real date, 18 or older', 'App real: dígito verificador del DUI (pesos de 9 a 2 sobre los primeros ocho dígitos, mod 10; confirmar con DUI reales); formato de pasaporte, sin país emisor ni vencimiento. Fecha de nacimiento: fecha real, 18 años o más')",
                    "Date of birth: a real date, 18 or older\\nA number that fails shows its message under the field (STR errDui, errPassport)', 'App real: dígito verificador del DUI (pesos de 9 a 2 sobre los primeros ocho dígitos, mod 10; confirmar con DUI reales); formato de pasaporte, sin país emisor ni vencimiento. Fecha de nacimiento: fecha real, 18 años o más\\nUn número que no pasa muestra su mensaje bajo el campo (STR errDui, errPassport)')",
                    b, '851 Validation note', n=1)
        else:
            t = rep(t, "nitError: v.noMatch ? T.noMatch : (v.nitError ? T.demoError : ''),", "nitError: v.noMatch ? T.noMatch : (v.nitError ? T.errNit : ''),", b, '851 the message of the NIT field', n=1)
            t = rep(t, "duiError: v.duiError ? T.demoError : '',", "duiError: v.duiError ? T.errDui : '',", b, '851 the message of the DUI field', n=1)
            t = rep(t, "Date of birth: a real date, 18 or older', 'App real: NIT contra el formato del registro tributario; dígito verificador del DUI (pesos de 9 a 2 sobre los primeros ocho dígitos, mod 10; confirmar con DUI reales). Fecha de nacimiento: fecha real, 18 años o más')",
                    "Date of birth: a real date, 18 or older\\nA number that fails shows its message under the field (STR errNit, errDui)', 'App real: NIT contra el formato del registro tributario; dígito verificador del DUI (pesos de 9 a 2 sobre los primeros ocho dígitos, mod 10; confirmar con DUI reales). Fecha de nacimiento: fecha real, 18 años o más\\nUn número que no pasa muestra su mensaje bajo el campo (STR errNit, errDui)')",
                    b, '851 Validation note', n=1)
        if 'demoError' in t: raise SystemExit('%s: the stand-in error text is still referenced after audit_fixes_851' % b)
    if b == 'PhoneChangeResult':
        t = rep(t, '<button type="button" aria-label="Back" onClick="{{back}}"', '<button type="button" aria-label="{{t.back}}" onClick="{{back}}"', b, '851 the back arrow is named in the language of the screen', n=1)
        t = rep(t, "  en: { bar: 'Change Number',\n", "  en: { bar: 'Change Number', back: 'Back',\n", b, '851 back, English', n=1)
        t = rep(t, "  es: { bar: 'Cambia tu número',\n", "  es: { bar: 'Cambia tu número', back: 'Atrás',\n", b, '851 back, Spanish', n=1)
    return t

# ---- build 852: the last names a screen reader reads in English on Spanish screens ------------------------------
# Jeff, Dec 28, 2026: "yes", when asked whether to fix them. Build 851 named the back arrow of P7 and C6 in Spanish; the
# audit had called it the only English left on a Spanish screen, which was wrong for names that only a screen reader reads.
# A scan of every JUMP row, tray and survey state in both languages (157 states) lists each aria-label, alt and title that
# is the same string in English and Spanish. Apart from the logo's alt "Chivo" and the two drawings on Netki's stand-in
# screens, which are left alone, two were left:
# 1. Main (Welcome): the group around the ES / EN switch was named "Language" in both languages. It follows the language,
#    "Language" / "Idioma", the words the testing guide's own switch already uses (tourLangAria).
# 2. Profile (A1) and Home (L7, L8): the tab bar was named "Main" in both languages. "Main" / "Principal".
# Names only: nothing that is drawn changes, on Welcome or anywhere else.
NAV_852 = ('<nav aria-label="Main" style="', '<nav aria-label="{{t.navMain}}" style="')
NAV_STR_852 = {'Profile': (("  en: { bar: 'Profile', home: 'Home',", "  en: { bar: 'Profile', navMain: 'Main', home: 'Home',"),
                           ("  es: { bar: 'Perfil', home: 'Inicio',", "  es: { bar: 'Perfil', navMain: 'Principal', home: 'Inicio',")),
               'Home': (("  en: { hello: 'Hello,',", "  en: { navMain: 'Main', hello: 'Hello,',"),
                        ("  es: { hello: 'Hola,',", "  es: { navMain: 'Principal', hello: 'Hola,',"))}

def reader_names_852(t, b):
    if b == 'Main':
        t = rep(t, '<div role="group" aria-label="Language" data-splash="fade" style="', '<div role="group" aria-label="{{langAria}}" data-splash="fade" style="',
                b, '852 the language switch of Welcome is named in the language of the screen', n=1)
        t = rep(t, "tourLangAria: L('Language', 'Idioma'),", "tourLangAria: L('Language', 'Idioma'), langAria: L('Language', 'Idioma'),", b, '852 langAria', n=1)
    if b in NAV_STR_852:
        t = rep(t, NAV_852[0], NAV_852[1], b, '852 the tab bar is named in the language of the screen', n=1)
        for old, new in NAV_STR_852[b]:
            t = rep(t, old, new, b, '852 navMain', n=1)
    return t

# ---- build 853: thirteen flow fixes from the review of build 849 (audit items 3, 10, 11, 13, 14, 15, 17, 18, 20, 24, 26, 27, 28) ------
# Jeff, Dec 28, 2026, answering the audit list item by item (claude/chivo-ui-audit-2026-12-27.md):
#  3  "Yes please fix"            No account matches (P3, C2, and the business document screen of those flows): every field the match used turns
#                                 red, not only the first. The Spanish message is one line shorter, so the screen fits as it does in English.
# 10  "agreed"                    The ES and EN buttons are announced as "Español" and "English" (Welcome and the testing guide). Names only.
# 11  "ok"                        The ID check inside Reset Your PIN and Change Number (P4, C3) keeps the flow's name in the bar and has no
#                                 section progress. It showed "Identity Check" and registration's bar at 3 of 4.
# 13  "you are correct. lets fix" The could-not-verify and limit screen (P7, C6) has no back arrow. Back returned to the step that had just
#                                 failed, which sent the person straight back. This replaces the build 764 rule for the limit screen.
# 14  "I agree lets do it."       A problem with the documents in a registration or a first 4.0 log in (R14, R15) shows the review clock, not the
#                                 red alert: the person continues and Support follows up. PIN reset and Change Number keep the alert (the flow
#                                 stops there). "pending" no longer sits alone on its line in the checklist (a no-break space).
# 15  "agreed"                    The SMS code screen of Log In, Reset Your PIN and Change Number keeps the flow's name in the bar and has
#                                 "Verification Code" as its page title, as in Register.
# 17  "it would be better if the back arrow took you back to the first PIN entry screen"
#                                 Back on Confirm Your PIN returns to the first entry, emptied. Back on the first entry leaves the screen.
# 18  "lets fix this"             Contact and Address (R7) has no back arrow in a registration: the PIN exists and the registration in progress is
#                                 saved from that step on. Back used to open an empty Create Your PIN. First 4.0 log in keeps its Back.
# 20  "Yes but it should only appear if someone enters a nonconforming email."
#                                 R7: an address that is not valid turns the field red and shows "Enter a valid email address." once the person
#                                 leaves the field. Both clear when the address is valid or the field is empty.
# 24  "Approved"                  Phone number error: one red line; the help ("Another country? Tap +503 to change the country code.") is one
#                                 grey line under it. It was three red paragraphs.
# 26  "great catch. please fix"   Results under review (R20) is headed "Your Application", like L14, not "Submitting Application".
# 27  "You are right lets fix."   Under review (L14, R20): "If you have questions, contact Chivo Support:" introduces the Support numbers.
# 28  "You are right. lets pin ES" The country list of R18 starts with El Salvador, then alphabetical, as R7 pins United States.
# 55  "Nobody under 18 can register. that is correct. fix"   The year list of the date of birth starts 18 years back.
# 17, second answer: "good idea do it."   The mismatch message ends "or tap Back to start over."
BACK_853 = ('<!-- Back only on the fail state, to the ID check. The ok state is final. -->\n'
            '<sc-if value="{{showBackArrow}}" hint-placeholder-val="{{ false }}">\n'
            '<button type="button" aria-label="{{t.back}}" onClick="{{back}}" style="position: absolute; left: 20px; top: 51px; width: 45px; height: 45px; border-radius: 12px; border: 0; background: rgba(255,255,255,0.12); box-shadow: 0 1px 1px rgba(27,39,87,0.25); display: flex; align-items: center; justify-content: center; cursor: pointer; padding: 0">\n'
            '<svg aria-hidden="true" width="27" height="27" viewBox="0 0 27 27" fill="none" stroke="#FFFFFF" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"><path d="M16.3125 7.3125L10.125 13.5L16.3125 19.6875"></path></svg>\n'
            '</button>\n'
            '</sc-if>\n',
            '<!-- No Back on either state (build 853). Both end the flow: the updated state leaves by Continue, the could-not-verify and limit states by Exit, under the Support numbers. Until build 852 the fail state had a back arrow that returned to the step that had just failed, which sent the person straight back here. -->\n')
P14 = '<p style="margin: 14px 0 0; font-size: 14px; line-height: 18px; letter-spacing: 0.02em; color: #121A3A">%s</p>\n'
HELP_853 = ('If you have questions, contact Chivo Support:', 'Si tienes preguntas, contacta a Soporte Chivo:')
NOMATCH_ES_853 = ("noMatch: 'No encontramos ninguna cuenta que coincida con la información proporcionada. Por favor inténtalo de nuevo o vuelve a iniciar sesión.',",
                  "noMatch: 'No encontramos ninguna cuenta que coincida con estos datos. Inténtalo de nuevo o vuelve a iniciar sesión.',")

def audit_flow_853(t, b):
    from icons import icon
    if b == 'PhoneChangeResult':   # 13
        t = rep(t, BACK_853[0], BACK_853[1], b, '853 no back arrow on the could-not-verify and limit screen', n=1)
        t = rep(t, "      showBackArrow: res === 'fail' && typeof this.props.back === 'function',\n      back: function () { if (typeof self.props.back === 'function') self.props.back(); },\n", '', b, '853 back bindings removed', n=1)
        t = rep(t, "  en: { bar: 'Change Number', back: 'Back',\n", "  en: { bar: 'Change Number',\n", b, '853 back string removed, English', n=1)
        t = rep(t, "  es: { bar: 'Cambia tu número', back: 'Atrás',\n", "  es: { bar: 'Cambia tu número',\n", b, '853 back string removed, Spanish', n=1)
        t = rep(t, '"next":{"editor":null},"back":{"editor":null},"report":{"editor":null}', '"next":{"editor":null},"report":{"editor":null}', b, '853 back property removed', n=1)
        t = rep(t, "      { k: L('Next', 'Siguiente'), v: res === 'ok' ? L('Continue → Welcome · Main.dc.html, to log in with the new number'",
                "      { k: L('Back', 'Atrás'), v: L('None. Number updated, could not verify and the limit all end the flow', 'Ninguno. Número actualizado, no se pudo verificar y el límite terminan el flujo') },\n"
                "      { k: L('Next', 'Siguiente'), v: res === 'ok' ? L('Continue → Welcome · Main.dc.html, to log in with the new number'", b, '853 Back note', n=1)
        if 'showBackArrow' in t or '{{back}}' in t: raise SystemExit('PhoneChangeResult: a back binding is left after audit_flow_853')
    if b == 'Main':
        # 13: the could-not-verify and limit screen is mounted without a Back handler
        t = rep(t, ' next="{{pcFinish}}" back="{{pcFailBack}}" report="{{devReport}}"', ' next="{{pcFinish}}" report="{{devReport}}"', b, '853 pcFail mounted without Back', n=1)
        t = rep(t, "      pcFailBack: function () { self.setState({ screen: s.pcWhy === 'limit' ? (s.pcBackTo || 'pcIntro') : 'verifying', childRows: null }); },\n",
                "      // The could-not-verify and limit screen (pcFail) has no Back (build 853): Exit is its way out.\n", b, '853 pcFailBack removed', n=1)
        t = rep(t, "capPin: true, pcBackTo: 'pcIntro' } },", "capPin: true } },", b, '853 pcBackTo, JUMP P7', n=1)
        t = rep(t, "capPhone: true, pcBackTo: 'pcDocP' } }", "capPhone: true } }", b, '853 pcBackTo, JUMP C6', n=1)
        t = rep(t, "capPhone: false, pcBackTo: null, docsUpd: 'none'", "capPhone: false, docsUpd: 'none'", b, '853 pcBackTo, state', n=2)
        t = rep(t, " (the ID CHECKS pill on the intro). pcBackTo: the screen the limit screen's Back returns to.", " (the ID CHECKS pill on the intro).", b, '853 pcBackTo, comment', n=1)
        t = rep(t, "pcWhy: 'limit', pcBackTo: 'pcIntro', childRows: null", "pcWhy: 'limit', childRows: null", b, '853 pcBackTo, PIN reset', n=1)
        t = rep(t, "pcWhy: 'limit', pcBackTo: s.screen === 'pcDocB' ? 'pcDocB' : 'pcDocP', childRows: null", "pcWhy: 'limit', childRows: null", b, '853 pcBackTo, Change phone', n=1)
        if 'pcBackTo' in t or 'pcFailBack' in t: raise SystemExit('Main: pcBackTo or pcFailBack is left after audit_flow_853')
        # 18: Contact and address has a Back only in a first 4.0 log in
        t = rep(t, "      // Back from Contact and address. Registration: Create your PIN. First 4.0 log in: ID details, or the PIN screen when the document step was already passed.\n"
                   "      contactBack: function () { self.setState({ screen: rk ? (s.idDone ? (s.fromUnlock ? 'unlock' : 'pinLegacy') : idScr(s.acctType)) : 'pinCreate', childRows: null }); },\n",
                "      // Back from Contact and address. First 4.0 log in: ID details, or the PIN screen when the document step was already passed.\n"
                "      // Registration (new, or resumed through Log in): none, so the board shows no back arrow (build 853). The PIN exists and the registration in progress is saved from that step on;\n"
                "      // Back used to open Create your PIN again, empty. Save Draft is the way out.\n"
                "      contactBack: rk ? function () { self.setState({ screen: s.idDone ? (s.fromUnlock ? 'unlock' : 'pinLegacy') : idScr(s.acctType), childRows: null }); } : null,\n", b, '853 Back from Contact', n=1)
        # 10: the language buttons are named
        t = rep(t, '<button type="button" aria-pressed="{{esPressed}}" onClick="{{pickEs}}" style="width: 46px; height: 38px;', '<button type="button" aria-label="Español" lang="es" aria-pressed="{{esPressed}}" onClick="{{pickEs}}" style="width: 46px; height: 38px;', b, '853 ES named Español', n=1)
        t = rep(t, '<button type="button" aria-pressed="{{enPressed}}" onClick="{{pickEn}}" style="width: 46px; height: 38px;', '<button type="button" aria-label="English" lang="en" aria-pressed="{{enPressed}}" onClick="{{pickEn}}" style="width: 46px; height: 38px;', b, '853 EN named English', n=1)
        t = rep(t, '<button id="tourEs" type="button" aria-pressed="{{esPressed}}"', '<button id="tourEs" type="button" aria-label="Español" lang="es" aria-pressed="{{esPressed}}"', b, '853 testing guide ES named', n=1)
        t = rep(t, '<button id="tourEn" type="button" aria-pressed="{{enPressed}}"', '<button id="tourEn" type="button" aria-label="English" lang="en" aria-pressed="{{enPressed}}"', b, '853 testing guide EN named', n=1)
    if b == 'Contact':
        # 18: the back arrow shows only when the flow passes a Back
        t = rep(t, '<div style="position: relative; display: flex; align-items: center; gap: 12px; padding: 51px 20px 0">\n<button type="button" aria-label="{{t.back}}" onClick="{{back}}" style="width: 45px; height: 45px; flex: none;',
                '<div style="position: relative; display: flex; align-items: center; gap: 12px; min-height: 45px; padding: 51px 20px 0">\n'
                '<!-- Back: only when the flow passes a handler (first 4.0 log in). A registration passes none (build 853): the PIN is created and there is nothing to go back to. The row keeps its 45px either way, so the title does not move. -->\n'
                '<sc-if value="{{hasBack}}" hint-placeholder-val="{{ true }}">\n<button type="button" aria-label="{{t.back}}" onClick="{{back}}" style="width: 45px; height: 45px; flex: none;', b, '853 back arrow only with a Back', n=1)
        t = rep(t, '<path d="M16.3125 7.3125L10.125 13.5L16.3125 19.6875"></path></svg>\n</button>\n<h1 style="flex: 1; margin: 0; padding-right: 57px; text-align: center;',
                '<path d="M16.3125 7.3125L10.125 13.5L16.3125 19.6875"></path></svg>\n</button>\n</sc-if>\n<h1 style="flex: 1; margin: 0; padding-right: {{barPadRight}}; text-align: center;', b, '853 title centred with or without the arrow', n=1)
        t = rep(t, "back: function () { if (hasBack) self.props.back(); },", "hasBack: hasBack, barPadRight: hasBack ? '57px' : '0px',\nback: function () { if (hasBack) self.props.back(); },", b, '853 hasBack', n=1)
        t = rep(t, "v: L('Register: Create your PIN\\nFirst 4.0 log in: ID details', 'Registro: Crea tu PIN\\nPrimer inicio de sesión en 4.0: Datos del documento') },",
                "v: L('Register: none, and no back arrow. The PIN is created and the registration in progress is saved from that step on; Save Draft leaves\\nFirst 4.0 log in: ID details, or the PIN screen when the document step was already passed', "
                "'Registro: ninguno, y sin flecha de regreso. El PIN ya se creó y el registro en curso queda guardado desde ese paso; Guardar borrador permite salir\\nPrimer inicio de sesión en 4.0: Datos del documento, o la pantalla del PIN cuando el paso del documento ya se aprobó') },", b, '853 Back note', n=1)
        # 20: an address that is not valid, once the person has left the field
        t = rep(t, "email: '', emailFocused: false, country: ''", "email: '', emailFocused: false, emailChecked: false, country: ''", b, '853 emailChecked', n=1)
        t = rep(t, "onEmailBlur: function () { self.setState({ emailFocused: false }); },", "onEmailBlur: function () { self.setState({ emailFocused: false, emailChecked: true }); },", b, '853 the field is checked when it is left', n=1)
        t = rep(t, 'onBlur="{{onEmailBlur}}" style="height: 56px; box-sizing: border-box; border-radius: 999px; border: 1px solid rgba(18,26,58,0.10);',
                'onBlur="{{onEmailBlur}}" aria-invalid="{{showEmailError}}" style="height: 56px; box-sizing: border-box; border-radius: 999px; border: 1px solid {{emailBorder}};', b, '853 the email field turns red', n=1)
        t = rep(t, '<!-- Email help. Personal: optional, why an email helps, a link confirms it.',
                '<!-- Build 853: an address that is not valid. Shown once the person has left the field, above the help; cleared when the address is valid or the field is empty. -->\n'
                '<sc-if value="{{showEmailError}}" hint-placeholder-val="{{ false }}">\n<p role="alert" style="margin: 0; font-size: 13px; line-height: 1.4; color: #B3261E">{{t.emailInvalid}}</p>\n</sc-if>\n'
                '<!-- Email help. Personal: optional, why an email helps, a link confirms it.', b, '853 the email message', n=1)
        t = rep(t, "emailHelp: biz ? T.emailHelpBiz : T.emailHelp,",
                "emailHelp: biz ? T.emailHelpBiz : T.emailHelp,\n"
                "// Build 853: nothing shows while the first attempt is typed. After the field has been left once, the check is live.\n"
                "showEmailError: !!(s.emailChecked && hasEmail && !emailOk),\n"
                "emailBorder: (s.emailChecked && hasEmail && !emailOk) ? '#B3261E' : 'rgba(18,26,58,0.10)',", b, '853 email error bindings', n=1)
        t = rep(t, "emailPh: 'name@example.com', ", "emailPh: 'name@example.com', emailInvalid: 'Enter a valid email address.', ", b, '853 email message, English', n=1)
        t = rep(t, "emailPh: 'nombre@ejemplo.com', ", "emailPh: 'nombre@ejemplo.com', emailInvalid: 'Ingresa un correo válido.', ", b, '853 email message, Spanish', n=1)
        t = rep(t, "The email tells a recipient who did not sign up to ignore it', ",
                "The email tells a recipient who did not sign up to ignore it\\nAn address that is not valid: the field turns red and “Enter a valid email address.” shows once the user has left the field. Both clear when the address is valid or the field is empty. Nothing shows while the first attempt is being typed', ", b, '853 Email note, English', n=1)
        t = rep(t, "El correo le dice a quien no se registró que lo ignore') },",
                "El correo le dice a quien no se registró que lo ignore\\nUna dirección no válida: el campo se pone rojo y aparece “Ingresa un correo válido.” cuando la persona sale del campo. Ambos se quitan cuando la dirección es válida o el campo queda vacío. No aparece nada mientras se escribe el primer intento') },", b, '853 Email note, Spanish', n=1)
    if b == 'Verifying':
        # 11: PIN reset and Change phone keep their own bar and have no section progress
        t = rep(t, "  en: { title: 'Identity Check', ", "  en: { title: 'Identity Check', barPin: 'Reset Your PIN', barPhone: 'Change Number', ", b, '853 bar names, English', n=1)
        t = rep(t, "  es: { title: 'Verificación', ", "  es: { title: 'Verificación', barPin: 'Restablece tu PIN', barPhone: 'Cambia tu número', ", b, '853 bar names, Spanish', n=1)
        t = rep(t, "      title: T.title,\n      titlePad: '0px',\n",
                "      // The bar names the flow. Registration and first 4.0 log in: Identity Check, with the section progress. PIN reset and Change phone (build 853): the flow's own name and no\n"
                "      // section progress, like the screens before and after this one.\n"
                "      title: rec ? (this.props.copy === 'pinReset' ? T.barPin : T.barPhone) : T.title,\n      titlePad: '0px',\n      showStrip: !rec,\n"
                "      // 14, the large icon of the problem state (build 853). Registration and first 4.0 log in: the review clock, because the person continues and Support follows up.\n"
                "      // PIN reset and Change phone: the alert, because the flow stops there.\n"
                "      probReview: !rec, probAlert: rec,\n", b, '853 title, strip and problem icon bindings', n=1)
        t = rx(t, r'<!-- Section progress: segment 3 of 4 \(Account · Your details · Identity · Final questions\)\. -->\n(<div aria-hidden="true" style="position: absolute; left: 22px; right: 22px; bottom: 10px; display: flex; gap: 14px">[^\n]*</div>)\n',
               lambda m: '<!-- Section progress: segment 3 of 4 (Account · Your details · Identity · Final questions). Registration and first 4.0 log in only; PIN reset and Change phone have no section progress (build 853). -->\n'
                         '<sc-if value="{{showStrip}}" hint-placeholder-val="{{ true }}">\n' + m.group(1) + '\n</sc-if>\n', b, '853 section progress only in a registration', n=1)
        # 14: the review clock on the problem state of a registration; no lone "pending"
        head = '<sc-if value="{{isProblem}}" hint-placeholder-val="{{ false }}">\n<div aria-hidden="true" style="margin-top: 35px; width: 84px; height: 84px; flex: none">'
        t = rep(t, head + icon('alert', 84) + '</div>',
                head + '<sc-if value="{{probReview}}" hint-placeholder-val="{{ true }}">' + icon('review', 84) + '</sc-if><sc-if value="{{probAlert}}" hint-placeholder-val="{{ false }}">' + icon('alert', 84) + '</sc-if></div>',
                b, '853 problem state: the review clock in a registration', n=1)
        t = rep(t, "pendingReview: 'Identity verification pending'", "pendingReview: 'Identity verification\\u00a0pending'", b, '853 no lone pending, English', n=1)
        t = rep(t, "pendingReview: 'Verificación de identidad pendiente'", "pendingReview: 'Verificación de identidad\\u00a0pendiente'", b, '853 no lone pendiente, Spanish', n=1)
    if b == 'Otp':   # 15
        t = rep(t, '<!-- Register: the bar names the section (Create Account), so the step name shows here as the heading. Log in and the PIN reset: the bar says Verification Code and there is no heading. -->\n'
                   '<sc-if value="{{showStrip}}" hint-placeholder-val="{{ false }}">\n'
                   '<h2 style="margin: 0 0 14px; font-size: 24px; line-height: 28px; font-weight: 600; text-align: left">{{headingText}}</h2>\n</sc-if>\n',
                '<!-- Every flow (build 853): the bar names the flow (Create Account, Log In, Reset Your PIN, Change Number) and the step name is the heading here. Until build 852 the bar said Verification Code outside Register and the page had no heading. -->\n'
                '<h2 style="margin: 0 0 14px; font-size: 24px; line-height: 28px; font-weight: 600; text-align: left">{{headingText}}</h2>\n', b, '853 the code screen always has its heading', n=1)
        t = rep(t, "      barTitle: (this.props.section || '') === 'account' ? (lang === 'es' ? 'Crear cuenta' : 'Create Account') : (lang === 'es' ? T.title : 'Verification Code'),",
                "      // The Phone board passes its own bar title (barLabel). On its own this artboard says Create Account (section account) or Log In.\n"
                "      barTitle: this.props.barLabel || ((this.props.section || '') === 'account' ? (lang === 'es' ? 'Crear cuenta' : 'Create Account') : (lang === 'es' ? 'Iniciar sesión' : 'Log In')),", b, '853 the bar keeps the flow name', n=1)
        t = rep(t, '"section":{"editor":null},"e164":{"editor":null}', '"section":{"editor":null},"barLabel":{"editor":null},"e164":{"editor":null}', b, '853 barLabel property', n=1)
    if b == 'Phone':
        t = rep(t, '<dc-import name="Otp" trayUp="{{trayUp}}" section="{{otpSection}}" lang=', '<dc-import name="Otp" trayUp="{{trayUp}}" section="{{otpSection}}" barLabel="{{barTitle}}" lang=', b, '853 the code screen gets the flow name', n=1)
        # 24: one red line, the help in grey
        t = rep(t, "svHint: 'Salvadoran mobile numbers have 8 digits and start with 6 or 7.\\n\\nFrom another country?\\n\\nTap +503 to change the country code.',",
                "svHint: 'Salvadoran mobile numbers have 8 digits and start with 6 or 7.', svHelp: 'Another country? Tap +503 to change the country code.',", b, '853 phone error and help, English', n=1)
        t = rep(t, "svHint: 'Los números de celular de El Salvador tienen 8 dígitos y empiezan con 6 o 7.\\n\\n¿Eres de otro país?\\n\\nToca +503 para cambiar el código de país.',",
                "svHint: 'Los números de celular de El Salvador tienen 8 dígitos y empiezan con 6 o 7.', svHelp: '¿Otro país? Toca +503 para cambiar el código de país.',", b, '853 phone error and help, Spanish', n=1)
        t = rep(t, '<p role="alert" style="margin: 10px 2px 0; font-size: 13px; line-height: 1.4; color: #B3261E; white-space: pre-line">{{errorText}}</p>\n</sc-if>\n',
                '<p role="alert" style="margin: 10px 2px 0; font-size: 13px; line-height: 1.4; color: #B3261E; white-space: pre-line; text-wrap: balance">{{errorText}}</p>\n</sc-if>\n'
                '<!-- Build 853: the help that belongs to the Salvadoran-number error, in grey: it is not an error. Until build 852 it was two more red paragraphs. -->\n'
                '<sc-if value="{{showSvHelp}}" hint-placeholder-val="{{ false }}">\n<p style="margin: 6px 2px 0; font-size: 13px; line-height: 1.4; color: #5C6279">{{t.svHelp}}</p>\n</sc-if>\n', b, '853 phone help in grey', n=1)
        t = rep(t, "      showError: !!error,", "      showError: !!error, showSvHelp: error === 'sv',", b, '853 showSvHelp', n=1)
        t = rep(t, "+503 by default; + or 00 typed at the start moves to the country code', ",
                "+503 by default; + or 00 typed at the start moves to the country code\\nA number that cannot be a Salvadoran mobile (a first digit other than 6 or 7, or a ninth digit) turns the field red with one error line; a grey line under it says how to change the country code', ", b, '853 Rule note, English', n=1)
        t = rep(t, "+503 por defecto; + o 00 al inicio pasa al código de país') },",
                "+503 por defecto; + o 00 al inicio pasa al código de país\\nUn número que no puede ser un celular salvadoreño (primer dígito distinto de 6 o 7, o un noveno dígito) pone el campo en rojo con una línea de error; una línea gris debajo dice cómo cambiar el código de país') },", b, '853 Rule note, Spanish', n=1)
    if b == 'PinNew':   # 17
        t = rep(t, "      back: function () { if (hasBack) self.props.back(); },",
                "      // Back (build 853). On the confirmation: to the first entry, emptied, so a slip in the first entry can be fixed. On the first entry: out of the screen. Not while the PIN is being saved.\n"
                "      back: function () { if (locked) return; if (s.stage === 'confirm') { self.setState({ stage: 'new', first: '', digits: '', msg: '' }); return; } if (hasBack) self.props.back(); },", b, '853 Back on the confirmation returns to the first entry', n=1)
        t = rep(t, "Confirmation: must equal the first entry; a mismatch clears this entry only', ",
                "Confirmation: must equal the first entry; a mismatch clears this entry only\\nBack on the confirmation returns to the first entry, emptied, and both are typed again', ", b, '853 Rule note, English', n=1)
        t = rep(t, "Confirmación: debe ser igual a la primera; si no coincide, se borra solo esta entrada') },",
                "Confirmación: debe ser igual a la primera; si no coincide, se borra solo esta entrada\\nAtrás en la confirmación vuelve a la primera entrada, vacía, y se escriben las dos de nuevo') },", b, '853 Rule note, Spanish', n=1)
        for a, z in (("mismatchCreate: 'The PINs don’t match. Enter your PIN again.'", "mismatchCreate: 'The PINs don’t match. Enter your PIN again, or tap Back to start over.'"),
                     ("mismatch: 'The PINs don’t match. Enter your new PIN again.'", "mismatch: 'The PINs don’t match. Enter your new PIN again, or tap Back to start over.'"),
                     ("mismatchCreate: 'Los PIN no coinciden. Ingresa tu PIN otra vez.'", "mismatchCreate: 'Los PIN no coinciden. Ingresa tu PIN otra vez, o toca Atrás para empezar de nuevo.'"),
                     ("mismatch: 'Los PIN no coinciden. Ingresa tu PIN nuevo otra vez.'", "mismatch: 'Los PIN no coinciden. Ingresa tu PIN nuevo otra vez, o toca Atrás para empezar de nuevo.'")):
            t = rep(t, a, z, b, '853 the mismatch message says how to start over', n=1)
        t = rep(t, "      { k: L('Back', 'Atrás'), v: create ? L('ID details', 'Datos del documento') : ",
                "      { k: L('Back', 'Atrás'), v: s.stage === 'confirm' ? L('The first entry, emptied', 'La primera entrada, vacía') : create ? L('ID details', 'Datos del documento') : ", b, '853 Back note', n=1)
    if b == 'Outcome':   # 26, 27
        t = rep(t, "  en: { bar: 'Submitting Application', barOk: 'Congratulations',", "  en: { bar: 'Submitting Application', barOk: 'Congratulations', barRev: 'Your Application',", b, '853 bar under review, English', n=1)
        t = rep(t, "  es: { bar: 'Enviando solicitud', barOk: 'Felicidades',", "  es: { bar: 'Enviando solicitud', barOk: 'Felicidades', barRev: 'Tu solicitud',", b, '853 bar under review, Spanish', n=1)
        t = rep(t, "      barTitle: isResult && res === 'approved' ? T.barOk : T.bar,",
                "      // Submitting Application while the request is out; then Congratulations, or Your Application when it goes to review (build 853, the bar of L14).\n"
                "      barTitle: isResult ? (res === 'approved' ? T.barOk : T.barRev) : T.bar,", b, '853 the bar follows the result', n=1)
        t = rep(t, "revBody: 'We will let you know in the app and by SMS when we are done.',", "revBody: 'We will let you know in the app and by SMS when we are done.', revHelp: '%s'," % HELP_853[0], b, '853 line before the numbers, English', n=1)
        t = rep(t, "revBody: 'Te avisaremos en la app y por SMS cuando terminemos.',", "revBody: 'Te avisaremos en la app y por SMS cuando terminemos.', revHelp: '%s'," % HELP_853[1], b, '853 line before the numbers, Spanish', n=1)
        t = rep(t, P14 % '{{t.revBody}}', P14 % '{{t.revBody}}' + '<!-- Build 853: says why the numbers follow, as the declined screen does. -->\n' + P14 % '{{t.revHelp}}', b, '853 line before the numbers', n=1)
    if b == 'ReviewStatus':   # 27
        t = rep(t, "pendBody: 'We will let you know in the app and by SMS when we are done.',", "pendBody: 'We will let you know in the app and by SMS when we are done.', pendHelp: '%s'," % HELP_853[0], b, '853 line before the numbers, English', n=1)
        t = rep(t, "pendBody: 'Te avisaremos en la app y por SMS cuando terminemos.',", "pendBody: 'Te avisaremos en la app y por SMS cuando terminemos.', pendHelp: '%s'," % HELP_853[1], b, '853 line before the numbers, Spanish', n=1)
        t = rep(t, P14 % '{{body}}', P14 % '{{body}}' + '<!-- Build 853, under review only: says why the numbers follow. The declined body already does. -->\n'
                '<sc-if value="{{isPend}}" hint-placeholder-val="{{ true }}">\n' + P14 % '{{t.pendHelp}}' + '</sc-if>\n', b, '853 line before the numbers', n=1)
    if b == 'Pep':   # 28
        t = rep(t, "// Rank 0: name, alias or a word in the name starts with the query. Rank 1: contains it. Alphabetical within each rank, in the current language. Nothing pinned.\nfunction searchCountries(query, lang) {",
                "// Rank 0: name, alias or a word in the name starts with the query. Rank 1: contains it. Alphabetical within each rank, in the current language.\n"
                "// No search text (build 853): El Salvador first, then alphabetical, as Contact and address pins United States. A search pins nothing.\n"
                "var PINNED = \"El Salvador\";\nfunction searchCountries(query, lang) {", b, '853 PINNED', n=1)
        t = rep(t, "  if (!q) return all.slice();", "  if (!q) return [PINNED].concat(all.filter(function (c) { return c !== PINNED; }));", b, '853 El Salvador first', n=1)
        t = rep(t, "border: 0; border-bottom: 1px solid #DFE2EC; background: transparent; padding: 0 4px; font-size: 16px; font-family: inherit; font-weight: {{r.weight}};",
                "border: 0; border-bottom: {{r.divider}}; background: transparent; padding: 0 4px; font-size: 16px; font-family: inherit; font-weight: {{r.weight}};", b, '853 the pinned row has the heavier divider', n=1)
        t = rep(t, "results: results.map(function (c) { var sel = c === s.country; return { name: nameOf(c, lang), selected: sel, weight: sel ? 700 : 400, pick:",
                "results: results.map(function (c, i) { var sel = c === s.country; var pinnedRow = !s.query.trim() && i === 0; return { name: nameOf(c, lang), selected: sel, weight: sel ? 700 : 400, divider: pinnedRow ? '2px solid #C9CDDB' : '1px solid #DFE2EC', pick:", b, '853 divider binding', n=1)
        t = rep(t, "a field that opens a searchable sheet. Alphabetical, nothing pinned. -->", "a field that opens a searchable sheet. El Salvador first, then alphabetical (build 853). -->", b, '853 comment, field', n=1)
        t = rep(t, "<!-- Country picker sheet, as on Contact and address without the pinned United States row. -->", "<!-- Country picker sheet, as on Contact and address. The pinned first row here is El Salvador (build 853). -->", b, '853 comment, sheet', n=1)
        t = rep(t, "Country picker: nothing pinned', ", "Country picker: El Salvador pinned first, then alphabetical; search works in both languages', ", b, '853 note, English', n=1)
        t = rep(t, "Selector de país: sin países fijos') },", "Selector de país: El Salvador fijo al inicio, luego en orden alfabético; la búsqueda funciona en ambos idiomas') },", b, '853 note, Spanish', n=1)
    if b in ('Document', 'DocumentBusiness'):   # 3
        t = rep(t, "      dobBorder: v.dobError ? '#B3261E' : 'rgba(18,26,58,0.12)',",
                "      // Build 853: when no account matches, every field the match used is red, not only the first. The message does not say which one is wrong.\n"
                "      dobBorder: (v.dobError || v.noMatch) ? '#B3261E' : 'rgba(18,26,58,0.12)',", b, '853 no match: the date of birth turns red too', n=1)
        if b == 'DocumentBusiness':
            t = rep(t, "      duiBorder: v.duiError ? '#B3261E' : 'rgba(18,26,58,0.12)',", "      duiBorder: (v.duiError || v.noMatch) ? '#B3261E' : 'rgba(18,26,58,0.12)',", b, '853 no match: the DUI turns red too', n=1)
        t = rep(t, NOMATCH_ES_853[0], NOMATCH_ES_853[1], b, '853 the Spanish no-match message fits two lines', n=1)
        # 55: nobody under 18 can register, so the year list starts 18 years back
        t = rep(t, "var YEARS = []; for (var y = TODAY.getFullYear(); y >= TODAY.getFullYear() - 100; y--) YEARS.push(String(y));   // 100 years back; under 18 is rejected with a message, not hidden",
                "var YEARS = []; for (var y = TODAY.getFullYear() - MIN_AGE; y >= TODAY.getFullYear() - 100; y--) YEARS.push(String(y));   // From 18 years back to 100 years back (build 853): nobody under 18 can register, so the years that cannot pass are not offered. A date in the first year that is still under 18 gets its message.", b, '853 the year list starts 18 years back', n=1)
        t = rep(t, "Date of birth: a real date, 18 or older\\n", "Date of birth: a real date, 18 or older. The year list starts 18 years back, so only a date in that first year can still be under 18; it gets its message\\n", b, '853 Validation note, English', n=1)
        t = rep(t, "Fecha de nacimiento: fecha real, 18 años o más\\n", "Fecha de nacimiento: fecha real, 18 años o más. La lista de años empieza 18 años atrás, así que solo una fecha de ese primer año puede ser de alguien menor de 18; recibe su mensaje\\n", b, '853 Validation note, Spanish', n=1)
    return t

# ---- build 854: look and copy fixes from the UI audit of build 849 (Jeff, Dec 28, 2026, 4:37 to 4:48 PM ET) ----------------
# Audit items 31 to 36, 39 to 43, 47, 49 to 53 and 58 of claude/chivo-ui-audit-2026-12-27.md. No flow or rule changes.
BARLINK_854 = ('align-self: center; height: 44px; margin: 8px 0 -8px; padding: 0 14px; border: 0; background: transparent; font-size: 15px; font-weight: 600; '
               'color: #121A3A; text-decoration: underline; text-decoration-thickness: 1.5px; text-underline-offset: 3px; cursor: pointer')
# Space between field groups, px. 32 is what Contact, Address, Funds and PEP already had; the two ID forms stretched to 52 when they had room and squeezed back to 32.
# Tried on Dec 28: at 36 the Spanish company form (R5) scrolls by 10px; at 40 the company document form (R10) scrolls by 4px and R18 after Sí by 2px. At 32 nothing new scrolls.
GAP_854 = 32
TYPED_854 = {'Address': 3, 'Contact': 2, 'Document': 5, 'DocumentBusiness': 4, 'FundsBusiness': 4, 'FundsPersonal': 11, 'Pep': 3, 'Phone': 1, 'Profile': 1}
PEP_DEF_854 = {
    'en': ('A Politically Exposed Person (PEP) is someone who holds or has held a prominent public role in El Salvador or another country, for example:',
           ['President', 'Minister', 'Member of the Legislative Assembly', 'Mayor or council member', 'Judge or magistrate', 'Attorney General', 'Ambassador',
            'Head of an autonomous institution or state-owned company', 'Political party leader', 'General of the Armed Forces or Director of the PNC'],
           'A person remains a PEP for 5 years after leaving the role.'),
    'es': ('Una Persona Expuesta Políticamente (PEP) es quien ocupa o ha ocupado un cargo público destacado en El Salvador u otro país, por ejemplo:',
           ['Presidente', 'Ministro', 'Diputado de la Asamblea Legislativa', 'Alcalde o concejal', 'Juez o magistrado', 'Fiscal General', 'Embajador',
            'Titular de una institución autónoma o empresa estatal', 'Dirigente de partido político', 'General de la Fuerza Armada o Director de la PNC'],
           'Una persona sigue siendo PEP durante 5 años después de dejar el cargo.'),
}

def audit_look_854(t, b):
    # 31: one gold. Buttons, the progress bar, the focus ring and the selection ring take the gold of the illustrations and of the brand guide (#F9AE00).
    # The disabled main button is the same 35% tint of it on white.
    t = rep(t, '#F7AD29', '#F9AE00', b, '854 one gold')
    t = rep(t, '#FCE2B4', '#FDE3A6', b, '854 disabled button, tint of the one gold')

    # 35: typed and chosen text is 18px in every field (it was 20, 18, 17 and 16)
    if b in TYPED_854:
        cnt = [0]
        def fix(m):
            tag = m.group(0)
            if 'type="checkbox"' in tag or 'type="radio"' in tag: return tag
            new = re.sub(r'font-size: (?:16|17|20)px', 'font-size: 18px', tag)
            if new != tag: cnt[0] += 1
            return new
        t = re.sub(r'<(?:input|select|textarea)\b[^>]*>', fix, t)
        if cnt[0] != TYPED_854[b]: raise SystemExit('%s: expected %d fields to take 18px, changed %d' % (b, TYPED_854[b], cnt[0]))
        note(b, '854 typed text 18px', cnt[0])
    if b in ('Contact', 'Pep'):
        t = rep(t, 'padding: 0 16px; font-size: 16px; font-family: inherit; color: {{countryColor}}', 'padding: 0 16px; font-size: 18px; font-family: inherit; color: {{countryColor}}', b, '854 country field 18px', n=1)

    # 36: one space between field groups, GAP_854 (5 less after an intro paragraph, the forms' own rule there). The space is fixed: it no longer stretches or squeezes.
    G = GAP_854
    if G != 32:   # Contact, Address, Funds and PEP already sit at 32
        if b in ('Contact', 'Address', 'FundsPersonal', 'FundsBusiness', 'Pep'):
            t = rep(t, 'padding: 35px 20px 12px; display: flex; flex-direction: column; gap: 32px', 'padding: 35px 20px 12px; display: flex; flex-direction: column; gap: %dpx' % G, b, '854 space between field groups', n=1)
        if b in ('Address', 'FundsBusiness'):
            t = rep(t, 'margin: -18px 0 -5px;', 'margin: -%dpx 0 -5px;' % (G - 14), b, '854 intro keeps its 14px under the title', n=1)
        if b == 'FundsPersonal':
            t = rep(t, '<div style="margin-top: -16px; display: flex; flex-direction: column; gap: 8px">', '<div style="margin-top: -%dpx; display: flex; flex-direction: column; gap: 8px">' % (G - 16), b, '854 Other field keeps its 16px', n=3)
        if b == 'FundsBusiness':
            t = rep(t, '<div style="margin-top: -16px; display: flex; flex-direction: column; gap: 8px">', '<div style="margin-top: -%dpx; display: flex; flex-direction: column; gap: 8px">' % (G - 16), b, '854 Other field keeps its 16px', n=1)
        if b == 'Pep':
            t = rep(t, '<div role="note" style="margin: -14px 0 8px;', '<div role="note" style="margin: -%dpx 0 8px;' % (G - 18), b, '854 definition keeps its place', n=1)
            t = rep(t, '<div style="margin-top: -18px; display: flex; flex-direction: column; gap: 12px">', '<div style="margin-top: -%dpx; display: flex; flex-direction: column; gap: 12px">' % (G - 14), b, '854 first question keeps its 14px', n=1)
    if b in ('Document', 'DocumentBusiness'):
        # 36, 43: the spacers no longer stretch and squeeze, so nothing moves when a message appears
        first = '<div data-air aria-hidden="true" style="flex: 1 0 27px; max-height: 47px"></div>' if b == 'Document' else '<div data-air aria-hidden="true" style="flex: 1 1 27px; min-height: 18px; max-height: 47px"></div>'
        t = rep(t, first, '<div data-air aria-hidden="true" style="flex: none; height: %dpx"></div>' % (G - 5), b, '854 space after the intro', n=1)
        t = rep(t, '<div data-air aria-hidden="true" style="flex: 1 0 32px; max-height: 52px"></div>', '<div data-air aria-hidden="true" style="flex: none; height: %dpx"></div>' % G, b, '854 space between field groups', n=2)
        # 34: three equal date fields; room for the month
        t = rep(t, 'padding: 0 30px 0 16px; font-size: 18px;', 'padding: 0 26px 0 14px; font-size: 18px;', b, '854 date fields, room for the month', n=3)
        t = rep(t, 'style="position: absolute; right: 14px; top: 24px; pointer-events: none"', 'style="position: absolute; right: 12px; top: 24px; pointer-events: none"', b, '854 date field chevrons', n=3)
        if b == 'DocumentBusiness':
            t = rep(t, '<div style="position: relative; flex: 1.2 1 0; min-width: 0">', '<div style="position: relative; flex: 1 1 0; min-width: 0">', b, '854 month field, equal width', n=1)
            t = rep(t, '<div style="position: relative; flex: 1.25 1 0; min-width: 0">', '<div style="position: relative; flex: 1 1 0; min-width: 0">', b, '854 year field, equal width', n=1)
        # 51: the month shows its number, as the document prints it, then its short name; the day has two digits
        t = rep(t, "months: T.months.map(function (label, i) { return { v: String(i + 1), label: label }; }),",
                "months: T.months.map(function (label, i) { return { v: String(i + 1), label: ('0' + (i + 1)).slice(-2) + ' ' + label }; }),   // build 854: 05 May, the number as the document prints it", b, '854 months with their number', n=1)
        t = rep(t, '<option value="{{d}}">{{d}}</option>', '<option value="{{d.v}}">{{d.label}}</option>', b, '854 day option', n=1)
        t = rep(t, "      days: DAYS,\n", "      days: DAYS.map(function (d) { return { v: d, label: ('0' + d).slice(-2) }; }),\n", b, '854 days with two digits', n=1)
    if b == 'Document':
        # 53: ID is not a Spanish noun
        t = rep(t, 'Este ID ya está en uso', 'Este documento ya está en uso', b, '854 Spanish: documento, not ID', n=2)

    # 33: a field with an error turns red on Source and Use of Funds too, and its help stays under the message
    if b in ('FundsPersonal', 'FundsBusiness'):
        t = rep(t, "        v[k + 'NoErr'] = !v[k + 'Err'];\n",
                "        v[k + 'NoErr'] = !v[k + 'Err'];\n        v[k + 'Border'] = v[k + 'Err'] ? '#B3261E' : 'rgba(18,26,58,0.10)';   // build 854: an error turns the field red, as on the other forms\n", b, '854 border follows the error', n=1)
        t = rep(t, "!touched[f.campo + '_otro'] && !s[f.campo + '_otro'].trim();\n",
                "!touched[f.campo + '_otro'] && !s[f.campo + '_otro'].trim();\n        v[k + 'OtroBorder'] = v[k + 'OtroErr'] ? '#B3261E' : 'rgba(18,26,58,0.10)';\n", b, '854 border of Other follows the error', n=1)
        cnt = [0]
        def red(m):
            tag = m.group(0)
            k = re.sub(r'_([a-z])', lambda x: x.group(1).upper(), m.group(1))
            if ('{{%sErr}}' % k) not in t: return tag
            if tag.count('border: 1px solid rgba(18,26,58,0.10);') != 1: raise SystemExit('%s: field %s has no plain border to bind' % (b, m.group(1)))
            cnt[0] += 1
            return tag.replace('border: 1px solid rgba(18,26,58,0.10);', 'border: 1px solid {{%sBorder}};' % k).replace(' id="%s"' % m.group(1), ' id="%s" aria-invalid="{{%sErr}}"' % (m.group(1), k), 1)
        t = re.sub(r'<(?:input|select)\b[^>]*\bid="([a-z_]+)"[^>]*>', red, t)
        want = {'FundsPersonal': 11, 'FundsBusiness': 4}[b]
        if cnt[0] != want: raise SystemExit('%s: expected %d fields with an error border, bound %d' % (b, want, cnt[0]))
        note(b, '854 error border on each field', cnt[0])
        t, c = re.subn(r'<sc-if value="\{\{\w+NoErr\}\}" hint-placeholder-val="\{\{ true \}\}">\n(<p style="margin: 0; font-size: 13px; line-height: 1\.45; color: #5C6279">\{\{t\.\w+\}\}</p>)\n</sc-if>', r'\1', t)
        want = {'FundsPersonal': 5, 'FundsBusiness': 3}[b]
        if c != want: raise SystemExit('%s: expected %d help lines to stay under the message, found %d' % (b, want, c))
        note(b, '854 help stays under the message', c)

    # 58: the PEP definition as a short list, at 14px
    if b == 'Pep':
        t = rep(t, '<p style="margin: 0; font-size: 13px; line-height: 1.5">{{t.definition}}</p>',
                '<div style="min-width: 0; font-size: 14px; line-height: 20px">\n<p style="margin: 0">{{t.defIntro}}</p>\n<ul style="margin: 8px 0; padding: 0 0 0 18px">\n'
                '<sc-for list="{{defItems}}" as="it" hint-placeholder-count="10"><li style="margin: 0; padding: 2px 0">{{it}}</li></sc-for>\n</ul>\n<p style="margin: 0">{{t.defOutro}}</p>\n</div>', b, '854 definition as a list', n=1)
        for lang in ('en', 'es'):
            intro, items, outro = PEP_DEF_854[lang]
            old = re.search(r"    definition: '[^'\n]*',\n", t)
            if not old: raise SystemExit('Pep: definition string not found (%s)' % lang)
            new = "    defIntro: '%s',\n    defItems: [%s],\n    defOutro: '%s',\n" % (intro, ', '.join("'%s'" % i for i in items), outro)
            t = t[:old.start()] + new + t[old.end():]
        if "definition: '" in t: raise SystemExit('Pep: a definition string is left')
        note(b, '854 definition strings split into intro, items and closing line', 2)
        t = rx(t, r"(\n      toggleInfo: )", r"\n      defItems: T.defItems,\1", b, '854 definition items bound', n=1)

    # 52: the Spanish title of Number updated breaks after celular
    if b == 'PhoneChangeResult':
        t = rep(t, "okH2: 'Tu número de celular se actualizó'", "okH2: 'Tu\\u00a0número\\u00a0de\\u00a0celular se\\u00a0actualizó'", b, '854 Spanish title breaks after celular', n=1)

    # 47: success text and the success state of the code and PIN boxes take the green of Verified (6.5:1 on white; it was 2.5:1)
    if b in ('Otp', 'PinEnter', 'PinNew', 'Unlock'):
        t = rep(t, "var GREEN = '#11BB6F';", "var GREEN = '#1B6B45';   // build 854: the green of Verified, 6.5:1 on white (was #11BB6F, 2.5:1)", b, '854 success green', n=1)
    if b == 'Otp':
        t = rep(t, 'color: #11BB6F">{{t.confirmed}}', 'color: #1B6B45">{{t.confirmed}}', b, '854 Code confirmed green', n=1)
        # 41: one left edge. The boxes span the panel; the status line, Resend and the resend note start at 20 like the text above.
        t = rep(t, '<label for="otp" style="align-self: center; margin-top: 16px;', '<label for="otp" style="align-self: stretch; margin-top: 16px;', b, '854 code boxes span the panel', n=1)
        t = rep(t, '<span style="width: 46px; height: 56px; box-sizing: border-box; border-radius: 12px; background: #EDEEF4; border: 2px solid {{b', '<span style="flex: 1 1 0; min-width: 0; height: 56px; box-sizing: border-box; border-radius: 12px; background: #EDEEF4; border: 2px solid {{b', b, '854 code box width', n=6)
        t = rep(t, '<div style="min-height: 18px; margin: 6px 30px 0; font-size: 13px; line-height: 18px">', '<div style="min-height: 18px; margin: 6px 0 0; font-size: 13px; line-height: 18px">', b, '854 status line at the left edge', n=1)
        t = rep(t, '<div style="display: flex; justify-content: space-between; align-items: center; margin: 2px 18px 0">', '<div style="display: flex; justify-content: space-between; align-items: center; margin: 2px 0 0">', b, '854 Resend row at the left edge', n=1)
        t = rep(t, 'style="height: 44px; border: 0; background: transparent; padding: 0 12px; font-family: inherit; font-size: 15px;', 'style="height: 44px; border: 0; background: transparent; padding: 0; font-family: inherit; font-size: 15px;', b, '854 Resend at the left edge', n=1)
        t = rep(t, '<a href="Phone.dc.html" style="height: 44px; padding: 0 12px;', '<a href="Phone.dc.html" style="height: 44px; padding: 0;', b, '854 Edit link at the right edge', n=1)
        t = rep(t, '<div style="height: 18px; margin: -9px 30px 0; font-size: 13px; line-height: 18px">', '<div style="height: 18px; margin: -9px 0 0; font-size: 13px; line-height: 18px">', b, '854 resend note at the left edge', n=1)

    # 40: Next on Log In and Reset Your PIN (L2, P1) sits where the first button of every button-and-link screen sits (720), with the link in the bar's place
    if b == 'Phone':
        t = rep(t, '<button type="button" onClick="{{changedTap}}" style="height: 44px; margin-top: 40px; border: 0; background: transparent; padding: 0 14px; text-align: center;',
                '<button type="button" onClick="{{changedTap}}" data-bar-link style="align-self: center; height: 44px; margin: 8px 0 -8px; border: 0; background: transparent; padding: 0 14px; text-align: center;', b, '854 Changed Your Number? in the bar link place', n=1)

    # 32: a way out that sits beside a main button is an underlined link, on screens as in trays
    if b == 'BiometricOffer':
        t = rx(t, r'<button type="button" onClick="\{\{decline\}\}" style="[^"]*">\{\{t\.notNow\}\}</button>', '<button type="button" onClick="{{decline}}" data-bar-link style="' + BARLINK_854 + '">{{t.notNow}}</button>', b, '854 Not Now is a link', n=1)
    if b == 'PhoneChange':
        t = rx(t, r'<button type="button" onClick="\{\{back\}\}" style="[^"]*">\{\{t\.cancel\}\}</button>', '<button type="button" onClick="{{back}}" data-bar-link style="' + BARLINK_854 + '">{{t.cancel}}</button>', b, '854 Cancel is a link', n=1)
    if b == 'Netki':
        t = rx(t, r'<button type="button" onClick="\{\{outExit\}\}" style="[^"]*">\{\{t\.exit\}\}</button>', '<button type="button" onClick="{{outExit}}" data-bar-link style="' + BARLINK_854 + '">{{t.exit}}</button>', b, '854 Exit is a link', n=1)
    if b == 'Verifying':
        t = rx(t, r'<button type="button" onClick="\{\{expExit\}\}" style="[^"]*">\{\{expExitLabel\}\}</button>', '<button type="button" onClick="{{expExit}}" data-bar-link style="' + BARLINK_854.replace('margin: 8px 0 -8px', 'margin: 8px 0 12px') + '">{{expExitLabel}}</button>', b, '854 Exit for Now is a link', n=1)
        t = rep(t, "      expGap: rec ? '20px' : '12px',", "      expGap: rec ? '20px' : '0px',   // build 854: the way out under it is a link, 8px below", b, '854 gap under the main button', n=1)
    if b == 'Main':
        t = rx(t, r'<button type="button" onClick="\{\{doLogout\}\}" style="[^"]*">\{\{duLogout\}\}</button>', '<button type="button" onClick="{{doLogout}}" data-bar-link style="' + BARLINK_854 + '">{{duLogout}}</button>', b, '854 Log Out on Updated Terms is a link', n=1)
        # 49: the language buttons are 44px tall to the finger and look as before (46 x 38)
        for code, name, lang in (('Es', 'Español', 'es'), ('En', 'English', 'en')):
            lo = code.lower()
            t = rep(t, '<button type="button" aria-label="%s" lang="%s" aria-pressed="{{%sPressed}}" onClick="{{pick%s}}" style="width: 46px; height: 38px; padding: 0; border: 0; border-radius: 9px; background: {{%sBg}}; color: {{%sColor}}; font-size: 13px; font-weight: 600; letter-spacing: 0.06em; cursor: pointer">%s</button>' % (name, lang, lo, code, lo, lo, code.upper()),
                    '<button type="button" aria-label="%s" lang="%s" aria-pressed="{{%sPressed}}" onClick="{{pick%s}}" style="width: 46px; height: 44px; margin: -3px 0; padding: 0; border: 0; background: transparent; display: flex; align-items: center; justify-content: center; cursor: pointer"><span style="width: 46px; height: 38px; box-sizing: border-box; border-radius: 9px; background: {{%sBg}}; color: {{%sColor}}; font-size: 13px; font-weight: 600; letter-spacing: 0.06em; display: flex; align-items: center; justify-content: center">%s</span></button>' % (name, lang, lo, code, lo, lo, code.upper()),
                    b, '854 language button %s, 44px to the finger' % code.upper(), n=1)

    # 49: Edit on Profile is 44px wide to the finger
    if b == 'Profile':
        t = rep(t, '<button type="button" onClick="{{startEdit}}" style="height: 44px; padding: 0; border: 0;', '<button type="button" onClick="{{startEdit}}" style="height: 44px; min-width: 44px; margin: 0 -9px; padding: 0 9px; border: 0;', b, '854 Edit, 44px to the finger', n=1)
    # 50: inactive tab labels and icons take the muted text grey (6:1 on white; it was 2.8:1)
    if b in ('Profile', 'Home'):
        t = rep(t, 'color: #9A98A8; font-size: 12px; font-weight: 400;', 'color: #5C6279; font-size: 12px; font-weight: 400;', b, '854 inactive tab label', n=2)
        t = rep(t, 'stroke="#9A98A8"', 'stroke="#5C6279"', b, '854 inactive tab icon', n=2)

    # 39, 42: Unlock. The keypad sits where it sits on every PIN screen (first key at 542): Not you? Log Out moves from under the keypad to the account row.
    # Use Face ID is a link like Forgot Your PIN? beside it, not a small outlined button.
    if b == 'Unlock':
        t = rep(t, '<div style="display: flex; align-items: center; gap: 12px; margin-bottom: 16px; max-width: 240px">', '<div style="display: flex; align-items: center; gap: 12px; margin-bottom: 16px">', b, '854 account row spans the panel', n=1)
        t = rep(t, '<div style="min-width: 0; display: flex; flex-direction: column; gap: 2px"><span style="font-size: 16px; line-height: 20px; font-weight: 600; overflow: hidden; text-overflow: ellipsis; white-space: nowrap">{{name}}</span><span style="font-size: 13px; line-height: 16px; color: #5C6279">{{phoneLine}}</span></div>\n</div>',
                '<div style="flex: 1; min-width: 0; display: flex; flex-direction: column; gap: 2px"><span style="font-size: 16px; line-height: 20px; font-weight: 600; overflow: hidden; text-overflow: ellipsis; white-space: nowrap">{{name}}</span><span style="font-size: 13px; line-height: 16px; color: #5C6279">{{phoneLine}}</span></div>\n'
                '<!-- Not you? (known device only): the way out on a shared or handed-down phone, beside the name it is about (build 854; it sat under the keypad, which pushed the keypad 48px up). Logging out forgets the device, so the next log in asks for the phone number and the SMS code. The link is 44px tall to the finger: it reaches up over the words Not you? -->\n'
                '<div style="flex: none; display: flex; flex-direction: column; align-items: flex-end">\n<span style="font-size: 13px; line-height: 20px; color: #5C6279">{{t.notYou}}</span>\n'
                '<button type="button" onClick="{{logout}}" style="height: 44px; min-width: 44px; margin: -24px 0 -2px; padding: 24px 0 0; border: 0; background: transparent; color: {{navy}}; font-size: 15px; line-height: 20px; font-weight: 600; text-align: right; text-decoration: underline; text-underline-offset: 3px; cursor: pointer">{{t.logout}}</button>\n</div>\n</div>', b, '854 Not you? Log Out beside the name', n=1)
        t = rx(t, r'\n<!-- Not you\? \(known device only\): the way out on a shared or handed-down phone\. Logging out forgets the device, so the next log in asks for the phone number and the SMS code\. -->\n<sc-if value="\{\{showWho\}\}" hint-placeholder-val="\{\{ true \}\}">\n<div style="display: flex; align-items: center; justify-content: center; gap: 6px; height: 44px; margin-top: 4px; font-size: 14px; color: #5C6279">\n<span>\{\{t\.notYou\}\}</span>\n<button type="button" onClick="\{\{logout\}\}" style="[^"]*">\{\{t\.logout\}\}</button>\n</div>\n</sc-if>', '', b, '854 Log Out no longer under the keypad', n=1)
        t = rx(t, r'<button type="button" onClick="\{\{startBio\}\}" style="[^"]*">\{\{bioButton\}\}</button>', '<button type="button" onClick="{{startBio}}" style="height: 44px; padding: 0; border: 0; background: transparent; color: {{navy}}; font-size: 15px; font-weight: 600; text-decoration: underline; text-underline-offset: 3px; cursor: pointer">{{bioButton}}</button>', b, '854 Use Face ID is a link', n=1)
    return t


# ---- build 855: the General illustration is the izote flower ----------------------------------------------------------------
ILLUS_IZOTE = '6bcb523a0357f3a4870eb81b43f9b316'  # izote_illus_alpha_tight@3x.png, 1074 x 1000 (358 x 333 at 3x), transparent; uploaded to the master Dec 29, 2026
def izote_855(t, b):
    """Jeff, Dec 29, 2026: "lets replace the fisherman with the national flower." R18 and L15. Same slot; the height limit goes from 320 to 333px, the drawing's own height."""
    if b in ('Pep', 'Main'):
        t = rep(t, '/_blob/' + ILLUS_FISHERMAN + '" alt="" aria-hidden="true" data-illus="fisherman" style="display: block; width: 100%; max-width: 358px; height: 100%; max-height: 320px;',
                '/_blob/' + ILLUS_IZOTE + '" alt="" aria-hidden="true" data-illus="izote" style="display: block; width: 100%; max-width: 358px; height: 100%; max-height: 333px;', b, '855 izote', n=1)
    return t

# ---- build 857: true mirrors under the izote and the torogoz --------------------------------------------------------------------
ILLUS_IZOTE_857 = '73f25fbb5bd66a849c7d2b260cf9bf3d'  # izote_mirror_illus_alpha_tight@3x.png, transparent; uploaded to the master Dec 29, 2026
ILLUS_SUBMITTING_857 = '6d28eb9ef10b440bbcbd095072dc6d22'  # submitting_mirror_illus_alpha_tight@3x.png, transparent; uploaded to the master Dec 29, 2026
def true_mirrors_857(t, b):
    """Jeff, Dec 29, 2026, on the drawings before the sun: "reflections on each picture are incorrect"; then, on the izote and the bird: "put the fixed
    versions for both into the prototype". The reflections were squeezed to 55 percent; they are true mirrors now, so both drawings are a little taller."""
    if b in ('Pep', 'Main'):
        t = rep(t, ILLUS_IZOTE + '" alt="" aria-hidden="true" data-illus="izote" style="display: block; width: 100%; max-width: 358px; height: 100%; max-height: 333px;',
                ILLUS_IZOTE_857 + '" alt="" aria-hidden="true" data-illus="izote" style="display: block; width: 100%; max-width: 358px; height: 100%; max-height: 333px;', b, '857 izote', n=1)
    if b == 'Outcome':
        t = rep(t, ILLUS_SUBMITTING + '" alt="" aria-hidden="true" data-illus="submitting" style="display: block; width: 100%; max-width: 350px; height: 100%; max-height: 337px;',
                ILLUS_SUBMITTING_857 + '" alt="" aria-hidden="true" data-illus="submitting" style="display: block; width: 100%; max-width: 350px; height: 100%; max-height: 377px;', b, '857 submitting', n=1)
    return t


# ---- build 876: the National Palace on Politically Exposed Person (R18) -----------------------------------------------------------
ILLUS_PALACE_876 = '323b964d9fc68488eca16bdda38702b3'  # centro_historico_illus_alpha_tight@3x.png, 1074 x 977 (358 x 326 at 3x), transparent; uploaded to the master Dec 31, 2026
def palace_pep_876(t, b):
    """Jeff, Dec 31, 2026: "Lets replace the PEP illustration with teh national palace." R18 only: the izote stays on We've Updated Our Terms (L15),
    which he did not name. Same slot and same rules (it shows while no answer is Yes, it shrinks with the room, a small phone hides it); the height
    limit goes from 333 to 326px, the drawing's own height. The post-KYC standalone shows the same drawing on Home while there are no transactions."""
    if b == 'Pep':
        t = rep(t, ILLUS_IZOTE_857 + '" alt="" aria-hidden="true" data-illus="izote" style="display: var(--il, block); width: 100%; max-width: 358px; height: 100%; max-height: 333px;',
                ILLUS_PALACE_876 + '" alt="" aria-hidden="true" data-illus="centro-historico" style="display: var(--il, block); width: 100%; max-width: 358px; height: 100%; max-height: 326px;', b, '876 palace', n=1)
    return t

# ---- build 856: the underline of Point of Sale on Welcome ------------------------------------------------------
# Jeff, Dec 27, 2026, on the one text link without an underline: "we should do it tomorrow"; Dec 29: "we should implment that."
# The underline only: the link's colour, size, weight and place stay. Its thickness is the font's own, as on the PIN screens' links,
# which matches the Medium letters; the 1.5px of the navy semibold links was rendered beside it and is too heavy for this text.
POS_856 = ('font-size: 14px; font-weight: 500; letter-spacing: 0.01em; text-shadow: 0 1px 0 rgba(0,0,0,0.2); cursor: pointer">%s</button>',
           'font-size: 14px; font-weight: 500; letter-spacing: 0.01em; text-shadow: 0 1px 0 rgba(0,0,0,0.2); text-decoration: underline; text-underline-offset: 3px; cursor: pointer">%s</button>')

def pos_underline_856(t, b):
    if b != 'Main': return t
    for label in ('Point of Sale', 'Punto de venta'):
        t = rep(t, POS_856[0] % label, POS_856[1] % label, b, '856 underline under %s on Welcome' % label, n=1)
    return t

# Build 858 (Jeff, Dec 29, 2026, 1:20 PM ET: "on the home page below or next to the chivo SA lets have the real version
# number of the app i.e. v4.00"). The footer line of Welcome ends with the app's version, on the same line. Next to, not
# below: the line sits 30px above the bottom edge (top 800 in the clean view), so a second line under it would end 3px
# above the iPhone's home indicator bar, and under the pill row when the test pills are on. Same text in both languages,
# same style, same place. In the app the number is the installed build's real version; v4.00 is the demo value (DEV row).
VERSION_858 = 'v4.00'
FOOTER_858 = ('letter-spacing: 0.02em; white-space: nowrap">CHIVO, S.A. de C.V.</p>',
              'letter-spacing: 0.02em; white-space: nowrap">CHIVO, S.A. de C.V. · ' + VERSION_858 + '</p>')
DEV_858 = ("      { k: L('Not built', 'No construido'), v: L('Point of Sale', 'Punto de venta') },\n",
           "      { k: L('App version', 'Versión de la app'), v: L('The footer line ends with the version of the installed app: “v” and the build’s version number (iOS CFBundleShortVersionString, Android versionName), read from the build, never typed in\\nDemo value: " + VERSION_858 + "', 'La línea al pie termina con la versión de la app instalada: “v” y el número de versión de la compilación (iOS CFBundleShortVersionString, Android versionName), leído de la compilación, nunca escrito a mano\\nValor de demostración: " + VERSION_858 + "') },\n"
           "      { k: L('Not built', 'No construido'), v: L('Point of Sale', 'Punto de venta') },\n")

def version_label_858(t, b):
    if b != 'Main': return t
    t = rep(t, FOOTER_858[0], FOOTER_858[1], b, '858 version number on the footer line of Welcome', n=1)
    t = rep(t, DEV_858[0], DEV_858[1], b, '858 DEV row on Welcome: app version', n=1)
    return t

# ---- build 859: Jeff's decisions of Dec 29, 2026 on the open items of the UI audit -----------------------------------------
# A field that opens a list sheet is drawn like a dropdown (grey gradient, the 14x9 chevron) and grows when its answer wraps.
LISTFIELD_859 = ('position: relative; width: 100%; min-height: 56px; box-sizing: border-box; display: flex; align-items: center; border-radius: 12px; border: 1px solid BORDER; '
                 'background: linear-gradient(180deg, #F3F4F8 0%, #DCDFEA 100%); box-shadow: 0 1px 0.5px rgba(16,39,95,0.25); padding: 12px 44px 12px 20px; font-size: 18px; line-height: 22px; '
                 'font-weight: 500; letter-spacing: 0.02em; font-family: inherit; color: COLOR; cursor: pointer; text-align: left')
# The dropdowns' chevron, inside the button: 19px and calc(50% - 4px) from the padding edge are the dropdown's 20px and 24px from the border edge of a 56px field.
CHEVRON_859 = ('<svg aria-hidden="true" width="14" height="9" viewBox="0 0 14 9" fill="none" stroke="#1B2757" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" '
               'style="position: absolute; right: 19px; top: calc(50% - 4px); pointer-events: none"><path d="M1 1l5.68 6.19L12.35 1"></path></svg>')
# The Yes / No control of the PEP questions (R18), key by key.
def radio_859(key, label):
    return ('<button type="button" role="radio" aria-checked="{{KEYIs}}" onClick="{{KEYPick}}" style="flex: 1; display: flex; align-items: center; justify-content: space-between; gap: 10px; box-sizing: border-box; '
            'height: 56px; padding: 0 18px; border-radius: 16px; background: #FFFFFF; border: {{KEYBorder}}; font-family: inherit; font-size: 16px; font-weight: 600; color: {{navy}}; cursor: pointer">'
            '<span>{{t.LABEL}}</span><span aria-hidden="true" style="width: 22px; height: 22px; flex: none; border-radius: 999px; border: 2px solid {{KEYDot}}; background: {{KEYFill}}"></span></button>').replace('KEY', key).replace('LABEL', label)
# The list sheet of the funds forms: the sheet of the country list (title, round close button, rows with a divider, the chosen row bold with a tick), without the search.
LISTSHEET_859 = '''<!-- Build 859: the list sheet. A question whose answers are longer than the field opens it in place of a standard dropdown. It is the sheet of the country list without the search: rows wrap to two lines, the chosen row is bold with a tick, a tap stores the answer and closes. -->
<sc-if value="{{listOpen}}" hint-placeholder-val="{{ false }}">
<div aria-hidden="true" style="position: absolute; inset: 0; background: rgba(12, 11, 48, 0.5)"></div>
<div role="dialog" aria-modal="true" aria-labelledby="listTitle" data-list-sheet style="position: absolute; left: 0; right: 0; bottom: 0; max-height: 720px; background: #FFFFFF; border-radius: 30px 30px 0 0; display: flex; flex-direction: column; padding: 27px 20px 0; box-sizing: border-box">
<div style="display: flex; align-items: flex-start; gap: 12px; margin-bottom: 8px">
<h2 id="listTitle" style="flex: 1; margin: 8px 0; font-size: 24px; line-height: 28px; font-weight: 600">{{listTitle}}</h2>
<button type="button" aria-label="{{t.close}}" onClick="{{closeList}}" style="width: 44px; height: 44px; flex: none; border-radius: 999px; border: 0; background: #EAECF5; display: flex; align-items: center; justify-content: center; cursor: pointer; padding: 0">
<svg aria-hidden="true" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="{{navy}}" stroke-width="2.4" stroke-linecap="round"><path d="M6 6l12 12"></path><path d="M18 6L6 18"></path></svg>
</button>
</div>
<div role="listbox" aria-labelledby="listTitle" style="flex: 1 1 auto; min-height: 0; overflow-y: auto; margin: 0 -20px; padding: 0 20px 24px">
<sc-for list="{{listRows}}" as="r" hint-placeholder-count="15">
<button type="button" role="option" aria-selected="{{r.selected}}" onClick="{{r.pick}}" style="width: 100%; min-height: 52px; box-sizing: border-box; display: flex; align-items: center; gap: 12px; border: 0; border-bottom: 1px solid #DFE2EC; background: transparent; padding: 10px 4px; font-size: 16px; line-height: 22px; font-family: inherit; font-weight: {{r.weight}}; color: {{navy}}; text-align: left; cursor: pointer">
<span style="flex: 1">{{r.label}}</span>
<sc-if value="{{r.selected}}" hint-placeholder-val="{{ false }}">
<svg aria-hidden="true" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="{{navy}}" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round" style="flex: none"><path d="M5 12.5l4.5 4.5L19 7.5"></path></svg>
</sc-if>
</button>
</sc-for>
</div>
</div>
</sc-if>
'''
# The questions of the funds forms whose answers do not fit the field on one line: id, bindings' stem, number of answers, the key of the question's label.
LISTS_859 = {'FundsPersonal': [('sector_trabajo', 'sectorTrabajo', 14, 'q_sector'), ('actividad_negocio', 'actividadNegocio', 15, 'q_negocio')],
             'FundsBusiness': [('actividad_negocio', 'actividadNegocio', 15, 'q_negocio')]}
LONG_ROW_859 = {
    'FundsPersonal': ('“What kind of work do you do?” and “What does your business do?” open a list sheet in place of a standard dropdown, because their answers are longer than the field',
                      '“¿Qué tipo de trabajo haces?” y “¿A qué se dedica tu negocio?” abren una hoja con la lista en lugar de un menú desplegable estándar, porque sus respuestas son más largas que el campo'),
    'FundsBusiness': ('“What does the company or organization do?” opens a list sheet in place of a standard dropdown, because its answers are longer than the field',
                      '“¿A qué se dedica la empresa u organización?” abre una hoja con la lista en lugar de un menú desplegable estándar, porque sus respuestas son más largas que el campo')}

def audit_decisions_859(t, b):
    """Jeff, Dec 29, 2026, on the items of the UI audit that were still open: 37 "agree.", 38 "agree", 44 "implement as recommended.", 57 "yes implmement", 29 "ok", 30 "agreed",
    L14 declined old account "Lets add them there." Navy: "Use the color that is currently everywhere in the ptotoype." (nothing to change)."""
    # 37: R7 asks "Do you currently live in El Salvador?" with Yes / No side by side, the control of R18, in place of a dropdown with two options. Yes stays selected when the screen opens.
    if b == 'Contact':
        old = ('<label for="residence" style="font-size: 16px; line-height: 24px; font-weight: 600; letter-spacing: 0.02em">{{t.residence}}</label>\n<div style="position: relative">\n'
               '<select id="residence" value="{{residence}}" onChange="{{onResidence}}" style="width: 100%; height: 56px; box-sizing: border-box; appearance: none; -webkit-appearance: none; border-radius: 12px; '
               'border: 1px solid rgba(18,26,58,0.10); background: linear-gradient(180deg, #F3F4F8 0%, #DCDFEA 100%); box-shadow: 0 1px 0.5px rgba(16,39,95,0.25); font-weight: 500; letter-spacing: 0.02em; '
               'padding: 0 44px 0 20px; font-size: 18px; font-family: inherit; color: {{navy}}; cursor: pointer">\n<option value="sv">{{t.optYes}}</option>\n<option value="abroad">{{t.optNo}}</option>\n</select>\n'
               '<svg aria-hidden="true" width="14" height="9" viewBox="0 0 14 9" fill="none" stroke="#1B2757" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" '
               'style="position: absolute; right: 20px; top: 24px; pointer-events: none"><path d="M1 1l5.68 6.19L12.35 1"></path></svg>\n</div>\n')
        new = ('<span id="residenceLabel" style="font-size: 16px; line-height: 24px; font-weight: 600; letter-spacing: 0.02em">{{t.residence}}</span>\n'
               '<!-- Build 859: Yes / No side by side, the control of the PEP questions (R18), in place of a dropdown with two options. Yes is selected when the screen opens. -->\n'
               '<div role="radiogroup" aria-labelledby="residenceLabel" style="display: flex; gap: 12px">\n' + radio_859('resYes', 'yes') + '\n' + radio_859('resNo', 'no') + '\n</div>\n')
        t = rep(t, old, new, b, '859 residence as Yes / No', n=1)
        t = rep(t, "onResidence: function (e) { self.setState({ residence: e.target.value }); },",
                "// Build 859: residence is asked with Yes / No side by side (the control of the PEP questions). 'sv' = Yes, 'abroad' = No.\n"
                "resYesIs: s.residence === 'sv' ? 'true' : 'false', resNoIs: s.residence === 'abroad' ? 'true' : 'false',\n"
                "resYesPick: function () { self.setState({ residence: 'sv' }); }, resNoPick: function () { self.setState({ residence: 'abroad' }); },\n"
                "resYesBorder: s.residence === 'sv' ? '2px solid ' + navy : '1px solid #E2DDD1', resNoBorder: s.residence === 'abroad' ? '2px solid ' + navy : '1px solid #E2DDD1',\n"
                "resYesDot: s.residence === 'sv' ? navy : '#C9C3B5', resNoDot: s.residence === 'abroad' ? navy : '#C9C3B5',\n"
                "resYesFill: s.residence === 'sv' ? navy : 'transparent', resNoFill: s.residence === 'abroad' ? navy : 'transparent',", b, '859 residence logic', n=1)
        t = rep(t, "optYes: 'Yes, I live in El Salvador', optNo: 'No, I live outside El Salvador', ", "yes: 'Yes', no: 'No', ", b, '859 Yes / No (EN)', n=1)
        t = rep(t, "optYes: 'Sí, vivo en El Salvador', optNo: 'No, vivo fuera de El Salvador', ", "yes: 'Sí', no: 'No', ", b, '859 Yes / No (ES)', n=1)
        t = rep(t, "v: L('Defaults to Yes. A user who lives abroad picks", "v: L('Asked with Yes / No side by side, the control of the PEP questions. Yes is selected when the screen opens. A user who lives abroad picks", b, '859 Residence note (EN)', n=1)
        t = rep(t, "'Sí por defecto. Quien vive en el exterior elige", "'Se pregunta con Sí / No lado a lado, el control de las preguntas PEP. Sí viene seleccionado al abrir la pantalla. Quien vive en el exterior elige", b, '859 Residence note (ES)', n=1)

    # 38: the country field (R7 living abroad, R18 after Yes) is drawn like the other dropdowns: grey gradient, soft edge, the dropdowns' chevron and weight. A long country name wraps and the field grows.
    if b in ('Contact', 'Pep'):
        t = rep(t, 'onClick="{{openPicker}}" style="width: 100%; height: 56px; box-sizing: border-box; display: flex; align-items: center; gap: 12px; border-radius: 14px; border: 1px solid rgba(18,26,58,0.10); background: #FFFFFF; '
                   'padding: 0 16px; font-size: 18px; font-family: inherit; color: {{countryColor}}; cursor: pointer; text-align: left">',
                'onClick="{{openPicker}}" data-list-field="country" style="' + LISTFIELD_859.replace('BORDER', 'rgba(18,26,58,0.10)').replace('COLOR', '{{countryColor}}') + '">', b, '859 country field drawn like a dropdown', n=1)
        t = rep(t, '<svg aria-hidden="true" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="{{navy}}" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M6 9l6 6 6-6"></path></svg>\n</button>',
                CHEVRON_859 + '\n</button>', b, '859 country field chevron', n=1)

    # 57: on R16 and R17 the questions whose answers are longer than the field open a list sheet (the country list's sheet, without the search). Rows wrap; the chosen answer wraps in the field.
    if b in LISTS_859:
        for fid, c, n, q in LISTS_859[b]:
            C = c[0].upper() + c[1:]
            old = ('<select id="ID" aria-invalid="{{STEMErr}}" value="{{STEM}}" onChange="{{onCAP}}" onBlur="{{onCAPBlur}}" style="width: 100%; height: 56px; box-sizing: border-box; appearance: none; -webkit-appearance: none; '
                   'border-radius: 12px; border: 1px solid {{STEMBorder}}; background: linear-gradient(180deg, #F3F4F8 0%, #DCDFEA 100%); padding: 0 44px 0 20px; font-size: 18px; font-weight: 500; letter-spacing: 0.02em; '
                   'color: {{STEMColor}}; cursor: pointer; box-shadow: 0 1px 0.5px rgba(16,39,95,0.25)">\n<option value="">{{t.phOpt}}</option>\n'
                   '<sc-for list="{{STEMOpts}}" as="o" hint-placeholder-count="COUNT"><option value="{{o.v}}">{{o.label}}</option></sc-for>\n</select>'
                   '<svg aria-hidden="true" width="14" height="9" viewBox="0 0 14 9" fill="none" stroke="#1B2757" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" '
                   'style="position: absolute; right: 20px; top: 24px; pointer-events: none"><path d="M1 1l5.68 6.19L12.35 1"></path></svg>')
            new = ('<button type="button" id="ID" data-list-field="ID" data-value="{{STEM}}" aria-haspopup="dialog" aria-labelledby="ID_label ID_value" onClick="{{openCAP}}" onBlur="{{onCAPBlur}}" style="'
                   + LISTFIELD_859.replace('BORDER', '{{STEMBorder}}').replace('COLOR', '{{STEMColor}}') + '"><span id="ID_value" style="flex: 1">{{STEMShown}}</span>' + CHEVRON_859 + '</button>')
            sub = lambda s: s.replace('ID', fid).replace('STEM', c).replace('CAP', C).replace('COUNT', str(n))
            t = rep(t, sub(old), sub(new), b, '859 list field ' + fid, n=1)
            t = rep(t, '<label for="%s" style=' % fid, '<label id="%s_label" for="%s" style=' % (fid, fid), b, '859 list field label ' + fid, n=1)
        t = rep(t, '<!-- Save draft tray. -->\n', LISTSHEET_859 + '<!-- Save draft tray. -->\n', b, '859 list sheet', n=1)
        t = rep(t, "function cap(s) { return s.charAt(0).toUpperCase() + s.slice(1); }\n",
                "function cap(s) { return s.charAt(0).toUpperCase() + s.slice(1); }\n"
                "// Build 859: the questions whose answers are longer than the field. They open a list sheet in place of a standard dropdown. campo: the key of the question's label in STR.\n"
                "var LISTS = { " + ', '.join("%s: '%s'" % (fid, q) for fid, c, n, q in LISTS_859[b]) + " };\n", b, '859 LISTS', n=1)
        t = rep(t, "var st = { draftOpen: false, touched: {} };", "var st = { draftOpen: false, listOpen: '', touched: {} };", b, '859 list state', n=1)
        t = rep(t, "if (k !== 'draftOpen' && k !== 'touched' && typeof kept[k] === 'string')", "if (k !== 'draftOpen' && k !== 'listOpen' && k !== 'touched' && typeof kept[k] === 'string')", b, '859 list state is never restored', n=1)
        t = rep(t, "        v['on' + K] = function (e) { var o = {}; o[f.campo] = e.target.value; self.setState(o); };\n",
                "        v['on' + K] = function (e) { var o = {}; o[f.campo] = e.target.value; self.setState(o); };\n"
                "        if (LISTS[f.campo]) {   // build 859: the field shows the chosen answer and opens the list sheet. Leaving it does not count while the sheet is open.\n"
                "          var cur = f.opts.filter(function (o) { return o[0] === s[f.campo]; })[0];\n"
                "          v[k + 'Shown'] = cur ? (lang === 'es' ? cur[2] : cur[1]) : T.phOpt;\n"
                "          v['open' + K] = function () { self.setState({ listOpen: f.campo }); };\n"
                "          v['on' + K + 'Blur'] = function () { if (!self.state.listOpen) touch(f.campo)(); };\n"
                "        }\n", b, '859 list field bindings', n=1)
        t = rep(t, "    });\n    return v;\n  }\n}\n</script>",
                "    });\n"
                "    // Build 859: the list sheet. A tap on a row stores the answer and closes. Closing without an answer counts as leaving the field empty, so its error shows.\n"
                "    var lf = FIELDS.filter(function (f) { return LISTS[f.campo] && f.campo === s.listOpen; })[0];\n"
                "    v.listOpen = !!lf;\n"
                "    v.listTitle = lf ? T[LISTS[lf.campo]] : '';\n"
                "    v.listRows = lf ? lf.opts.map(function (o) { var on = s[lf.campo] === o[0]; return { label: lang === 'es' ? o[2] : o[1], selected: on, weight: on ? 700 : 400, pick: function () { var x = { listOpen: '' }; x[lf.campo] = o[0]; self.setState(x); } }; }) : [];\n"
                "    v.closeList = function () { var tt = Object.assign({}, self.state.touched); if (lf) tt[lf.campo] = true; self.setState({ listOpen: '', touched: tt }); };\n"
                "    return v;\n  }\n}\n</script>", b, '859 list sheet bindings', n=1)
        t = rep(t, "(s.draftOpen ? L(' (progress saved screen open)', ' (pantalla de progreso guardado abierta)') : '') },",
                "(s.draftOpen ? L(' (progress saved screen open)', ' (pantalla de progreso guardado abierta)') : '') + (s.listOpen ? L(' (answer list open)', ' (lista de respuestas abierta)') : '') },", b, '859 Screen note', n=1)
        en, es = LONG_ROW_859[b]
        t = rep(t, "{ k: L('Rule', 'Regla'), v: L('Continue disabled until every visible question is answered', 'Continuar deshabilitado hasta responder todas las preguntas visibles') },\n",
                "{ k: L('Rule', 'Regla'), v: L('Continue disabled until every visible question is answered', 'Continuar deshabilitado hasta responder todas las preguntas visibles') },\n"
                "      { k: L('Long answers', 'Respuestas largas'), v: L('" + en + ". It is the sheet of the country list without the search\\nA row wraps to two lines. The chosen answer wraps in the field, which grows with it\\n"
                "A tap on a row stores the answer and closes the sheet. Closing it without an answer counts as leaving the field empty: its error shows\\n"
                "Rule: a question uses the list sheet when its answers do not all fit the field on one line. The other pickers stay standard dropdowns', '"
                + es + ". Es la hoja de la lista de países, sin la búsqueda\\nUna fila ocupa hasta dos líneas. La respuesta elegida se ajusta en varias líneas dentro del campo, que crece con ella\\n"
                "Tocar una fila guarda la respuesta y cierra la hoja. Cerrarla sin respuesta cuenta como dejar el campo vacío: se muestra su error\\n"
                "Regla: una pregunta usa la hoja con la lista cuando sus respuestas no caben todas en una línea del campo. Los demás selectores siguen siendo menús desplegables estándar') },\n", b, '859 Long answers note', n=1)

    # 29 and 30: the account type screen outside registration and on the first 4.0 log in.
    if b == 'AccountType':
        # 29: in Change Number ("Your Account Type") the cards carry no helper text. Registration's text advises what to open, not which account the person has.
        for k in ('persona', 'negocio'):
            t = rep(t, '<span style="font-size: 14px; line-height: 18px; letter-spacing: 0.02em">{{%sHelpText}}</span>' % k,
                    '<sc-if value="{{showHelp}}" hint-placeholder-val="{{ true }}"><span style="font-size: 14px; line-height: 18px; letter-spacing: 0.02em">{{%sHelpText}}</span></sc-if>' % k, b, '859 helper text only in registration', n=1)
            t = rep(t, 'box-sizing: border-box; padding: 12px 15px 20px 19px; border-radius: 12px; background: {{%sBg}}' % k, 'box-sizing: border-box; padding: {{cardPad}}; border-radius: 12px; background: {{%sBg}}' % k, b, '859 card padding', n=1)
        # 30: on the first 4.0 log in the type comes from the account on file, so the screen is a statement with Continue: no cards, and the sentence about the other type at full strength.
        t = rep(t, '<fieldset style="border: 0; margin: 0; padding: 0; display: flex; flex-direction: column; gap: 20px">',
                '<sc-if value="{{choose}}" hint-placeholder-val="{{ true }}">\n<fieldset style="border: 0; margin: 0; padding: 0; display: flex; flex-direction: column; gap: 20px">', b, '859 cards only when there is a choice', n=1)
        t = rep(t, '</fieldset>\n',
                '</fieldset>\n</sc-if>\n'
                '<!-- Build 859, first 4.0 log in: the type comes from the account on file, so nothing is chosen. The title states the type; this sentence, 14px under it, says how the other type is opened later. -->\n'
                '<sc-if value="{{isStatement}}" hint-placeholder-val="{{ false }}">\n<p style="margin: -2px 0 0; font-size: 14px; line-height: 18px; letter-spacing: 0.02em; color: #121A3A">{{statementText}}</p>\n</sc-if>\n', b, '859 statement', n=1)
        t = rep(t, 'opacity: {{nextOpacity}}">{{t.next}}</button>', 'opacity: {{nextOpacity}}">{{nextLabel}}</button>', b, '859 Continue on the statement', n=1)
        t = rep(t, "      showStrip: pur === 'register',\n",
                "      showStrip: pur === 'register',\n"
                "      // Build 859. First 4.0 log in (lock): a statement with Continue, no cards. Outside registration (Change Number): the cards carry no helper text.\n"
                "      choose: !lock, isStatement: !!lock, statementText: lock === 'negocio' ? T.lockOtherPersona : T.lockOtherNegocio, nextLabel: lock ? T.cont : T.next,\n"
                "      showHelp: pur === 'register', cardPad: pur === 'register' ? '12px 15px 20px 19px' : '16px 15px 16px 19px',\n", b, '859 statement and helper bindings', n=1)
        t = rep(t, "next: 'Next',", "next: 'Next', cont: 'Continue',", b, '859 Continue (EN)', n=1)
        t = rep(t, "next: 'Siguiente',", "next: 'Siguiente', cont: 'Continuar',", b, '859 Continue (ES)', n=1)
        t = rep(t, "{ k: L('Rule', 'Regla'), v: L('Next disabled until an option is chosen; Personal is preselected. Changing the type after verification starts means restarting in the other flow', "
                   "'Siguiente deshabilitado hasta elegir una opción; Personal viene preseleccionado. Cambiar el tipo después de iniciar la verificación implica reiniciar en el otro flujo') },",
                "{ k: L('Rule', 'Regla'), v: this.lock() ? L('A statement, not a choice: the title names the type of the account on file and Continue is always enabled. No option is shown', "
                "'Una declaración, no una elección: el título nombra el tipo de la cuenta registrada y Continuar siempre está habilitado. No se muestra ninguna opción') : "
                "L('Next disabled until an option is chosen; Personal is preselected. Changing the type after verification starts means restarting in the other flow', "
                "'Siguiente deshabilitado hasta elegir una opción; Personal viene preseleccionado. Cambiar el tipo después de iniciar la verificación implica reiniciar en el otro flujo')"
                " + (isChange ? L('\\nThe cards show the type only, with no helper text: the person is saying which account they have, not choosing one to open', "
                "'\\nLas tarjetas muestran solo el tipo, sin texto de ayuda: la persona indica qué cuenta tiene, no elige una para abrir') : '') },", b, '859 Rule note', n=1)
        t = rep(t, "v: L('The type comes from the account on file: selected and locked. The other type is registered later with the same phone number', "
                   "'El tipo viene de la cuenta registrada: seleccionado y bloqueado. El otro tipo se registra después con el mismo número') }",
                "v: L('The type comes from the account on file. The screen states it and says how the other type is opened later: finish verifying this account, then register the other type with the same phone number. "
                "Continue → ID details with that tipo_cuenta. Until build 859 it showed both cards with the other one unavailable', "
                "'El tipo viene de la cuenta registrada. La pantalla lo indica y dice cómo se abre después el otro tipo: terminar de verificar esta cuenta y luego registrar el otro tipo con el mismo número. "
                "Continuar → Datos del documento con ese tipo_cuenta. Hasta la compilación 859 mostraba las dos tarjetas con la otra no disponible') }", b, '859 First 4.0 log in note', n=1)

    # L14, declined old account: a line introduces the Support numbers, as under review. The declined text of a new registration already does.
    if b == 'ReviewStatus':
        t = rep(t, '<!-- Build 853, under review only: says why the numbers follow. The declined body already does. -->\n<sc-if value="{{isPend}}" hint-placeholder-val="{{ true }}">\n',
                '<!-- Build 853: under review, a line says why the numbers follow. Build 859: the same line on a declined old account, whose text did not introduce them. The declined text of a new registration already does. -->\n'
                '<sc-if value="{{showHelp}}" hint-placeholder-val="{{ true }}">\n', b, '859 the line before the Support numbers, declined old account', n=1)
        t = rep(t, "isPend: !dec, isDec: dec, h2:", "isPend: !dec, isDec: dec, showHelp: !dec || old, h2:", b, '859 showHelp', n=1)

    # 44: five pairs of wording, one way each.
    if b in ('Document', 'DocumentBusiness'):   # the tray after the person refused the camera no longer shares its title with the tray that asks first
        t = rep(t, "deniedTitle: 'Camera Access Is Needed'", "deniedTitle: 'Camera Access Is Off'", b, '859 camera refused title (EN)', n=1)
        t = rep(t, "deniedTitle: 'Se necesita acceso a la cámara'", "deniedTitle: 'El acceso a la cámara está desactivado'", b, '859 camera refused title (ES)', n=1)
    CALL = {'Document': (2, 1, 2, 1, 0), 'DocumentBusiness': (2, 0, 1, 0, 1), 'Verifying': (1, 0, 1, 0, 0)}   # "contact Chivo Support" everywhere
    if b in CALL:
        for (a, z), n in zip((('call Chivo Support', 'contact Chivo Support'), ('Call Chivo Support', 'Contact Chivo Support'), ('llama a Soporte Chivo', 'contacta a Soporte Chivo'),
                              ('Llama a Soporte Chivo', 'Contacta a Soporte Chivo'), ('llamar a Soporte Chivo', 'contactar a Soporte Chivo')), CALL[b]):
            t = rep(t, a, z, b, '859 ' + z, n=n)
    if b == 'PinDone':   # "SMS", as everywhere else
        t = rep(t, 'We have sent a text message confirming this change.', 'We have sent an SMS confirming this change.', b, '859 SMS (EN)', n=2)
        t = rep(t, 'Te enviamos un mensaje de texto confirmando este cambio.', 'Te enviamos un SMS confirmando este cambio.', b, '859 SMS (ES)', n=2)
    WILL = {'DocumentBusiness': 1, 'Outcome': 2, 'ReviewStatus': 1, 'Verifying': 1}   # "We’ll", as in the other six places (English only)
    if b in WILL:
        t = rep(t, "'We will ", "'We’ll ", b, '859 We’ll', n=WILL[b])
    if b == 'Main':   # L15 names the document that changed when it is only the Privacy Policy
        t = rep(t, "duH1: L('We’ve Updated Our Terms', 'Actualizamos nuestros términos'),",
                "duH1: s.docsUpd === 'privacy' ? L('We’ve Updated Our Privacy Policy', 'Actualizamos nuestra Política de Privacidad') : L('We’ve Updated Our Terms', 'Actualizamos nuestros términos'),", b, '859 L15 title, Privacy Policy only', n=1)
        t = rep(t, "      { k: L('Boxes', 'Casillas'), v: L('Only the document that changed",
                "      { k: L('Title', 'Título'), v: L('“We’ve Updated Our Privacy Policy” when only the Privacy Policy changed. “We’ve Updated Our Terms” when the Terms & Conditions changed, alone or with the Privacy Policy', "
                "'“Actualizamos nuestra Política de Privacidad” cuando solo cambió la Política de Privacidad. “Actualizamos nuestros términos” cuando cambiaron los Términos y Condiciones, solos o junto con la Política de Privacidad') },\n"
                "      { k: L('Boxes', 'Casillas'), v: L('Only the document that changed", b, '859 L15 Title note', n=1)
    return t

# Build 860 (Jeff, Dec 29, 2026, on the recommendation with a picture: "approved"). Identity Check, the result that needs a review
# (R14, R15, and the same step in Reset Your PIN and Change Number): the third row of the checklist reads "Verification pending" /
# "Verificación pendiente". The row has 197px for its text; "Identity verification pending" needs 230px and the Spanish 291px, so
# each broke into two lines, in English after its first word since 853 tied the last two together. The short wording needs 165px
# and 185px: one line in both languages, and parallel with "Document received" and "Selfie received" above it. Copy only.
def pending_row_860(t, b):
    if b == 'Verifying':
        t = rep(t, "pendingReview: 'Identity verification\\u00a0pending'", "pendingReview: 'Verification pending'", b, '860 Verification pending', n=1)
        t = rep(t, "pendingReview: 'Verificación de identidad\\u00a0pendiente'", "pendingReview: 'Verificación pendiente'", b, '860 Verificación pendiente', n=1)
    return t

# Build 861 (Jeff, Dec 29, 2026, 2:35 PM ET, on a draft of the locked PIN screens: "i think this is a good idea").
# Item 19 of the UI audit. With the PIN locked (5 wrong PINs) the only way forward is the PIN reset, and it was a small link
# above a grey keypad that did nothing. Now the keypad and the link are not drawn in that state, and the reset is the
# screen's main button: gold, 350 x 60, 20px from the bottom, where every main button sits. It calls the handler the link
# calls. Every other state of the two boards is unchanged. His rule of the same day for second actions: links, "except when
# it is the only option a user can take to continue or exit".
GOLD_861 = ('<button type="button" onClick="{{forgot}}" data-btn="primary" style="position: absolute; left: 20px; right: 20px; bottom: 20px; height: 60px; padding: 0; border-radius: 12px; border: 0; background: #F9AE00; color: #121A3A; font-size: 18px; font-weight: 600; letter-spacing: 0.01em; cursor: pointer; '
            'box-shadow: 0 1px 1px rgba(0,0,0,0.25), inset 0.5px 1px 0 rgba(255,255,255,0.75); text-shadow: 0 1px 0 rgba(255,255,255,0.5)">{{t.resetPin}}</button>')
GRID_861 = '<div style="display: grid; grid-template-columns: repeat(3, 1fr); gap: 10px 18px; padding: 0 12px">'
LINK_861 = {
    'PinEnter': '<button type="button" onClick="{{forgot}}" style="align-self: flex-start; height: 44px; padding: 0; border: 0; background: transparent; color: {{navy}}; font-size: 15px; font-weight: 600; text-decoration: underline; text-underline-offset: 3px; cursor: pointer">{{t.forgot}}</button>',
    'Unlock': '<button type="button" onClick="{{forgot}}" style="height: 44px; padding: 0; border: 0; background: transparent; color: {{navy}}; font-size: 15px; font-weight: 600; text-decoration: underline; text-underline-offset: 3px; cursor: pointer">{{t.forgot}}</button>',
}
OPEN_861 = '<sc-if value="{{pinOpen}}" hint-placeholder-val="{{ true }}">\n'
LOCKED_861 = ('<!-- PIN locked (build 861): the PIN reset is the only way forward, so it is the main button, where every main button sits. The keypad and the link are not drawn in this state. -->\n'
              '<sc-if value="{{pinLocked}}" hint-placeholder-val="{{ false }}">\n' + GOLD_861 + '\n</sc-if>')
DEV_861 = {
    'PinEnter': [
        ("L(' wrong PINs lock the keypad. After that only ', ' PIN incorrectos bloquean el teclado. Después solo funciona ') + S.forgot + L(' still works\\nThe lock does not expire",
         "L(' wrong PINs lock the PIN. The keypad and ', ' PIN incorrectos bloquean el PIN. El teclado y ') + S.forgot + L(' then give way to one gold button, ', ' dan paso a un solo botón dorado, ') + S.resetPin + L(', which opens the PIN reset\\nThe lock does not expire"),
        ("does not count', '\\nEl bloqueo no vence", "does not count', ', que abre el restablecimiento de PIN\\nEl bloqueo no vence"),
    ],
    'Unlock': [
        ("→ new PIN. 5 wrong PINs lock the keypad'", "→ new PIN. 5 wrong PINs lock the PIN'"),
        ("→ PIN nuevo. 5 PIN incorrectos bloquean el teclado'", "→ PIN nuevo. 5 PIN incorrectos bloquean el PIN'"),
        ("L('. After that only this link still works\\nThe lock", "L('. The keypad and this link then give way to one gold button, Reset Your PIN, which opens the same reset\\nThe lock"),
        ("'. Después solo funciona este enlace\\nEl bloqueo", "'. El teclado y este enlace dan paso a un solo botón dorado, Restablece tu PIN, que abre el mismo restablecimiento\\nEl bloqueo"),
    ],
}

def pin_locked_861(t, b):
    if b not in LINK_861: return t
    link = LINK_861[b]
    t = rep(t, link, OPEN_861 + link + '\n</sc-if>', b, '861 Forgot Your PIN? only while the PIN is not locked', n=1)
    if t.count(GRID_861) != 1 or t.count('onClick="{{kDel}}"') != 1:
        raise SystemExit('%s: 860 expected one keypad' % b)
    i = t.index(GRID_861); j = t.index('\n</div>\n', t.index('onClick="{{kDel}}"', i)) + len('\n</div>')
    t = t[:i] + OPEN_861 + t[i:j] + '\n</sc-if>\n' + LOCKED_861 + t[j:]
    note(b, '861 keypad only while the PIN is not locked; gold Reset Your PIN when it is', 1)
    t = rep(t, "      keyCursor: locked ? 'default' : 'pointer',\n", "      keyCursor: locked ? 'default' : 'pointer',\n      pinLocked: s.msg === 'locked', pinOpen: s.msg !== 'locked',\n", b, '861 values pinLocked and pinOpen', n=1)
    t = rep(t, "forgot: 'Forgot Your PIN?',", "forgot: 'Forgot Your PIN?', resetPin: 'Reset Your PIN',", b, '861 button label, English', n=1)
    t = rep(t, "forgot: '¿Olvidaste tu PIN?',", "forgot: '¿Olvidaste tu PIN?', resetPin: 'Restablece tu PIN',", b, '861 button label, Spanish', n=1)
    for a, z in DEV_861[b]:
        t = rep(t, a, z, b, '861 DEV note: what the lock shows', n=1)
    return t

# Build 862 (Jeff, Dec 29, 2026, 2:49 PM ET, on the pictures of two open items of the UI audit).
# Item 12, "do it": in Reset Your PIN and Change Number a failed ID check showed two failure screens in a row. First this board's own
# state, "We Could Not Verify Your Identity" over a checklist that said "Verification pending", with no Support numbers and a Continue
# button (for an expired ID: "Your ID Has Expired", the drawing and Continue); then the could-not-verify screen, the same title with the
# Support numbers and Exit. Now a result that is not approved is handed on the moment it arrives, so the could-not-verify screen opens
# directly. The Verifying board shows no failure state in those two flows any more, and the copy that only they used is gone from it.
# Registration and the first 4.0 log in are untouched: there a problem continues to the questions and an expired ID offers another scan.
# Item 59, "lets take a look at it": on R18 the drawing left at the first answer, so after No and No, the answer nearly everyone gives,
# half the screen was empty. It now stays while no answer is Yes and shrinks to the room that is left; a Yes brings fields and it goes.
def one_failure_screen_862(t, b):
    if b == 'Verifying':
        # the result is handed on at once in the two recovery flows
        t = rep(t, "  componentDidUpdate() { this.report(); }\n",
                "  componentDidUpdate() { this.report(); this.handOn(); }\n"
                "  // Build 862. PIN reset and Change phone: a result that is not approved, a problem or an expired document, is handed on the moment it is ready.\n"
                "  // The flow player then opens the could-not-verify screen, which carries the Support numbers. This board shows no failure state in those two flows.\n"
                "  handOn() {\n"
                "    if (this.handed || !recoverish(this.props.copy) || !this.ready() || this.result() === 'approved' || typeof this.props.next !== 'function') return;\n"
                "    this.handed = true; this.props.next(this.payload());\n"
                "  }\n", b, '862 hand the failed result on', n=1)
        t = rep(t, "      isChecking: !done || dup,\n", "      // PIN reset and Change phone (build 862): while a failed result is being handed on, the wait stays on screen.\n      isChecking: !done || dup || (rec && res !== 'approved'),\n", b, '862 the wait stays while handing on', n=1)
        t = rep(t, "      isProblem: done && res === 'problem',\n", "      isProblem: done && res === 'problem' && !rec,\n", b, '862 no problem state in the recovery flows', n=1)
        t = rep(t, "      // Expired: an expired document is refused. Registration: scan another document (next, with accion reintentar) or exit for now (accion salir). Identity check: Continue hands the result on, which leads to the could-not-verify screen.\n      isExpired: done && res === 'expired',\n",
                "      // Expired: an expired document is refused. Registration and first 4.0 log in: scan another document (next, with accion reintentar) or exit for now (accion salir). PIN reset and Change phone: not shown here, the result is handed on (handOn).\n      isExpired: done && res === 'expired' && !rec,\n", b, '862 no expired state in the recovery flows', n=1)
        # what only the recovery flows used on these two states
        t = rep(t, "      expH2: (!rec && biz) ? T.expH2Biz : T.expH2,\n      expBody: rec ? (this.props.copy === 'pinReset' ? T.expBodyPin : T.expBodyPhone) : (biz ? T.expBodyBiz : T.expBody),\n      expPrimary: rec ? T.cont : (biz ? T.expAgainBiz : T.expAgain),\n      expCanExit: !rec,\n",
                "      expH2: biz ? T.expH2Biz : T.expH2,\n      expBody: biz ? T.expBodyBiz : T.expBody,\n      expPrimary: biz ? T.expAgainBiz : T.expAgain,\n      expCanExit: true,\n", b, '862 expired state, registration wording only', n=1)
        t = rep(t, "      expGap: rec ? '20px' : '0px',   // build 854: the way out under it is a link, 8px below\n", "      expGap: '0px',   // build 854: the way out under it is a link, 8px below\n", b, '862 expired gap', n=1)
        t = rep(t, "self.props.next(rec ? self.payload() : Object.assign({}, self.payload(), { accion: 'reintentar' })); },", "self.props.next(Object.assign({}, self.payload(), { accion: 'reintentar' })); },", b, '862 scan another document', n=1)
        t = rep(t, "      // 14, the large icon of the problem state (build 853). Registration and first 4.0 log in: the review clock, because the person continues and Support follows up.\n      // PIN reset and Change phone: the alert, because the flow stops there.\n      probReview: !rec, probAlert: rec,\n      // Change phone: Netki passes copy=\"phoneChange\", so the problem state names the phone change (contact Support) instead of the registration.\n",
                "      // 14, the large icon of the problem state (build 853): the review clock, because the person continues and Support follows up.\n      // The state shows in a registration and in a first 4.0 log in only (build 862); the wording follows which of the two it is.\n", b, '862 problem icon and comments', n=1)
        t = rx(t, r'<sc-if value="\{\{probReview\}\}" hint-placeholder-val="\{\{ true \}\}">(<svg (?:(?!</svg>).)*</svg>)</sc-if><sc-if value="\{\{probAlert\}\}" hint-placeholder-val="\{\{ false \}\}"><svg (?:(?!</svg>).)*</svg></sc-if>', lambda m: m.group(1), b, '862 one icon on the problem state', n=1)
        t = rep(t, "      probH2: recoverish(this.props.copy) ? (lang === 'es' ? 'No pudimos verificar tu identidad' : 'We Could Not Verify Your Identity') : T.problemH2,\n", "      probH2: T.problemH2,\n", b, '862 problem title', n=1)
        t = rep(t, "      probBody: (this.props.copy === 'pinReset' ? (lang === 'es' ? 'Por favor contacta a Soporte Chivo para restablecer tu PIN.' : 'Please contact Chivo Support to reset your PIN.') : this.props.copy === 'phoneChange' ? (lang === 'es' ? 'Por favor contacta a Soporte Chivo para cambiar tu número de celular.' : 'Please contact Chivo Support to change your phone number.') : (((this.props.path || 'register') === 'login') ?",
                "      probBody: ((((this.props.path || 'register') === 'login') ?", b, '862 problem text', n=1)
        t = rep(t, ",\n    expBodyPin: 'Renew your ID and try again, or contact Chivo Support to reset your PIN.', expBodyPhone: 'Renew your ID and try again, or contact Chivo Support to change your phone number.' },", " },", b, '862 strings of the expired state in the recovery flows (EN)', n=1)
        t = rep(t, ",\n    expBodyPin: 'Renueva tu documento e inténtalo de nuevo, o contacta a Soporte Chivo para restablecer tu PIN.', expBodyPhone: 'Renueva tu documento e inténtalo de nuevo, o contacta a Soporte Chivo para cambiar tu número de celular.' }", " }", b, '862 strings of the expired state in the recovery flows (ES)', n=1)
        t = rep(t, "Registration and first 4.0 log in: scan another document, or exit (progress is saved). Change phone and PIN reset: Continue leads to the could-not-verify screen. -->",
                "Registration and first 4.0 log in: scan another document, or exit (progress is saved). Change phone and PIN reset: this state is not shown; the could-not-verify screen opens at once (build 862). -->", b, '862 expired comment', n=1)
        # DEV notes
        t = rep(t, "PIN reset and Change phone: Approved → Continue. Problem or expired document → “We Could Not Verify Your Identity”, with the Support numbers. It counts",
                "PIN reset and Change phone: Approved → Continue. Problem or expired document → the app opens “We Could Not Verify Your Identity”, with the Support numbers, as soon as the result arrives. This screen shows no failure state in those two flows. It counts", b, '862 Result note (EN)', n=1)
        t = rep(t, "Restablecer PIN y Cambio de número: Aprobado → Continuar. Problema o documento vencido → “No pudimos verificar tu identidad”, con los números de Soporte. Cuenta",
                "Restablecer PIN y Cambio de número: Aprobado → Continuar. Problema o documento vencido → la app abre “No pudimos verificar tu identidad”, con los números de Soporte, en cuanto llega el resultado. Esta pantalla no muestra ningún estado de fallo en esos dos flujos. Cuenta", b, '862 Result note (ES)', n=1)
        t = rep(t, "L(' (→ Welcome, progress saved)\\nChange phone and PIN reset: Continue → could not verify', ' (→ Bienvenida, progreso guardado)\\nCambio de número y restablecer PIN: Continuar → no se pudo verificar')",
                "L(' (→ Welcome, progress saved)\\nChange phone and PIN reset: → could not verify, as soon as the result arrives', ' (→ Bienvenida, progreso guardado)\\nCambio de número y restablecer PIN: → no se pudo verificar, en cuanto llega el resultado')", b, '862 Expired note', n=1)
    if b == 'PhoneChangeResult':
        t = rep(t, "Could not verify: shown when the identity check came back with a problem or an expired document. Exit → Welcome",
                "Could not verify: opens as soon as the identity check comes back with a problem or an expired document; the ID check screen shows no failure state of its own in these flows. Exit → Welcome", b, '862 Rule note (EN)', n=1)
        t = rep(t, "No se pudo verificar: se muestra cuando la verificación de identidad volvió con un problema o un documento vencido. Salir → Bienvenida",
                "No se pudo verificar: se abre en cuanto la verificación de identidad vuelve con un problema o un documento vencido; la pantalla de verificación no muestra ningún estado de fallo propio en estos flujos. Salir → Bienvenida", b, '862 Rule note (ES)', n=1)
    if b == 'Pep':
        t = rep(t, "<!-- The General illustration (agency brief, slot 2): only until the first answer, and not while the definition is open; shrinks when there is less room. -->",
                "<!-- The General illustration (agency brief, slot 2): while no answer is Yes, and not while the definition is open; shrinks when there is less room. Build 862: it used to leave at the first answer, which left half the screen empty after No and No. -->", b, '862 drawing comment', n=1)
        t = rep(t, "showScene: !s.q1 && !s.infoOpen,", "showScene: !s.infoOpen && s.q1 !== 'yes' && s.q2 !== 'yes',", b, '862 the drawing stays while the answers are No', n=1)
    return t

# Build 863 (Jeff, Dec 29, 2026). The keypad as buttons, and the name on the known-device log in in a box.
# 2:43 PM ET, on Create Your PIN: "should we handle the number pad differently here? can it be stylized more attractively? should it move up?"
# The digits stood bare on the white panel: nothing looked tappable. He saw five rounds of mock-ups on the real screens (a tray, round keys,
# three finishes of round keys, then the app's own button styles, then four outline weights). 2:54 PM, of the round ones: "none of these work
# for me. What is the design pattern we are using for buttons?" 2:56 PM, of the keys built as the app's white button (60px tall, 12px corners,
# white, the 1px shadow): "C1 feels better but the stroke feels too light". 3:08 PM: "lets go with D2 Medium and the the name in a light blue box".
# D2: the white button with a 1.5px outline in navy at 50% (3.3:1 on white; the white button's own outline, navy at 10%, is 1.2:1).
# The keypad stays custom on both platforms (PIN screens) and stays at the bottom; the keys span the panel like the PIN boxes and the main buttons.
#   - Keys: 60px tall, 10px apart, 110px wide; first key at y 540, last row ends at 810, which is the edge of the iPhone's home indicator zone.
#     The digits were 56px tall and started at 542.
#   - {{keyEdge}} is the outline: navy at 50%, and at 20% for the moment the keys do not answer (a PIN being checked or saved, a code confirmed).
#   - Backspace keeps its drawing and has no outline: it is not a digit.
#   - The Android keypad of the SMS code screen (Otp) is the same keypad now: same keys, same backspace drawing (it had its own, thinner),
#     same place. It sat right under Resend SMS, at 433 to 633, with the rest of the screen empty below it. The iPhone's number pad there is
#     the phone's own and is not touched.
#   - No pressed state: no button of the prototype has one. Proposed to Jeff for the DEV notes and not decided: a key darkens slightly and
#     gives a short vibration when pressed, never a bright flash, which makes a PIN easier to read over a shoulder.
# 2:59 PM, on the known-device log in (L6, L11): "i don't l;ike the way we handle the user's name. it gets lost and blended. I feel like it
# needs to framed in its own graphical element." The row shared the title's left edge and colour, 16px above it. Of two mock-ups (the row in
# the app's box for things that are not tappable; the row in the navy bar in place of the bar title, which was the recommendation) he chose the box.
#   - The box is the standing one for things that are not tappable: #EAECF5, 12px corners, no shadow, as on Profile. 72px tall, 24px above
#     the title, so the title, the boxes and the link sit 36px lower than before; the keypad does not move.
#   - The circle with the initials is white inside the box, 40px. The phone line stays 13px: at 14px, as in the mock-up, the Spanish line
#     ("Celular terminado en 4567") filled its column to the pixel beside "Cerrar sesión".
KEY_OLD_863 = 'style="height: 56px; border: 0; border-radius: 14px; background: #FFFFFF; color: {{keyColor}}; font-size: 24px; font-weight: 600; cursor: {{keyCursor}}"'
KEY_OTP_OLD_863 = 'style="height: 50px; border: 0; background: transparent; padding: 0; font-family: inherit; font-size: 28px; font-weight: 600; color: {{keyColor}}; cursor: {{keyCursor}}"'
KEY_863 = 'style="height: 60px; padding: 0; box-sizing: border-box; border: 1.5px solid {{keyEdge}}; border-radius: 12px; background: #FFFFFF; box-shadow: 0 1px 1px rgba(0,0,0,0.16); color: {{keyColor}}; font-size: 24px; font-weight: 600; letter-spacing: 0.01em; cursor: {{keyCursor}}"'
DEL_OLD_863 = 'style="height: 56px; border: 0; border-radius: 14px; background: transparent; display: flex; align-items: center; justify-content: center; cursor: {{keyCursor}}"'
DEL_863 = 'style="height: 60px; padding: 0; border: 0; border-radius: 12px; background: transparent; display: flex; align-items: center; justify-content: center; cursor: {{keyCursor}}"'
DEL_ICON_863 = '<svg aria-hidden="true" width="28" height="28" viewBox="0 0 24 24" fill="none" stroke="{{keyColor}}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M21 4H8l-7 8 7 8h13a2 2 0 0 0 2-2V6a2 2 0 0 0-2-2z"></path><path d="M18 9l-6 6"></path><path d="M12 9l6 6"></path></svg>'
DEL_OTP_OLD_863 = ('<button type="button" aria-label="{{t.del}}" onClick="{{kDel}}" style="height: 50px; border: 0; background: transparent; padding: 0; display: flex; align-items: center; justify-content: center; cursor: {{keyCursor}}">\n'
                   '<svg aria-hidden="true" width="26" height="26" viewBox="0 0 24 24" fill="none" stroke="{{keyColor}}" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><path d="M20.5 5.5H9.2a1 1 0 0 0-.75.34L3.2 11.3a1 1 0 0 0 0 1.4l5.25 5.46a1 1 0 0 0 .75.34h11.3a1 1 0 0 0 1-1V6.5a1 1 0 0 0-1-1z"></path><path d="M17 9.5l-5 5"></path><path d="M12 9.5l5 5"></path></svg>\n'
                   '</button>')
GRID_OLD_863 = '<div style="display: grid; grid-template-columns: repeat(3, 1fr); gap: 10px 18px; padding: 0 12px">'
# The panel of the PIN screens ends 48px above the bottom edge; -14px brings the last row to 810. `style` stays the first attribute:
# the journey of build 861 finds the keypad by the start of this tag.
GRID_863 = '<div style="display: grid; grid-template-columns: repeat(3, 1fr); gap: 10px; margin-bottom: -14px" data-keypad>'
GRID_OTP_OLD_863 = '<div style="display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); margin: 12px 9px 0">'
# The panel of the SMS code screen ends 20px above the bottom edge: `auto` above pushes the keypad down, 14px below ends it at 810.
GRID_OTP_863 = '<div style="display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 10px; margin: auto 0 14px" data-keypad>'
EDGE_AT_863 = "      keyColor: locked ? '#A3A4BD' : navy,\n"
EDGE_863 = EDGE_AT_863 + "      keyEdge: locked ? 'rgba(18,26,58,0.2)' : 'rgba(18,26,58,0.5)',\n"
NOTE_OLD_863 = {
    'PinNew': '<!-- In-app numeric keypad. -->',
    'PinEnter': '<!-- In-app numeric keypad. -->',
    'Unlock': '<!-- In-app keypad, as on the other PIN screens; a computer keyboard works too. -->',
    'Otp': '<!-- In-app keypad (Android mode; on iOS the system number pad shows instead). Greyed and inert once the code is confirmed. -->',
}
NOTE_863 = (' Since build 863 each digit is a key drawn as the app’s white button: 60px tall, 12px corners, a 1.5px outline ({{keyEdge}}: navy at 50%, at 20% while the keys do not answer), 10px apart, as wide as the panel. '
            'The last row ends at y 810, so the first key is at 540 on every screen that has this keypad. Backspace has no outline. -->')
WHO_OLD_863 = ('<!-- Whose account this device opens. -->\n'
               '<sc-if value="{{showWho}}" hint-placeholder-val="{{ true }}">\n'
               '<div style="display: flex; align-items: center; gap: 12px; margin-bottom: 16px">\n'
               '<div aria-hidden="true" style="width: 44px; height: 44px; flex: none; border-radius: 999px; background: #EAECF5; display: flex; align-items: center; justify-content: center; font-size: 16px; font-weight: 700">{{initials}}</div>')
WHO_863 = ('<!-- Whose account this device opens. Since build 863 in a box of its own, the one for things that are not tappable (light blue, 12px corners, no shadow), so the name does not read as part of the title under it. Not you? Log Out is inside the box. -->\n'
           '<sc-if value="{{showWho}}" hint-placeholder-val="{{ true }}">\n'
           '<div data-who style="display: flex; align-items: center; gap: 12px; margin-bottom: 24px; min-height: 72px; box-sizing: border-box; padding: 14px 16px; border-radius: 12px; background: #EAECF5">\n'
           '<div aria-hidden="true" style="width: 40px; height: 40px; flex: none; border-radius: 999px; background: #FFFFFF; display: flex; align-items: center; justify-content: center; font-size: 15px; font-weight: 700">{{initials}}</div>')

def keypad_863(t, b):
    if b not in NOTE_OLD_863: return t
    if b == 'Otp':
        t = rep(t, GRID_OTP_OLD_863, GRID_OTP_863, b, '863 Android keypad: as wide as the panel, at the bottom', n=1)
        t = rep(t, KEY_OTP_OLD_863, KEY_863, b, '863 keys as white buttons with the 1.5px outline', n=10)
        t = rep(t, DEL_OTP_OLD_863, '<button type="button" aria-label="{{t.del}}" onClick="{{kDel}}" ' + DEL_863 + '>' + DEL_ICON_863 + '</button>', b, '863 backspace: the drawing of the PIN screens', n=1)
    else:
        t = rep(t, GRID_OLD_863, GRID_863, b, '863 keypad: as wide as the panel, last row at 810', n=1)
        t = rep(t, KEY_OLD_863, KEY_863, b, '863 keys as white buttons with the 1.5px outline', n=10)
        t = rep(t, DEL_OLD_863 + '>' + DEL_ICON_863, DEL_863 + '>' + DEL_ICON_863, b, '863 backspace: 60px, no outline', n=1)
    t = rep(t, EDGE_AT_863, EDGE_863, b, '863 value keyEdge', n=1)
    old = NOTE_OLD_863[b]
    t = rep(t, old, old[:-len(' -->')] + NOTE_863, b, '863 comment on the keypad', n=1)
    if b == 'Unlock':
        t = rep(t, WHO_OLD_863, WHO_863, b, '863 the name in a light blue box', n=1)
    return t

# Build 864 (Jeff, Dec 29, 2026, 4:23 PM ET). Two answers to the closing message of build 863.
# "Yes add that as a dev notes", of: "Engineering notes for the custom keypad. A spoken name for every key (VoiceOver, TalkBack), a key sound
# or vibration, a pressed state, and no screenshots of the PIN screens on Android."
#   - One DEV row, Keypad, on every screen that has the in-app keypad: PinNew (R6, P5), PinEnter (L4, L10, and the Register variant), Unlock
#     (L6, L11) and, for its Android keypad, Otp (the SMS code step of R2, L2, P1 and C4). The row sits right above Should.
#   - Requirements only. Nothing a screen does changes, and the prototype still has no pressed state on any button; the row says so.
#   - The backspace's spoken name is the one the boards already carry (t.del). The screenshot rule is on the PIN screens only, as approved.
# "agreed please do", of: "Seven other white buttons still have the faint outline you found too light on the keys: Log Out on Profile, plus
# Register, Open Another Account and Close & Exit in the trays. I recommend moving them to the D2 outline, otherwise the app has two versions
# of the white button."
#   - The seven: Profile (Log Out); Phone (Open Another Account and Close & Exit in the tray of a number that is in use, Register in "We
#     Couldn't Find a Chivo Account With This Number"); Document (Close & Exit in "This ID Is Already in Use" and in "This Phone Number
#     Belongs to Someone Else"); DocumentBusiness (Close & Exit in its tray of the same kind).
#   - Their outline is the keys' now: 1.5px, navy at 50%. Height, corners, shadow, text and place are unchanged (a button's box includes its
#     border, so the 60px stay 60px).
#   - Register on Welcome is white on the navy glass tray and has no outline: it is not one of them, and Welcome is not touched.
#   - The build stops if a white button with the 1px outline at 10% is left on any board.
WHITE_OLD_864 = 'height: 60px; border-radius: 12px; border: 1px solid rgba(18,26,58,0.10); background: #FFFFFF; color: #121A3A; font-size: 18px; font-weight: 600; letter-spacing: 0.01em; cursor: pointer; box-shadow: 0 1px 1px rgba(0,0,0,0.16)"'
WHITE_864 = 'height: 60px; border-radius: 12px; border: 1.5px solid rgba(18,26,58,0.5); background: #FFFFFF; color: #121A3A; font-size: 18px; font-weight: 600; letter-spacing: 0.01em; cursor: pointer; box-shadow: 0 1px 1px rgba(0,0,0,0.16)"'
WHITE_PER_BOARD_864 = {'Document': 2, 'DocumentBusiness': 1, 'Phone': 3, 'Profile': 1}
WHITE_LEFT_864 = 'border: 1px solid rgba(18,26,58,0.10); background: #FFFFFF; color: #121A3A; font-size: 18px'
KEYPAD_PIN_EN_864 = ('In-app keypad on iOS and Android: ten digit keys and a backspace. The system keyboard never opens on this screen\\n'
                     'Spoken names: every key is a button that VoiceOver and TalkBack read by name (accessibilityLabel, contentDescription): the digit on a digit key, “Delete last digit” on the backspace\\n'
                     'Feedback: a press plays the system key sound or a light vibration, following the phone’s sound and vibration settings\\n'
                     'Pressed state: a key darkens slightly while it is pressed. Never a bright flash, which makes a PIN easier to read over a shoulder\\n'
                     'Android: this screen blocks screenshots and screen recording (FLAG_SECURE)\\n'
                     'Not built in the prototype: the pressed state, the sound or vibration, the screenshot block')
KEYPAD_PIN_ES_864 = ('Teclado de la app en iOS y Android: diez teclas de dígitos y una de borrar. El teclado del sistema nunca se abre en esta pantalla\\n'
                     'Nombres hablados: cada tecla es un botón que VoiceOver y TalkBack leen por su nombre (accessibilityLabel, contentDescription): el dígito en las teclas de dígitos, “Borrar el último dígito” en la de borrar\\n'
                     'Respuesta: cada pulsación reproduce el sonido de teclas del sistema o una vibración leve, según los ajustes de sonido y vibración del teléfono\\n'
                     'Estado pulsado: una tecla se oscurece un poco mientras está pulsada. Nunca un destello brillante, que hace más fácil leer un PIN por encima del hombro\\n'
                     'Android: esta pantalla bloquea las capturas y la grabación de pantalla (FLAG_SECURE)\\n'
                     'No construido en el prototipo: el estado pulsado, el sonido o la vibración, el bloqueo de capturas')
KEYPAD_OTP_EN_864 = ('Android: the in-app keypad is the keypad of the PIN screens and follows its rules. Every key is a button that TalkBack reads by name (contentDescription): the digit on a digit key, “Delete last digit” on the backspace. A press plays the system key sound or a light vibration, following the phone’s settings. A key darkens slightly while it is pressed and never flashes\\n'
                     'iOS: the system number pad; nothing to build\\n'
                     'Not built in the prototype: the pressed state, the sound or vibration')
KEYPAD_OTP_ES_864 = ('Android: el teclado de la app es el de las pantallas de PIN y sigue sus reglas. Cada tecla es un botón que TalkBack lee por su nombre (contentDescription): el dígito en las teclas de dígitos, “Borrar el último dígito” en la de borrar. Cada pulsación reproduce el sonido de teclas del sistema o una vibración leve, según los ajustes del teléfono. Una tecla se oscurece un poco mientras está pulsada y nunca destella\\n'
                     'iOS: el teclado numérico del sistema; nada que construir\\n'
                     'No construido en el prototipo: el estado pulsado, el sonido o la vibración')
KEYPAD_ROW_864 = "{ k: L('Keypad', 'Teclado'), v: L('%s', '%s') }"
SHOULD_AT_864 = {
    'PinNew': "      { k: L('Should', 'Requisito'), v: create ? L('Hash the PIN server-side;",
    'Unlock': "      { k: L('Should', 'Requisito'), v: L('Device token in the Keychain / Keystore",
    'Otp': "      { k: L('Should', 'Requisito'), v: L('The SMS carries only the code",
}
SHOULD_VAR_864 = "    var should = { k: L('Should', 'Requisito'), v: L('Verify server-side against the phone number just confirmed;"

def white_and_keypad_notes_864(t, b):
    if b in WHITE_PER_BOARD_864:
        t = rep(t, WHITE_OLD_864, WHITE_864, b, '864 white button: the keys’ outline, 1.5px navy at 50%', n=WHITE_PER_BOARD_864[b])
    if WHITE_LEFT_864 in t: raise SystemExit('%s: a white button with the 1px outline at 10%% is left after build 864' % b)
    if b in SHOULD_AT_864:
        row = KEYPAD_ROW_864 % ((KEYPAD_OTP_EN_864, KEYPAD_OTP_ES_864) if b == 'Otp' else (KEYPAD_PIN_EN_864, KEYPAD_PIN_ES_864))
        t = rep(t, SHOULD_AT_864[b], '      ' + row + ',\n' + SHOULD_AT_864[b], b, '864 DEV row Keypad, above Should', n=1)
    if b == 'PinEnter':
        t = rep(t, SHOULD_VAR_864, '    var keypad = ' + (KEYPAD_ROW_864 % (KEYPAD_PIN_EN_864, KEYPAD_PIN_ES_864)) + ';\n' + SHOULD_VAR_864, b, '864 DEV row Keypad', n=1)
        t = rep(t, '      should, demo,\n', '      keypad, should, demo,\n', b, '864 DEV row Keypad in the three variants, above Should', n=3)
    return t

# Build 865 (Jeff, Dec 29, 2026, on three lines of the UI chat's list of open issues: "agreed lets do it", "agreed", "yes agree").
# 1. Known-device log in (Unlock: L6, L11): the PIN boxes sit 32px under the intro and the message line 14px under the boxes,
#    the spacing of PinEnter and PinNew. They were 24px and 8px.
UNLOCK_BOXES_865 = ('<div role="img" aria-label="{{boxesAria}}" style="display: flex; justify-content: center; gap: 12px; margin-top: 24px">',
                    '<div role="img" aria-label="{{boxesAria}}" style="display: flex; justify-content: center; gap: 12px; margin-top: 32px">')
UNLOCK_STATUS_865 = ('<p role="status" style="margin: 8px 0 0; min-height: 20px; font-size: 13px; line-height: 20px; color: {{msgColor}}">{{msg}}</p>',
                     '<p role="status" style="margin: 14px 0 0; min-height: 20px; font-size: 13px; line-height: 20px; color: {{msgColor}}">{{msg}}</p>')
# 2. SMS code screen (Otp): the line above the number is body text, 14 / 18 navy with 0.02em tracking, like the first line under
#    every other title. It was grey (#5C6279) on a 21px line.
OTP_SENT_865 = ('<p style="margin: 0 0 6px; text-align: left; font-size: 14px; line-height: 21px; color: #5C6279">{{sentToText}}</p>',
                '<p style="margin: 0 0 6px; text-align: left; font-size: 14px; line-height: 18px; letter-spacing: 0.02em; color: #121A3A">{{sentToText}}</p>')
# 3. Two titles were written inline (lang === 'es' ? … : …), where the copy registry does not look, so the NEW COPY tab never
#    listed them. They move into the STR tables under a key of their own. Nothing on a screen changes.
TITLES_865 = {
    'AccountType': [
        ("introText: pur !== 'register' ? (lang === 'es' ? 'Tu tipo de cuenta' : 'Your Account Type') : (lock ?",
         "introText: pur !== 'register' ? T.yourType : (lock ?"),
        ("intro: 'Choose an Account Type',", "intro: 'Choose an Account Type', yourType: 'Your Account Type',"),
        ("intro: 'Elige un tipo de cuenta',", "intro: 'Elige un tipo de cuenta', yourType: 'Tu tipo de cuenta',"),
    ],
    'Document': [
        ("draftTitleText: isChange ? (lang === 'es' ? 'Salir de la verificación de identidad' : 'Exit the Identity Check') : T.draftTitle,",
         "draftTitleText: isChange ? T.exitTitle : T.draftTitle,"),
        ("draftTitle: 'Your Progress Is Saved',", "draftTitle: 'Your Progress Is Saved', exitTitle: 'Exit the Identity Check',"),
        ("draftTitle: 'Tu progreso está guardado',", "draftTitle: 'Tu progreso está guardado', exitTitle: 'Salir de la verificación de identidad',"),
    ],
}
TITLES_865['DocumentBusiness'] = TITLES_865['Document']

def small_fixes_865(t, b):
    if b == 'Unlock':
        t = rep(t, UNLOCK_BOXES_865[0], UNLOCK_BOXES_865[1], b, '865 PIN boxes 32px under the intro', n=1)
        t = rep(t, UNLOCK_STATUS_865[0], UNLOCK_STATUS_865[1], b, '865 message line 14px under the boxes', n=1)
    if b == 'Otp':
        t = rep(t, OTP_SENT_865[0], OTP_SENT_865[1], b, '865 the line above the number as body text', n=1)
    if b in TITLES_865:
        if 'yourType' in t or 'exitTitle' in t: raise SystemExit('%s: a key that build 865 adds is already in use' % b)
        for a, z in TITLES_865[b]:
            t = rep(t, a, z, b, '865 a title into the STR table, for the NEW COPY list', n=1)
    return t

# Build 866 (Jeff, Dec 29, 2026, 5:35 PM ET: "yes" to the test pills move, "do ti" to the ten sentences).
# 1. The row of five test pills (JUMP, SCREEN NAME, PILLS at the left; CHANGE LOG, DEV at the right) sat at the bottom of every
#    screen, on top of the link under a main button (Verify Later, Save Draft, Not Now, Cancel, Changed Your Number?). It moves to
#    the navy strip at the top, above the title bar, where nothing is drawn. Where the top is taken it stays at the bottom:
#    Welcome (the language switch and Point of Sale), the ID scan (Netki's own pills) and the home screen (its own pills).
#    A tooltip opens away from the edge the row is on: `above …` at the bottom, the style sheet's default (below) at the top.
ROW_WRAP_866 = ('<div style="position: absolute; left: 12px; bottom: 12px; display: flex; gap: 5px">',
                '<div style="position: absolute; left: 12px; {{rowAt}}; display: flex; gap: 5px">')
ROW_DEV_866 = ('data-tip-at="above" style="position: absolute; right: 12px; bottom: 12px; z-index: 35;',
               'data-tip-at="{{tipRight}}" style="position: absolute; right: 12px; {{rowAt}}; z-index: 35;')
ROW_LOG_866 = ('data-tip-at="above" style="position: absolute; right: {{logRight}}; bottom: 12px; z-index: 35;',
               'data-tip-at="{{tipRight}}" style="position: absolute; right: {{logRight}}; {{rowAt}}; z-index: 35;')
ROW_TIP_LEFT_866 = ('data-tip-at="above left" style="z-index: 40;', 'data-tip-at="{{tipLeft}}" style="z-index: 40;')
ROW_TIP_CENTER_866 = ('data-tip-at="above center" style="z-index: 40;', 'data-tip-at="{{tipCenter}}" style="z-index: 40;')
ROW_VAR_866 = ("    return {\n      navy: this.props.navy ?? '#121A3A',\n      devClosed:",
               "    // Build 866: where the row of five test pills sits. At the top, on the navy strip above the title bar, it covers nothing.\n"
               "    // Where the top is taken it stays at the bottom: Welcome (the language switch, Point of Sale), the ID scan and the home\n"
               "    // screen (their own pills). The SMS banner of the code screen is drawn above the row (z-index 41 in Otp).\n"
               "    var rowLow = s.screen === 'welcome' || s.screen === 'netki' || s.screen === 'home';\n"
               "    return {\n      navy: this.props.navy ?? '#121A3A',\n      devClosed:")
# With the row at the top the DEV pill is no longer under the JUMP menu, so it is hidden while the menu is open, as CHANGE LOG is.
ROW_DEV_CLOSED_866 = ('      devClosed: devOn && !s.devOpen && !s.logOpen && !s.pillsOff,\n',
                      '      devClosed: devOn && !s.devOpen && !s.logOpen && !s.jumpOpen && !s.pillsOff,\n')
ROW_BIND_866 = ("      screenMinW: L('90px', '70px'), logRight: '56px',\n",
                "      screenMinW: L('90px', '70px'), logRight: '56px',\n"
                "      rowAt: rowLow ? 'bottom: 12px' : 'top: 12px', tipLeft: rowLow ? 'above left' : 'left', tipCenter: rowLow ? 'above center' : 'center', tipRight: rowLow ? 'above' : '',\n")
# The testing guide said that PILLS is at the bottom. It names the row instead, and card 2 says where the row is.
GUIDE_866 = [
    ("PILLS at the bottom hides every yellow pill when you want a clean view of a screen.",
     "PILLS, in the row with JUMP and DEV, hides every yellow pill when you want a clean view of a screen."),
    ("PILLS at the bottom hides every yellow pill, this row included,",
     "PILLS, in the row with JUMP and DEV, hides every yellow pill, this row included,"),
    ("PÍLDORAS, abajo, oculta todas las píldoras amarillas cuando quieres ver una pantalla limpia.",
     "PÍLDORAS, en la fila de IR A y DEV, oculta todas las píldoras amarillas cuando quieres ver una pantalla limpia."),
    ("PÍLDORAS, abajo, oculta todas las píldoras amarillas, esta fila incluida,",
     "PÍLDORAS, en la fila de IR A y DEV, oculta todas las píldoras amarillas, esta fila incluida,"),
    ("Rows tagged NEW changed recently, and the tag clears once you have viewed the screen.' },",
     "Rows tagged NEW changed recently, and the tag clears once you have viewed the screen.\\n\\nThe row with JUMP sits at the top of most screens. On Welcome, the ID scan and the app home screen it sits at the bottom, where the top is taken.' },"),
    ("Las filas marcadas NUEVO cambiaron hace poco, y la marca se quita cuando ya viste la pantalla.' },",
     "Las filas marcadas NUEVO cambiaron hace poco, y la marca se quita cuando ya viste la pantalla.\\n\\nLa fila de IR A está arriba en casi todas las pantallas. En Bienvenida, en el escaneo del documento y en la pantalla de inicio de la app está abajo, porque arriba no hay lugar.' },"),
]
# The two SMS banners of the code screen slide in at the top for six seconds. They are drawn above the row of pills (35 and 40
# in Main), as a notification covers an app, and stay under the pills-back hotspots (45).
OTP_BANNERS_866 = [
    ('style="position: absolute; left: 10px; right: 10px; top: 12px; z-index: 25;', 'style="position: absolute; left: 10px; right: 10px; top: 12px; z-index: 41;'),
    ('style="position: absolute; left: 8px; right: 8px; top: 10px; z-index: 25;', 'style="position: absolute; left: 8px; right: 8px; top: 10px; z-index: 41;'),
]
# 2. Ten sentences were written inline (lang === 'es' ? … : …), where the copy registry does not look, so no list held them for
#    the translation review. In the boards they become keys of the STR tables; in Main, L('en', 'es') pairs of pcFailBody, which
#    suite/copy_registry.js reads since this build. No word on a screen changes.
INLINE_866 = {
    'Document': [
        ("draftBodyText: isChange ? (lang === 'es' ? 'No ha cambiado nada. Puedes empezar de nuevo cuando quieras.' : 'Nothing has changed. You can start over anytime.') : T.draftBody,",
         "draftBodyText: isChange ? T.exitBody : T.draftBody,"),
        ("exitTitle: 'Exit the Identity Check',", "exitTitle: 'Exit the Identity Check', exitBody: 'Nothing has changed. You can start over anytime.',"),
        ("exitTitle: 'Salir de la verificación de identidad',", "exitTitle: 'Salir de la verificación de identidad', exitBody: 'No ha cambiado nada. Puedes empezar de nuevo cuando quieras.',"),
    ],
    'Phone': [
        ("introLoginText: (this.props.path ?? 'login') === 'phoneChange' ? (lang === 'es' ? 'Ingresa tu nuevo número de celular. Te enviaremos un código por SMS para confirmarlo.' : 'Enter your new mobile number. We’ll text you a code to confirm it.') : T.introLogin,",
         "introLoginText: (this.props.path ?? 'login') === 'phoneChange' ? T.introNewNumber : T.introLogin,"),
        ("    codeHint: 'We don’t recognize that country code.',\n", "    codeHint: 'We don’t recognize that country code.',\n    introNewNumber: 'Enter your new mobile number. We’ll text you a code to confirm it.',\n"),
        ("    codeHint: 'No reconocemos ese código de país.',\n", "    codeHint: 'No reconocemos ese código de país.',\n    introNewNumber: 'Ingresa tu nuevo número de celular. Te enviaremos un código por SMS para confirmarlo.',\n"),
    ],
    'Verifying': [
        ("probBody: ((((this.props.path || 'register') === 'login') ? (lang === 'es' ? 'Por favor completa el proceso de verificación. Soporte Chivo se pondrá en contacto contigo cuando termines.' : 'Please finish the verification process. Chivo Support will contact you after you’re done.') : T.problemBody)),",
         "probBody: ((((this.props.path || 'register') === 'login') ? T.problemBodyLogin : T.problemBody)),"),
        ("succBody: (this.props.copy === 'pinReset' ? (lang === 'es' ? 'Ahora crea tu PIN nuevo.' : 'Now create your new PIN.') : this.props.copy === 'phoneChange' ? (lang === 'es' ? 'Ahora cambiemos tu número de celular.' : 'Let’s go ahead and change your phone number.') : T.successBody),",
         "succBody: (this.props.copy === 'pinReset' ? T.successBodyPin : this.props.copy === 'phoneChange' ? T.successBodyPhone : T.successBody),"),
        ("problemBody: 'Please finish the account creation process. Chivo Support will contact you after you’re done.',",
         "problemBody: 'Please finish the account creation process. Chivo Support will contact you after you’re done.', problemBodyLogin: 'Please finish the verification process. Chivo Support will contact you after you’re done.', successBodyPin: 'Now create your new PIN.', successBodyPhone: 'Let’s go ahead and change your phone number.',"),
        ("problemBody: 'Por favor completa el proceso de creación de tu cuenta. Soporte Chivo se pondrá en contacto contigo cuando termines.',",
         "problemBody: 'Por favor completa el proceso de creación de tu cuenta. Soporte Chivo se pondrá en contacto contigo cuando termines.', problemBodyLogin: 'Por favor completa el proceso de verificación. Soporte Chivo se pondrá en contacto contigo cuando termines.', successBodyPin: 'Ahora crea tu PIN nuevo.', successBodyPhone: 'Ahora cambiemos tu número de celular.',"),
    ],
}
INLINE_866['DocumentBusiness'] = INLINE_866['Document']
INLINE_KEYS_866 = {'Document': ['exitBody'], 'DocumentBusiness': ['exitBody'], 'Phone': ['introNewNumber'], 'Verifying': ['problemBodyLogin', 'successBodyPin', 'successBodyPhone']}
# Main, pcFailBody: (English, Spanish) of the five texts of the could-not-verify screen of Reset Your PIN and Change Number.
PCFAIL_866 = [
    ('You have reached the limit of identity checks for this account. Try again in 24 hours, or contact Chivo Support to reset your PIN.',
     'Alcanzaste el límite de verificaciones de identidad para esta cuenta. Inténtalo de nuevo en 24 horas, o contacta a Soporte Chivo para restablecer tu PIN.'),
    ('You have reached the limit of identity checks for this account. Try again in 24 hours, or contact Chivo Support to change your phone number.',
     'Alcanzaste el límite de verificaciones de identidad para esta cuenta. Inténtalo de nuevo en 24 horas, o contacta a Soporte Chivo para cambiar tu número de celular.'),
    ('Your ID has expired. Renew it and try again, or contact Chivo Support to reset your PIN.',
     'Tu documento está vencido. Renuévalo e inténtalo de nuevo, o contacta a Soporte Chivo para restablecer tu PIN.'),
    ('Your ID has expired. Renew it and try again, or contact Chivo Support to change your phone number.',
     'Tu documento está vencido. Renuévalo e inténtalo de nuevo, o contacta a Soporte Chivo para cambiar tu número de celular.'),
    ('Please contact Chivo Support to help reset your PIN.',
     'Por favor contacta a Soporte Chivo para ayudarte a restablecer tu PIN.'),
]

def pills_top_inline_copy_866(t, b):
    if b == 'Main':
        t = rep(t, ROW_WRAP_866[0], ROW_WRAP_866[1], b, '866 the left group of the pill row, top or bottom', n=1)
        t = rep(t, ROW_DEV_866[0], ROW_DEV_866[1], b, '866 the DEV pill, top or bottom', n=1)
        t = rep(t, ROW_LOG_866[0], ROW_LOG_866[1], b, '866 the CHANGE LOG pill, top or bottom', n=1)
        t = rep(t, ROW_TIP_LEFT_866[0], ROW_TIP_LEFT_866[1], b, '866 tooltips of JUMP and SCREEN NAME', n=2)
        t = rep(t, ROW_TIP_CENTER_866[0], ROW_TIP_CENTER_866[1], b, '866 tooltip of PILLS', n=1)
        t = rep(t, ROW_VAR_866[0], ROW_VAR_866[1], b, '866 rowLow', n=1)
        t = rep(t, ROW_BIND_866[0], ROW_BIND_866[1], b, '866 rowAt and the tooltip sides', n=1)
        t = rep(t, ROW_DEV_CLOSED_866[0], ROW_DEV_CLOSED_866[1], b, '866 DEV hidden while the JUMP menu is open', n=1)
        for a, z in GUIDE_866:
            t = rep(t, a, z, b, '866 testing guide: where the row is', n=1)
        if 'data-tip-at="above' in t: raise SystemExit('Main: a tooltip of the pill row still opens upward only')
        for en, es in PCFAIL_866:
            t = rep(t, "(s.lang === 'es' ? '%s' : '%s')" % (es, en), "L('%s', '%s')" % (en, es), b, '866 pcFailBody as an L pair', n=1)
        if "s.lang === 'es' ? '" in t.split('pcFailBody:')[1].split('\n')[0]: raise SystemExit('Main: pcFailBody still holds inline text')
    if b == 'Otp':
        for a, z in OTP_BANNERS_866:
            t = rep(t, a, z, b, '866 SMS banner above the row of pills', n=1)
    if b in INLINE_866:
        for k in INLINE_KEYS_866[b]:
            if re.search(r'\b%s\b' % k, t): raise SystemExit('%s: the key %s that build 866 adds is already in use' % (b, k))
        for a, z in INLINE_866[b]:
            t = rep(t, a, z, b, '866 an inline sentence into the STR table, for the NEW COPY list', n=1)
    return t

# ---- build 867 (Jeff, Dec 29, 2026, 7:34 and 7:35 PM ET) -----------------------------------------------------------------
# 1. "plese do that." and "do it", of the ID scan's outage screens, where the row of test pills still sat at the bottom and
#    covered Exit: the scan board tells the frame around it (Main) when it shows a screen of the app and not Netki's capture.
#    Those are its two outage screens and the verifying screens (step done). The JUMP rows R14 and R15 open the verifying
#    screens with the row at the top already; reached through the scan they had it at the bottom, over Not Now and Exit for
#    Now. During the capture the row stays at the bottom, because the NEXT SCAN pill is in the top strip there.
# 2. "please add this", of the bar title Verificación: copy_entries() lists it (COPY_BEFORE_BASE, further down).
# 3. "Change CHIVO, S.A. de C.V. · v4.00 so it says CHIVO, S.A. de C.V. · v4.00 Build ### where ### will be supplied by
#    engineering.": the footer line of Welcome, the same in both languages, and the DEV row App version.
ROW_LOW_867 = ("    var rowLow = s.screen === 'welcome' || s.screen === 'netki' || s.screen === 'home';\n",
               "    // Build 867: the ID scan keeps the row at the bottom only during Netki's capture. On the screens of the app that the\n"
               "    // scan board shows itself, its two outage screens and the verifying screens, the board says so (netkiApp) and the\n"
               "    // row sits at the top, where it does not cover Exit, Not Now or Exit for Now.\n"
               "    var rowLow = s.screen === 'welcome' || (s.screen === 'netki' && !s.netkiApp) || s.screen === 'home';\n")
ROW_HANDLER_867 = ("      devReport: function (rows) { self.setState({ childRows: rows }); },\n",
                   "      devReport: function (rows) { self.setState({ childRows: rows }); },\n"
                   "      netkiAppScreen: function (own) { if (!!self.state.netkiApp !== !!own) self.setState({ netkiApp: !!own }); },\n")
ROW_MOUNT_867 = ('quit="{{netkiQuit}}" navy="{{navy}}" barLabel="{{netkiBar}}"',
                 'quit="{{netkiQuit}}" onAppScreen="{{netkiAppScreen}}" navy="{{navy}}" barLabel="{{netkiBar}}"')
NETKI_867 = [
    ('"report":{"editor":null},"$preview"', '"report":{"editor":null},"onAppScreen":{"editor":null},"$preview"', '867 the prop onAppScreen is declared'),
    ("    this.lastReport = '';\n    this.timer = null;\n", "    this.lastReport = '';\n    this.lastOwn = null;\n    this.timer = null;\n", '867 lastOwn'),
    ("  componentDidMount() { this.schedule(); this.report(); }\n  componentDidUpdate() { this.schedule(); this.report(); }\n",
     "  componentDidMount() { this.schedule(); this.report(); this.tellFrame(); }\n  componentDidUpdate() { this.schedule(); this.report(); this.tellFrame(); }\n",
     '867 the board tells the frame after it mounts and after every update'),
    ("  payload() {\n",
     "  // Build 867, prototype only: tells the frame around the board (Main) whether the board shows a screen of the app, one of\n"
     "  // the two outage screens or the verifying screen, and not Netki's capture. The frame keeps its row of test pills at the\n"
     "  // bottom during the capture, whose top strip holds the NEXT SCAN pill, and at the top on the app's screens.\n"
     "  tellFrame() {\n"
     "    if (typeof this.props.onAppScreen !== 'function') return;\n"
     "    var st = this.state.step, own = st === 'outStart' || st === 'outSend' || st === 'done';\n"
     "    if (own === this.lastOwn) return;\n"
     "    this.lastOwn = own;\n"
     "    this.props.onAppScreen(own);\n"
     "  }\n"
     "  payload() {\n", '867 tellFrame'),
]
# The footer line: the version, a space, the word Build and the build number. ### is what the prototype shows for the number.
BUILD_NO_867 = 'Build ###'
FOOTER_867 = ('letter-spacing: 0.02em; white-space: nowrap">CHIVO, S.A. de C.V. · ' + VERSION_858 + '</p>',
              'letter-spacing: 0.02em; white-space: nowrap">CHIVO, S.A. de C.V. · ' + VERSION_858 + ' ' + BUILD_NO_867 + '</p>')
DEV_867 = (DEV_858[1].split("      { k: L('Not built', 'No construido')")[0],
           "      { k: L('App version', 'Versión de la app'), v: L('The footer line ends with the version and the build number of the installed app: “v” and the version number, a space, the word “Build” and the build number"
           "\\nVersion number: iOS CFBundleShortVersionString, Android versionName, read from the installed build, never typed in"
           "\\nBuild number: supplied by engineering, read from the installed build (normally iOS CFBundleVersion, Android versionCode), never typed in"
           "\\nThe line is the same in English and Spanish"
           "\\nDemo values: " + VERSION_858 + " and ###. ### stands for the build number; it is not the prototype’s own build number, which the test pills show under the logo', "
           "'La línea al pie termina con la versión y el número de compilación de la app instalada: “v” y el número de versión, un espacio, la palabra “Build” y el número de compilación"
           "\\nNúmero de versión: iOS CFBundleShortVersionString, Android versionName, leído de la compilación instalada, nunca escrito a mano"
           "\\nNúmero de compilación: lo proporciona ingeniería, leído de la compilación instalada (normalmente iOS CFBundleVersion, Android versionCode), nunca escrito a mano"
           "\\nLa línea es igual en inglés y en español"
           "\\nValores de demostración: " + VERSION_858 + " y ###. ### representa el número de compilación; no es el número de compilación del prototipo, que las píldoras de prueba muestran bajo el logo') },\n")

def outage_row_footer_867(t, b):
    if b == 'Main':
        t = rep(t, ROW_LOW_867[0], ROW_LOW_867[1], b, '867 the scan keeps the row at the bottom only during the capture', n=1)
        t = rep(t, ROW_HANDLER_867[0], ROW_HANDLER_867[1], b, '867 netkiAppScreen: what the scan board reports', n=1)
        t = rep(t, ROW_MOUNT_867[0], ROW_MOUNT_867[1], b, '867 the scan board gets onAppScreen', n=1)
        t = rep(t, FOOTER_867[0], FOOTER_867[1], b, '867 Build ### on the footer line of Welcome', n=1)
        t = rep(t, DEV_867[0], DEV_867[1], b, '867 DEV row App version: the build number', n=1)
    if b == 'Netki':
        for a, c, what in NETKI_867:
            t = rep(t, a, c, b, what, n=1)
    return t

# ---- build 869 (Jeff, Dec 29, 2026, in the functional changes chat, of the tray "Turn On Notifications" on Home) -------------------------
# 9:09 PM ET: "we had established the line or grip was wrong because it means that the user can drag which you cant". 9:59 PM: "i think if there
# is a grip then the tabs need to be swipe to close. if thats not the behavior the grips should be removed fro everywhere". 10:11 PM, of a note
# that would have told engineering to switch swiping off: "i dont think we need to purposefully remove or prevent swiping from trayis if ios or
# android natively allow it. i just dot think we should have the grips".
# No tray has a handle. Build 842 had kept it on the trays that a tap outside closes, 19 of the 27. The title stays 35px under the tray's top
# edge: 12 + 5 + 18 with the handle, 35px of padding without it, which is how the trays that never had one are built. What a tray does is
# unchanged. Nothing is said to engineering about swiping: a tray may be swiped away where the phone does that by itself, and the app neither
# adds nor blocks it.
GRIPS_869 = {'Contact': 1, 'Declaration': 1, 'Document': 5, 'DocumentBusiness': 6, 'FundsBusiness': 1, 'FundsPersonal': 1, 'Home': 1, 'Outcome': 1, 'Pep': 1, 'Verifying': 1}
GRIP_869 = 'width: 40px; height: 5px; border-radius: 999px; background: #D3D6E2'
def no_grips_869(t, b):
    if b in GRIPS_869:
        t = rep(t, 'padding: 12px 20px 20px; display: flex; flex-direction: column">\n<div aria-hidden="true" style="align-self: center; ' + GRIP_869 + '; margin-bottom: 18px"></div>\n',
                'padding: 35px 20px 20px; display: flex; flex-direction: column">\n', b, '869 tray without its handle', n=GRIPS_869[b])
    if GRIP_869 in t:
        raise SystemExit('%s: a tray still has a handle after build 869' % b)
    return t

# ---- build 870 (Jeff, Dec 29, 2026, in the functional changes chat, of the tray "Turn On Notifications") ---------------------------------------
# 10:03 PM ET: "i think this text could be better". Of the text proposed for Home's tray, 10:25 PM: "approved". Of the last sentence on the two
# other trays, 10:32 PM: "yes". The sentence the three trays share said "Allow notifications on the next screen.", but what comes next is the
# phone's own prompt, so it now says what to do there: "When your phone asks, tap Allow." (the prompt's button is Allow / Permitir). Home's first
# sentence said the same thing twice ("Get notified ... and get alerts"). The first sentences of the two other trays are unchanged. Copy only.
NOTIF_870 = [("notifNext: ' Allow notifications on the next screen.'", "notifNext: ' When your phone asks, tap Allow.'", '870 notification tray, last sentence en'),
             ("notifNext: ' Permite las notificaciones en la siguiente pantalla.'", "notifNext: ' Cuando tu teléfono pregunte, toca Permitir.'", '870 notification tray, last sentence es')]
NOTIF_HOME_870 = [("notifBody: 'Get notified the moment you receive money, and get alerts that help keep your account secure.'", "notifBody: 'Know the moment money arrives, and get security alerts for your account.'", '870 Home tray, first sentence en'),
                  ("notifBody: 'Recibe un aviso en cuanto te llegue dinero, y alertas que ayudan a mantener tu cuenta segura.'", "notifBody: 'Entérate en cuanto te llegue dinero y recibe alertas de seguridad de tu cuenta.'", '870 Home tray, first sentence es')]
def notif_copy_870(t, b):
    if b in ('Home', 'Outcome', 'Verifying'):
        for a, c, what in NOTIF_870 + (NOTIF_HOME_870 if b == 'Home' else []):
            t = rep(t, a, c, b, what, n=1)
    return t

# ---- build 871: with the pills off, a double click or a double tap anywhere brings them back (Jeff, Dec 29, 2026) ----
# "on the master prorotype when you turn off the pills lets change the setting to turn them back on just double click
# any where on the prorotype". Until now two invisible hotspots in the bottom-right corner did it. The frame's own
# element hears every click in the capture phase (onClickCapture: the rig counts only onClick as a control, and no
# board stops a click from bubbling, so capture and bubble are the same in the page). Two clicks within half a second
# and 30px of each other bring the pills back, unless one of them landed on a button, a link, a key or a field, which
# stay the app's own: a PIN with the same digit twice leaves the pills hidden. The second click also counts when the
# system itself calls it a double click (detail of 2 or more), so that a slower double-click speed set on the computer
# is honoured; the click before it must still have been one on the screen and not on a control. Clicks and not
# pointerup, because on a touch screen the click of a tap is aimed after pointerup, and a pill that had just appeared
# under the finger would take it. The hotspots are gone. One button is left for the keyboard and for screen readers,
# SHOW PILLS: it sits where the row of pills starts (left: 12px and the row's own top or bottom), so it never lies over
# the app's own controls; it shows, and takes a click, only while it has the focus, and only the keyboard can give it
# the focus, because without the focus no pointer reaches it. While the pills are off the frame sets touch-action:
# manipulation, so that a phone's browser does not take the second tap for a zoom. Looked at in the real viewer with
# splash26/look_pills_back.py: React's root container there is div#dc-root, below <body>, and it is the element that
# listens for clicks, which is what makes iOS send a click for a tap on plain text (not checked on an iPhone).
MAIN_871 = [
    ('<div data-lang="{{lang}}" style="width: 390px; height: 844px; position: relative; overflow: hidden;',
     '<div data-lang="{{lang}}" onClickCapture="{{pillsTap}}" style="width: 390px; height: 844px; position: relative; overflow: hidden;',
     '871 the frame hears every click first (onClickCapture)'),
    ('Two transparent hotspots in the bottom-right corner bring the pills back (see "pills back" below). -->',
     'A double click or a double tap anywhere on the screen that is not a control brings the pills back (see "pills back" below). -->',
     '871 comment of the PILLS switch'),
    ('<style>button[style*="rgba(8, 6, 40, 0.9)"]{display:none !important}</style>',
     '<style>button[style*="rgba(8, 6, 40, 0.9)"]{display:none !important}[data-lang]{touch-action:manipulation}[data-pills-back]:focus{opacity:1 !important;pointer-events:auto !important}</style>',
     '871 pills off: no double-tap zoom, and the keyboard button shows and takes a click while it has the focus'),
    ('for a clean view of the screen. Tap the bottom-right corner of the screen to bring them back." data-tip-es=',
     'for a clean view of the screen. Double-click or double-tap anywhere on the screen to bring them back." data-tip-es=',
     '871 PILLS tooltip, English'),
    ('para ver la pantalla limpia. Toca la esquina inferior derecha de la pantalla para verlas de nuevo." data-tip-at=',
     'para ver la pantalla limpia. Haz doble clic o doble toque en cualquier parte de la pantalla para verlas de nuevo." data-tip-at=',
     '871 PILLS tooltip, Spanish'),
    ('<!-- Pills back: while the pills are off, two transparent hotspots in the bottom-right corner (right edge and bottom edge, clear of the 350px buttons) bring every pill back, and a toast says so for three seconds after they were hidden. Prototype only. -->\n<sc-if value="{{pillsOff}}" hint-placeholder-val="{{ false }}">\n<button type="button" onClick="{{showPills}}" aria-label="{{showPillsLabel}}" title="{{showPillsLabel}}" style="position: absolute; right: 0; bottom: 0; width: 20px; height: 72px; z-index: 45; border: 0; padding: 0; margin: 0; background: transparent; cursor: pointer"></button>\n<button type="button" onClick="{{showPills}}" aria-label="{{showPillsLabel}}" title="{{showPillsLabel}}" style="position: absolute; right: 0; bottom: 0; width: 120px; height: 10px; z-index: 45; border: 0; padding: 0; margin: 0; background: transparent; cursor: pointer"></button>\n</sc-if>',
     '<!-- Pills back: while the pills are off, a double click or a double tap anywhere on the screen that is not a button, a link, a key or a field brings every pill back (pillsTap, on the frame\'s own element), and a toast says so for three seconds after they were hidden. The one button here is for the keyboard and for screen readers: it sits where the row of pills starts, and it shows, and takes a click, only while it has the focus, which a pointer cannot give it. Prototype only. -->\n<sc-if value="{{pillsOff}}" hint-placeholder-val="{{ false }}">\n<button type="button" data-pills-back="1" onClick="{{showPills}}" style="position: absolute; left: 12px; {{rowAt}}; z-index: 45; height: 28px; padding: 0 9px; border-radius: 999px; border: 1px solid #F9AE00; background: #080628; color: #F9AE00; font-size: 10px; font-weight: 600; letter-spacing: 0.05em; white-space: nowrap; cursor: pointer; opacity: 0; pointer-events: none">{{showPillsText}}</button>\n</sc-if>',
     '871 the corner hotspots go; one button for the keyboard'),
    ('To bring the pills back, tap the bottom-right corner of the screen. Two invisible hotspots live there, one along the right edge and one along the bottom edge, both clear of the app’s buttons. On a computer the cursor changes and a tooltip appears when you are over them.',
     'To bring the pills back, double-click anywhere on the screen, or double-tap on a phone. A tap on a button, a link, a key or a field stays the app’s own, so entering a PIN with the same digit twice leaves the pills hidden. With a keyboard, press Tab until SHOW PILLS appears, then Enter.',
     '871 testing guide card 8, English'),
    ('Para que vuelvan, toca la esquina inferior derecha de la pantalla. Ahí hay dos zonas invisibles, una a lo largo del borde derecho y otra a lo largo del borde inferior, lejos de los botones de la app. En una computadora, el cursor cambia y aparece una descripción al pasar por encima.',
     'Para que vuelvan, haz doble clic en cualquier parte de la pantalla, o doble toque en un teléfono. Un toque en un botón, un enlace, una tecla o un campo sigue siendo de la app, así que ingresar un PIN con el mismo dígito dos veces deja las píldoras ocultas. Con teclado, pulsa Tab hasta que aparezca MOSTRAR PÍLDORAS y luego Enter.',
     '871 testing guide card 8, Spanish'),
    ('The corner hotspots (showPills) bring everything back.',
     'A double click or a double tap anywhere but on a control (pillsTap) brings everything back; showPills is the keyboard button.',
     '871 comment of togglePills'),
    ('      showPills: function () { if (self.toastTimer) clearTimeout(self.toastTimer); self.setState({ pillsOff: false, pillsToast: false }); },\n',
     '      showPills: function () { self.pillsTapLast = null; if (self.toastTimer) clearTimeout(self.toastTimer); self.setState({ pillsOff: false, pillsToast: false }); },\n      // Pills back (build 871): while the pills are off, two clicks or taps within half a second and 30px of each other, anywhere on the screen but on a control, bring them back; so does a second click that the system itself counts as a double click (detail 2 or more: it follows the double-click speed set on the computer). The frame\'s element hears every click first (onClickCapture). A click on a button, a link, a key or a field is the app\'s own: it never counts and it breaks a pair, so a PIN with the same digit twice leaves the pills hidden.\n      pillsTap: function (e) {\n        if (!self.state.pillsOff || !e) return;\n        var el = e.target, at = typeof e.timeStamp === \'number\' ? e.timeStamp : Date.now(), x = e.clientX || 0, y = e.clientY || 0, last = self.pillsTapLast;\n        if (el && el.closest && el.closest(\'button, a, input, select, textarea, label, [role="button"], [role="radio"], [role="option"], [role="checkbox"], [role="switch"], [contenteditable="true"]\')) { self.pillsTapLast = null; return; }\n        if (last && (e.detail >= 2 || (at >= last.at && at - last.at <= 500 && Math.abs(x - last.x) <= 30 && Math.abs(y - last.y) <= 30))) {\n          self.pillsTapLast = null;\n          try { var sel = typeof window !== \'undefined\' && window.getSelection && window.getSelection(); if (sel && sel.removeAllRanges) sel.removeAllRanges(); } catch (err) {}\n          if (self.toastTimer) clearTimeout(self.toastTimer);\n          self.setState({ pillsOff: false, pillsToast: false });\n          return;\n        }\n        self.pillsTapLast = { at: at, x: x, y: y };\n      },\n',
     '871 pillsTap: two clicks close together bring the pills back'),
    ('      togglePills: function () { var off = !s.pillsOff, toast = off && !self.toastShown;',
     '      togglePills: function () { self.pillsTapLast = null; var off = !s.pillsOff, toast = off && !self.toastShown;',
     '871 the PILLS switch forgets the last click, so every time the pills are hidden the count starts afresh'),
    ("L('Pills hidden. Tap the bottom-right corner of the screen to bring them back.', 'Píldoras ocultas. Toca la esquina inferior derecha de la pantalla para verlas de nuevo.')",
     "L('Pills hidden. Double-click or double-tap anywhere to bring them back.', 'Píldoras ocultas. Haz doble clic o doble toque en cualquier parte para verlas de nuevo.')",
     '871 the toast'),
    ("      showPillsLabel: L('Show the test pills again', 'Volver a mostrar las píldoras de prueba'),",
     "      showPillsText: L('SHOW PILLS', 'MOSTRAR PÍLDORAS'),",
     '871 the keyboard button reads SHOW PILLS'),
]

def pills_back_871(t, b):
    if b == 'Main':
        for a, c, what in MAIN_871:
            t = rep(t, a, c, b, what, n=1)
        if 'showPillsLabel' in t or 'transparent hotspots' in t:
            raise SystemExit('Main: something of the corner hotspots is left')
    return t

# ---- build 872 (Jeff, Dec 30, 2026, 9:55 AM ET, in the UI chat, of the question whether Spanish should say "Compilación"
# in place of "Build" on Welcome's footer line): "use the spanish word when spanish is selected."
# The footer line is one L() pair now, `footerLine`, and no longer static text: English keeps
# "CHIVO, S.A. de C.V. · v4.00 Build ###", Spanish reads "CHIVO, S.A. de C.V. · v4.00 Compilación ###". Only the word
# follows the language; the company name, the version and the build number do not. suite/copy_registry.js reads the pair
# (MAIN_L_KEEP), so the line stays on the list of new and changed copy, under the key Main.L:footerLine:<English>, and the
# static key Main.text:CHIVO… is gone. The DEV row App version says which word goes with which language: five cases, one
# a line, as before. The word is capitalised like "Build"; the Spanish reviewers have the last word on that.
FOOTER_EN_872 = 'CHIVO, S.A. de C.V. · ' + VERSION_858 + ' ' + BUILD_NO_867
FOOTER_ES_872 = 'CHIVO, S.A. de C.V. · ' + VERSION_858 + ' Compilación ###'
MAIN_872 = [
    (FOOTER_867[1], 'letter-spacing: 0.02em; white-space: nowrap">{{footerLine}}</p>',
     '872 the footer line of Welcome is bound, so that it can follow the language'),
    ("      footerTop: s.pillsOff ? '800px' : '786px',\n",
     "      footerTop: s.pillsOff ? '800px' : '786px',\n      footerLine: L('" + FOOTER_EN_872 + "', '" + FOOTER_ES_872 + "'),\n",
     '872 the footer line in English and in Spanish'),
    ("a space, the word “Build” and the build number\\nVersion number:",
     "a space, the word for build and the build number\\nVersion number:", '872 DEV row App version, English, the first case'),
    ("\\nThe line is the same in English and Spanish\\nDemo values:",
     "\\nThe word for build follows the app’s language: “Build” in English, “Compilación” in Spanish. The company name, the version and the build number are the same in both\\nDemo values:",
     '872 DEV row App version, English, the case of the language'),
    ("un espacio, la palabra “Build” y el número de compilación\\nNúmero de versión:",
     "un espacio, la palabra para compilación y el número de compilación\\nNúmero de versión:", '872 DEV row App version, Spanish, the first case'),
    ("\\nLa línea es igual en inglés y en español\\nValores de demostración:",
     "\\nLa palabra para compilación sigue el idioma de la app: “Build” en inglés, “Compilación” en español. El nombre de la empresa, la versión y el número de compilación son iguales en ambos\\nValores de demostración:",
     '872 DEV row App version, Spanish, the case of the language'),
]


def footer_word_872(t, b):
    if b == 'Main':
        for a, c, what in MAIN_872:
            t = rep(t, a, c, b, what, n=1)
        if '>CHIVO, S.A. de C.V.' in t:
            raise SystemExit('Main: a footer line is still written as static text')
    return t

# ---- build 873 (Jeff, Dec 30, 2026, 11:23 AM ET, in the animation chat, of "Add a size switch to the test pills (Galaxy A16,
# 360 × 800, 360 × 780, iPhone SE, 320 × 569, each with its bars), so you and the reviewers judge on the phones people have.
# Nothing changes at 390 × 844.": "Agree lets do this"). It follows his data on the phones of the active accounts
# (claude/chivo-screen-size-analysis-2026-12-30.md): 64% are narrower than the prototype and 52% shorter.
# 1 The frame is a variable. Every board says width: var(--fw, 390px); height: var(--fh, 844px) where it said
#   width: 390px; height: 844px (exact counts per board, FRAMES_873), so a board on its own is 390 × 844 as before.
# 2 Main draws the app inside a box of its own, the phone (data-phone), and the test controls stay outside it, on the
#   390 × 844 board, where they were. The phone carries data-size, and six rules in Main's helmet set the variables for it:
#   --fw and --fh the frame the phone leaves the app, --ft how far the frame is lifted so that the header's 51px for the
#   status bar become the phone's own status bar, --sh the screen height, --st the status bar, --tb what Welcome's tray
#   grows by, --dk the scale at which Welcome's dots cover the screen. The frame is H + 51 − status bar − (max(20, bottom
#   inset + 8) − 20): rule 9 of the small-screen page. The Android sizes take a 24dp status bar and the 48dp three-button
#   bar, which is what Galaxy phones ship with; the iPhone SE a 20pt status bar and no bar below.
# 3 The custom properties are set by a style sheet and only read in style attributes, because a viewer that turns a
#   style attribute into an object may not keep a property whose name starts with two dashes.
# 4 Welcome is drawn from the top in the prototype. Here its tray, its two buttons and its footer line are held to the
#   bottom edge and grow by the bottom inset, its top row sits under the status bar, and its dots and wordmark cover the
#   screen from the centre: what the engineering package of build 824 does (ChivoWelcome.tsx). At 390 × 844 every value
#   computes to what it was.
# 5 The SIZE pill is a test control like the others (the pills' shared style, so PILLS: OFF hides it and the opening
#   animation fades it in), at left 12, top 133 of the board: over the band between the title bar and the title on every
#   screen and at every size, and never moving, so it can be tapped again and again. The phone is centred, 44px from the
#   top when it is 800 high or less, so that the row of test pills sits above it, and at the bottom otherwise.
# No screen of the app is fitted to the small sizes by this build: what breaks there shows, and is fixed in later builds.
FRAME_873 = 'width: 390px; height: 844px'
FRAME_VAR_873 = 'width: var(--fw, 390px); height: var(--fh, 844px)'
FRAMES_873 = {'AccountType': 1, 'Accounts': 1, 'Address': 1, 'BiometricOffer': 4, 'Contact': 2, 'Declaration': 2, 'Document': 8,
              'DocumentBusiness': 9, 'FundsBusiness': 2, 'FundsPersonal': 2, 'Home': 4, 'Netki': 3, 'Otp': 1, 'Outcome': 4, 'Pep': 2,
              'Phone': 5, 'PhoneChange': 1, 'PhoneChangeResult': 1, 'PinDone': 1, 'PinEnter': 1, 'PinNew': 1, 'PrivacyLogin': 1,
              'PrivacyLoginEs': 1, 'PrivacyRegister': 1, 'PrivacyRegisterEs': 1, 'Profile': 1, 'ReviewStatus': 1, 'Unlock': 3, 'Verifying': 5}
# The stand-ins for the phone's own alerts were centred by a fixed left edge: they are centred in the frame now.
ALERT_873 = ('position: absolute; left: 60px; top: 330px; width: 270px', 'position: absolute; left: calc((var(--fw, 390px) - 270px) / 2); top: 330px; width: 270px')
ALERTS_873 = {'BiometricOffer': 1, 'Document': 1, 'DocumentBusiness': 1, 'Home': 1, 'Outcome': 1, 'Verifying': 1}
HUD_873 = ('position: absolute; left: 125px; top: 340px; width: 140px', 'position: absolute; left: calc((var(--fw, 390px) - 140px) / 2); top: 340px; width: 140px')
SIZES_873 = [  # key, the pill's text, screen width, screen height, status bar, bottom inset (48 = the three-button bar)
    ('', '390 × 844', 390, 844, None, None),
    ('a16', 'GALAXY A16', 384, 832, 24, 48),
    ('c800', '360 × 800', 360, 800, 24, 48),
    ('c780', '360 × 780', 360, 780, 24, 48),
    ('se', 'IPHONE SE', 375, 667, 20, 0),
    ('z569', '320 × 569', 320, 569, 24, 48),
]
SIZE_LIFT_873 = 15   # on every other size the frame of the app starts 15px above the top of the board (the phone at 36px - its status bar, the frame --ft above it), so a screen stands at the same height on all of them
def size_frame_873(h, st, nb): return h + 51 - st - (max(20, nb + 8) - 20)
def size_css_873():
    out = []
    for key, name, w, h, st, nb in SIZES_873[1:]:
        out.append('[data-size="%s"]{--fw:%dpx;--fh:%dpx;--ft:%dpx;--sh:%dpx;--st:%dpx;--tb:%dpx;--dk:%.5f}'
                   % (key, w, size_frame_873(h, st, nb), st - 51, h, st, max(nb, 30) - 30, max(w / 390, h / 844)))
    out.append('[data-size]:not([data-size=""]) [data-wclip]{transform:scale(var(--dk,1))}')
    # the SIZE pill takes taps SIZE_LIFT_873 px beyond itself: above it at 390 x 844 (low), below it on the other sizes (high), where it stands that much higher
    out.append('[data-size-hit]::before{content:"";position:absolute;left:-1px;right:-1px;top:-%dpx;height:%dpx}[data-size-hit="high"]::before{top:auto;bottom:-%dpx}' % (SIZE_LIFT_873 + 1, SIZE_LIFT_873, SIZE_LIFT_873 + 1))
    return ''.join(out)
SIZES_JS_873 = 'var CHIVO_SIZES = [' + ', '.join("{ key: '%s', name: '%s', w: %d, h: %d, st: %d, nav: %s }" % (k, n, w, h, st or 0, 'true' if nb else 'false') for k, n, w, h, st, nb in SIZES_873) + '];\n'
SIZE_TIP_EN_873 = ('Prototype only. SIZE shows every screen on the phones Chivo’s accounts have, each with the phone’s own button bar and, with PILLS: OFF, its clock. Tap for the next one.'
                   '&#10;390 × 844: the design size, an iPhone 13 (4% of phones).&#10;GALAXY A16: 384 × 832, the most common phone (23%).'
                   '&#10;360 × 800: Honor and Redmi (15%; one phone in five is 360 wide).&#10;360 × 780: the low end of the usual phones (2%).'
                   '&#10;IPHONE SE: 375 × 667, the small iPhone (507 accounts).&#10;320 × 569: the smallest size in real use (344 accounts).')
SIZE_TIP_ES_873 = ('Solo en el prototipo. TAMAÑO muestra cada pantalla en los teléfonos que tienen las cuentas de Chivo, cada uno con la barra de botones del propio teléfono y, con PÍLDORAS: NO, su reloj. Toca para pasar al siguiente.'
                   '&#10;390 × 844: el tamaño de diseño, un iPhone 13 (4 % de los teléfonos).&#10;GALAXY A16: 384 × 832, el teléfono más común (23 %).'
                   '&#10;360 × 800: Honor y Redmi (15 %; uno de cada cinco teléfonos mide 360 de ancho).&#10;360 × 780: el extremo bajo de los teléfonos habituales (2 %).'
                   '&#10;IPHONE SE: 375 × 667, el iPhone pequeño (507 cuentas).&#10;320 × 569: el tamaño más pequeño en uso real (344 cuentas).')
PHONE_OPEN_873 = ('<!-- SIZE (build 873): the phone. Every screen of the app is drawn inside this box; the test controls of this board (the row of pills, SIZE, the JUMP, DEV and CHANGE LOG panels, the guide) stay outside it. At 390 × 844 it is the board itself: it clips nothing and has no background of its own (a second navy under the viewer’s rounded corners made their edge harder in the real viewer; look_viewer.py found it). With SIZE on another phone it takes that phone’s screen size, data-size names the phone, and the rules for data-size in the helmet set the frame the phone leaves the app (--fw, --fh, lifted by --ft so that the header’s 51px for the status bar are the phone’s own), which every board reads. -->\n'
                  '<div data-phone="1" data-size="{{sizeKey}}" style="position: absolute; left: {{phLeft}}; top: {{phTop}}; width: {{phW}}; height: {{phH}}; overflow: {{phClip}}; background: {{phBg}}; {{phEdge}}">\n')
BARS_873 = ('<!-- SIZE: the phone’s own bars, drawn only on the other sizes. The status bar (the clock and the battery) is the top --st px; where the row of test pills stands on it, at the top of most screens, it is drawn only with PILLS: OFF, so that the clock does not show between the pills; the three-button bar of an Android phone is the bottom 48px, and the frame ends 12px under its top edge, so that a main button sits 8px above it. Neither takes a tap. -->\n'
            '<sc-if value="{{sizeBars}}" hint-placeholder-val="{{ false }}">\n'
            '<div aria-hidden="true" data-os-bar="status" style="position: absolute; left: 0; right: 0; top: 0; height: var(--st, 0px); z-index: 33; box-sizing: border-box; padding: 0 16px; display: flex; align-items: center; justify-content: space-between; color: #FFFFFF; font-family: system-ui, sans-serif; font-size: 12px; line-height: 1; font-weight: 600; letter-spacing: 0.02em; mix-blend-mode: difference; pointer-events: none"><span>9:41</span><svg width="24" height="12" viewBox="0 0 24 12" fill="none" style="display: block"><rect x="0.5" y="0.5" width="20" height="11" rx="3" stroke="#FFFFFF" stroke-opacity="0.6"></rect><rect x="2" y="2" width="15" height="8" rx="1.5" fill="#FFFFFF"></rect><rect x="22" y="4" width="2" height="4" rx="1" fill="#FFFFFF" fill-opacity="0.6"></rect></svg></div>\n'
            '</sc-if>\n'
            '<sc-if value="{{sizeNav}}" hint-placeholder-val="{{ false }}">\n'
            '<div aria-hidden="true" data-os-bar="nav" style="position: absolute; left: 0; right: 0; bottom: 0; height: 48px; z-index: 33; box-sizing: border-box; padding: 0 48px; display: flex; align-items: center; justify-content: space-between; background: #000000; pointer-events: none">'
            '<svg width="18" height="18" viewBox="0 0 18 18" fill="none" stroke="#D9D9D9" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" style="display: block"><path d="M4 3.5v11M9 3.5v11M14 3.5v11"></path></svg>'
            '<svg width="18" height="18" viewBox="0 0 18 18" fill="none" stroke="#D9D9D9" stroke-width="1.6" style="display: block"><rect x="3" y="3" width="12" height="12" rx="3.5"></rect></svg>'
            '<svg width="18" height="18" viewBox="0 0 18 18" fill="none" stroke="#D9D9D9" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" style="display: block"><path d="M11.5 3.5L6 9l5.5 5.5"></path></svg>'
            '</div>\n'
            '</sc-if>\n'
            '</div>\n')
SIZE_PILL_873 = ('<!-- SIZE (build 873). Prototype only: shows the app on the phones Chivo’s accounts have (Jeff’s data of Dec 30, 2026). One tap goes to the next size. The pill keeps its place on the screen: at the left under the title bar (133px under the top of the frame; on the home screen 163, clear of the account chip; on the ID check’s own screens 201, under that board’s two pills at the left). On the other sizes the frame starts 15px higher, and the pill with it. So that a second tap in the same place still lands, the button takes taps 15px beyond the pill, above it at 390 × 844 and below it on the other sizes (data-size-hit and its rule in the helmet): the area that takes the tap never moves. Not drawn while a panel is open or with PILLS: OFF. -->\n'
                 '<sc-if value="{{jumpClosed}}" hint-placeholder-val="{{ true }}">\n'
                 '<button type="button" onClick="{{cycleSize}}" aria-label="Demo: the size of the phone" data-size-hit="{{sizeHit}}" data-tip="' + SIZE_TIP_EN_873 + '" data-tip-es="' + SIZE_TIP_ES_873 + '" data-tip-at="left" '
                 'style="position: absolute; left: 12px; {{sizeAt}}; z-index: 40; height: 28px; padding: 0 10px; border-radius: 999px; border: 1px solid #F9AE00; background: rgba(8, 6, 40, 0.9); color: #F9AE00; font-size: 10px; font-weight: 600; letter-spacing: 0.08em; white-space: nowrap; cursor: pointer">{{sizeLabel}}</button>\n'
                 '</sc-if>\n')
W_UP_873 = ' + (var(--sh, 844px) - 844px) / 2)'   # Welcome's dots and wordmark keep their place about the centre of the screen
MAIN_873 = [  # (old, new, how many, what)
    ("onClickCapture=\"{{pillsTap}}\" style=\"width: 390px; height: 844px; position: relative; overflow: hidden; font-family: 'Articulat CF', system-ui, sans-serif; background: {{navy}}; color: #FFFFFF\">",
     "onClickCapture=\"{{pillsTap}}\" style=\"width: 390px; height: 844px; position: relative; overflow: hidden; font-family: 'Articulat CF', system-ui, sans-serif; background: {{stageBg}}; color: #FFFFFF\">", 1, '873 the board behind the phone'),
    ('<div style="position: absolute; left: 0; top: 0; width: 390px; height: 844px; box-sizing: border-box; background',
     '<div style="position: absolute; left: 0; top: var(--ft, 0px); ' + FRAME_VAR_873 + '; box-sizing: border-box; background', 1, '873 the frame of the updated terms screen'),
    ('data-splash="art" style="position: absolute; left: 0; top: 0; width: 390px; height: 844px; display: block; pointer-events: none">',
     'data-splash="art" data-wclip="1" style="position: absolute; left: calc((var(--fw, 390px) - 390px) / 2); top: calc((var(--sh, 844px) - 844px) / 2); width: 390px; height: 844px; display: block; pointer-events: none">', 1, '873 Welcome: the dots cover the screen from its centre'),
    ('<canvas ref="{{splashRef}}" aria-hidden="true" style="position: absolute; left: 0; top: 0; width: 390px; height: 844px; display: block; pointer-events: none">',
     '<canvas ref="{{splashRef}}" aria-hidden="true" data-wclip="1" style="position: absolute; left: calc((var(--fw, 390px) - 390px) / 2); top: calc((var(--sh, 844px) - 844px) / 2); width: 390px; height: 844px; display: block; pointer-events: none">', 1, '873 Welcome: the opening animation likewise'),
    ('data-splash="tray" style="position: absolute; left: 0; right: 0; top: 620px; height: 224px;',
     'data-splash="tray" style="position: absolute; left: 0; right: 0; top: calc(var(--sh, 844px) - 224px - var(--tb, 0px)); height: calc(224px + var(--tb, 0px));', 1, '873 Welcome: the tray is held to the bottom edge'),
    ('<svg aria-hidden="true" viewBox="0 0 390 224" width="390" height="224" fill="none" stroke-width="0.62" style="position: absolute; left: 0; top: 0; display: block; pointer-events: none">',
     '<svg aria-hidden="true" viewBox="0 0 390 224" width="390" height="224" preserveAspectRatio="none" fill="none" stroke-width="0.62" style="position: absolute; left: 0; top: 0; width: 100%; height: 100%; display: block; pointer-events: none">', 1, '873 Welcome: the tray’s lit edge follows the tray'),
    ('data-splash="art" style="position: absolute; left: 70px; top: 337px; width: 250px; height: 87px; display: block">',
     'data-splash="art" data-wclip="1" style="position: absolute; left: calc((var(--fw, 390px) - 250px) / 2); top: calc(337px' + W_UP_873 + '; width: 250px; height: 87px; display: block; transform-origin: 125px 85px">', 1, '873 Welcome: the wordmark'),
    ('data-splash="fade" style="position: absolute; left: 0; right: 0; top: 446px; margin: 0;',
     'data-splash="fade" data-wclip="1" style="position: absolute; left: 0; right: 0; top: calc(446px' + W_UP_873 + '; transform-origin: 50% -24px; margin: 0;', 1, '873 Welcome: the Master Prototype label'),
    ('data-splash="fade" style="position: absolute; left: 0; right: 0; top: 468px; margin: 0;',
     'data-splash="fade" data-wclip="1" style="position: absolute; left: 0; right: 0; top: calc(468px' + W_UP_873 + '; transform-origin: 50% -46px; margin: 0;', 1, '873 Welcome: the build line'),
    ('data-splash="fade" style="position: absolute; left: 20px; top: 16px;', 'data-splash="fade" style="position: absolute; left: 20px; top: calc(16px + var(--st, 0px));', 1, '873 Welcome: the language switch under the status bar'),
    ('data-splash="fade" style="position: absolute; right: 8px; top: 16px;', 'data-splash="fade" style="position: absolute; right: 8px; top: calc(16px + var(--st, 0px));', 2, '873 Welcome: Point of Sale under the status bar'),
    ('data-splash="btn" style="position: absolute; left: 20px; right: 20px; top: 645px;', 'data-splash="btn" style="position: absolute; left: 20px; right: 20px; top: calc(var(--sh, 844px) - 199px - var(--tb, 0px));', 2, '873 Welcome: Register held to the bottom edge'),
    ('data-splash="btn" style="position: absolute; left: 20px; right: 20px; top: 718px;', 'data-splash="btn" style="position: absolute; left: 20px; right: 20px; top: calc(var(--sh, 844px) - 126px - var(--tb, 0px));', 2, '873 Welcome: Log In held to the bottom edge'),
    ('<!-- Screen W: Welcome. Register mounts', PHONE_OPEN_873 + '<!-- Screen W: Welcome. Register mounts', 1, '873 the phone opens before the first screen'),
    ('<!-- Jump menu: a JUMP pill', BARS_873 + SIZE_PILL_873 + '<!-- Jump menu: a JUMP pill', 1, '873 the phone’s bars, the end of the phone, the SIZE pill'),
    ('class Component extends DCLogic {', SIZES_JS_873 + 'class Component extends DCLogic {', 1, '873 the table of sizes'),
    ("pillsOff: false, pillsToast: false, idData: null", "pillsOff: false, pillsToast: false, size: 0, idData: null", 1, '873 state: the size, 0 = 390 × 844'),
    ("    return {\n      navy: this.props.navy ?? '#121A3A',\n",
     "    // SIZE (build 873): the phone the app is drawn on. 0 is the design size, 390 × 844.\n    var SZ = CHIVO_SIZES[s.size || 0], szOn = !!s.size;\n    return {\n      navy: this.props.navy ?? '#121A3A',\n      stageBg: szOn ? '#04031A' : (this.props.navy ?? '#121A3A'), sizeKey: SZ.key, phLeft: Math.floor((390 - SZ.w) / 2) + 'px', phTop: (szOn ? 36 - SZ.st : 0) + 'px', phW: SZ.w + 'px', phH: SZ.h + 'px', phClip: szOn ? 'hidden' : 'visible', phBg: szOn ? (this.props.navy ?? '#121A3A') : 'transparent', phEdge: szOn ? 'outline: 1px solid rgba(255,255,255,0.28)' : '', sizeLabel: L('SIZE: ', 'TAMAÑO: ') + SZ.name, sizeAt: 'top: ' + ((s.screen === 'home' ? 163 : (s.screen === 'verifying' || (s.screen === 'netki' && s.netkiApp)) ? 201 : 133) - (szOn ? 15 : 0)) + 'px', sizeHit: szOn ? 'high' : 'low', sizeBars: szOn && (rowLow || !!s.pillsOff), sizeNav: szOn && SZ.nav, cycleSize: function () { self.setState({ size: ((s.size || 0) + 1) % CHIVO_SIZES.length }); },\n",
     1, '873 the bindings of the phone and of the SIZE pill'),
    ("footerTop: s.pillsOff ? '800px' : '786px',", "footerTop: 'calc(var(--sh, 844px) - ' + (s.pillsOff ? '44px' : '58px') + ' - var(--tb, 0px))',", 1, '873 Welcome: the footer line held to the bottom edge'),
    ("var END = 2700, root = cv.parentNode,", "var END = 2700, root = (cv.closest && cv.closest('[data-lang]')) || cv.parentNode,", 1, '873 the opening animation still finds the test pills, which are outside the phone'),
]


def size_switch_873(t, b):
    if b in FRAMES_873:
        t = rep(t, FRAME_873, FRAME_VAR_873, b, '873 the frame is a variable', n=FRAMES_873[b])
        if b in ALERTS_873: t = rep(t, ALERT_873[0], ALERT_873[1], b, '873 the phone’s own alert centred in the frame', n=ALERTS_873[b])
        if b == 'BiometricOffer': t = rep(t, HUD_873[0], HUD_873[1], b, '873 the Face ID mark centred in the frame', n=1)
    elif b == 'Main':
        t = rx(t, r'<div style="position: absolute; left: 0; top: 0; width: 390px; height: 844px">(\s*<dc-import )',
               lambda m: '<div style="position: absolute; left: 0; top: var(--ft, 0px); ' + FRAME_VAR_873 + '">' + m.group(1), b, '873 the frame of every mounted screen', n=39)
        for a, c, n, what in MAIN_873:
            t = rep(t, a, c, b, what, n=n)
        # Welcome's own test pills stand under Point of Sale, which moves down with the status bar: they move with it
        t = rx(t, r'(<button type="button" onClick="\{\{toggle(?:Kyc|Device|IdPassed|AcctCount|Splash)\}\}"[^>]*? style="position: absolute; right: 12px; top: )(60|94|128|162)px;',
               lambda m: m.group(1) + 'calc(' + m.group(2) + 'px + var(--st, 0px));', b, '873 Welcome: its test pills follow the status bar', n=5)
        t = rx(t, r'(\s*</style>\s*</helmet>)', lambda m: size_css_873() + m.group(1), b, '873 the sizes in the helmet', n=1)
        for key, name, w, h, st, nb in SIZES_873[1:]:   # the phone stands 36px - its status bar under the top of the board: it must fit the board, and its frame must start SIZE_LIFT_873 above the board on every size
            if (36 - st) + (st - 51) != -SIZE_LIFT_873 or 36 - st < 0 or 36 - st + h > 844: raise SystemExit('SIZE %s: the phone does not fit the board (top %d, bottom %d)' % (name, 36 - st, 36 - st + h))
        i, j = t.index('<div data-phone="1"'), t.index('<!-- SIZE (build 873). Prototype only')
        inside = t[i:j]
        if inside.count('<div') != inside.count('</div>'): raise SystemExit('Main: the phone does not close where it should (%d div, %d /div)' % (inside.count('<div'), inside.count('</div>')))
        tpl = t[:t.index('<script type="text/x-dc"')]
        if tpl.count(FRAME_873) != 5: raise SystemExit('Main: expected five fixed frames in the template (the board, the scrims of JUMP and of the guide, Welcome’s dots and its opening animation, which keep their own size), found %d' % tpl.count(FRAME_873))
    elif FRAME_873 in t:
        raise SystemExit(b + ': a fixed frame on a board that FRAMES_873 does not list')
    return t

# ---- build 874 (Jeff, Dec 30, 2026, 10:44 AM ET, in the UI chat, of the finding that a Safari before 26 does not know
# text-wrap: pretty and leaves a lone last word on 57 of 254 screens and states): "lets add the no widowed word rule and add
# the engineering requirement."
# The rule of build 802 is CSS and holds only where the browser knows it. Where it does not, Main now joins the last two words
# of a text with a no-break space when the text's last line holds one word. It runs in the page, after a screen is drawn and
# whenever its texts change (a MutationObserver, installed once per page like the tooltip helper above it), and only in a
# browser that does not know text-wrap: pretty, so Chrome and Safari 26 run none of it and their screens do not change.
# It measures before it joins, so a text without a lone last word is never touched, and it takes a join back when the two
# words together do not fit their box. No string of a board changes: the copy tables, the copy registry and the rig, which
# has no page, see the texts as before. window.__chivoWidowsForce = true before the board loads makes it run in any browser,
# which is how it is tested (render.js with CHIVO_WIDOWS=1 runs this very block, cut out between its two markers).
# The requirement for the app is a DEV row on Welcome, Text wrapping, beside the other rules for every screen.
WIDOWS_AT_874 = "      document.addEventListener('mouseover', tipCol, true); document.addEventListener('focusin', tipCol, true);\n    }\n"
WIDOWS_JS_874 = r'''    // No widowed words (build 802) where the browser cannot do it by itself (build 874). A browser that knows text-wrap: pretty keeps a lone word off a last line, and nothing here runs. In one that does not (Safari before 26, so every browser on an iPhone before iOS 26) this joins the last two words of a text with a no-break space when its last line holds one word: after a screen is drawn and whenever its texts change. It measures first, so a text without a lone last word is never touched, and it takes the join back when the two words together do not fit their box. Installed once per page; boards mounted here are covered too. window.__chivoWidowsForce = true, set before this runs, makes it run in any browser (for tests).
    /* widows:start */
    (function () {
      if (typeof window === 'undefined' || typeof document === 'undefined' || !window.MutationObserver || !window.getComputedStyle || !document.createRange || !document.createTreeWalker || window.__chivoWidows) return;
      window.__chivoWidows = 'off';
      var knows = false; try { knows = !!(window.CSS && CSS.supports && CSS.supports('text-wrap', 'pretty')); } catch (x) {}
      if (knows && !window.__chivoWidowsForce) return;
      window.__chivoWidows = 'on';
      var NB = '\u00a0', SKIP = { SCRIPT: 1, STYLE: 1, TEXTAREA: 1, SELECT: 1, OPTION: 1 }, busy = false, obs = null;
      var rects = function (tn, a, b) { var r = document.createRange(); r.setStart(tn, a); r.setEnd(tn, b); return r.getClientRects(); };
      // The element in which this node's text ends a line: nothing follows it there but white space, a line break or a block, in its parent and in every inline parent above. null when more of the sentence follows on the same line, so a word in the middle of a sentence is never joined.
      var block = function (n) {
        for (var ended = false; ;) {
          for (var x = n.nextSibling; x && !ended; x = x.nextSibling) {
            if (x.nodeType === 3) { if (/\S/.test(x.data)) return null; continue; }
            if (x.nodeType !== 1) continue;
            var d = x.tagName === 'BR' ? 'block' : window.getComputedStyle(x).display;
            if (d === 'none') continue;
            if (d.indexOf('inline') === 0 || d === 'contents') return null;
            ended = true;
          }
          var p = n.parentNode; if (!p || p.nodeType !== 1 || SKIP[p.tagName]) return null;
          var cs = window.getComputedStyle(p); if (cs.display !== 'inline' && cs.display !== 'contents') return { el: p, cs: cs };
          n = p;
        }
      };
      var one = function (tn) {
        var s = tn.data; if (tn.__chivoNoJoin === s) return;
        // three words or more, and an ordinary space before the last one (a no-break space there means it is joined already)
        var m = /\S\s+(\S+)([ \t\n\r\f]+)(\S+)\s*$/.exec(s); if (!m) return;
        var b = block(tn); if (!b) return;
        var ws = b.cs.whiteSpace || ''; if (/nowrap/.test(ws) || ws === 'pre' || (/pre|break-spaces/.test(ws) && /[\n\r]/.test(m[2]))) return;
        var e3 = s.replace(/\s+$/, '').length, b3 = e3 - m[3].length, e2 = b3 - m[2].length, b2 = e2 - m[1].length;
        var A = rects(tn, b3, e3), B = rects(tn, b2, e2); if (!A.length || !B.length) return;
        var a = A[0], p = B[B.length - 1]; if (!(a.height > 0) || a.top - p.top <= Math.max(2, a.height * 0.5)) return;
        // the last word stands alone on its line: join it to the word before, then see that the two fit
        tn.data = s.slice(0, e2) + NB + s.slice(b3);
        var J = rects(tn, b2, e2 + 1 + m[3].length), box = b.el.getBoundingClientRect(), ok = J.length > 0;
        var left = box.left + (parseFloat(b.cs.borderLeftWidth) || 0) + (parseFloat(b.cs.paddingLeft) || 0), right = box.right - (parseFloat(b.cs.borderRightWidth) || 0) - (parseFloat(b.cs.paddingRight) || 0);
        for (var i = 0; ok && i < J.length; i++) if (Math.abs(J[i].top - J[0].top) > 1 || J[i].right > right + 1 || J[i].left < left - 1) ok = false;
        if (!ok) { tn.data = s; tn.__chivoNoJoin = s; } else tn.__chivoJoin = { was: s, is: tn.data };
        window.__chivoWidowsCount = window.__chivoWidowsCount || { joined: 0, left: 0 }; window.__chivoWidowsCount[ok ? 'joined' : 'left']++;
      };
      var each = function (fn) {
        var roots = document.querySelectorAll('[data-lang]');
        for (var i = 0; i < roots.length; i++) { var w = document.createTreeWalker(roots[i], 4, null, false), n, list = []; while ((n = w.nextNode())) list.push(n); for (var j = 0; j < list.length; j++) fn(list[j]); }
      };
      // resized: the phone took another size (the SIZE pill of build 873 sets data-size on it). Texts wrap anew there, so every join is taken back first and decided again at the new width.
      var run = function (resized) {
        if (busy) return; busy = true;
        try {
          if (resized === true) each(function (tn) { var k = tn.__chivoJoin; if (k && tn.data === k.is) tn.data = k.was; tn.__chivoJoin = null; tn.__chivoNoJoin = null; });
          each(one);
        } catch (x) {}
        if (obs) obs.takeRecords(); busy = false;
      };
      obs = new MutationObserver(function (list) { var resized = false; for (var i = 0; list && i < list.length; i++) if (list[i].type === 'attributes') resized = true; run(resized); });
      obs.observe(document.documentElement, { childList: true, subtree: true, characterData: true, attributes: true, attributeFilter: ['data-size'] });
      if (document.fonts && document.fonts.ready && document.fonts.ready.then) document.fonts.ready.then(function () { run(); });
      if (document.fonts && document.fonts.addEventListener) document.fonts.addEventListener('loadingdone', function () { run(); });
      run();
    })();
    /* widows:end */
'''
DEV_AT_874 = "      { k: L('App version', 'Versión de la app'), v: L("
DEV_ROW_874 = (r"      { k: L('Text wrapping', 'Ajuste de texto'), v: L('"
    r"No text ends on a line that holds a single word: on every screen and in every tray, in English and in Spanish\n"
    r"Applies to every text that takes two lines or more: titles, body copy, helper and error text, and the text of cards, checkboxes and list rows\n"
    r"How: the app keeps the last two words of such a text together when it draws the text, with a no-break space between them or with the platform’s own control for short last lines. Phones differ in width and text size, so no line break is written into a string\n"
    r"Exception: when the two words together are wider than the text’s box, they wrap as usual\n"
    r"In this prototype: a browser that knows “text-wrap: pretty” does this by itself; in any other the last two words are joined after a screen is drawn"
    r"', '"
    r"Ningún texto termina en una línea con una sola palabra: en todas las pantallas y en todas las bandejas, en inglés y en español\n"
    r"Se aplica a todo texto que ocupa dos líneas o más: títulos, texto de cuerpo, textos de ayuda y de error, y el texto de tarjetas, casillas y filas de lista\n"
    r"Cómo: la app mantiene juntas las dos últimas palabras de un texto así al dibujarlo, con un espacio de no separación entre ellas o con el control propio de la plataforma para últimas líneas cortas. Los teléfonos varían en ancho y en tamaño de texto, así que no se escribe ningún salto de línea en un texto\n"
    r"Excepción: cuando las dos palabras juntas son más anchas que la caja del texto, se ajustan como siempre\n"
    r"En este prototipo: un navegador que conoce “text-wrap: pretty” lo hace solo; en cualquier otro, las dos últimas palabras se unen después de dibujar la pantalla"
    r"') }," + "\n")


LANG_EN_A_874 = "applied to every screen. Spanish is a draft; Netki’s Spanish is a placeholder'"
LANG_EN_B_874 = "applied to every screen. The Spanish is approved'"
LANG_ES_A_874 = "aplicada a todas las pantallas. El español es un borrador; el de Netki es provisional'"
LANG_ES_B_874 = "aplicada a todas las pantallas. El español está aprobado'"
DRAFT_NOTE_A_874 = '// Copy, both languages (Spanish is a draft).'
DRAFT_NOTE_B_874 = '// Copy, both languages.'
# Netki keeps its own note (the SDK ships its Spanish). Pep's note said "a draft for compliance to confirm"; Jeff, Dec 30, 12:35 PM ET: "Pep text is approved."
PEP_NOTE_A_874 = '// Copy, both languages. The Spanish is a draft for compliance to confirm.'
PEP_NOTE_B_874 = '// Copy, both languages.'
DRAFT_NOTE_BOARDS_874 = {'Accounts', 'BiometricOffer', 'Contact', 'Otp', 'Outcome', 'Phone', 'PhoneChange', 'PhoneChangeResult', 'PinDone', 'PinEnter', 'PinNew', 'Unlock'}
def no_widows_874(t, b):
    if b == 'Main':
        t = rep(t, WIDOWS_AT_874, WIDOWS_AT_874 + WIDOWS_JS_874, b, '874 no widowed words where the browser does not know text-wrap: pretty', n=1)
        t = rep(t, DEV_AT_874, DEV_ROW_874 + DEV_AT_874, b, '874 DEV row on Welcome: Text wrapping', n=1)
        if t.count('/* widows:start */') != 1 or t.count('/* widows:end */') != 1:
            raise SystemExit('Main: the block of the no-widows helper must be there once, between its two markers')
        # Jeff, Dec 30: "engineering doesnt need to know the back and forth other than all spanish is approved."
        t = rep(t, LANG_EN_A_874, LANG_EN_B_874, b, '874 DEV row Language on Welcome: the Spanish is approved (English note)', n=1)
        t = rep(t, LANG_ES_A_874, LANG_ES_B_874, b, '874 DEV row Language on Welcome: the Spanish is approved (Spanish note)', n=1)
    if b in DRAFT_NOTE_BOARDS_874:
        # the note above a board's copy table said the same thing to whoever reads the source
        t = rep(t, DRAFT_NOTE_A_874, DRAFT_NOTE_B_874, b, '874 the note above the copy table no longer calls the Spanish a draft', n=1)
    if b == 'Pep':
        t = rep(t, PEP_NOTE_A_874, PEP_NOTE_B_874, b, '874 Pep: the note above the copy table no longer calls the Spanish a draft for compliance to confirm', n=1)
    return t

def main():
    if os.path.exists(OUT): shutil.rmtree(OUT)
    os.makedirs(OUT)
    for f in sorted(os.listdir(SRC)):
        if not f.endswith('.dc.html'): continue
        b = f[:-8]
        t = open(SRC + '/' + f, encoding='utf-8').read()
        t = shared(t, b)
        if b in PER_BOARD: t = PER_BOARD[b](t, b)
        t = badges(t, b)
        t = bar_titles(t, b)
        t = expiry_notes(t, b)
        t = passport_dui_notes(t, b)
        t = passport_qa_notes(t, b)
        t = later_dui_notes(t, b)
        t = ops_102_notes(t, b)
        t = drop_cases_7_8(t, b)
        t = pin_intro_es(t, b)
        t = p16_notes(t, b)
        t = middleware_notes(t, b)
        t = accounts_illus(t, b)
        t = phone_illus(t, b)
        t = radio_dot(t, b)
        t = gold_ring(t, b)
        t = bottom_strip(t, b)
        t = coast_illus(t, b)
        t = panel_everywhere(t, b)
        t = bar_title_size(t, b)
        t = info_dot(t, b)
        t = headline_case(t, b)
        t = pattern_825(t, b)
        t = titles_825(t, b)
        t = pattern_826(t, b)
        t = forgot_827(t, b)
        t = pattern_828(t, b)
        t = icon_set(t, b)
        t = error_illus(t, b)
        t = idcheck_ready_illus(t, b)
        t = account_icons_831(t, b)
        t = legal_832(t, b)
        t = verified_illus_834(t, b)
        t = look_835(t, b)
        t = welcome_back_836(t, b)
        t = welcome_back_837(t, b)
        t = verified_man_838(t, b)
        t = idcheck_centred_839(t, b)
        t = notes_840(t, b)
        t = pep_body_841(t, b)
        t = trays_842(t, b)
        t = tray_links_843(t, b)
        t = title_gap_844(t, b)
        t = support_rows_844(t, b)
        t = umbrella_845(t, b)
        t = verified_pocket_846(t, b)
        t = verified_plain_847(t, b)
        t = fisherman_848(t, b)
        t = row_optics_849(t, b)
        t = button_bar_850(t, b)
        t = audit_fixes_851(t, b)
        t = reader_names_852(t, b)
        t = audit_flow_853(t, b)
        t = audit_look_854(t, b)
        t = izote_855(t, b)
        t = pos_underline_856(t, b)
        t = true_mirrors_857(t, b)
        t = version_label_858(t, b)
        t = audit_decisions_859(t, b)
        t = pending_row_860(t, b)
        t = pin_locked_861(t, b)
        t = one_failure_screen_862(t, b)
        t = keypad_863(t, b)
        t = white_and_keypad_notes_864(t, b)
        t = small_fixes_865(t, b)
        t = pills_top_inline_copy_866(t, b)
        t = outage_row_footer_867(t, b)
        t = no_grips_869(t, b)
        t = notif_copy_870(t, b)
        t = pills_back_871(t, b)
        t = footer_word_872(t, b)
        t = size_switch_873(t, b)
        t = no_widows_874(t, b)
        t = small_phones_875(t, b)
        t = palace_pep_876(t, b)
        t = one_cutoff_877(t, b)
        open(OUT + '/' + f, 'w', encoding='utf-8').write(t)
    open(HERE + '/build.log', 'w').write('\n'.join(log) + '\n')
    print(len(log), 'edits logged; boards written to', OUT)

if __name__ == '__main__' and 'all' not in sys.argv:
    main()

# Build 875 (Jeff, Dec 30, 2026, 4:50 PM ET: "Yes make the changes"): the small-phone layout, which the SIZE pill shows, and the rules
# for engineering as DEV rows. From his data of active accounts by phone screen size (claude/chivo-screen-size-analysis-2026-12-30.md) and his
# decisions of that afternoon (record 2026-12-30d): two cut-offs on the phone's screen height, not a rule that measures the room.
#   under 820 high: the keypad's keys are 48px, not 60px (--kh).            SIZE: 360 x 800, 360 x 780, IPHONE SE, 320 x 569
#   under 800 high: also no illustration (--il: every img[data-illus]).     SIZE: 360 x 780, IPHONE SE, 320 x 569
# Both are custom properties set by rules for data-size in Main's helmet and read with their default in inline styles, like the frame of 873:
# at 390 x 844 and on the Galaxy A16 nothing sets them, so nothing changes there.
# On the keypad screens (PinNew, PinEnter, Unlock, Otp) everything above the keypad is one scrolling area, data-keypad-top: the keypad keeps
# its size and its place, and what does not fit above it scrolls. The area takes the room the spacer took, so a screen that fits looks as it did.
# Its box covers the panel's top and side padding (negative margins, the same padding inside), so nothing is clipped that was not clipped
# before; its children stay flex items of a column of their own, which has no fixed height and therefore never squeezes them.
# Under 384 wide the three date of birth fields (Document, DocumentBusiness) get 10px inner padding (not 14), their arrow 8px from the edge
# (not 12) and an 8px gap (not 10). The widest chosen value, "05 may" in Spanish, is 63.2px wide (Articulat CF Medium 18px, 0.02em). The room a
# field leaves its text is (W - 40 - 2 gaps) / 3 - 2 - padding: as drawn 68px at 390 and 66px at 384, but 63.0px at 375 and 58px at 360; with the
# tighter values 72.3px at 375 and 67.3px at 360. So the cut-off is 384, not 375: look_small.py found the 375-wide phones (2.2% of the accounts)
# 0.2px short. It fits from 348 wide up; under 348 wide (0.14% of the accounts, the 320-wide phones) it is still cut: open, for the next build.
# The area above the keypad hides its scrollbar (scrollbar-width: none): a phone shows none, and a browser that draws one takes 15px from the area.
DOB_TIGHT_875 = 384
def small_css_875():
    out = []
    for key, name, w, h, st, nb in SIZES_873[1:]:
        v = []
        if h < 820: v.append('--kh:48px')
        if h < 800: v.append('--il:none')
        if w < DOB_TIGHT_875: v.append('--dg:8px;--dl:10px;--dr:22px;--dc:8px')
        if v: out.append('[data-size="%s"]{%s}' % (key, ';'.join(v)))
    return ''.join(out)
CSS_AT_875 = '[data-size-hit="high"]::before{top:auto;bottom:-%dpx}' % (SIZE_LIFT_873 + 1)
KEY_875 = ('height: 60px; padding: 0; box-sizing: border-box; border: 1.5px solid {{keyEdge}}',
           'height: var(--kh, 60px); padding: 0; box-sizing: border-box; border: 1.5px solid {{keyEdge}}')
BACK_875 = ('height: 60px; padding: 0; border: 0; border-radius: 12px; background: transparent;',
            'height: var(--kh, 60px); padding: 0; border: 0; border-radius: 12px; background: transparent;')
PANEL_875 = {
    'PinNew': '<div style="position: absolute; top: 144px; left: 0; right: 0; bottom: 0; background: #FFFFFF; border-radius: 30px 30px 0 0; display: flex; flex-direction: column; padding: 35px 20px 48px; box-sizing: border-box">',
    'PinEnter': '<div style="position: absolute; top: 144px; left: 0; right: 0; bottom: 0; background: #FFFFFF; border-radius: 30px 30px 0 0; display: flex; flex-direction: column; padding: 35px 20px 48px; box-sizing: border-box">',
    'Unlock': '<div style="position: absolute; top: 144px; left: 0; right: 0; bottom: 0; background: #FFFFFF; border-radius: 30px 30px 0 0; box-sizing: border-box; padding: 35px 20px 48px; display: flex; flex-direction: column">',
    'Otp': '<div style="position: absolute; top: 144px; left: 0; right: 0; bottom: 0; box-sizing: border-box; background: #FFFFFF; border-radius: 30px 30px 0 0; padding: 35px 20px 20px; display: flex; flex-direction: column">',
}
TOP_OPEN_875 = ('\n<!-- Small phones (build 875): everything above the keypad is one scrolling area. It takes the room that is left over the keypad; on a phone where the screen does not fit, this area scrolls and the keypad stays whole and in place. Its box covers the panel’s top and side padding, so it clips nothing that was not clipped before. -->\n'
                '<div data-keypad-top style="flex: 1 1 auto; min-height: 0; overflow-y: auto; scrollbar-width: none; margin: -35px -20px 0; padding: 35px 20px 0"><div style="display: flex; flex-direction: column">')
TOP_CLOSE_875 = '</div></div>'
SPACER_875 = '<div style="flex: 1"></div>'
UNLOCK_SPACER_875 = SPACER_875 + '\n\n<!-- In-app keypad, as on the other PIN screens'
OTP_PAD_875 = ('<sc-if value="{{isAndroid}}" hint-placeholder-val="{{ false }}">\n<div style="display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 10px; margin: %s 0 14px" data-keypad>')
ILLUS_PER_BOARD_875 = {'AccountType': 1, 'Accounts': 1, 'BiometricOffer': 1, 'Main': 1, 'Netki': 1, 'Outcome': 2, 'Pep': 1, 'Phone': 1, 'PhoneChange': 1, 'PhoneChangeResult': 1,
                       'PinDone': 1, 'PrivacyLogin': 1, 'PrivacyLoginEs': 1, 'PrivacyRegister': 1, 'PrivacyRegisterEs': 1, 'Verifying': 2}
DOB_GROUP_875 = ('<div role="group" aria-labelledby="dobLabel" style="display: flex; gap: 10px">', '<div role="group" aria-labelledby="dobLabel" style="display: flex; gap: var(--dg, 10px)">')
DOB_PAD_875 = ('padding: 0 26px 0 14px', 'padding: 0 var(--dr, 26px) 0 var(--dl, 14px)')
DOB_ARROW_875 = ('style="position: absolute; right: 12px; top: 24px; pointer-events: none"', 'style="position: absolute; right: var(--dc, 12px); top: 24px; pointer-events: none"')
def dob_arrows_875(t, b):
    # only the three arrows of the date of birth row: from the row's opening tag to the third arrow after it
    a = t.find(DOB_GROUP_875[1])
    if a < 0: raise SystemExit('%s: the date of birth row was not found' % b)
    e = a
    for _ in range(3):
        e = t.find('</svg>', e) + len('</svg>')
        if e < len('</svg>'): raise SystemExit('%s: the date of birth row has fewer than three arrows' % b)
    seg = t[a:e]
    if seg.count(DOB_ARROW_875[0]) != 3 or seg.count('<select') != 3:
        raise SystemExit('%s: the date of birth row should hold three fields with an arrow each, found %d and %d' % (b, seg.count('<select'), seg.count(DOB_ARROW_875[0])))
    note(b, '875 date of birth: the three arrows read --dc', 3)
    return t[:a] + seg.replace(DOB_ARROW_875[0], DOB_ARROW_875[1]) + t[e:]

# The rules for engineering, as DEV rows on Welcome, in front of App version: the text Jeff approved on Dec 30 for the ClickUp task, one rule a line.
def dev_row_875(k_en, k_es, en, es):
    return "      { k: L('" + k_en + "', '" + k_es + "'), v: L('" + r'\n'.join(en) + "', '" + r'\n'.join(es) + "') },\n"
DEV_ROWS_875 = ''.join([
    dev_row_875('Sizes: terms', 'Tamaños: términos', [
        'Header: the navy area at the top of a screen, with the back arrow and the title',
        'Button area: the main button at the bottom of a screen, with the link under it where there is one',
        'Tray: a panel that slides up from the bottom over a screen, such as the country list',
        'Status bar, navigation bar: the phone’s own bars at the top and at the bottom of the screen',
        'Sizes are dp on Android and points on iOS. Screen height is the full height of the screen, bars included',
    ], [
        'Cabecera: la zona azul marino en la parte superior de una pantalla, con la flecha de volver y el título',
        'Zona de botones: el botón principal en la parte inferior de una pantalla, con el enlace debajo cuando lo hay',
        'Bandeja: un panel que sube desde abajo sobre una pantalla, como la lista de países',
        'Barra de estado, barra de navegación: las barras propias del teléfono, arriba y abajo de la pantalla',
        'Las medidas son dp en Android y puntos en iOS. La altura de pantalla es la altura completa de la pantalla, barras incluidas',
    ]),
    dev_row_875('Sizes: screen structure', 'Tamaños: estructura de pantalla', [
        'Every screen has three parts: the header fixed at the top, the button area fixed at the bottom, and everything between them in one scrolling area',
        'Keypad screens (R6, P5, L4, L10, L6, L11, and the SMS code screen on Android): the keypad takes the place of the button area. Everything between the header and the keypad is the scrolling area. The keypad never scrolls',
        'Trays: a tray is as tall as its content, up to 9px below the status bar. Past that, its content scrolls inside it. Its title and Close stay fixed',
        'In the prototype: forms and the keypad screens scroll this way. Screens that are not forms, and tall trays, do not yet',
    ], [
        'Cada pantalla tiene tres partes: la cabecera fija arriba, la zona de botones fija abajo y todo lo que hay entre ellas en una sola zona con desplazamiento',
        'Pantallas con teclado de la app (R6, P5, L4, L10, L6, L11 y la pantalla del código SMS en Android): el teclado ocupa el lugar de la zona de botones. Todo lo que hay entre la cabecera y el teclado es la zona con desplazamiento. El teclado nunca se desplaza',
        'Bandejas: una bandeja es tan alta como su contenido, hasta 9px por debajo de la barra de estado. A partir de ahí, su contenido se desplaza dentro de ella. Su título y Cerrar quedan fijos',
        'En el prototipo: los formularios y las pantallas con teclado se desplazan así. Las pantallas que no son formularios y las bandejas altas, todavía no',
    ]),
    dev_row_875('Sizes: phone bars', 'Tamaños: barras del teléfono', [
        'Read the top and bottom safe-area insets. Never use fixed numbers for the phone’s bars',
        'Top: the header’s top padding equals the top inset. The prototype’s 51px stands for it, so the header is the top inset + 74px high, and everything below it moves with it',
        'Bottom: everything pinned to the bottom keeps the prototype’s distance from the bottom edge and adds max(0, bottom inset − 12px)',
        'In the prototype: the SIZE pill draws the bars and applies both rules',
    ], [
        'Lee los márgenes seguros (safe-area insets) superior e inferior. Nunca uses números fijos para las barras del teléfono',
        'Arriba: el relleno superior de la cabecera es igual al margen seguro superior. Los 51px del prototipo lo representan, así que la cabecera mide el margen superior + 74px de alto y todo lo que hay debajo se mueve con ella',
        'Abajo: todo lo que está fijado abajo mantiene la distancia del prototipo al borde inferior y suma max(0, margen seguro inferior − 12px)',
        'En el prototipo: la píldora TAMAÑO dibuja las barras y aplica las dos reglas',
    ]),
    dev_row_875('Sizes: small phones', 'Tamaños: teléfonos pequeños', [
        'Screen height under 820: keypad keys are 48px high instead of 60px. Nothing else about the keypad changes',
        'Screen height under 800: also show no illustrations. An illustration is the large drawing between the text and the buttons. Remove it and its space. Icons, the logo and Welcome’s dots always show',
        'Screen width under 384: the three date of birth fields (R4, R5, R9, R10, P3, C2) are tighter, so a chosen date fits: 8px between them, the text 10px from the left edge, the arrow 8px from the right edge',
        'Text scale above 1.0 (row Sizes: text size): the same layout on every phone, 48px keys and no illustrations',
        'In the prototype: SIZE: 360 × 800 shows the 48px keys and the tighter date fields; SIZE: 360 × 780, IPHONE SE and 320 × 569 also show no illustrations',
    ], [
        'Altura de pantalla menor de 820: las teclas del teclado miden 48px de alto en lugar de 60px. Nada más cambia en el teclado',
        'Altura de pantalla menor de 800: además, no se muestran ilustraciones. Una ilustración es el dibujo grande entre el texto y los botones. Se quita con su espacio. Los iconos, el logotipo y los puntos de Bienvenida se muestran siempre',
        'Ancho de pantalla menor de 384: los tres campos de la fecha de nacimiento (R4, R5, R9, R10, P3, C2) van más ajustados, para que quepa la fecha elegida: 8px entre ellos, el texto a 10px del borde izquierdo, la flecha a 8px del borde derecho',
        'Escala de texto mayor de 1,0 (fila Tamaños: tamaño del texto): el mismo diseño en cualquier teléfono, teclas de 48px y sin ilustraciones',
        'En el prototipo: TAMAÑO: 360 × 800 muestra las teclas de 48px y los campos de fecha ajustados; TAMAÑO: 360 × 780, IPHONE SE y 320 × 569 tampoco muestran ilustraciones',
    ]),
    dev_row_875('Sizes: keyboard', 'Tamaños: teclado del sistema', [
        'While the on-screen keyboard is open, treat the top of the keyboard as the bottom of the screen. The header stays, the button area sits directly above the keyboard with the prototype’s spacing, and the middle scrolls',
        'When a field gets focus, scroll so that the field, its label and its message line are fully visible',
        'The keyboard’s action key reads Next and moves to the next field. On the last field it reads Done and closes the keyboard',
        'A tap outside a field closes the keyboard',
        'Not built in the prototype',
    ], [
        'Mientras el teclado del sistema está abierto, el borde superior del teclado cuenta como el borde inferior de la pantalla. La cabecera se queda, la zona de botones se sitúa justo encima del teclado con la separación del prototipo y la parte central se desplaza',
        'Cuando un campo recibe el foco, la pantalla se desplaza hasta que el campo, su etiqueta y su línea de mensaje se ven completos',
        'La tecla de acción del teclado dice Siguiente y pasa al campo siguiente. En el último campo dice Listo y cierra el teclado',
        'Un toque fuera de un campo cierra el teclado',
        'No construido en el prototipo',
    ]),
    dev_row_875('Sizes: text size', 'Tamaños: tamaño del texto', [
        'Scale factor = the phone’s font scale, limited to the range 1.0 to 1.3. Text is never smaller than in the prototype and never more than 130% of it',
        'Only this text scales: screen titles and tray titles, paragraphs, labels above fields, helper and error lines, checkbox and radio text, legal copy',
        'No other text scales: not the title in the header, not buttons or links, not text inside fields, dropdowns or list rows, not tabs, not keypad keys, and nothing on Welcome',
        'A box that holds scaling text has no fixed height. It grows with the text',
        'Scale factor above 1.0: use the small-phone layout on every phone, 48px keys and no illustrations',
        'Not built in the prototype',
    ], [
        'Factor de escala = la escala de fuente del teléfono, limitada al rango de 1,0 a 1,3. El texto nunca es más pequeño que en el prototipo ni supera el 130 %',
        'Solo se escala este texto: títulos de pantalla y de bandeja, párrafos, etiquetas sobre los campos, líneas de ayuda y de error, texto de casillas y de opciones, texto legal',
        'Ningún otro texto se escala: ni el título de la cabecera, ni botones ni enlaces, ni el texto dentro de campos, desplegables o filas de lista, ni pestañas, ni teclas del teclado, ni nada en Bienvenida',
        'Una caja que contiene texto escalable no tiene altura fija. Crece con el texto',
        'Factor de escala mayor de 1,0: el diseño de teléfono pequeño en cualquier teléfono, teclas de 48px y sin ilustraciones',
        'No construido en el prototipo',
    ]),
    dev_row_875('Sizes: devices', 'Tamaños: dispositivos', [
        'Screens wider than 440 (tablets, unfolded phones): lay the whole app out in a column 440 wide, centred. Fill the rest with navy #121A3A',
        'Portrait only. No landscape and no split screen',
        'Supported from 320 × 568 up. On every supported screen nothing is cut off, covered or overlapping, and every control can be reached. Scrolling is fine',
        'Test on: Galaxy A16 (384 × 832), Redmi 13C or Honor X6 (360 × 800), Galaxy S23 (360 × 780), iPhone SE (375 × 667) and ZTE Blade A35 Core (320 × 569). Set Android to three-button navigation. Run every flow in English and Spanish, at normal text size and at the largest',
        'Not built in the prototype: the column on wide screens. The prototype does not yet fit every screen at IPHONE SE and 320 × 569',
    ], [
        'Pantallas de más de 440 de ancho (tabletas, teléfonos plegables abiertos): toda la app se dispone en una columna de 440 de ancho, centrada. El resto se rellena con azul marino #121A3A',
        'Solo vertical. Sin modo horizontal ni pantalla dividida',
        'Compatible desde 320 × 568. En toda pantalla compatible nada queda cortado, tapado ni superpuesto, y se puede llegar a todos los controles. Desplazarse está bien',
        'Probar en: Galaxy A16 (384 × 832), Redmi 13C u Honor X6 (360 × 800), Galaxy S23 (360 × 780), iPhone SE (375 × 667) y ZTE Blade A35 Core (320 × 569). En Android, con la navegación de tres botones. Recorrer cada flujo en inglés y en español, con el tamaño de texto normal y con el mayor',
        'No construido en el prototipo: la columna en pantallas anchas. El prototipo todavía no ajusta todas las pantallas en IPHONE SE y 320 × 569',
    ]),
    dev_row_875('Sizes: logging', 'Tamaños: registro', [
        'At app start, record the phone’s font scale, its screen width and height, and its top and bottom insets',
    ], [
        'Al iniciar la app, registra la escala de fuente del teléfono, el ancho y el alto de su pantalla y sus márgenes seguros superior e inferior',
    ]),
])
KEYPAD_SIZE_EN_875 = ('Screen height under 820, or text scale above 1.0: keys 48px high. Otherwise 60px\\n'
                      'Everything between the header and the keypad is a scrolling area. The keypad never scrolls\\n'
                      'The keypad keeps the prototype’s distance from the bottom edge and adds max(0, bottom inset − 12px)\\n'
                      'All rules for screen sizes: Welcome, DEV, the rows Sizes')
KEYPAD_SIZE_ES_875 = ('Altura de pantalla menor de 820, o escala de texto mayor de 1,0: teclas de 48px de alto. Si no, 60px\\n'
                      'Todo lo que hay entre la cabecera y el teclado es una zona con desplazamiento. El teclado nunca se desplaza\\n'
                      'El teclado mantiene la distancia del prototipo al borde inferior y suma max(0, margen seguro inferior − 12px)\\n'
                      'Todas las reglas de tamaños de pantalla: Bienvenida, DEV, las filas Tamaños')
KEYPAD_SIZE_ROW_875 = "{ k: L('Keypad size', 'Tamaño del teclado'), v: L('" + KEYPAD_SIZE_EN_875 + "', '" + KEYPAD_SIZE_ES_875 + "') }"
KEYPAD_SIZE_ROW_OTP_875 = "{ k: L('Keypad size', 'Tamaño del teclado'), v: L('Android: " + KEYPAD_SIZE_EN_875[0].lower() + KEYPAD_SIZE_EN_875[1:] + "', 'Android: " + KEYPAD_SIZE_ES_875[0].lower() + KEYPAD_SIZE_ES_875[1:] + "') }"
DOB_ROW_EN_875 = ('Screen width under 384: the three date of birth fields have 8px between them, not 10px. In each field the text starts 10px from the left edge, not 14px, and the arrow is 8px from the right edge, not 12px, with 22px kept for it, not 26px\\n'
                  'The widest chosen value is “05 may” in Spanish, 63.2px wide. It fits on every screen 348 wide or wider. Under 348 wide it is still cut: open\\n'
                  'All rules for screen sizes: Welcome, DEV, the rows Sizes')
DOB_ROW_ES_875 = ('Ancho de pantalla menor de 384: los tres campos de la fecha de nacimiento tienen 8px entre ellos, no 10px. En cada campo el texto empieza a 10px del borde izquierdo, no a 14px, y la flecha está a 8px del borde derecho, no a 12px, con 22px reservados para ella, no 26px\\n'
                  'El valor elegido más ancho es “05 may” en español, de 63,2px de ancho. Cabe en toda pantalla de 348 de ancho o más. Con menos de 348 de ancho todavía se corta: pendiente\\n'
                  'Todas las reglas de tamaños de pantalla: Bienvenida, DEV, las filas Tamaños')
DOB_ROW_875 = "      dobSize: { k: L('Date fields', 'Campos de fecha'), v: L('" + DOB_ROW_EN_875 + "', '" + DOB_ROW_ES_875 + "') },\n"
DOB_ROW_AT_875 = "      real: { k: L('Validation', 'Validación'), v: L('Real app: "
SIZE_TIP_ADD_875 = (('Tap for the next one.', 'Tap for the next one. Under 820 high the keypad’s keys are 48px; under 800 high no illustration shows.'),
                    ('Toca para pasar al siguiente.', 'Toca para pasar al siguiente. Con menos de 820 de alto las teclas del teclado miden 48px; con menos de 800 no se muestran ilustraciones.'))

def small_phones_875(t, b):
    if b == 'Main':
        t = rep(t, CSS_AT_875, CSS_AT_875 + small_css_875(), b, '875 the small-phone values by size (--kh, --il, the date of birth row), in the helmet', n=1)
        t = rep(t, DEV_AT_874, DEV_ROWS_875 + DEV_AT_874, b, '875 DEV rows on Welcome: Sizes, eight rows', n=1)
        for a, z in SIZE_TIP_ADD_875: t = rep(t, a, z, b, '875 the SIZE pill’s tooltip names the two cut-offs', n=1)
    if b in PANEL_875:
        t = rep(t, KEY_875[0], KEY_875[1], b, '875 keypad: the ten digit keys read --kh', n=10)
        t = rep(t, BACK_875[0], BACK_875[1], b, '875 keypad: the backspace reads --kh', n=1)
        t = rep(t, PANEL_875[b], PANEL_875[b] + TOP_OPEN_875, b, '875 the scrolling area above the keypad opens', n=1)
        if b == 'Otp':
            t = rep(t, OTP_PAD_875 % 'auto', TOP_CLOSE_875 + '\n' + OTP_PAD_875 % '0', b, '875 the scrolling area closes above the Android keypad, which no longer needs its auto margin', n=1)
        elif b == 'Unlock':
            t = rep(t, UNLOCK_SPACER_875, TOP_CLOSE_875 + UNLOCK_SPACER_875[len(SPACER_875):], b, '875 the scrolling area closes where the spacer was', n=1)
        else:
            t = rep(t, SPACER_875, TOP_CLOSE_875, b, '875 the scrolling area closes where the spacer was', n=1)
        if t.count('data-keypad-top') != 1: raise SystemExit('%s: one scrolling area above the keypad expected' % b)
        # the DEV row Keypad size, right under Keypad
        row = KEYPAD_SIZE_ROW_OTP_875 if b == 'Otp' else KEYPAD_SIZE_ROW_875
        if b in SHOULD_AT_864:
            t = rep(t, SHOULD_AT_864[b], '      ' + row + ',\n' + SHOULD_AT_864[b], b, '875 DEV row Keypad size, above Should', n=1)
        else:
            t = rep(t, SHOULD_VAR_864, '    var keypadSize = ' + row + ';\n' + SHOULD_VAR_864, b, '875 DEV row Keypad size', n=1)
            t = rep(t, '      keypad, should, demo,\n', '      keypad, keypadSize, should, demo,\n', b, '875 DEV row Keypad size in the three variants', n=3)
    if b in ILLUS_PER_BOARD_875:
        t = rx(t, r'(<img\b[^>]*\bdata-illus\b[^>]*?style=")display: block;', r'\1display: var(--il, block);', b, '875 an illustration shows unless the phone is under 800 high (--il)', n=ILLUS_PER_BOARD_875[b])
    if re.search(r'<img\b[^>]*\bdata-illus\b[^>]*style="display: block;', t): raise SystemExit('%s: an illustration does not read --il' % b)
    if b in ('Document', 'DocumentBusiness'):
        t = rep(t, DOB_GROUP_875[0], DOB_GROUP_875[1], b, '875 date of birth: the gap reads --dg', n=1)
        t = rep(t, DOB_PAD_875[0], DOB_PAD_875[1], b, '875 date of birth: the three fields read --dl and --dr', n=3)
        t = dob_arrows_875(t, b)
        # the DEV row Date fields: on every stage of the board that shows the three fields (ID details, the scan with the details filled in, the document check of the phone change and the PIN reset)
        t = rep(t, DOB_ROW_AT_875, DOB_ROW_875 + DOB_ROW_AT_875, b, '875 DEV row Date fields', n=1)
        t = rep(t, 'R.real, ', 'R.real, R.dobSize, ', b, '875 DEV row Date fields after Validation', n=2)
        t = rep(t, 'R.prefill, ', 'R.prefill, R.dobSize, ', b, '875 DEV row Date fields after Prefill', n=1)
    return t

# ---- build 877: one cut-off for small phones, and the rules for engineering as the ClickUp task has them ---------------------------
def small_css_877():
    out = []
    for key, name, w, h, st, nb in SIZES_873[1:]:
        v = []
        if h < 820: v.append('--kh:48px;--il:none')
        if w < DOB_TIGHT_875: v.append('--dg:8px;--dl:10px;--dr:22px;--dc:8px')
        if v: out.append('[data-size="%s"]{%s}' % (key, ';'.join(v)))
    return ''.join(out)
# (old, new, what): each old text stands once in Main, in a DEV row Sizes on Welcome or in the SIZE pill's tooltip
SIZES_TEXT_877 = [
    ('Screen height under 820: keypad keys are 48px high instead of 60px. Nothing else about the keypad changes',
     'Screen height under 820: keypad keys are 48px high instead of 60px, and no illustrations are shown. Nothing else about the keypad changes', 'Sizes: small phones, one cut-off (EN)'),
    ('Screen height under 800: also show no illustrations. An illustration is', 'An illustration is', 'Sizes: small phones, no second cut-off (EN)'),
    ('Text scale above 1.0 (row Sizes: text size)', 'Phone text set larger than normal (row Sizes: text size)', 'Sizes: small phones, larger text (EN)'),
    ('In the prototype: SIZE: 360 × 800 shows the 48px keys and the tighter date fields; SIZE: 360 × 780, IPHONE SE and 320 × 569 also show no illustrations',
     'In the prototype: SIZE: 360 × 800, 360 × 780, IPHONE SE and 320 × 569 show the 48px keys, no illustrations and the tighter date fields', 'Sizes: small phones, what SIZE shows (EN)'),
    ('Altura de pantalla menor de 820: las teclas del teclado miden 48px de alto en lugar de 60px. Nada más cambia en el teclado',
     'Altura de pantalla menor de 820: las teclas del teclado miden 48px de alto en lugar de 60px y no se muestran ilustraciones. Nada más cambia en el teclado', 'Sizes: small phones, one cut-off (ES)'),
    ('Altura de pantalla menor de 800: además, no se muestran ilustraciones. Una ilustración es', 'Una ilustración es', 'Sizes: small phones, no second cut-off (ES)'),
    ('Escala de texto mayor de 1,0 (fila Tamaños: tamaño del texto)', 'Texto del teléfono más grande de lo normal (fila Tamaños: tamaño del texto)', 'Sizes: small phones, larger text (ES)'),
    ('En el prototipo: TAMAÑO: 360 × 800 muestra las teclas de 48px y los campos de fecha ajustados; TAMAÑO: 360 × 780, IPHONE SE y 320 × 569 tampoco muestran ilustraciones',
     'En el prototipo: TAMAÑO: 360 × 800, 360 × 780, IPHONE SE y 320 × 569 muestran las teclas de 48px, sin ilustraciones y con los campos de fecha ajustados', 'Sizes: small phones, what SIZE shows (ES)'),
    ('A tap outside a field closes the keyboard\\nNot built in the prototype', 'A tap outside a field closes the keyboard. Add no bar above the keyboard\\nNot built in the prototype', 'Sizes: keyboard, no bar (EN)'),
    ('Un toque fuera de un campo cierra el teclado\\nNo construido en el prototipo', 'Un toque fuera de un campo cierra el teclado. No se añade ninguna barra encima del teclado\\nNo construido en el prototipo', 'Sizes: keyboard, no bar (ES)'),
    ('Scale factor = the phone’s font scale, limited to the range 1.0 to 1.3. Text is never smaller than in the prototype and never more than 130% of it',
     'Reading text follows the phone’s text-size setting, up to 130% of the prototype’s size. There is no lower limit: on a phone set to small text it is smaller', 'Sizes: text size, no lower limit (EN)'),
    ('Scale factor above 1.0: use the small-phone layout on every phone, 48px keys and no illustrations',
     'Phone text set larger than normal: use the small-phone layout on every phone, 48px keys and no illustrations', 'Sizes: text size, larger text (EN)'),
    ('Factor de escala = la escala de fuente del teléfono, limitada al rango de 1,0 a 1,3. El texto nunca es más pequeño que en el prototipo ni supera el 130 %',
     'El texto de lectura sigue el tamaño de texto del teléfono, hasta el 130 % del tamaño del prototipo. No hay límite inferior: en un teléfono con texto pequeño es más pequeño', 'Sizes: text size, no lower limit (ES)'),
    ('Factor de escala mayor de 1,0: el diseño de teléfono pequeño en cualquier teléfono, teclas de 48px y sin ilustraciones',
     'Texto del teléfono más grande de lo normal: el diseño de teléfono pequeño en cualquier teléfono, teclas de 48px y sin ilustraciones', 'Sizes: text size, larger text (ES)'),
    ('Supported from 320 × 568 up. On every supported screen nothing is cut off, covered or overlapping, and every control can be reached. Scrolling is fine',
     'On screens at least 360 wide and 780 high nothing is cut off, covered or overlapping, and every control can be reached. Scrolling is fine. Smaller screens (about 1% of accounts) get the same rules, with no extra work and no testing', 'Sizes: devices, what must fit (EN)'),
    ('Test on: Galaxy A16 (384 × 832), Redmi 13C or Honor X6 (360 × 800), Galaxy S23 (360 × 780), iPhone SE (375 × 667) and ZTE Blade A35 Core (320 × 569). Set Android to three-button navigation. Run every flow',
     'Test at 384 × 832 and 360 × 780, Android with three-button navigation. Run every flow', 'Sizes: devices, two sizes to test at (EN)'),
    ('The prototype does not yet fit every screen at IPHONE SE and 320 × 569', 'The prototype is not fitted at IPHONE SE and 320 × 569, which are among the smaller screens', 'Sizes: devices, the two smallest sizes (EN)'),
    ('Compatible desde 320 × 568. En toda pantalla compatible nada queda cortado, tapado ni superpuesto, y se puede llegar a todos los controles. Desplazarse está bien',
     'En pantallas de al menos 360 de ancho y 780 de alto nada queda cortado, tapado ni superpuesto, y se puede llegar a todos los controles. Desplazarse está bien. Las pantallas más pequeñas (alrededor del 1 % de las cuentas) siguen las mismas reglas, sin trabajo adicional y sin pruebas', 'Sizes: devices, what must fit (ES)'),
    ('Probar en: Galaxy A16 (384 × 832), Redmi 13C u Honor X6 (360 × 800), Galaxy S23 (360 × 780), iPhone SE (375 × 667) y ZTE Blade A35 Core (320 × 569). En Android, con la navegación de tres botones. Recorrer cada flujo',
     'Probar en 384 × 832 y 360 × 780, en Android con la navegación de tres botones. Recorrer cada flujo', 'Sizes: devices, two sizes to test at (ES)'),
    ('El prototipo todavía no ajusta todas las pantallas en IPHONE SE y 320 × 569', 'El prototipo no está ajustado en IPHONE SE y 320 × 569, que están entre las pantallas más pequeñas', 'Sizes: devices, the two smallest sizes (ES)'),
    ('Tap for the next one. Under 820 high the keypad’s keys are 48px; under 800 high no illustration shows.', 'Tap for the next one. Under 820 high the keypad’s keys are 48px and no illustration shows.', 'the SIZE pill’s tooltip, one cut-off (EN)'),
    ('Toca para pasar al siguiente. Con menos de 820 de alto las teclas del teclado miden 48px; con menos de 800 no se muestran ilustraciones.', 'Toca para pasar al siguiente. Con menos de 820 de alto las teclas del teclado miden 48px y no se muestran ilustraciones.', 'the SIZE pill’s tooltip, one cut-off (ES)'),
]
DOB_TEXT_877 = [
    ('Under 348 wide it is still cut: open', 'Under 348 wide it is cut: those are among the smaller screens, which get no extra work'),
    ('Con menos de 348 de ancho todavía se corta: pendiente', 'Con menos de 348 de ancho se corta: esas están entre las pantallas más pequeñas, que no reciben trabajo adicional'),
]
def one_cutoff_877(t, b):
    """Jeff, Dec 31, 2026, in the functional changes chat. 9:59 AM ET, on two cut-offs or one: "lets just keep one rule". 10:34 AM ET, once the task
    for engineering was on ClickUp (17tn9eah2z2): "yes we need to get the porortype current so it does not disagree with the tasks." One cut-off on
    the screen height: under 820 the keypad's keys are 48px AND no illustration shows (build 875 hid the illustrations under 800 only). Of the sizes
    of SIZE that changes 360 x 800. The DEV rows Sizes on Welcome and the row Date fields say what the task says: one cut-off; reading text follows
    the phone's setting up to 130% with no lower limit (his "let keep the revised scaling"); nothing cut off on screens at least 360 x 780, smaller
    screens with no extra work and no testing ("i dont care about the 1%"); two sizes to test at; no bar above the keyboard. Nothing changes at
    390 x 844 or on the Galaxy A16."""
    if b == 'Main':
        t = rep(t, small_css_875(), small_css_877(), b, '877 one cut-off: under 820 high the keys are 48px and no illustration shows (--il with --kh)', n=1)
        for a, z, what in SIZES_TEXT_877: t = rep(t, a, z, b, '877 ' + what, n=1)
        for bad in ('under 800', 'menos de 800', 'menor de 800', '320 × 568', 'ZTE Blade', 'Scale factor', 'Factor de escala'):
            if bad in t[t.find("k: L('Sizes: terms'"):t.find("k: L('Sizes: logging'")]: raise SystemExit('Main: the DEV rows Sizes still say “%s”' % bad)
    if b in ('Document', 'DocumentBusiness'):
        for a, z in DOB_TEXT_877: t = rep(t, a, z, b, '877 DEV row Date fields: narrower phones get no extra work', n=1)
    return t

# ---- build number, change log, engineering copy ---------------------------------------------------
BUILD = 877
STAMP = 'Dec 31, 2026 · 7:54 AM PT · 15:54 GMT'
SYNC_EN = 'Dec 31, 2026'
SYNC_ES = '31 dic 2026'
SPLASH26 = True  # the 00D26 opening animation, prototype/splash26 (replaces SPLASH, the build 803 attempt)
SPLASH = False  # the build 803 opening animation: off since 805
LOG_793_EN = ("b793 · New look on every screen, from the designer’s Figma (Chivo Visual Design, page V05): Articulat CF type, navy #121A3A and gold #F7AD29, "
          "a white panel with rounded top under a taller header, square back button, 12px buttons and cards, pill text fields, gradient dropdowns, gold selection cards, green check badges. "
          "Welcome: the designer’s logotype and dot pattern, Register (white) and Log In (gold). Disabled buttons are a solid tint, not faded. "
          "Copy, flows, rules and DEV notes are unchanged. Home (L7, L8) keeps its layout until its design is done.")
LOG_793_ES = ("b793 · Nuevo aspecto en todas las pantallas, según el Figma del diseñador (Chivo Visual Design, página V05): tipografía Articulat CF, azul marino #121A3A y dorado #F7AD29, "
          "panel blanco con esquinas redondeadas bajo un encabezado más alto, botón Atrás cuadrado, botones y tarjetas de 12 px, campos de texto en píldora, listas desplegables con degradado, tarjetas de selección doradas, insignias verdes de verificación. "
          "Bienvenida: el logotipo y el patrón de puntos del diseñador, Registrarse (blanco) e Iniciar sesión (dorado). Los botones deshabilitados son un tono sólido, no atenuado. "
          "Textos, flujos, reglas y notas DEV sin cambios. Inicio (L7, L8) mantiene su diseño hasta que el suyo esté listo.")
LOG_794_EN = ("b794 · Check badges now use the designer’s exact vectors: the heavier check mark, the circle’s inner edge and the glyph’s shadow, at the Figma sizes (104 on ID check outcomes, 58 on Results, 29 on the checklist rows). "
          "The amber notice badges (problem, expired, limit reached, under review) follow the same construction. Screens: R14, R15, R20, L14, P4, P6, P7, C3, C5, C6.")
LOG_794_ES = ("b794 · Las insignias de verificación usan los vectores exactos del diseñador: la palomita más gruesa, el borde interior del círculo y la sombra del símbolo, en los tamaños del Figma (104 en Resultados de la verificación de ID, 58 en Resultados, 29 en las filas de la lista). "
          "Las insignias ámbar de aviso (problema, vencido, límite alcanzado, en revisión) siguen la misma construcción. Pantallas: R14, R15, R20, L14, P4, P6, P7, C3, C5, C6.")
LOG_795_EN = ("b795 · Vertical rhythm of the form screens now follows the Figma: screen title at the same height as the designer’s, intro 10px under it, field labels 24px tall with the field 8px below, 32px between field groups; the account cards on Registration type sit where the Figma puts them. "
          "Dropdowns stay rounded rectangles and text fields stay pills, by decision (fields you type in are pills; dropdowns are rounded).")
LOG_795_ES = ("b795 · El ritmo vertical de los formularios sigue el Figma: título a la misma altura que en el diseño, introducción 10 px debajo, etiquetas de 24 px con el campo 8 px debajo, 32 px entre grupos de campos; las tarjetas de Tipo de registro quedan donde las pone el Figma. "
          "Las listas desplegables siguen siendo rectángulos redondeados y los campos de texto, píldoras, por decisión.")
LOG_796_EN = ("b796 · Fields read as selectable: text-field placeholders are the secondary navy instead of pale grey, empty dropdowns show their label in full navy (as in the Figma), and pill text fields get a hairline border so they stand out on the white panel.")
LOG_877_EN = 'b877 · Small phones: one cut-off. With SIZE, a phone under 820 high shows the 48px keypad keys and no illustrations; until now the illustrations went only under 800, so 360 × 800 is the size that changes. The DEV rows Sizes on Welcome, and the row Date fields, say what the engineering task on screen sizes says: one cut-off, reading text up to 130% with no lower limit, nothing cut off on screens at least 360 × 780, two sizes to test at, no bar above the keyboard. Nothing changes at 390 × 844.'
LOG_877_ES = 'b877 · Teléfonos pequeños: un solo límite. Con TAMAÑO, un teléfono de menos de 820 de alto muestra las teclas de 48px y ninguna ilustración; hasta ahora las ilustraciones solo se quitaban por debajo de 800, así que cambia el tamaño 360 × 800. Las filas DEV Tamaños de Bienvenida, y la fila Campos de fecha, dicen lo que dice la tarea de ingeniería sobre tamaños de pantalla: un solo límite, texto de lectura hasta el 130 % sin límite inferior, nada cortado en pantallas de al menos 360 × 780, dos tamaños de prueba, ninguna barra encima del teclado. Nada cambia en 390 × 844.'
LOG_876_EN = 'b876 · Politically Exposed Person (R18): a new illustration, the National Palace in San Salvador, in front of the sun, replaces the izote flower. Nothing else on the screen changed. We’ve Updated Our Terms (L15) keeps the izote.'
LOG_876_ES = 'b876 · Persona expuesta políticamente (R18): una ilustración nueva, el Palacio Nacional de San Salvador, frente al sol, reemplaza a la flor de izote. Nada más cambió en la pantalla. Actualizamos nuestros términos (L15) conserva el izote.'
LOG_875_EN = 'b875 · Small phones, shown by the SIZE pill: a phone under 820 high has keypad keys 48px high, not 60px, and a phone under 800 high shows no illustrations. On the keypad screens everything above the keypad scrolls when it does not fit, and the keypad stays whole. On phones under 384 wide the three date of birth fields are tighter, so a chosen date fits. Nothing changes at 390 × 844 or on the Galaxy A16. Welcome: eight DEV rows named Sizes hold the rules for engineering, the keypad screens have the DEV row Keypad size and the screens with a date of birth the DEV row Date fields (Jeff, Dec 30).'
LOG_875_ES = 'b875 · Teléfonos pequeños, con la píldora TAMAÑO: un teléfono de menos de 820 de alto tiene teclas de 48px de alto, no de 60px, y uno de menos de 800 de alto no muestra ilustraciones. En las pantallas con teclado, todo lo que hay sobre el teclado se desplaza cuando no cabe y el teclado queda entero. En teléfonos de menos de 384 de ancho los tres campos de la fecha de nacimiento van más ajustados, para que quepa la fecha elegida. Nada cambia en 390 × 844 ni en el Galaxy A16. Bienvenida: ocho filas DEV llamadas Tamaños contienen las reglas para ingeniería, las pantallas con teclado tienen la fila DEV Tamaño del teclado y las pantallas con fecha de nacimiento la fila DEV Campos de fecha (Jeff, 30 dic).'
LOG_874_EN = 'b874 · Every screen: no text ends on a line that holds one word, in every browser. Chrome, and Safari on iOS 26 or later, already kept to that rule and show no change. On an older iPhone the last two words of such a text now stay together; before, 57 of the 254 screens and states ended a text on a single word there (Jeff, Dec 30). Welcome: the DEV row Text wrapping states the rule for the app, and the DEV row Language says that the Spanish is approved.'
LOG_874_ES = 'b874 · Todas las pantallas: ningún texto termina en una línea con una sola palabra, en cualquier navegador. Chrome, y Safari en iOS 26 o posterior, ya cumplían esa regla y no cambian. En un iPhone más antiguo las dos últimas palabras de un texto así ahora quedan juntas; antes, 57 de las 254 pantallas y estados terminaban un texto en una sola palabra (Jeff, 30 dic). Bienvenida: la fila DEV Ajuste de texto establece la regla para la app, y la fila DEV Idioma dice que el español está aprobado.'
LOG_873_EN = 'b873 · A SIZE pill, at the left under the title bar, shows every screen on the phones Chivo’s accounts have: Galaxy A16 (384 × 832, the most common phone), 360 × 800, 360 × 780, iPhone SE and 320 × 569, each in its own outline with the phone’s button bar. One tap goes to the next size; 390 × 844 is the design size, and nothing changes there. On the other sizes the row of test pills stands on the phone’s clock, so the clock shows with PILLS: OFF. Welcome is held to the bottom edge at every size, as in the app. A screen that does not fit a small phone yet shows it there; the fixes come as builds of their own. Prototype only.'
LOG_873_ES = 'b873 · Una píldora TAMAÑO, a la izquierda bajo la barra de título, muestra cada pantalla en los teléfonos que tienen las cuentas de Chivo: Galaxy A16 (384 × 832, el teléfono más común), 360 × 800, 360 × 780, iPhone SE y 320 × 569, cada uno en su propio contorno con la barra de botones del teléfono. Un toque pasa al siguiente tamaño; 390 × 844 es el tamaño de diseño, y ahí nada cambia. En los otros tamaños la fila de píldoras de prueba queda sobre el reloj del teléfono, así que el reloj se ve con PÍLDORAS: NO. Bienvenida queda sujeta al borde inferior en todos los tamaños, como en la app. Una pantalla que todavía no cabe en un teléfono pequeño lo muestra ahí; los arreglos llegan en compilaciones aparte. Solo en el prototipo.'
LOG_872_EN = 'b872 · Welcome: with Spanish selected the footer line reads “CHIVO, S.A. de C.V. · v4.00 Compilación ###”; in English it stays “CHIVO, S.A. de C.V. · v4.00 Build ###”. Only the word before the build number follows the language (Jeff, Dec 30). The DEV row App version says so. Nothing else changed.'
LOG_872_ES = 'b872 · Bienvenida: con el español seleccionado la línea al pie dice “CHIVO, S.A. de C.V. · v4.00 Compilación ###”; en inglés sigue diciendo “CHIVO, S.A. de C.V. · v4.00 Build ###”. Solo la palabra antes del número de compilación sigue el idioma (Jeff, 30 dic). La fila DEV Versión de la app lo dice. Nada más cambió.'
LOG_871_EN = 'b871 · Test pills: with PILLS: OFF, double-click anywhere on the screen to bring the pills back, or double-tap on a phone. A tap on a button, a link, a key or a field stays the app’s own, so entering a PIN with the same digit twice does not bring them back. The two invisible hotspots in the bottom-right corner are gone. With a keyboard, press Tab until SHOW PILLS appears, then Enter. The message that shows when the pills are hidden, the pill’s tooltip and card 8 of the testing guide say so. No screen of the app changed.'
LOG_871_ES = 'b871 · Píldoras de prueba: con PÍLDORAS: NO, haz doble clic en cualquier parte de la pantalla para que vuelvan, o doble toque en un teléfono. Un toque en un botón, un enlace, una tecla o un campo sigue siendo de la app, así que ingresar un PIN con el mismo dígito dos veces no las devuelve. Las dos zonas invisibles de la esquina inferior derecha ya no existen. Con teclado, pulsa Tab hasta que aparezca MOSTRAR PÍLDORAS y luego Enter. El mensaje que aparece al ocultar las píldoras, la descripción de la píldora y la tarjeta 8 de la guía de pruebas lo indican. Ninguna pantalla de la app cambió.'
LOG_870_EN = 'b870 · The tray “Turn On Notifications”, in its three places (Home, the ID check, the application under review): its last sentence reads “When your phone asks, tap Allow.” It said “Allow notifications on the next screen.”, but what comes next is the phone’s own prompt. On Home the first sentence reads “Know the moment money arrives, and get security alerts for your account.” Copy only (Jeff, Dec 29).'
LOG_870_ES = 'b870 · La bandeja “Activa las notificaciones”, en sus tres lugares (Inicio, la verificación de identidad, la solicitud en revisión): su última oración dice “Cuando tu teléfono pregunte, toca Permitir.” Decía “Permite las notificaciones en la siguiente pantalla.”, pero lo que sigue es el aviso del propio teléfono. En Inicio la primera oración dice “Entérate en cuanto te llegue dinero y recibe alertas de seguridad de tu cuenta.” Solo texto (Jeff, 29 dic).'
LOG_869_EN = 'b869 · Trays (the panels that slide up over a screen): the small handle at the top edge is gone from the 19 trays that still had it, so no tray has one. A handle says that a tray can be dragged, and none can (Jeff, Dec 29). The title, the text and the buttons of every tray are where they were, and what a tray does is unchanged.'
LOG_869_ES = 'b869 · Bandejas (los paneles que suben sobre una pantalla): el pequeño tirador del borde superior desaparece de las 19 bandejas que aún lo tenían, así que ninguna lo tiene. Un tirador dice que una bandeja se puede arrastrar, y ninguna se puede (Jeff, 29 dic). El título, el texto y los botones de cada bandeja siguen donde estaban, y lo que hace cada bandeja no cambia.'
LOG_868_EN = 'b868 · Change log: the NEW COPY tab is gone from this panel, and with it the dot on the CHANGE LOG pill. New and changed copy is reviewed on the English and Spanish copy review sheet, not in the prototype. The panel shows the change log alone again, one line per build, newest first. No screen of the app changed.'
LOG_868_ES = 'b868 · Cambios: la pestaña TEXTOS NUEVOS ya no está en este panel, ni el punto en la píldora CAMBIOS. Los textos nuevos y cambiados se revisan en la hoja de revisión de textos en inglés y español, no en el prototipo. El panel vuelve a mostrar solo la lista de cambios, una línea por compilación, la más reciente primero. Ninguna pantalla de la app cambió.'
LOG_867_EN = 'b867 · Welcome: the footer line reads “CHIVO, S.A. de C.V. · v4.00 Build ###”, the same in English and Spanish. ### stands for the app’s build number, which engineering supplies; the DEV row App version says where both numbers come from. Test pills: on the screens of the app that the ID scan opens, its two outage screens (“Identity Check Unavailable”) and the verifying screens, the row of five sits at the top, as on every screen with a title bar. At the bottom it covered Exit, Not Now and Exit for Now. During Netki’s capture it stays at the bottom. Copy list: the NEW COPY tab also lists the six bar titles that changed at build 805, after the copy review sheet and before the list’s baseline: “Identity Check” / “Verificación” in four places, and “Change Number” in two, where only the English changed. Their words did not change.'
LOG_867_ES = 'b867 · Bienvenida: la línea al pie dice “CHIVO, S.A. de C.V. · v4.00 Build ###”, igual en inglés y en español. ### representa el número de compilación de la app, que proporciona ingeniería; la fila DEV Versión de la app dice de dónde salen los dos números. Píldoras de prueba: en las pantallas de la app que abre el escaneo del documento, sus dos pantallas de caída (“Verificación de identidad no disponible”) y las pantallas de verificación, la fila de cinco está arriba, como en toda pantalla con barra de título. Abajo tapaba Salir, Ahora no y Salir por ahora. Durante la captura de Netki sigue abajo. Lista de textos: la pestaña TEXTOS NUEVOS también lista los seis títulos de barra que cambiaron en la compilación 805, después de la hoja de revisión de textos y antes de la base de la lista: “Identity Check” / “Verificación” en cuatro lugares, y “Change Number” en dos, donde solo cambió el inglés. Sus palabras no cambiaron.'
LOG_866_EN = 'b866 · Test pills: the row of five (JUMP, SCREEN NAME, PILLS, CHANGE LOG, DEV) sits at the top of the screen now, on the navy strip above the title bar. At the bottom it covered the link under a main button (Verify Later, Save Draft, Not Now, Cancel, Changed Your Number?). On Welcome, the ID scan (R11 to R13) and the home screen (L7, L8) the top is taken, so there the row stays at the bottom. At the top its tooltips open downward, and on the SMS code screen the SMS banner slides over the row for the seconds it shows. The testing guide says where the row is. No screen of the app changed. Copy list: ten sentences that were written outside the copy tables are in them now, so the NEW COPY tab lists them for the translation review: the tray behind Cancel on the ID check (P3, C2), the new number screen (C4), the ID check results of Reset Your PIN, Change Number and the first 4.0 log in, and the messages of the could-not-verify screen (P7, C6). Their words did not change.'
LOG_866_ES = 'b866 · Píldoras de prueba: la fila de cinco (IR A, PANTALLA, PÍLDORAS, CAMBIOS, DEV) ahora está arriba, en la franja azul marino sobre la barra del título. Abajo tapaba el enlace que está bajo el botón principal (Verificar después, Guardar borrador, Ahora no, Cancelar, ¿Cambiaste de número?). En Bienvenida, en el escaneo del documento (R11 a R13) y en la pantalla de inicio (L7, L8) no hay lugar arriba, así que ahí la fila sigue abajo. Arriba, sus descripciones se abren hacia abajo, y en la pantalla del código SMS el aviso del SMS pasa por encima de la fila durante los segundos que se muestra. La guía de pruebas dice dónde está la fila. Ninguna pantalla de la app cambió. Lista de textos: diez frases que estaban escritas fuera de las tablas de textos ahora están en ellas, así que la pestaña TEXTOS NUEVOS las lista para la revisión de la traducción: la bandeja de Cancelar en la verificación de identidad (P3, C2), la pantalla del número nuevo (C4), los resultados de la verificación de identidad en Restablece tu PIN, Cambia tu número y el primer inicio de sesión en 4.0, y los mensajes de la pantalla de no pudimos verificar (P7, C6). Sus palabras no cambiaron.'
LOG_865_EN = 'b865 · Known-device log in (L6, L11): the PIN boxes sit 32px under the intro and the message line 14px under the boxes, as on the other PIN screens; they were 24px and 8px. SMS code screen (R2, L2, P1, C4): “Enter the code sent by SMS to:” is body text, navy on an 18px line; it was grey on a looser line. Two titles joined the NEW COPY list, with nothing changed on a screen: “Your Account Type” (Change Number) and “Exit the Identity Check” (the tray of the identity check in PIN reset and Change Number).'
LOG_865_ES = 'b865 · Inicio de sesión en un dispositivo conocido (L6, L11): las casillas del PIN quedan a 32px de la introducción y la línea de mensaje a 14px de las casillas, como en las demás pantallas de PIN; estaban a 24px y 8px. Pantalla del código SMS (R2, L2, P1, C4): “Ingresa el código que enviamos por SMS a:” es texto de cuerpo, azul marino en una línea de 18px; era gris en una línea más abierta. Dos títulos entraron a la lista TEXTOS NUEVOS, sin cambios en pantalla: “Tu tipo de cuenta” (Cambia tu número) y “Salir de la verificación de identidad” (la bandeja de la verificación de identidad en Restablece tu PIN y Cambia tu número).'
LOG_864_EN = 'b864 · DEV notes, new row Keypad on the screens with the in-app keypad (Create Your PIN, R6; Create a New PIN, P5; Enter Your PIN, L4, L10, L6 and L11; and the SMS code screen for its Android keypad, R2, L2, P1 and C4): every key has a spoken name for VoiceOver and TalkBack, a press gives the system key sound or a light vibration, a pressed key darkens slightly and never flashes, and on Android the PIN screens block screenshots. These are requirements for engineering; nothing a screen does changed. White buttons: Log Out on Profile (A1) and the white buttons in the trays of the phone number and ID screens (Register, Open Another Account, Close & Exit) now carry the outline of the keypad’s keys, 1.5px in navy at 50%, in place of the faint 1px line, so the app has one white button. No copy changed.'
LOG_864_ES = 'b864 · Notas DEV, fila nueva Teclado en las pantallas con el teclado de la app (Crea tu PIN, R6; Crea un PIN nuevo, P5; Ingresa tu PIN, L4, L10, L6 y L11; y la pantalla del código SMS por su teclado de Android, R2, L2, P1 y C4): cada tecla tiene un nombre hablado para VoiceOver y TalkBack, cada pulsación da el sonido de teclas del sistema o una vibración leve, una tecla pulsada se oscurece un poco y nunca destella, y en Android las pantallas de PIN bloquean las capturas de pantalla. Son requisitos para ingeniería; no cambió lo que hace ninguna pantalla. Botones blancos: Cerrar sesión en Perfil (A1) y los botones blancos de las bandejas de las pantallas de número de celular y de documento (Registrarse, Abrir otra cuenta, Cerrar y salir) llevan ahora el contorno de las teclas del teclado, 1.5 px en azul marino al 50 %, en lugar de la línea tenue de 1 px, para que la app tenga un solo botón blanco. No cambió ningún texto.'
LOG_863_EN = 'b863 · The keypad of the PIN screens (Create Your PIN and Confirm Your PIN, R6; Create a New PIN, P5; Enter Your PIN, L4, L10, L6 and L11) and the Android keypad of the SMS code screen: each digit is now a key drawn as the app’s white button, 60px tall with 12px corners and a 1.5px outline, where the digits stood bare on the white panel. The keys span the panel and sit at the bottom, in the same place on every one of these screens; on the Android SMS code screen the keypad moved down to that place. Known-device log in (L6, L11): the name, the phone line and Not you? Log Out sit in a light blue box above the title, so the name no longer reads as part of the title. No copy and no behaviour changed.'
LOG_863_ES = 'b863 · El teclado de las pantallas de PIN (Crea tu PIN y Confirma tu PIN, R6; Crea un PIN nuevo, P5; Ingresa tu PIN, L4, L10, L6 y L11) y el teclado de Android de la pantalla del código SMS: cada dígito es ahora una tecla dibujada como el botón blanco de la app, de 60 px de alto, con esquinas de 12 px y un contorno de 1.5 px, donde antes los dígitos estaban sueltos sobre el panel blanco. Las teclas ocupan el ancho del panel y quedan al pie, en el mismo lugar en todas estas pantallas; en la pantalla del código SMS de Android el teclado bajó a ese lugar. Inicio de sesión en un dispositivo conocido (L6, L11): el nombre, la línea del celular y ¿No eres tú? Cerrar sesión quedan en un recuadro azul claro sobre el título, para que el nombre ya no se lea como parte del título. No cambió ningún texto ni el comportamiento.'
LOG_862_EN = 'b862 · Reset Your PIN and Change Number (P4, C3): when the identity check cannot verify the person, or the ID is expired, the app opens “We Could Not Verify Your Identity” with the Support numbers directly. Until now a first failure screen with Continue came before it, so the person read the same news twice. Registration and the first 4.0 log in are unchanged. Politically Exposed Person (R18): the drawing stays while the answers are No and shrinks to the room that is left; it used to leave at the first answer.'
LOG_862_ES = 'b862 · Restablece tu PIN y Cambia tu número (P4, C3): cuando la verificación de identidad no puede verificar a la persona, o el documento está vencido, la app abre directamente “No pudimos verificar tu identidad” con los números de Soporte. Hasta ahora aparecía antes una primera pantalla de fallo con Continuar, así que la persona leía la misma noticia dos veces. El registro y el primer inicio de sesión en 4.0 no cambian. Persona expuesta políticamente (R18): el dibujo se queda mientras las respuestas son No y se ajusta al espacio que queda; antes desaparecía con la primera respuesta.'
LOG_861_EN = 'b861 · PIN locked after 5 wrong PINs (Enter Your PIN in Log In, on a new device and on a known one): the keypad and the link Forgot Your PIN? are no longer shown in that state. In their place is one gold button at the bottom, Reset Your PIN, which opens the PIN reset. Until now the only thing to tap was a small link above a grey keypad that did nothing. Every other state of these screens is unchanged.'
LOG_861_ES = 'b861 · PIN bloqueado tras 5 PIN incorrectos (Ingresa tu PIN en Iniciar sesión, en un dispositivo nuevo y en uno conocido): el teclado y el enlace ¿Olvidaste tu PIN? ya no se muestran en ese estado. En su lugar hay un solo botón dorado al pie, Restablece tu PIN, que abre el restablecimiento de PIN. Hasta ahora lo único que se podía tocar era un enlace pequeño sobre un teclado gris que no hacía nada. Los demás estados de estas pantallas no cambian.'
LOG_860_EN = 'b860 · Identity Check, the result that needs a review (R14, R15, and the same step in Reset Your PIN and Change Number): the third row of the checklist reads “Verification pending” in place of “Identity verification pending”, which broke into two lines. One line in both languages. Nothing else changed.'
LOG_860_ES = 'b860 · Verificación, el resultado que necesita una revisión (R14, R15, y el mismo paso en Restablece tu PIN y Cambia tu número): la tercera fila de la lista dice “Verificación pendiente” en lugar de “Verificación de identidad pendiente”, que ocupaba dos líneas. Una línea en ambos idiomas. Nada más cambió.'
LOG_859_EN = 'b859 · Jeff’s decisions of Dec 29 on the items of the review that were still open. Contact and Address (R7): “Do you currently live in El Salvador?” is answered with Yes / No side by side, the control of R18, in place of a dropdown; Yes is still selected when the screen opens. R7 and R18: the country field is drawn like the other dropdowns (grey, soft edge, the same arrow). Source and Use of Funds (R16, R17): the three questions whose answers are longer than the field (“What kind of work do you do?”, “What does your business do?”, “What does the company or organization do?”) open a list sheet like the country list in place of a standard dropdown; rows wrap to two lines and the chosen answer wraps in the field. First 4.0 log in, “You’re Verifying Your Personal Account”: a statement with Continue and no cards (from L10, enter the PIN). Change Number, “Your Account Type”: the two types without helper text (from C1, Continue). Application status (L14), declined old account: “If you have questions, contact Chivo Support:” introduces the Support numbers. Copy: “Camera Access Is Off” titles the tray shown after the camera was refused (R9, R10 and the other scan steps); “contact Chivo Support” in the six texts that said to call; “SMS” on P6; “We’ll” in the five texts that said “We will”; L15 is titled “We’ve Updated Our Privacy Policy” when only the Privacy Policy changed (from L6, DOCS UPDATED: PRIVACY, then the PIN).'
LOG_859_ES = 'b859 · Decisiones de Jeff del 29 de diciembre sobre los puntos de la revisión que seguían abiertos. Contacto y dirección (R7): “¿Vives actualmente en El Salvador?” se responde con Sí / No lado a lado, el control de R18, en lugar de una lista desplegable; Sí sigue seleccionado al abrir la pantalla. R7 y R18: el campo de país se dibuja como las demás listas desplegables (gris, borde suave, la misma flecha). Origen y uso de fondos (R16, R17): las tres preguntas con respuestas más largas que el campo (“¿Qué tipo de trabajo haces?”, “¿A qué se dedica tu negocio?”, “¿A qué se dedica la empresa u organización?”) abren una hoja con la lista, como la de países, en lugar de una lista desplegable estándar; las filas ocupan hasta dos líneas y la respuesta elegida se ajusta dentro del campo. Primer inicio de sesión en 4.0, “Estás verificando tu cuenta Personal”: una declaración con Continuar y sin tarjetas (desde L10, ingresa el PIN). Cambia tu número, “Tu tipo de cuenta”: los dos tipos sin texto de ayuda (desde C1, Continuar). Estado de la solicitud (L14), cuenta antigua rechazada: “Si tienes preguntas, contacta a Soporte Chivo:” presenta los números de Soporte. Textos: “El acceso a la cámara está desactivado” titula la hoja que aparece después de rechazar la cámara (R9, R10 y los demás pasos de escaneo); “contacta a Soporte Chivo” en los seis textos que decían llamar; “SMS” en P6; en inglés, “We’ll” en los cinco textos que decían “We will”; L15 se titula “Actualizamos nuestra Política de Privacidad” cuando solo cambió la Política de Privacidad (desde L6, DOCS NUEVOS: PRIVACIDAD, luego el PIN).'
LOG_858_EN = 'b858 · Welcome: the footer line now ends with the app’s version number, “CHIVO, S.A. de C.V. · v4.00”, the same in English and Spanish. In the app the number is the real version of the installed build; v4.00 is the demo value. Nothing else changed.'
LOG_858_ES = 'b858 · Bienvenida: la línea al pie ahora termina con el número de versión de la app, “CHIVO, S.A. de C.V. · v4.00”, igual en inglés y en español. En la app el número es la versión real de la compilación instalada; v4.00 es el valor de demostración. Nada más cambió.'
LOG_857_EN = 'b857 · Politically Exposed Person (R18), We’ve Updated Our Terms (L15) and Submitting Your Registration (R20): the reflections under the izote flower and the torogoz are true mirrors of the drawings. Nothing else changed.'
LOG_857_ES = 'b857 · Persona expuesta políticamente (R18), Actualizamos nuestros términos (L15) y Enviando tu registro (R20): los reflejos bajo la flor de izote y el torogoz son espejos fieles de los dibujos. Nada más cambió.'
LOG_856_EN = 'b856 · Welcome: the text link Point of Sale is underlined, like every other text link. Its colour, size and place are unchanged. Nothing else changed.'
LOG_856_ES = 'b856 · Bienvenida: el enlace de texto Punto de venta va subrayado, como todos los demás enlaces de texto. Su color, tamaño y posición no cambian. Nada más cambió.'
LOG_855_EN = 'b855 · Politically Exposed Person (R18) and We’ve Updated Our Terms (L15): a new illustration, the izote, El Salvador’s national flower, in front of the sun, replaces the fisherman. Nothing else changed.'
LOG_855_ES = 'b855 · Persona expuesta políticamente (R18) y Actualizamos nuestros términos (L15): una ilustración nueva, el izote, la flor nacional de El Salvador, frente al sol, reemplaza al pescador. Nada más cambió.'
LOG_854_EN = 'b854 · Eighteen look and copy fixes from the review of build 849; no flow or rule changed. One gold: buttons, the progress bar, the focus ring and the selection ring use the gold of the illustrations and of the brand guide (#F9AE00; it was #F7AD29), on every screen. Ways out: a way out beside a main button is an underlined link on screens, as in trays: Not Now (L5), Log Out (L15), Cancel (P2, C1), Exit for Now (R14, R15 with an expired ID) and Exit when the ID scan cannot start (R11 to R13); the main button of those screens sits at 720, as on the forms. Next on L2 and P1 sits at 720 too, with Changed Your Number? in the link’s place. Forms: typed and chosen text is 18px in every field (it was 20, 18, 17 and 16); the space between field groups is 32px everywhere and no longer stretches or squeezes on the ID forms (R4, R5, R9, R10, L12, P3, C2), so the fields of R5 stay put when a message appears; the three date of birth fields are equal on the company forms too; the month shows its number and short name (05 May) and the day has two digits; on Source and Use of Funds (R16, R17) a field with an error turns red and its help stays under the message. PIN screens: on the known-device log in (L6, L11) Not you? Log Out sits beside the name, so the keypad sits where it sits on every PIN screen; Use Face ID is a link like Forgot Your PIN?. SMS code: the boxes, the status line and Resend SMS share the left edge of the text. Contrast and touch: success text and the success state of the code and PIN boxes use the green of Verified; the inactive tab labels of Profile and Home are darker; the language buttons of Welcome and Edit on Profile are 44px to the finger. Copy: the PEP definition (R18, the i beside the title) is a short list at 14px; Spanish: the title of C5 breaks after celular, and Este documento ya está en uso replaces Este ID ya está en uso.'
LOG_854_ES = 'b854 · Dieciocho correcciones de aspecto y de texto de la revisión de la compilación 849; no cambia ningún flujo ni regla. Un solo dorado: los botones, la barra de progreso, el anillo de foco y el anillo de selección usan el dorado de las ilustraciones y de la guía de marca (#F9AE00; era #F7AD29), en todas las pantallas. Salidas: una salida junto a un botón principal es un enlace subrayado en las pantallas, como en las bandejas: Ahora no (L5), Cerrar sesión (L15), Cancelar (P2, C1), Salir por ahora (R14, R15 con documento vencido) y Salir cuando el escaneo no puede empezar (R11 a R13); el botón principal de esas pantallas queda en 720, como en los formularios. Siguiente en L2 y P1 también queda en 720, con ¿Cambiaste de número? en el lugar del enlace. Formularios: el texto escrito y el elegido mide 18 px en todos los campos (era 20, 18, 17 y 16); el espacio entre grupos de campos es de 32 px en todas partes y ya no se estira ni se encoge en los formularios de documento (R4, R5, R9, R10, L12, P3, C2), así que los campos de R5 no se mueven cuando aparece un mensaje; los tres campos de fecha de nacimiento son iguales también en los formularios de empresa; el mes muestra su número y su nombre corto (05 may) y el día tiene dos dígitos; en Origen y uso de fondos (R16, R17) un campo con error se pone rojo y su ayuda queda bajo el mensaje. Pantallas de PIN: en el inicio de sesión en un dispositivo conocido (L6, L11) ¿No eres tú? Cerrar sesión queda junto al nombre, así que el teclado queda donde está en todas las pantallas de PIN; Usar Face ID es un enlace como ¿Olvidaste tu PIN?. Código SMS: las casillas, la línea de estado y Reenviar SMS comparten el borde izquierdo del texto. Contraste y tacto: el texto de éxito y el estado de éxito de las casillas de código y de PIN usan el verde de Verificado; las etiquetas inactivas de la barra de pestañas de Perfil e Inicio son más oscuras; los botones de idioma de Bienvenida y Editar en Perfil miden 44 px para el dedo. Textos: la definición de PEP (R18, la i junto al título) es una lista corta a 14 px; en español, el título de C5 se corta después de celular, y Este documento ya está en uso reemplaza a Este ID ya está en uso.'
LOG_853_EN = 'b853 · Fourteen fixes from the review of build 849. Headers: the ID check inside Reset Your PIN and Change Number (P4, C3) keeps the flow’s name and drops registration’s progress bar; the SMS code screen of Log In, Reset Your PIN and Change Number (L2, P1, C4) keeps the flow’s name in the bar and has “Verification Code” as its title, as in Register. Back: on the PIN confirmation (R6, P5) the back arrow returns to the first entry, and the message for PINs that differ says so; Contact and Address (R7) has no back arrow in a registration, where it opened an empty Create Your PIN; the could-not-verify and limit screen (P7, C6) has no back arrow. Errors: on R7 an email address that is not valid turns the field red with “Enter a valid email address.” once the person leaves the field; the phone number error (R2, L2, P1, C4) is one red line with the help in grey under it; when no account matches (P3, C2) the date of birth turns red together with the number. Status screens: a problem with the documents in a registration (R14, R15) shows the review clock, not the red alert, and “pending” no longer sits alone on its line; Results under review (R20) is headed “Your Application”; under review (L14, R20) a line introduces the Support numbers. Lists: the country list on R18 starts with El Salvador; the year of birth starts 18 years back (R4, R5, R9, R10, L12, P3, C2). The ES and EN buttons on Welcome are announced as “Español” and “English”.'
LOG_853_ES = 'b853 · Catorce correcciones de la revisión de la compilación 849. Encabezados: la verificación de identidad dentro de Restablece tu PIN y Cambia tu número (P4, C3) conserva el nombre del flujo y ya no muestra la barra de progreso del registro; la pantalla del código SMS de Iniciar sesión, Restablece tu PIN y Cambia tu número (L2, P1, C4) conserva el nombre del flujo en la barra y lleva “Código de verificación” como título, igual que en Registro. Atrás: en la confirmación del PIN (R6, P5) la flecha de regreso vuelve a la primera entrada, y el mensaje de PIN distintos lo dice; Contacto y dirección (R7) no tiene flecha de regreso en un registro, donde abría Crea tu PIN vacío; la pantalla de no pudimos verificar y de límite (P7, C6) no tiene flecha de regreso. Errores: en R7 un correo que no es válido pone el campo en rojo con “Ingresa un correo válido.” cuando la persona sale del campo; el error del número de celular (R2, L2, P1, C4) es una línea roja con la ayuda en gris debajo; cuando ninguna cuenta coincide (P3, C2) la fecha de nacimiento se pone roja junto con el número, y el mensaje en español es más corto. Pantallas de estado: un problema con los documentos en un registro (R14, R15) muestra el reloj de revisión, no la alerta roja, y “pendiente” ya no queda sola en su línea; Resultados en revisión (R20) se titula “Tu solicitud”; en revisión (L14, R20) una línea presenta los números de Soporte. Listas: la lista de países de R18 empieza con El Salvador; el año de nacimiento empieza 18 años atrás (R4, R5, R9, R10, L12, P3, C2). Los botones ES y EN de Bienvenida se anuncian como “Español” y “English”.'
LOG_852_EN = 'b852 · Names that only a screen reader reads, on the Spanish screens: the language switch on Welcome is now announced as “Idioma”, and the tab bar on Profile (A1) and Home (L7, L8) as “Principal”. They were “Language” and “Main” in both languages. With the back arrow of build 851 these were the last such names in English, apart from the scan screens that stand in for Netki. Nothing that is seen changed.'
LOG_852_ES = 'b852 · Nombres que solo lee un lector de pantalla, en las pantallas en español: el selector de idioma de Bienvenida ahora se anuncia como “Idioma”, y la barra de pestañas de Perfil (A1) e Inicio (L7, L8) como “Principal”. Antes decían “Language” y “Main” en ambos idiomas. Con la flecha de regreso de la compilación 851, eran los últimos nombres de ese tipo en inglés, aparte de las pantallas de escaneo que representan a Netki. Nada de lo que se ve cambió.'
LOG_851_EN = 'b851 · Five fixes from the review of build 849. Contact and Address (R7), for someone who lives outside El Salvador: the note under the country field no longer runs into the field. It is helper text now, in the style of the note under the email field, and the screen fits without scrolling in both languages. Choose an Account Type (R3) and the account lists: the screen no longer scrolls by 4px; nothing on it moved. Placeholders that were cut off at the end of their field are shorter: the district field of Current Address (R8) in Spanish, and the fields that open when the answer is Other on Source and Use of Funds (two on R16, one on R17) in both languages. Your ID Document, Company Details and Document Verification (R4, R5, R9, R10, L12, P3, C2): a number that is not valid now shows a real message under its field, “That DUI number isn’t valid. Check it and enter it again.”, with its own wording for a passport number and for a NIT, in place of the stand-in “Display error messages here.” The Spanish wording is a draft. We Could Not Verify Your Identity (P7, C6): in Spanish a screen reader now reads the back arrow as “Atrás”, not “Back”.'
LOG_851_ES = 'b851 · Cinco correcciones de la revisión de la compilación 849. Contacto y dirección (R7), para quien vive fuera de El Salvador: la nota bajo el campo de país ya no se monta sobre el campo. Ahora es texto de ayuda, con el estilo de la nota bajo el campo de correo, y la pantalla cabe sin desplazarse en ambos idiomas. Elige un tipo de cuenta (R3) y las listas de cuentas: la pantalla ya no se desplaza 4 px; nada en ella se movió. Los textos de ejemplo que quedaban cortados al final de su campo son más cortos: el campo de distrito de Dirección actual (R8) en español, y los campos que se abren al responder Otro en Origen y uso de fondos (dos en R16, uno en R17) en ambos idiomas. Tu documento de identidad, Datos de la empresa y Verificación de documento (R4, R5, R9, R10, L12, P3, C2): un número que no es válido muestra ahora un mensaje real bajo su campo, “Ese número de DUI no es válido. Revísalo y corrígelo.”, con su propia redacción para un número de pasaporte y para un NIT, en lugar del texto provisional “Muestra los mensajes de error aquí.” La redacción en español es un borrador. No pudimos verificar tu identidad (P7, C6): en español un lector de pantalla lee ahora la flecha de regreso como “Atrás”, no “Back”.'
LOG_850_EN = ('b850 · Forms that are longer than the screen now show it. The buttons at the bottom sit on a bar whose top edge appears, a thin line with a soft shadow above it, while there is more of the form below, so the form reads as passing under the buttons. The edge fades out as the end of the form comes near, and a form that fits shows no edge. It replaces the white fade, which hid the next question. On these screens the second action is now an underlined link under the gold button, as in the trays, which leaves 28px more of the form in view: Save Draft on Contact and Address (R7), Source and Use of Funds (R16, R17), Politically Exposed Person (R18) and One Last Step (R19); Verify Later on Document Verification (R9, R10, L12), and in Reset Your PIN and Change Number (P3, C2) that link reads Cancel. On Choose an Account Type (R3) the bottom of the drawing is no longer washed out by the fade. No text changed.')
LOG_850_ES = ('b850 · Los formularios más largos que la pantalla ahora lo muestran. Los botones de abajo quedan sobre una barra cuyo borde superior aparece, una línea fina con una sombra suave encima, mientras quede formulario por debajo, de modo que el formulario se ve pasar bajo los botones. El borde se desvanece al acercarse el final del formulario, y un formulario que cabe en la pantalla no muestra borde. Reemplaza el degradado blanco, que ocultaba la siguiente pregunta. En estas pantallas la segunda acción es ahora un enlace subrayado bajo el botón dorado, como en las bandejas, lo que deja 28 px más de formulario a la vista: Guardar borrador en Contacto y dirección (R7), Origen y uso de fondos (R16, R17), Persona expuesta políticamente (R18) y Un último paso (R19); Verificar después en Verificación de documento (R9, R10, L12), y en Restablece tu PIN y Cambia tu número (P3, C2) ese enlace dice Cancelar. En Elige un tipo de cuenta (R3) la parte baja del dibujo ya no queda lavada por el degradado. Ningún texto cambió.')
LOG_849_EN = ('b849 · Your Phone Number Has Been Updated (C5), English: the sentence about the other account now ends with the quoted question mark, “Changed Your Number?”, with no period after it. The Spanish keeps its period, as Spanish requires. Support number rows (L14, P7, C6, the under-review result on R20 and the trays that list the numbers): the phone icon is centred in its circle by its ink, 0.6px up and to the right, and the text sits 1px lower, so the icon and the text beside it share one centre line. By their boxes they were centred already.')
LOG_849_ES = ('b849 · Tu número de celular se actualizó (C5), en inglés: la frase sobre la otra cuenta termina ahora con la pregunta entre comillas, “Changed Your Number?”, sin punto después. El español conserva su punto, como exige la norma. Filas de los números de Soporte (L14, P7, C6, el resultado en revisión en R20 y las bandejas que muestran los números): el ícono de teléfono queda centrado en su círculo según su tinta, 0.6 px arriba y a la derecha, y el texto baja 1 px, de modo que el ícono y el texto a su lado comparten una misma línea central. Según sus cajas ya estaban centrados.')
LOG_848_EN = 'b848 · Politically Exposed Person (R18) and We’ve Updated Our Terms (L15): a new illustration, a fisherman in his boat in front of the sun, replaces the coast with the boat and palms. It is taller on R18. On L15 the line with the links to the Privacy Policy and the Terms moves under the illustration, just above Continue, as on R1 and L1.'
LOG_848_ES = 'b848 · Persona expuesta políticamente (R18) y Actualizamos nuestros términos (L15): una ilustración nueva, un pescador en su lancha frente al sol, reemplaza la costa con la lancha y las palmeras. En R18 es más alta. En L15 la línea con los enlaces a la Política de Privacidad y a los Términos pasa debajo de la ilustración, justo encima de Continuar, como en R1 y L1.'
LOG_847_EN = 'b847 · Your Identity Is Verified (P4, C3, R14, R15): the ID card in the businessman’s hand is plain gold; the two lines on it are gone.'
LOG_847_ES = 'b847 · Tu identidad está verificada (P4, C3, R14, R15): la tarjeta de identidad en la mano del hombre de negocios es dorada y lisa; ya no tiene las dos líneas.'
LOG_846_EN = 'b846 · Your Identity Is Verified (P4, C3, R14, R15): a new drawing of the businessman. He faces forward and slides a real-size ID card back into his jacket, instead of holding up a large one with a hand in his pocket. Nothing else changed.'
LOG_846_ES = 'b846 · Tu identidad está verificada (P4, C3, R14, R15): un dibujo nuevo del hombre de negocios. Mira al frente y guarda en el saco una tarjeta de identidad de tamaño real, en lugar de mostrar una grande con una mano en el bolsillo. Nada más cambió.'
LOG_845_EN = ("b845 · The man with the umbrella is about a third larger on every screen that shows him: Identity Check Unavailable (R11, R12, R13) and the expired ID screens (R14, R15, P4, C3). The cloud now sits behind his umbrella, which frees the room, and the ground line runs off both sides of the screen. No text changes.")
LOG_845_ES = ("b845 · El hombre del paraguas es cerca de un tercio más grande en todas las pantallas donde aparece: Verificación de identidad no disponible (R11, R12, R13) y las pantallas de documento vencido (R14, R15, P4, C3). La nube queda ahora detrás del paraguas, lo que libera espacio, y la línea del suelo sale por ambos lados de la pantalla. Ningún texto cambia.")
LOG_844_EN = ("b844 · The first paragraph sits 14px under the title, one value everywhere: on every screen and in every tray. It was 10px on 30 screens and in the trays, 8px on Your Phone Number (R2, L2, P1, C4) and 12px on the SMS code screen. Paragraphs stay 10px apart. On the company form of Document Verification (R10), which fills its screen, the gap under the intro gives the 4px back. The Support number rows are built like the account rows of Choose an Account: a small phone icon in a white circle, the text, a chevron; 72px tall and 16px apart. They are on Your Application Is Under Review (L14 and the result on R20), on We Could Not Verify Your Identity (P7, C6) and in the trays that list the numbers. No wording changed.")
LOG_844_ES = ("b844 · El primer párrafo queda a 14 px del título, un solo valor en todas partes: en cada pantalla y en cada bandeja. Estaba a 10 px en 30 pantallas y en las bandejas, a 8 px en Tu número de celular (R2, L2, P1, C4) y a 12 px en la pantalla del código SMS. Los párrafos siguen a 10 px entre sí. En el formulario de empresa de Verificación de documento (R10), que llena su pantalla, el espacio bajo la introducción devuelve esos 4 px. Las filas de los números de Soporte se construyen como las filas de cuenta de Elige una cuenta: un ícono de teléfono en un círculo blanco, el texto y una flecha; 72 px de alto y 16 px entre sí. Están en Tu solicitud está en revisión (L14 y el resultado en R20), en No pudimos verificar tu identidad (P7, C6) y en las bandejas que muestran los números. Ningún texto cambió.")
LOG_843_EN = 'b843 · In trays, Exit for Now, Not Now and Verify Later are underlined links under the gold button, like Close & Exit. Tapping them does the same as before. No wording changed.'
LOG_843_ES = 'b843 · En las bandejas, Salir por ahora, Ahora no y Verificar después son enlaces subrayados debajo del botón dorado, como Cerrar y salir. Al tocarlos pasa lo mismo que antes. Ningún texto cambió.'
LOG_842_EN = 'b842 · Every tray (the panel that slides up over a screen, 25 of them) now looks like the screens: white, 30px top corners, the screens’ title and body copy, no beige. Close & Exit is an underlined link when there is a button above it, and stays a button when it is the only action. The handle is gone from trays that a tap outside does not close. Support numbers in trays are the same grey rows as on the screens. No wording changed.'
LOG_842_ES = 'b842 · Todas las bandejas (el panel que sube sobre una pantalla, 25 en total) ahora se ven como las pantallas: blancas, esquinas superiores de 30 px, el título y el texto de las pantallas, sin beige. Cerrar y salir es un enlace subrayado cuando hay un botón encima, y sigue siendo un botón cuando es la única acción. El tirador desaparece de las bandejas que no se cierran al tocar fuera. Los números de Soporte en las bandejas son las mismas filas grises de las pantallas. Ningún texto cambió.'
LOG_841_EN = ("b841 · Politically Exposed Person (R18): the two questions are body copy (14px, regular) instead of 16px semibold, and the first one sits 10px under the title like body copy on every other screen. Sections sit 32px apart, the rhythm of Source and Use of Funds, so each question stays with its Yes and No. One Last Step (R19): the first line sits 10px under the title (it sat 18px under it). No wording changed.")
LOG_841_ES = ("b841 · Persona expuesta políticamente (R18): las dos preguntas son texto de cuerpo (14 px, normal) en lugar de 16 px seminegrita, y la primera queda a 10 px del título, como el texto de cuerpo en las demás pantallas. Las secciones quedan a 32 px entre sí, el ritmo de Origen y uso de fondos, para que cada pregunta quede junto a su Sí y su No. Un último paso (R19): la primera línea queda a 10 px del título (estaba a 18 px). Ningún texto cambió.")
LOG_840_EN = ("b840 · The identity check takes “about 5 minutes” everywhere it is mentioned: Hello (R1) and Welcome Back (L1) said “about three minutes”, the intro to the identity check (P2, C1) said “about 3 minutes”. On that intro the line with what to bring now carries the lighting and the time, “You’ll need your DUI, good lighting and about 5 minutes.” (the passport, or the company NIT and the legal representative’s DUI, by account type), and the separate line “The process takes about 3 minutes.” is gone; where the account type is not known yet, the last line reads “You’ll also need good lighting and about 5 minutes.” Your Phone Number Has Been Updated (C5): the text reads “We sent a notification of this change to your old phone number.”, without the sentence about logging in with the new number, and the line about another account no longer ends in “again”. Its drawing is larger: full size with one paragraph and about 17% larger with two, because the space above the drawing now gives way before the drawing shrinks. Log In Faster Next Time (L5) has no icon above the title, and its title and text start at the left margin like every screen without a status icon. Source and Use of Funds (R16, R17): sections sit 32px apart instead of 18, the rhythm of the other field forms; on the business form the intro sits 27px above the first question (it sat 13px above it); an “Other, specify” field stays 16px under its question. Choose an Account to Verify (L9): the second line ends “You can verify your other account after this.” (it began “If you want, you can” and ended “after this one”). Text links: Cancel on Profile (A1) and the two footer links of the web page for users abroad are underlined like every other text link.")
LOG_840_ES = ("b840 · La verificación de identidad toma “unos 5 minutos” en todos los lugares donde se menciona: Hola (R1) y Hola de nuevo (L1) decían “unos tres minutos”, la introducción a la verificación de identidad (P2, C1) decía “unos 3 minutos”. En esa introducción, la línea de lo que hay que tener a mano ahora incluye la iluminación y el tiempo, “Necesitarás tu DUI, buena iluminación y unos 5 minutos.” (el pasaporte, o el NIT de la empresa y el DUI del representante legal, según el tipo de cuenta), y la línea aparte “El proceso toma unos 3 minutos.” desaparece; donde aún no se conoce el tipo de cuenta, la última línea dice “También necesitarás buena iluminación y unos 5 minutos.” Tu número de celular se actualizó (C5): el texto dice “Enviamos una notificación de este cambio a tu número anterior.”, sin la frase sobre entrar con el número nuevo, y la línea sobre la otra cuenta ya no termina en “otra vez”. Su dibujo es más grande: a tamaño completo con un párrafo y cerca de un 17% más grande con dos, porque el espacio sobre el dibujo ahora cede antes de que el dibujo se reduzca. Inicia sesión más rápido la próxima vez (L5) no tiene ícono sobre el título, y su título y su texto empiezan en el margen izquierdo, como toda pantalla sin ícono de estado. Origen y uso de fondos (R16, R17): las secciones quedan a 32 px entre sí en lugar de 18, el ritmo de los demás formularios; en el formulario de empresa la introducción queda a 27 px de la primera pregunta (estaba a 13 px); un campo “Otro, especifica” queda a 16 px de su pregunta. Elige una cuenta para verificar (L9): la segunda línea termina en “Puedes verificar tu otra cuenta después de esta.” (antes empezaba con “Si quieres, puedes”). Enlaces de texto: Cancelar en Perfil (A1) y los dos enlaces del pie de la página web para usuarios en el exterior van subrayados como los demás enlaces de texto.")
LOG_839_EN = "b839 · The gold ID card with the magnifying glass (R1, L1, P2, C1) is centred left to right by its visual weight. It sat to the right because it was centred by the line under it. On R1 and L1 it also sits 4px higher; on P2 and C1 the card is about 9% smaller. Choose an Account Type (R3): the illustration is about a quarter larger. Your Account Is Ready (R20): the illustration sits 12px lower, clear of the text. No wording changed."
LOG_839_ES = "b839 · La tarjeta de identidad dorada con la lupa (R1, L1, P2, C1) está centrada de izquierda a derecha según su peso visual. Quedaba a la derecha porque estaba centrada según la línea de abajo. En R1 y L1 también queda 4 px más arriba; en P2 y C1 la tarjeta es cerca de 9 % más pequeña. Elige un tipo de cuenta (R3): la ilustración es cerca de una cuarta parte más grande. Tu cuenta está lista (R20): la ilustración queda 12 px más abajo, separada del texto. Ningún texto cambió."
LOG_838_EN = "b838 · Your Identity Is Verified (P4, C3, R14, R15): a new illustration, the businessman holding up his gold ID, replaces the ID card and stamp. The checklist (Document received, Selfie received, Identity verified) is gone from this result because it repeated the headline. It stays while the check runs and on the problem result."
LOG_838_ES = "b838 · Tu identidad está verificada (P4, C3, R14, R15): una ilustración nueva, el hombre de negocios que muestra su documento dorado, reemplaza la tarjeta y el sello. La lista (Documento recibido, Selfie recibida, Identidad verificada) ya no aparece en este resultado porque repetía el título. Sigue mientras se hace la verificación y en el resultado con problema."
LOG_837_EN = "b837 · Welcome Back (L1): the second paragraph now reads “If your account isn’t verified yet, you’ll need your ID, good lighting and about three minutes.” It replaces the paragraph shared with Hello in b836, because people who are already verified also see this screen and need no ID. Nothing else changed."
LOG_837_ES = "b837 · Hola de nuevo (L1): el segundo párrafo ahora dice “Si tu cuenta aún no está verificada, necesitarás tu documento de identidad, buena iluminación y unos tres minutos.” Reemplaza el párrafo compartido con Hola en b836, porque las personas ya verificadas también ven esta pantalla y no necesitan su documento. Nada más cambió."
LOG_836_EN = "b836 · Welcome Back (L1) now matches Hello (R1). Its second paragraph is the same as on Hello: “First, let’s confirm it’s you. You’ll need your identity document, good lighting and about three minutes.” The gold ID card sits between the second checkbox and the legal copy at the same size, and the legal copy moves down to just above Continue. Your Identity Is Verified (P4, C3, R14, R15): the illustration sits a little higher, clear of Continue."
LOG_836_ES = "b836 · Hola de nuevo (L1) ahora coincide con Hola (R1). Su segundo párrafo es el mismo que en Hola: “Primero, confirmemos que eres tú. Necesitarás tu documento de identidad, buena iluminación y unos tres minutos.” La tarjeta de identidad dorada va entre la segunda casilla y el texto legal, al mismo tamaño, y el texto legal baja hasta quedar justo encima de Continuar. Tu identidad está verificada (P4, C3, R14, R15): la ilustración queda un poco más arriba, separada de Continuar."
LOG_835_EN = ("b835 · Drawings are centred between the text above them and the button below by their visual weight, not by their picture box (the reflection under a drawing fades and weighs little, so a drawing centred by its box sits high): Registration type (R3), the identity check intro (P2, C1), the biometric offer (L5), Your Phone Number Has Been Updated (C5, the drawing about 4% smaller) and Your PIN Has Been Reset (P6, about 13% smaller, it sat 14px under the text). On Identity Check Unavailable (R11 to R13) and Your ID Has Expired (R14, R15, P4, C3) the drawing’s offset is a share of the room, so it stays balanced on screens with one button and with two; with two buttons it is 6 to 14% smaller than before. The headline on Registration type reads “Choose an Account Type” (it was “Choose the Account You Want to Register”). On Your ID Document and Company Details (R4, R5; the same form on R9, R10, P3, C2) the fields spread out when the screen has room, up to 20px more between groups, and the two intro paragraphs of the company form sit 10px apart like every other screen (they sat 5px apart). The small icons in the list of the identity check (R14, R15, P4, C3) are the icons of the large set, soft ring included.")
LOG_835_ES = ("b835 · Los dibujos se centran entre el texto de arriba y el botón de abajo por su peso visual, no por la caja de la imagen (el reflejo bajo un dibujo se desvanece y pesa poco, así que un dibujo centrado por su caja queda alto): Tipo de registro (R3), la introducción a la verificación de identidad (P2, C1), la oferta biométrica (L5), Tu número de celular se actualizó (C5, el dibujo cerca de un 4% más pequeño) y Tu PIN se restableció (P6, cerca de un 13% más pequeño; quedaba a 14 px del texto). En Verificación de identidad no disponible (R11 a R13) y Tu documento está vencido (R14, R15, P4, C3) el desplazamiento del dibujo es una parte del espacio disponible, así que queda equilibrado en pantallas con un botón y con dos; con dos botones es entre 6 y 14% más pequeño que antes. El título de Tipo de registro dice “Elige un tipo de cuenta” (antes “Elige el tipo de cuenta que quieres registrar”). En Tu documento de identidad y Datos de la empresa (R4, R5; el mismo formulario en R9, R10, P3, C2) los campos se separan cuando la pantalla tiene espacio, hasta 20 px más entre grupos, y los dos párrafos de introducción del formulario de empresa quedan a 10 px entre sí, como en las demás pantallas (estaban a 5 px). Los íconos pequeños de la lista de la verificación de identidad (R14, R15, P4, C3) son los íconos del juego grande, con su aro suave.")
LOG_834_EN = "b834 · Your Identity Is Verified (P4, C3, R14, R15): a new illustration in the space above Continue, a white ID card with a gold check mark beside a rubber stamp. It shows only on the verified result. No wording changed."
LOG_834_ES = "b834 · Tu identidad está verificada (P4, C3, R14, R15): una ilustración nueva en el espacio sobre Continuar, una tarjeta de identidad blanca con una marca dorada junto a un sello. Solo aparece en el resultado verificado. Ningún texto cambió."
LOG_833_EN = ("b833 · The ID check icon on Verifying Your Identity (R14, R15, P4, C3): the person inside the magnifying glass is now drawn like the Personal account icon of the account lists (build 831), an outlined head and open shoulders. It was a filled head and shoulders. Same size, same place, nothing else on the icon changes. No copy changed.")
LOG_833_ES = ("b833 · El ícono de verificación de identidad en Verificando tu identidad (R14, R15, P4, C3): la persona dentro de la lupa se dibuja ahora como el ícono de cuenta Personal de las listas de cuentas (compilación 831), una cabeza en contorno y hombros abiertos. Antes era una cabeza y unos hombros rellenos. Mismo tamaño, mismo lugar, nada más cambia en el ícono. Ningún texto cambió.")
LOG_832_EN = "b832 · Legal copy is now 9px wherever it appears: the data notice on Hello and Welcome Back (R1, L1, was 13px), the links line on updated terms (L15, was 13px) and the authorization text on the selfie consent sheet (R9, R10, L12, P3, C2, was 12px). The links keep a larger tap area than the text. On R1 the notice moves down to just above Continue, and the gold ID card with the magnifying glass takes the room above it. No wording changed."
LOG_832_ES = "b832 · El texto legal ahora mide 9 px en todos los lugares donde aparece: el aviso de datos en Hola y en el inicio de sesión (R1, L1, antes 13 px), la línea de enlaces de términos actualizados (L15, antes 13 px) y el texto de autorización en el panel de consentimiento de la selfie (R9, R10, L12, P3, C2, antes 12 px). Los enlaces conservan un área táctil mayor que el texto. En R1 el aviso baja hasta quedar justo encima de Continuar y la tarjeta de identidad dorada con la lupa ocupa el espacio de arriba. Ningún texto cambió."
LOG_831_EN = ("b831 · Account lists (L3, L9, L13): the circle at the left of each row now shows the account type as an icon, a person for a Personal account and a storefront for a Business account, in navy line on the same white circle. It showed letters (P, B, or the first letters of a company name such as “PL”), which said nothing the row’s own label does not say. The initials on the known-device log in (L6, L11), Home and Profile (A1) are unchanged. No copy changed.")
LOG_831_ES = ("b831 · Listas de cuentas (L3, L9, L13): el círculo a la izquierda de cada fila muestra ahora el tipo de cuenta con un ícono, una persona para una cuenta Personal y una tienda para una cuenta de Negocio, en línea azul marino sobre el mismo círculo blanco. Antes mostraba letras (P, N o las primeras letras del nombre de una empresa, como “PL”), que no decían nada que la etiqueta de la fila no diga. Las iniciales en el inicio de sesión en un dispositivo conocido (L6, L11), en Inicio y en Perfil (A1) no cambian. Ningún texto cambió.")
LOG_830_EN = ("b830 · The last two illustrations. The biometric log in offer (L5) shows a woman glancing at her phone, and Submitting Your Registration (R20) shows a torogoz flying across the sun. On L5 the title sits 4px higher, at the same height as on the other result screens. No copy changed.")
LOG_830_ES = ("b830 · Las dos últimas ilustraciones. La oferta de acceso biométrico (L5) muestra a una mujer que mira su teléfono, y Enviando tu registro (R20) muestra un torogoz que vuela frente al sol. En L5 el título está 4px más arriba, a la misma altura que en las demás pantallas de resultado. Ningún texto cambió.")
LOG_829_EN = ("b829 · Illustrations and icons. New illustrations: the man waiting out the rain on Identity Check Unavailable (R11) and on the expired ID screens (R14, R15, P4, C3), the ID card with a magnifying glass on the identity check intro (P2, C1), the people of the Phone number screen celebrating on Your Account Is Ready (R20), the student leaning on a key on Your PIN Has Been Reset (P6) and the man on the phone on Your Phone Number Has Been Updated (C5). One set of large icons, all 84px, a disc with a soft ring: red for errors, green for success, gold for everything else. Under review has its own icon, a clock (R20, L14); a declined application shows the red one. The biometric log in offer (L5) and the web page for users abroad use the same set. In the identity check list, the pending line has a gold clock. No copy changed.")
LOG_829_ES = ("b829 · Ilustraciones e íconos. Ilustraciones nuevas: el hombre que espera a que pase la lluvia en Verificación de identidad no disponible (R11) y en las pantallas de documento vencido (R14, R15, P4, C3), el documento de identidad con una lupa en la introducción a la verificación (P2, C1), las personas de la pantalla del número de celular celebrando en Tu cuenta está lista (R20), el estudiante apoyado en una llave en Tu PIN se restableció (P6) y el hombre al teléfono en Tu número de celular se actualizó (C5). Un solo juego de íconos grandes, todos de 84px, un disco con un anillo suave: rojo para errores, verde para éxito, dorado para lo demás. En revisión tiene su propio ícono, un reloj (R20, L14); una solicitud rechazada muestra el rojo. La oferta de acceso biométrico (L5) y la página web para usuarios en el exterior usan el mismo juego. En la lista de la verificación, la línea pendiente lleva un reloj dorado. Ningún texto cambió.")
LOG_828_EN = ('b828 · Three changes. The two Funds screens (R16, R17) share one title, “Source and Use of Funds” (they were “Source & Use of Funds: Personal” and “Source & Use of Funds: Business”). Every button in a sheet is 60px tall, like the buttons on the screens (they were 56px); so is Save in the email card on Profile. The text under the title on the Privacy screens (R1, L1) and on updated terms (L15) is the same 14px text as on every other screen (it was 16px).')
LOG_828_ES = ('b828 · Tres cambios. Las dos pantallas de fondos (R16, R17) comparten un título, “Origen y uso de fondos” (antes “Origen y uso de fondos: Personal” y “Origen y uso de fondos: Negocio”). Todos los botones de las hojas miden 60 px de alto, como los botones de las pantallas (antes 56 px); también Guardar en la tarjeta del correo en Perfil. El texto bajo el título en las pantallas de Privacidad (R1, L1) y en términos actualizados (L15) es el mismo texto de 14 px que en las demás pantallas (antes 16 px).')
LOG_827_EN = ('b827 · “Forgot Your PIN?” on Enter your PIN (L4, L10) is left-aligned, 15px and 44px tall, the same link as on the known-device log in (L6, L11); it was centred and 14px. The status line under the PIN boxes is left-aligned on all PIN screens (R6, L4, L10, P5), as it already was on L6 and L11, so an error lines up with the link.')
LOG_827_ES = ('b827 · “¿Olvidaste tu PIN?” en Ingresa tu PIN (L4, L10) va alineado a la izquierda, a 15 px y con 44 px de alto, el mismo enlace que en el inicio de sesión en un dispositivo conocido (L6, L11); antes iba centrado y a 14 px. La línea de estado bajo las casillas del PIN va alineada a la izquierda en todas las pantallas del PIN (R6, L4, L10, P5), como ya iba en L6 y L11, para que un error quede alineado con el enlace.')
LOG_826_EN = ('b826 · The alignment pass after 825. Every screen with its title at the top of the panel now has it at the same height: Privacy (R1, L1), updated terms (L15), the phone number screens (R2, L2, P1, C4), the SMS code screen and the PIN screens (R6, L4, L10, P5) moved down by 3 to 7px; the Declaration (R19) and Registration type with its test pill moved up by 20px. The PIN screens and the known-device log in (L6, L11) take the 20px side margins, and their intro is the same 14px navy text as elsewhere. Next on the phone number screens is 60px tall, like every other main button. Body text is 14px on the identity check intro (P2, C1), on the Declaration and in the PEP details. On the nine scrolling forms the fade above the buttons ends in white (it still ended in the old grey). In Change phone, the account type step reads “Your Account Type” (it was “What Type of Account Do You Have”). Still held for a wording decision: Source & Use of Funds: Business / Personal.')
LOG_826_ES = ('b826 · El ajuste de alineación tras la 825. Toda pantalla con el título en la parte superior del panel lo tiene ahora a la misma altura: Privacidad (R1, L1), términos actualizados (L15), las pantallas del número de celular (R2, L2, P1, C4), la del código SMS y las del PIN (R6, L4, L10, P5) bajaron entre 3 y 7 px; la Declaración (R19) y Tipo de registro con su píldora de prueba subieron 20 px. Las pantallas del PIN y el inicio de sesión en un dispositivo conocido (L6, L11) toman los márgenes laterales de 20 px, y su introducción es el mismo texto azul marino de 14 px que en el resto. Siguiente en las pantallas del número de celular mide 60 px de alto, como los demás botones principales. El texto es de 14 px en la introducción de la verificación de identidad (P2, C1), en la Declaración y en los detalles de PEP. En los nueve formularios con desplazamiento, el degradado sobre los botones termina en blanco (aún terminaba en el gris anterior). En Cambiar número, el paso del tipo de cuenta dice “Tu tipo de cuenta” (antes “Qué tipo de cuenta tienes”). Sigue en espera de una decisión de redacción: Origen y uso de fondos: Negocio / Personal.')
LOG_825_EN = ("b825 · Four follow-ups to 822. The six screens that still had narrower buttons (R16, R17, R18, R19, P2, C1) take the same margins as the rest: 20px at the sides for the content and the buttons, the title at the same height as on the other forms, the main button 350px wide. On R17 the intro sits 10px under the title again (it touched it). Profile (A1) now sits on the white panel; its two info boxes are light blue on white. Three titles are reworded: the sheet on Cancel in the identity check of Change phone and PIN reset (P3, C2) reads “Exit the Identity Check” (it was “Stop here?”), L9 reads “Choose an Account to Verify”, and the web page for users abroad reads “Open Chivo on Your Phone”. Home (L7, L8) is now the only screen on the old grey ground. Still held for a wording decision: Source & Use of Funds: Business / Personal.")
LOG_825_ES = ("b825 · Cuatro ajustes tras la 822. Las seis pantallas que aún tenían botones más estrechos (R16, R17, R18, R19, P2, C1) toman los mismos márgenes que el resto: 20 px a los lados para el contenido y los botones, el título a la misma altura que en los demás formularios, el botón principal de 350 px de ancho. En R17 la introducción vuelve a quedar 10 px debajo del título (lo tocaba). Perfil (A1) va ahora sobre el panel blanco; sus dos cuadros de información son azul claro sobre blanco. Tres títulos cambian de redacción: la hoja de Cancelar en la verificación de identidad de Cambiar número y Restablecer PIN (P3, C2) dice “Salir de la verificación de identidad” (antes “¿Salir ahora?”), L9 dice “Elige una cuenta para verificar” y la página web para quienes están en el exterior dice “Abre Chivo en tu teléfono”. Inicio (L7, L8) es ahora la única pantalla sobre el fondo gris anterior. Sigue en espera de una decisión de redacción: Origen y uso de fondos: Negocio / Personal.")
LOG_824_EN = ("b824 · Welcome: the dots now match the illustrations. Same halftone as the drawings (round dots in staggered rows that grow and shrink with the light), larger than before, and the opening animation runs in these same dots. "
              "They fade to the background more slowly and evenly, so the opening lasts 2.7 seconds (it was 2.1). The ES / EN switch is the same glass as the tray at the bottom: same tint, opacity, blur and edge. No text changes.")
LOG_824_ES = ("b824 · Bienvenida: los puntos ahora coinciden con las ilustraciones. El mismo medio tono de los dibujos (puntos redondos en filas alternadas que crecen y se reducen con la luz), más grandes que antes, y la animación de apertura usa estos mismos puntos. "
              "Se desvanecen hacia el fondo de forma más lenta y pareja, así que la apertura dura 2,7 segundos (antes 2,1). El selector ES / EN es del mismo vidrio que la bandeja de abajo: mismo tono, opacidad, desenfoque y borde. Ningún texto cambia.")
LOG_823_EN = ("b823 · The General illustration, for the agency brief’s slot 2: the Pacific coast with a gold fishing boat, a surfboard and palms, on the PEP questions (R18) and on the updated Privacy Policy / Terms screen (L15). "
              "On R18 it shows until the first question is answered and hides while the PEP definition is open. On L15 the gaps above the boxes and above the links line are tighter, so the illustration is larger. No text changes.")
LOG_823_ES = ("b823 · La ilustración General, para el espacio 2 del brief de la agencia: la costa del Pacífico con una lancha dorada, una tabla de surf y palmeras, en las preguntas PEP (R18) y en la pantalla de Política de Privacidad / Términos actualizados (L15). "
              "En R18 se ve hasta que se responde la primera pregunta y se oculta mientras la definición de PEP está abierta. En L15 los espacios sobre las casillas y sobre la línea de enlaces son menores, para que la ilustración sea más grande. Ningún texto cambia.")
LOG_822_EN = ("b822 · One look for every screen. The result, status and offer screens (R14, R15, R20, L5, L14, P4, P6, P7, C3, C5, C6), the account lists (L3, L9, L13) and the PIN screen of a known device (L6, L11) now sit on the white panel like the rest of the flow, with the same margins and button position; support phone numbers and account rows use the grey card of Registration type. "
              "The title in the navy bar is smaller (20px, was 26px), so the screen title under it leads. Screen titles and sheet titles follow one rule: title case in English, sentence case in Spanish, no punctuation in either. The info dot beside the PEP title is smaller (20px, was 30px). "
              "Profile (A1) keeps its layout for now (only its bar title is smaller) and Home (L7, L8) is unchanged. Two titles are held for a wording decision (Source & Use of Funds: Business / Personal; the sheet Stop here?).")
LOG_822_ES = ("b822 · Un solo aspecto para todas las pantallas. Las pantallas de resultado, estado y oferta (R14, R15, R20, L5, L14, P4, P6, P7, C3, C5, C6), las listas de cuentas (L3, L9, L13) y la pantalla de PIN en un dispositivo conocido (L6, L11) ahora van sobre el panel blanco como el resto del flujo, con los mismos márgenes y la misma posición del botón; los teléfonos de soporte y las filas de cuentas usan la tarjeta gris de Tipo de registro. "
              "El título de la barra azul es más pequeño (20 px, antes 26 px), para que destaque el título de la pantalla. Los títulos de pantalla y de las hojas siguen una regla: mayúscula en cada palabra en inglés, solo mayúscula inicial en español, sin puntuación en ninguno. El punto de información junto al título de PEP es más pequeño (20 px, antes 30 px). "
              "Perfil (A1) conserva su diseño por ahora (solo cambia el título de la barra) e Inicio (L7, L8) queda sin cambios. Dos títulos esperan una decisión de redacción (Origen y uso de fondos: Negocio / Personal; la hoja ¿Salir ahora?).")
LOG_821_EN = ("b821 · The tray behind the two buttons on Welcome now has the designer’s glass look (Figma 00D26), in the opening animation and at rest: a thin light line along its edge, brightest at the top-left and bottom-right corners, light shading inside the edge, and the dots behind it slightly blurred. Nothing moves and no text changes.")
LOG_821_ES = ("b821 · La bandeja detrás de los dos botones en Bienvenida tiene ahora el aspecto de vidrio de la diseñadora (Figma 00D26), en la animación de apertura y en reposo: una línea clara y fina en el borde, más brillante en las esquinas superior izquierda e inferior derecha, un sombreado leve por dentro del borde y los puntos de atrás un poco desenfocados. Nada se mueve y ningún texto cambia.")
LOG_820_EN = ("b820 · Opening animation on Welcome, from the designer’s Figma (00D26, Soft Center Dot), in both languages. White dots come in from two corners and close on the center, one of them becomes the dot of the “i”, the logo is written by hand, and the panel with the two buttons rises. It takes 2 seconds and ends on Welcome as it was. It plays once each time the prototype is opened; on a first visit it waits until the testing guide is closed. New pill SPLASH: ON / OFF on Welcome: turn it off and on to play it again. On a device with Reduce Motion on, it plays only from the pill. Replaces the animation of build 803.")
LOG_820_ES = ("b820 · Animación de apertura en Bienvenida, del Figma de la diseñadora (00D26, Soft Center Dot), en los dos idiomas. Los puntos blancos entran desde dos esquinas y se cierran en el centro, uno de ellos se convierte en el punto de la “i”, el logo se escribe a mano y sube el panel con los dos botones. Dura 2 segundos y termina en Bienvenida como estaba. Se reproduce una vez cada vez que se abre el prototipo; en la primera visita espera a que se cierre la guía de prueba. Nueva píldora ANIMACIÓN: SÍ / NO en Bienvenida: ponla en NO y luego en SÍ para verla otra vez. En un dispositivo con Reducir movimiento activado, solo se reproduce desde la píldora. Reemplaza la animación de la compilación 803.")
LOG_819_EN = ("b819 · The Phone number illustration now also shows on the phone number screen of PIN reset (P1) and of Change phone (C4), the same image in the same place as on Register (R2) and Log in (L2). On those four screens and on the SMS code screens that follow them, the dark strip along the bottom edge is gone: it covered the lower 8px of the Next button (R2, C4) and of the “Changed Your Number?” link (L2, P1). The white panel now runs to the bottom of the screen, as on every other screen. Nothing else moves.")
LOG_819_ES = ("b819 · La ilustración de Número de celular ahora también aparece en la pantalla del número de celular de Restablecer PIN (P1) y de Cambio de número (C4), la misma imagen en el mismo lugar que en Registro (R2) e Iniciar sesión (L2). En esas cuatro pantallas y en las del código SMS que les siguen ya no está la franja oscura del borde inferior: tapaba los 8 px inferiores del botón Siguiente (R2, C4) y del enlace “¿Cambiaste de número?” (L2, P1). El panel blanco llega ahora hasta el borde inferior de la pantalla, como en las demás pantallas. Nada más se mueve.")
LOG_818_EN = ("b818 · A ticked box and a chosen circle now keep their gold ring for as long as they are ticked or chosen. Before, the ring was only a focus mark: it showed on the control tapped last. Screens: the privacy notices (R1, L1), updated terms (L15), the Declaration (R19), Registration type (R3), For myself / For someone else (R16) and Yes / No on the PEP questions (R18). The fill stays navy; the ring is the 2px gold outline the text fields show while you type. An unticked box shows no ring. Departs from the Figma checkbox and radio: for the designer.")
LOG_818_ES = ("b818 · Una casilla marcada y un círculo elegido conservan ahora su aro dorado mientras estén marcados o elegidos. Antes el aro era solo una marca de foco: aparecía en el último control tocado. Pantallas: los avisos de privacidad (R1, L1), los términos actualizados (L15), la Declaración (R19), Tipo de registro (R3), Por cuenta propia / Por cuenta de otro (R16) y Sí / No en las preguntas PEP (R18). El relleno sigue azul marino; el aro es el contorno dorado de 2 px que muestran los campos de texto al escribir. Una casilla sin marcar no muestra aro. Se aparta de la casilla y el radio del Figma: para el diseñador.")
LOG_817_EN = ("b817 · The second illustration in the prototype, for the agency brief’s slot 4 (Phone number): a businessman, a young woman, a mother with her son and a tienda owner in a row, each adult with a gold phone. On the phone number screen of Register (R2) and of Log in (L2), centred between the number field and the Next button. It shrinks when an error message takes room, so it never covers content. PIN reset (P1) and Change phone (C4) use the same screen without the illustration, as in the brief. Production candidate G2, chosen by Jeff (Figma, Proto/Illustrations · Phone number).")
LOG_817_ES = ("b817 · La segunda ilustración en el prototipo, para el espacio 4 del brief de la agencia (Número de celular): un hombre de negocios, una joven, una madre con su hijo y una dueña de tienda en fila, cada adulto con un celular dorado. En la pantalla del número de celular de Registro (R2) y de Iniciar sesión (L2), centrada entre el campo del número y el botón Siguiente. Se reduce cuando un mensaje de error ocupa espacio, así que nunca tapa el contenido. Restablecer PIN (P1) y Cambio de número (C4) usan la misma pantalla sin la ilustración, como en el brief. Candidata de producción G2, elegida por Jeff (Figma, Proto/Illustrations · Phone number).")
LOG_816_EN = ("b816 · Circles and boxes, told apart: a chosen circle (Registration type R3, For myself / For someone else R16, Yes / No on the PEP questions R18) now shows a filled dot instead of the check mark, which stays the checkbox’s; the unselected circle takes the same white, inset look as an unticked box. The rule is unchanged: a square is an independent yes / no (privacy notices, updated terms, the declaration, the retake acknowledgement), a circle is one choice of a set. Departs from the Figma radio (check glyph, grey fill): for the designer. Also R3: the Accounts illustration is centred in the space between the cards and the Next button.")
LOG_816_ES = ("b816 · Círculos y casillas, distinguibles: un círculo elegido (Tipo de registro R3, Por cuenta propia / Por cuenta de otro R16, Sí / No en las preguntas PEP R18) muestra ahora un punto relleno en lugar de la palomita, que queda para las casillas; el círculo sin elegir toma el mismo aspecto blanco con sombra interior que una casilla sin marcar. La regla no cambia: una casilla cuadrada es un sí / no independiente (avisos de privacidad, términos actualizados, declaración, aviso de repetir la foto), un círculo es una opción de un conjunto. Se aparta del radio del Figma (palomita, relleno gris): para el diseñador. Además, R3: la ilustración de Cuentas queda centrada en el espacio entre las tarjetas y el botón Siguiente.")
LOG_815_EN = ("b815 · The Accounts illustration (L3, L13, L9, R3) now fills the room it has: the image file is cropped to the drawing itself instead of the brief’s 358 × 340 frame, which carried white space above and below the buildings. Where the band is short the drawing is about half as tall again (Registration type: 187px of drawing instead of 121px; Choose an account with three accounts: 231px instead of 161px). Same image, same placement rule.")
LOG_815_ES = ("b815 · La ilustración de Cuentas (L3, L13, L9, R3) ahora ocupa el espacio que tiene: el archivo está recortado al dibujo mismo en lugar del marco de 358 × 340 del brief, que llevaba espacio en blanco arriba y abajo de los edificios. Donde el espacio es corto, el dibujo se ve cerca de una mitad más alto (Tipo de registro: 187 px de dibujo en lugar de 121; Elegir una cuenta con tres cuentas: 231 px en lugar de 161). Misma imagen, misma regla de colocación.")
LOG_814_EN = ("b814 · First illustration in the prototype, for the agency brief’s slot 1 (Accounts, 358 × 340): a tienda and a house side by side in the new halftone style (two inks, navy and gold; the shop’s sign and the house’s door in gold), at the bottom of Choose an account (L3, L13) and Which account to verify (L9), and above the Next button on Registration type (R3). The same image on the four screens. It shrinks when the list or the cards leave less than 340px of room, so it never covers content. Direction 4b of the Dec 26 explorations (Figma, Proto/Illustrations · Accounts), chosen by Jeff to see it in place.")
LOG_814_ES = ("b814 · Primera ilustración en el prototipo, para el espacio 1 del brief de la agencia (Cuentas, 358 × 340): una tienda y una casa lado a lado en el nuevo estilo de semitonos (dos tintas, azul marino y dorado; el letrero de la tienda y la puerta de la casa en dorado), al pie de Elegir una cuenta (L3, L13) y Qué cuenta verificar (L9), y sobre el botón Siguiente en Tipo de registro (R3). La misma imagen en las cuatro pantallas. Se reduce cuando la lista o las tarjetas dejan menos de 340 px de espacio, así que nunca tapa el contenido. Dirección 4b de las exploraciones del 26 dic (Figma, Proto/Illustrations · Accounts), elegida por Jeff para verla en su lugar.")
LOG_813_EN = ("b813 · NEW COPY, the list for the translation check: the CHANGE LOG panel has a second tab, NEW COPY, that lists every text added or changed since build 812 in both languages (the English and the Spanish side by side, which of the two changed, the build, and a button to each screen the text is on), plus COPY LIST, which copies the whole list as a table for a ticket. A dot on the CHANGE LOG pill means the list is not empty. The list is generated at build time from the prototype’s own text tables, so it cannot go stale; the copy review sheet of build 780 is retired. Also, DEV notes: Change phone done (C5), row Old number: the AlphaPoint check is confirmed (one number can hold a Personal and a Business account; one account’s number can be changed on its own), closing ClickUp P-16; one point stays with P-02. Create your PIN (R6), row Registration: the registration in progress is Chivo’s record in the middleware, not in AlphaPoint’s APEX; the APEX user is created at approval if AlphaPoint allows it, else reused; declined applicants’ images are pulled into Chivo’s archive (direction of Dec 22, ClickUp P-02). Testing guide card 6 and the pill’s tooltip mention the new tab.")
LOG_813_ES = ("b813 · TEXTOS NUEVOS, la lista para revisar la traducción: el panel CAMBIOS tiene una segunda pestaña, TEXTOS NUEVOS, que lista cada texto nuevo o cambiado desde la compilación 812 en los dos idiomas (el inglés y el español lado a lado, cuál de los dos cambió, la compilación y un botón a cada pantalla donde está el texto), más COPIAR LISTA, que copia toda la lista como tabla para un ticket. Un punto en la píldora CAMBIOS indica que la lista no está vacía. La lista se genera al compilar a partir de las tablas de texto del prototipo, así que no se desactualiza; la hoja de revisión de textos de la compilación 780 se retira. Además, notas DEV: Cambio de número listo (C5), fila Número anterior: la verificación con AlphaPoint queda confirmada (un número puede tener una cuenta Personal y una de Negocio; el número de una cuenta se puede cambiar por separado), lo que cierra el ticket P-16; un punto queda en P-02. Crea tu PIN (R6), fila Registro: el registro en curso es de Chivo y vive en el middleware, no en APEX de AlphaPoint; el usuario de APEX se crea al aprobarse si AlphaPoint lo permite, o se reutiliza; las imágenes de las solicitudes rechazadas pasan al archivo de Chivo (dirección del 22 dic, ticket P-02). La tarjeta 6 de la guía de pruebas y la descripción de la píldora mencionan la pestaña nueva.")
LOG_812_EN = ("b812 · Spanish only, Create a new PIN (PIN reset, P5): the intro now reads “Elige 6 dígitos que puedas recordar. Evita tu fecha de nacimiento, dígitos repetidos o una secuencia como 123456.” It said “Elige 6 dígitos que recuerdes…”. From the copy review (Jeff, Dec 22, 2026). English and the registration’s Create your PIN (R6) unchanged.")
LOG_812_ES = ("b812 · Solo español, Crea un PIN nuevo (restablecer PIN, P5): la introducción ahora dice “Elige 6 dígitos que puedas recordar. Evita tu fecha de nacimiento, dígitos repetidos o una secuencia como 123456.” Decía “Elige 6 dígitos que recuerdes…”. De la revisión de textos (Jeff, 22 dic 2026). El inglés y Crea tu PIN del registro (R6) no cambian.")
LOG_811_EN = ("b811 · DEV notes only. Review cases 7 and 8 of Dec 15 are dropped (Jeff, Dec 20, 2026): a passport result with no DUI number no longer goes to review, because the passport API returns the holder’s DUI number whenever one exists, so no number means the holder has no DUI and there is no DUI account to find; and a first 4.0 log in with a passport whose DUI number is on another Personal account no longer goes to review, because Chivo ops says accounts from before 4.0 need no handling. Results (R20), Goes to review: six cases, as before Dec 15. ID check outcome (R14, R15, P4, C3) and the first 4.0 log in’s ID check, row Duplicate: updated to match. Nothing changes on screen; the prototype never played either case.")
LOG_811_ES = ("b811 · Solo notas DEV. Se retiran los casos 7 y 8 de revisión del 15 dic (Jeff, 20 dic 2026): un resultado de pasaporte sin número de DUI ya no pasa a revisión, porque la API de pasaportes devuelve el número de DUI del titular siempre que existe, así que sin número el titular no tiene DUI y no hay cuenta de DUI que encontrar; y un primer inicio en 4.0 con un pasaporte cuyo número de DUI está en otra cuenta Personal ya no pasa a revisión, porque operaciones de Chivo dice que las cuentas anteriores a 4.0 no requieren manejo. Resultados (R20), Pasa a revisión: seis casos, como antes del 15 dic. Resultados de la verificación de ID (R14, R15, P4, C3) y la verificación del primer inicio en 4.0, fila Duplicados: actualizadas. Nada cambia en pantalla; el prototipo nunca reprodujo ninguno de los dos casos.")
LOG_810_EN = ("b810 · DEV notes only, two confirmations from Chivo ops (Dec 20, 2026). AlphaPoint’s error 102 does not prevent the lookups needed at later stages, so the “not confirmed” on the allowed flows is closed (ID check outcome R14, R15, P4, C3, row Who runs the check; Business ID details R5, row Representative). Passport accounts opened before 4.0 need no handling; the line that assumed they had no DUI number on record is replaced, and review case 8 stays as a safety net until decided otherwise. In 4.0 Chivo’s own lookup runs before any provider error. Rules unchanged.")
LOG_810_ES = ("b810 · Solo notas DEV, dos confirmaciones de operaciones de Chivo (20 dic 2026). El error 102 de AlphaPoint no impide las búsquedas necesarias en etapas posteriores, así que el “sin confirmar” de los flujos permitidos queda cerrado (Resultados de la verificación de ID R14, R15, P4, C3, fila Quién hace la comprobación; Datos del documento de Negocio R5, fila Representante). Las cuentas abiertas con pasaporte antes de 4.0 no requieren manejo; la línea que suponía que no tenían número de DUI registrado se reemplaza, y el caso 8 de revisión se mantiene como resguardo hasta que se decida otra cosa. En 4.0 la búsqueda propia de Chivo corre antes que cualquier error del proveedor. Las reglas no cambian.")
LOG_809_EN = ("b809 · DEV notes only. The later-DUI case (a person registers with a passport that has no DUI and gets a DUI afterwards): ops’ statement that the system links the new DUI to the existing account is taken as the answer, with no further QA run (Jeff, Dec 20, 2026). The request for that test is removed from the ID check outcome (R14, R15, P4, C3, row Duplicate) and from Results (R20, review case 7), and the Compliance question on this case is closed. Rules unchanged.")
LOG_809_ES = ("b809 · Solo notas DEV. El caso del DUI posterior (una persona se registra con un pasaporte sin DUI y obtiene un DUI después): la afirmación de operaciones de que el sistema vincula el DUI nuevo a la cuenta existente se toma como respuesta, sin más pruebas de QA (Jeff, 20 dic 2026). La solicitud de esa prueba se quita de Resultados de la verificación de ID (R14, R15, P4, C3, fila Duplicados) y de Resultados (R20, caso 7 de revisión), y la pregunta a Cumplimiento sobre este caso queda cerrada. Las reglas no cambian.")
LOG_808_EN = ("b808 · DEV notes only, the DUI tied to a passport, from Chivo ops/QA’s written answer (shared Dec 20, 2026). QA tested both directions: a user registered with a DUI cannot create a second account with their passport, and one registered with a passport cannot create one with their DUI. The reason: the passport API returns the holder’s DUI number when one exists, so the app ties both documents to one identity; ops adds that a DUI obtained after a passport-only registration is linked to the existing account (not among the listed tests; QA asked to run that case). Notes updated on the ID check outcome (R14, R15, P4, C3: Who runs the check, Duplicate), ID details (R4, L12: the second check), Results (R20, review case 7). Rules unchanged.")
LOG_808_ES = ("b808 · Solo notas DEV, el DUI vinculado a un pasaporte, según la respuesta escrita de operaciones/QA de Chivo (compartida el 20 dic 2026). QA probó en los dos sentidos: una persona registrada con DUI no puede crear una segunda cuenta con su pasaporte, y una registrada con pasaporte no puede crearla con su DUI. La razón: la API de pasaportes devuelve el número de DUI del titular cuando existe, así que la app vincula los dos documentos a una identidad; operaciones agrega que un DUI obtenido después de un registro solo con pasaporte se vincula a la cuenta existente (no está entre las pruebas listadas; se pide a QA probarlo). Notas actualizadas en Resultados de la verificación de ID (R14, R15, P4, C3: Quién hace la comprobación, Duplicados), Datos del documento (R4, L12: la segunda comprobación), Resultados (R20, caso 7 de revisión). Las reglas no cambian.")
LOG_807_EN = ("b807 · DEV notes only, the DUI tied to a passport. The Chivo ops team tested opening a second account with a passport on a different phone number in production; the system refused it with “the document already exists”. Taken as validation that the system finds the DUI tied to a passport (Jeff, Dec 20, 2026). The lines that said this depended on Netki returning the DUI number (asked, not yet confirmed) now say so, on the ID check outcome (R14, R15, P4, C3: rows Who runs the check, Duplicate, Result) and on the document details of PIN reset and Change phone (P3, C2: rows Renewed passport and Repeat scan). Engineering still traces which call makes the link. Rules unchanged; review cases 7 and 8 stay.")
LOG_807_ES = ("b807 · Solo notas DEV, el DUI vinculado a un pasaporte. El equipo de operaciones de Chivo probó en producción abrir una segunda cuenta con pasaporte y otro número de celular; el sistema la rechazó con “el documento ya existe”. Se toma como validación de que el sistema encuentra el DUI vinculado a un pasaporte (Jeff, 20 dic 2026). Las líneas que decían que esto dependía de que Netki devolviera el número de DUI (preguntado, sin confirmar) ahora lo dicen, en Resultados de la verificación de ID (R14, R15, P4, C3: filas Quién hace la comprobación, Duplicados, Resultado) y en los datos del documento de Restablecer PIN y Cambio de número (P3, C2: filas Pasaporte renovado y Escaneo repetido). Ingeniería sigue rastreando qué llamada hace el vínculo. Las reglas no cambian; los casos 7 y 8 de revisión se mantienen.")
LOG_806_EN = ("b806 · DEV notes only, document expiry. The El Salvador ops team confirmed (Dec 20, 2026) that the expiry date of every document on record is already in Chivo’s database, DUIs and passports, as the document’s own expiry, and that every record has one; the check needs no extra Netki call. Declaration (R19), row ID expiry; ID check outcome (R14, R15, P4, C3), row Result: a new scan stores the date read from the document and replaces the one on record; Results (R20), review case 6 stays as a safeguard. The rule itself is unchanged: one check, at Continue on the Declaration (decided Dec 14, kept Dec 20).")
LOG_806_ES = ("b806 · Solo notas DEV, vigencia del documento. El equipo de operaciones de El Salvador confirmó (20 dic 2026) que la fecha de vencimiento de cada documento registrado ya está en la base de datos de Chivo, DUI y pasaportes, como vencimiento del propio documento, y que todos los registros la tienen; la comprobación no necesita otra llamada a Netki. Declaración (R19), fila Vigencia del documento; Resultados de la verificación de ID (R14, R15, P4, C3), fila Resultado: un escaneo nuevo guarda la fecha leída del documento y reemplaza la registrada; Resultados (R20), el caso 6 de revisión queda como resguardo. La regla no cambia: una sola comprobación, al tocar Continuar en la Declaración (decidido el 14 dic, mantenido el 20 dic).")
LOG_805_EN = ("b805 · Header-bar titles shortened where they did not fit beside the back button, the same label on every screen of the section: “Change Number” for the phone-change flow (C1 to C6, was “Change Phone Number”), “Identity Check” for the identity check (R9 to R15, was “Validating Your Identity”), and in Spanish “Verificación” (was “Validando tu identidad”); “Cambia tu número” already fit and stays. Welcome: the opening animation from build 803 is removed for now (it did not play correctly in the live viewer); Welcome is the still screen again and the SPLASH pill is gone. The company-name footer from 804 stays.")
LOG_805_ES = ("b805 · Títulos de la barra superior acortados donde no cabían junto al botón Atrás, con la misma etiqueta en todas las pantallas de la sección: “Change Number” en el cambio de número (C1 a C6, antes “Change Phone Number”), “Identity Check” en la verificación de identidad (R9 a R15, antes “Validating Your Identity”) y en español “Verificación” (antes “Validando tu identidad”); “Cambia tu número” ya cabía y se queda. Bienvenida: la animación de apertura de la compilación 803 se quita por ahora (no se reprodujo bien en el visor); Bienvenida vuelve a ser la pantalla fija y la píldora ANIMACIÓN desaparece. La línea con el nombre de la empresa de la 804 se queda.")
LOG_804_EN = ("b804 · Welcome: the company name, CHIVO, S.A. de C.V., as a small quiet footer line under Log In (11px, white at 70%), the same in English and Spanish. Name only, no rights line, and on no other screen. It rises with the panel in the opening animation.")
LOG_804_ES = ("b804 · Bienvenida: el nombre de la empresa, CHIVO, S.A. de C.V., como una línea pequeña y discreta al pie, bajo Iniciar sesión (11 px, blanco al 70 %), igual en inglés y en español. Solo el nombre, sin línea de derechos, y en ninguna otra pantalla. Sube con el panel en la animación de apertura.")
LOG_803_EN = ("b803 · Opening animation on Welcome, from the designer’s Figma (00D23_Splash · 2× Duration), in both languages: the dot patterns pop in white dot by dot with the designer’s per-dot timing and settle to their resting colour by 1.46 s; the logotype, the language switch, Point of Sale and the build line fade in from 1.36 s to 2.43 s; the panel and its two buttons rise from below the screen with the designer’s overshoot. It plays once each time the prototype is opened (after the testing guide, when that opens first) and the test pills appear when it ends, at about 3 s. Welcome itself is unchanged at rest. New SPLASH pill under the right-edge stack: ON → OFF stops the animation, OFF → ON plays it again.")
LOG_803_ES = ("b803 · Animación de apertura en Bienvenida, según el Figma del diseñador (00D23_Splash · 2× Duration), en ambos idiomas: los puntos aparecen en blanco uno a uno con los tiempos por punto del diseñador y toman su color de reposo a los 1,46 s; el logotipo, el selector de idioma, Punto de venta y la línea de compilación aparecen de 1,36 s a 2,43 s; el panel y sus dos botones suben desde abajo de la pantalla con el rebote del diseñador. Se reproduce una vez cada vez que se abre el prototipo (después de la guía de pruebas, cuando esta se abre primero) y las píldoras de prueba aparecen al terminar, a los 3 s. Bienvenida en reposo no cambia. Nueva píldora ANIMACIÓN bajo la columna derecha: SÍ → NO la detiene, NO → SÍ la reproduce otra vez.")
LOG_802_EN = ("b802 · Form screens: the screen title and its intro are left-aligned on every form screen, in both languages (one rule, no line counting; decided after a review of the eleven screens whose intro ran past three lines). Result screens keep the centered badge, title and short text; the Netki capture screens keep the SDK’s own look. "
              "No widowed words: headings balance their lines and body text wraps so that a single word is not left alone on the last line (Chrome 117+, Safari 26+, Firefox 141+; older browsers wrap as before). Two titles the rule could not fix are tied by hand: Persona expuesta políticamente, and Source & Use of Funds in both languages. The Figma’s centered form titles are set aside by decision.")
LOG_802_ES = ("b802 · Formularios: el título de la pantalla y su introducción van alineados a la izquierda en todos los formularios, en ambos idiomas (una sola regla, sin contar líneas; decidido tras revisar las once pantallas cuya introducción pasaba de tres líneas). Las pantallas de resultado conservan la insignia, el título y el texto corto centrados; las pantallas de captura de Netki conservan el aspecto del SDK. "
              "Sin palabras viudas: los títulos equilibran sus líneas y el texto se ajusta para no dejar una sola palabra en la última línea (Chrome 117+, Safari 26+, Firefox 141+; los navegadores anteriores ajustan como antes). Dos títulos que la regla no resolvía se atan a mano: Persona expuesta políticamente y Origen y uso de fondos en ambos idiomas. Los títulos centrados del Figma se dejan de lado por decisión.")
LOG_801_EN = ("b801 · Registration type (R3): the chosen card no longer turns gold either; the radio alone shows the choice, as on every other selection in the prototype. The Figma’s gold selected card is set aside by decision: gold is the button colour.")
LOG_801_ES = ("b801 · Tipo de registro (R3): la tarjeta elegida tampoco se vuelve dorada; solo el botón de opción muestra la elección, como en todas las demás selecciones del prototipo. La tarjeta dorada del Figma se deja de lado por decisión: el dorado es el color de los botones.")
LOG_800_EN = ("b800 · Ticked boxes and chosen options no longer turn gold: gold is the button colour, so a ticked “I have read the Privacy Policy” looked like a button (R1). The checkbox or radio alone shows the state: privacy notices (R1, L1), Declaration (R19, whose oath card also drops its navy border), updated terms (L15), and the Yes / No and For myself / For someone else options (R16, R18). The Registration type cards (R3) keep the designer’s gold selected card.")
LOG_800_ES = ("b800 · Las casillas marcadas y las opciones elegidas ya no se vuelven doradas: el dorado es el color de los botones, así que un “He leído la Política de privacidad” marcado parecía un botón (R1). Solo la casilla o el botón de opción muestra el estado: avisos de privacidad (R1, L1), Declaración (R19, cuya tarjeta de juramento también deja su borde azul), términos actualizados (L15) y las opciones Sí / No y Por cuenta propia / Por cuenta de otro (R16, R18). Las tarjetas de Tipo de registro (R3) conservan la tarjeta dorada del diseñador.")
LOG_799_EN = ("b799 · The testing guide opens once more for every viewer, so everyone sees the new card 8 (PILLS: a clean view, and the way back). After that it stays closed as before; GUIDE inside CHANGE LOG reopens it.")
LOG_799_ES = ("b799 · La guía de pruebas se abre una vez más para todos, para que todos vean la nueva tarjeta 8 (PÍLDORAS: una vista limpia, y cómo volver). Después queda cerrada como antes; GUÍA dentro de CAMBIOS la reabre.")
LOG_798_EN = ("b798 · Testing guide: a new card 8, PILLS: a clean view, and the way back, says what PILLS: OFF hides and how to bring the pills back (the bottom-right corner, the one-time message, a reload). Card 7 keeps its original PILLS sentence. Viewers who have seen the guide are not shown it again; GUIDE inside CHANGE LOG reopens it.")
LOG_798_ES = ("b798 · Guía de pruebas: una nueva tarjeta 8, PÍLDORAS: una vista limpia, y cómo volver, explica qué oculta PÍLDORAS: NO y cómo hacer que vuelvan (la esquina inferior derecha, el mensaje único, recargar). La tarjeta 7 conserva su frase original sobre PÍLDORAS. Quien ya vio la guía no la vuelve a ver; GUÍA dentro de CAMBIOS la reabre.")
LOG_797_EN = ("b797 · Text fields: the placeholder disappears when you tap into the field and comes back if you leave it empty. The phone number’s placeholder is now the same secondary navy as every other field (it was full navy), and the Declaration, Source of funds and PEP fields drop their old grey. "
              "PILLS: OFF now hides every pill, the bottom row included (JUMP, SCREEN NAME, PILLS, CHANGE LOG, DEV), for a clean view of any screen. Tap the bottom-right corner of the screen to bring them back; reloading the page also brings them back. The testing guide and the pill’s tooltip say so.")
LOG_797_ES = ("b797 · Campos de texto: el texto de ejemplo desaparece al tocar el campo y vuelve si lo dejas vacío. El del número de teléfono usa ahora el mismo azul secundario que los demás campos (era azul marino), y los campos de Declaración, Origen de fondos y PEP dejan su gris anterior. "
              "PÍLDORAS: NO ahora oculta todas las píldoras, incluida la fila de abajo (IR A, PANTALLA, PÍLDORAS, CAMBIOS, DEV), para ver cualquier pantalla limpia. Toca la esquina inferior derecha de la pantalla para verlas de nuevo; recargar la página también las devuelve. La guía de pruebas y la descripción de la píldora lo indican.")
LOG_796_ES = ("b796 · Los campos se ven seleccionables: los textos de ejemplo usan el azul secundario en lugar de gris claro, las listas desplegables vacías muestran su etiqueta en azul marino (como en el Figma) y los campos de texto en píldora llevan un borde fino para destacar sobre el panel blanco.")
ROWS_825 = {'fundsPersonal', 'fundsBusiness', 'pep', 'declaration', 'pinKycIntro', 'pcIntro', 'pinKycDoc', 'pcDoc', 'rekycPick', 'profile'}  # build 825: margins and buttons on R16 to R19, P2, C1; the Cancel sheet title on P3 and C2; the L9 title; Profile on the panel
ROWS_826 = {'register', 'phone', 'account', 'idDetails', 'idDetailsBusiness', 'pinCreate', 'contact', 'address', 'document', 'documentBusiness', 'fundsPersonal', 'fundsBusiness', 'pep', 'declaration', 'rekycLogin', 'loginPhone', 'loginPin', 'unlock', 'rekycPin', 'rekycResume', 'rekycRescan', 'docsUpdate', 'pinPhone', 'pinKycIntro', 'pinKycDoc', 'pinNew', 'pcIntro', 'pcDoc', 'pcPhone'}  # build 826: the alignment pass (titles at one height, PIN screens, 14px body text, the fade in white)
ROWS_827 = {'loginPin', 'rekycPin', 'pinCreate', 'pinNew'}  # build 827: Forgot Your PIN? left-aligned on L4 and L10; the status line left on the PIN screens
ROWS_828 = {'register', 'rekycLogin', 'docsUpdate', 'fundsPersonal', 'fundsBusiness', 'contact', 'declaration', 'idDetails', 'document', 'rekycRescan', 'pinKycDoc', 'pcDoc', 'idDetailsBusiness', 'documentBusiness', 'home', 'homeAbroad', 'outcome', 'pep', 'phone', 'loginPhone', 'pinPhone', 'pcPhone', 'profile', 'verifying', 'verifyingBiz', 'pinKycVerifying', 'pcVerifying'}  # build 828: the Funds title, 60px buttons in sheets, 14px text on Privacy and updated terms
ROWS_860 = {'verifying', 'verifyingBiz', 'pinKycVerifying', 'pcVerifying'}  # build 860: the checklist row reads Verification pending
ROWS_859 = {'contact', 'pep', 'fundsPersonal', 'fundsBusiness', 'rekycPin', 'pcIntro', 'reviewStatus', 'idDetails', 'idDetailsBusiness', 'document', 'documentBusiness', 'rekycRescan', 'pinKycDoc', 'pcDoc', 'verifying', 'verifyingBiz', 'pinDone', 'outcome', 'docsUpdate'}  # build 859: Jeff's decisions of Dec 29 on the audit (Yes / No on R7, the country field, the list sheets, the account type statement after L10 and the plain cards after C1, the L14 line, five copy pairs)
ROWS_877 = {'welcome', 'idDetails', 'idDetailsBusiness', 'document', 'documentBusiness', 'pinKycDoc', 'pcDoc', 'rekycRescan'}  # build 877: the DEV rows Sizes on Welcome and the DEV row Date fields say what the engineering task says; one cut-off at 820 shows on every screen with a drawing at SIZE: 360 × 800
ROWS_876 = {'pep'}  # build 876: the National Palace on R18
ROWS_875 = {'welcome', 'pinCreate', 'pinNew', 'loginPin', 'rekycPin', 'unlock', 'rekycResume', 'phone', 'loginPhone', 'pinPhone', 'pcPhone', 'idDetails', 'idDetailsBusiness', 'document', 'documentBusiness', 'pinKycDoc', 'pcDoc', 'rekycRescan'}  # build 875: the DEV rows Sizes on Welcome; the keypad screens, whose keys are 48px on a phone under 820 high and which have the DEV row Keypad size (the SMS code step of the four phone rows has the Android keypad); the seven rows that show the date of birth fields, tighter under 384 wide, with the DEV row Date fields
ROWS_874 = {'welcome'}  # build 874: the DEV row Text wrapping on Welcome; the no-widows helper changes no screen in a browser that knows text-wrap: pretty
ROWS_873 = {'welcome'}  # build 873: the SIZE pill; Welcome held to the bottom edge
ROWS_872 = {'welcome'}  # build 872: the Spanish footer line of Welcome says Compilación
ROWS_871 = set()  # build 871: the way back from PILLS: OFF is a double click; a test control, so no row is marked
ROWS_870 = {'home', 'outcome', 'verifying', 'verifyingBiz', 'pinKycVerifying', 'pcVerifying'}  # build 870: the text of the tray Turn On Notifications
ROWS_869 = {'fundsPersonal', 'fundsBusiness', 'contact', 'declaration', 'idDetails', 'document', 'rekycRescan', 'pinKycDoc', 'pcDoc', 'idDetailsBusiness', 'documentBusiness', 'home', 'outcome', 'pep', 'verifying', 'verifyingBiz', 'pinKycVerifying', 'pcVerifying'}  # build 869: the 19 trays that had a handle lose it
ROWS_868 = set()  # build 868: the NEW COPY tab left the CHANGE LOG panel; no screen of the app changed, so no row is marked
ROWS_867 = {'welcome'}  # build 867: Build ### on the footer line of Welcome; the row of test pills and the copy list change no screen of the app
ROWS_866 = set()  # build 866: the row of test pills moved and ten sentences moved into the copy tables; no screen of the app changed, so no row is marked
ROWS_865 = {'unlock', 'rekycResume', 'phone', 'loginPhone', 'pinPhone', 'pcPhone'}  # build 865: the PIN boxes' spacing on L6 and L11; the line above the number on the SMS code step of the four phone rows
ROWS_864 = {'pinCreate', 'pinNew', 'loginPin', 'rekycPin', 'unlock', 'rekycResume', 'phone', 'loginPhone', 'pinPhone', 'pcPhone', 'idDetails', 'idDetailsBusiness', 'pinKycDoc', 'pcDoc', 'profile'}  # build 864: the DEV row Keypad on the PIN screens and the SMS code step; the white buttons on Profile and in the trays of the phone number and ID screens
ROWS_863 = {'pinCreate', 'pinNew', 'loginPin', 'rekycPin', 'unlock', 'rekycResume', 'phone', 'loginPhone', 'pinPhone', 'pcPhone'}  # build 863 (rekycResume, the row L11, added at 864: it had been left out): the keypad as white keys (the SMS code step of the four phone rows in Android mode); the name box on L6 and L11
ROWS_862 = {'pinKycVerifying', 'pcVerifying', 'pep'}  # build 862: a failed ID check in PIN reset and Change Number opens the could-not-verify screen directly; the R18 drawing stays while the answers are No
ROWS_861 = {'loginPin', 'rekycPin', 'unlock'}  # build 861: PIN locked shows a gold Reset Your PIN button, no keypad
ROWS_858 = {'welcome'}  # build 858: the app's version number on the footer line
ROWS_857 = {'pep', 'docsUpdate', 'outcome'}  # build 857: true mirrors
ROWS_856 = {'welcome'}  # build 856: Point of Sale underlined
ROWS_855 = {'pep', 'docsUpdate'}  # build 855: the izote flower
ROWS_854 = {'welcome', 'register', 'phone', 'account', 'idDetails', 'idDetailsBusiness', 'pinCreate', 'contact', 'address', 'document', 'documentBusiness', 'netkiDui', 'netkiPassport', 'netkiBusiness', 'verifying', 'verifyingBiz', 'fundsPersonal', 'fundsBusiness', 'pep', 'declaration', 'outcome', 'rekycLogin', 'loginPhone', 'accounts', 'loginPin', 'bioOffer', 'unlock', 'home', 'homeAbroad', 'rekycPick', 'rekycPin', 'rekycResume', 'rekycRescan', 'acctMixed', 'reviewStatus', 'docsUpdate', 'profile', 'pinPhone', 'pinKycIntro', 'pinKycDoc', 'pinKycVerifying', 'pinNew', 'pinDone', 'pinLimit', 'pcIntro', 'pcDoc', 'pcVerifying', 'pcPhone', 'pcResult', 'pcLimit'}  # build 854: every row (one gold on every screen), with the look and copy fixes of the UI audit on most of them
ROWS_853 = {'welcome', 'phone', 'loginPhone', 'pinPhone', 'pcPhone', 'pinCreate', 'pinNew', 'contact', 'verifying', 'verifyingBiz', 'pinKycVerifying', 'pcVerifying', 'pinLimit', 'pcLimit', 'pinKycDoc', 'pcDoc', 'pep', 'outcome', 'reviewStatus', 'idDetails', 'idDetailsBusiness', 'document', 'documentBusiness', 'rekycRescan'}  # build 853: fourteen flow fixes from the audit (headers of P4, C3 and the SMS code screens; Back on the PIN confirmation, R7 and P7, C6; email, phone and no-match errors; the review clock on R14, R15; R20 and L14 under review; El Salvador first on R18; the year list; the ES and EN names)
ROWS_852 = {'welcome', 'profile', 'home', 'homeAbroad'}  # build 852: the language switch of Welcome and the tab bar of Profile and Home named in the language of the screen (screen reader names only)
ROWS_851 = {'contact', 'account', 'address', 'fundsPersonal', 'fundsBusiness', 'idDetails', 'idDetailsBusiness', 'document', 'documentBusiness', 'rekycRescan', 'pinKycDoc', 'pcDoc', 'pinLimit', 'pcLimit'}  # build 851: five audit fixes (R7 note, R3 scroll, placeholders, messages for a number that is not valid, the back arrow's Spanish name)
ROWS_850 = {'account', 'contact', 'declaration', 'document', 'documentBusiness', 'rekycRescan', 'pinKycDoc', 'pcDoc', 'fundsPersonal', 'fundsBusiness', 'pep'}  # build 850: the button bar of a scrolling form, the second action as a link
ROWS_849 = {'pcResult', 'reviewStatus', 'pinLimit', 'pcLimit', 'outcome', 'idDetails', 'document', 'rekycRescan', 'pinKycDoc', 'pcDoc', 'idDetailsBusiness', 'documentBusiness', 'phone', 'loginPhone', 'pinPhone', 'pcPhone', 'verifying', 'verifyingBiz', 'pinKycVerifying', 'pcVerifying'}  # build 849: C5 period, Support row optics
ROWS_848 = {'pep', 'docsUpdate'}  # build 848: the fisherman
ROWS_847 = {'verifying', 'verifyingBiz', 'pinKycVerifying', 'pcVerifying'}  # build 847: plain ID card
ROWS_846 = {'verifying', 'verifyingBiz', 'pinKycVerifying', 'pcVerifying'}  # build 846: the businessman puts his ID away
ROWS_845 = {'netkiDui', 'netkiPassport', 'netkiBusiness', 'verifying', 'verifyingBiz', 'pinKycVerifying', 'pcVerifying'}  # build 845: the larger umbrella drawing
ROWS_844 = {'accounts', 'acctMixed', 'address', 'bioOffer', 'contact', 'declaration', 'docsUpdate', 'document', 'documentBusiness', 'fundsBusiness', 'fundsPersonal', 'home', 'homeAbroad', 'idDetails', 'idDetailsBusiness', 'loginPhone', 'loginPin', 'netkiBusiness', 'netkiDui', 'netkiPassport', 'outcome', 'pcDoc', 'pcIntro', 'pcLimit', 'pcPhone', 'pcResult', 'pcVerifying', 'pep', 'phone', 'pinCreate', 'pinDone', 'pinKycDoc', 'pinKycIntro', 'pinKycVerifying', 'pinLimit', 'pinNew', 'pinPhone', 'register', 'rekycLogin', 'rekycPick', 'rekycPin', 'rekycRescan', 'rekycResume', 'reviewStatus', 'unlock', 'verifying', 'verifyingBiz'}  # build 844: the first paragraph 14px under the title, on screens and in trays (every row that has one); Support number rows in the account row style (L14, P7, C6, R20 and the trays)
ROWS_843 = {'fundsPersonal', 'fundsBusiness', 'contact', 'declaration', 'document', 'rekycRescan', 'pinKycDoc', 'pcDoc', 'documentBusiness', 'home', 'homeAbroad', 'outcome', 'pep', 'verifying', 'verifyingBiz', 'pinKycVerifying', 'pcVerifying'}  # build 843: Exit for Now, Not Now, Verify Later as links in trays
ROWS_842 = {'fundsPersonal', 'fundsBusiness', 'contact', 'declaration', 'idDetails', 'document', 'rekycRescan', 'pinKycDoc', 'pcDoc', 'idDetailsBusiness', 'documentBusiness', 'home', 'homeAbroad', 'outcome', 'pep', 'phone', 'loginPhone', 'pinPhone', 'pcPhone', 'verifying', 'verifyingBiz', 'pinKycVerifying', 'pcVerifying'}  # build 842: the 25 trays in the house style
ROWS_841 = {'pep', 'declaration'}  # build 841: PEP questions as body copy, 32px between sections; R19 first line 10px under the title
ROWS_840 = {'register', 'rekycLogin', 'rekycPick', 'fundsPersonal', 'fundsBusiness', 'bioOffer', 'profile', 'pinKycIntro', 'pcIntro', 'pcResult'}  # build 840: about 5 minutes (R1, L1, P2, C1), C5 text and larger drawing, L5 left-aligned without its icon, room between the sections of Funds, Cancel underlined
ROWS_839 = {'account', 'outcome', 'register', 'rekycLogin', 'pinKycIntro', 'pcIntro'}  # build 839: the ID card centred by weight
ROWS_838 = {'pinKycVerifying', 'pcVerifying', 'verifying', 'verifyingBiz'}  # build 838: the verified result
ROWS_837 = {'rekycLogin'}  # build 837: Welcome Back's second paragraph
ROWS_836 = {'rekycLogin', 'pinKycVerifying', 'pcVerifying', 'verifying', 'verifyingBiz'}  # build 836: Welcome Back as Hello, the verified drawing lifted
ROWS_835 = {'account', 'pinKycIntro', 'pcIntro', 'bioOffer', 'netkiDui', 'netkiPassport', 'netkiBusiness', 'verifying', 'verifyingBiz', 'pinKycVerifying', 'pcVerifying', 'pcResult', 'pinDone', 'idDetails', 'idDetailsBusiness', 'document', 'documentBusiness', 'pinKycDoc', 'pcDoc'}  # build 835: centring by weight, room in the ID forms, the R3 headline, the checklist icons
ROWS_834 = {'pinKycVerifying', 'pcVerifying', 'verifying', 'verifyingBiz'}  # build 834: the identity verified illustration
ROWS_833 = {'verifying', 'verifyingBiz', 'pinKycVerifying', 'pcVerifying'}  # build 833: the person in the ID check icon matches the Personal account icon
ROWS_832 = {'register', 'rekycLogin', 'docsUpdate', 'document', 'documentBusiness', 'rekycRescan', 'pinKycDoc', 'pcDoc'}  # build 832: the screens with legal copy
ROWS_831 = {'accounts', 'rekycPick', 'acctMixed'}  # build 831: the account type icons on the three account lists
ROWS_830 = {'bioOffer', 'outcome'}  # build 830: the Biometric and Submitting illustrations
ROWS_829 = {'netkiDui', 'netkiPassport', 'netkiBusiness', 'verifying', 'verifyingBiz', 'pinKycVerifying', 'pcVerifying', 'outcome', 'reviewStatus', 'pinLimit', 'pcLimit', 'pcResult', 'pinDone', 'bioOffer', 'pinKycIntro', 'pcIntro'}  # build 829: the icon set and the Error, Identity check, Account ready, PIN reset and Phone number updated illustrations
ROWS_824 = {'welcome'}  # build 824: halftone dots, softer fade and the glass language switch on Welcome
ROWS_823 = {'pep', 'docsUpdate'}  # build 823: the General illustration (coast) on R18 and L15
ROWS_822_EXCEPT = {'welcome', 'home', 'homeAbroad'}  # build 822: every screen changed (bar title on all of them; panel, titles, info dot) except Welcome and Home
ROWS_821 = {'welcome'}  # build 821: the glass tray on Welcome
ROWS_820 = {'welcome'}  # build 820: the opening animation (00D26) on Welcome
ROWS_819 = {'phone', 'loginPhone', 'pinPhone', 'pcPhone'}  # build 819: the Phone number illustration also on P1 and C4; the bottom navy strip removed on the phone number and SMS code screens (R2, L2, P1, C4)
ROWS_818 = {'register', 'rekycLogin', 'docsUpdate', 'declaration', 'account', 'fundsPersonal', 'pep'}  # build 818: the gold ring stays on ticked boxes and chosen circles (R1, L1, L15, R19, R3, R16, R18)
ROWS_817 = {'phone', 'loginPhone'}  # build 817: the Phone number illustration on R2 and L2
ROWS_816 = {'account', 'fundsPersonal', 'pep'}  # build 816: radio dot and unselected look (R3, R16, R18); R3 illustration centred
ROWS_815 = {'accounts', 'acctMixed', 'rekycPick', 'account'}  # build 815: the Accounts illustration cropped to its drawing (larger where the band is short)
ROWS_814 = {'accounts', 'acctMixed', 'rekycPick', 'account'}  # build 814: the Accounts illustration on L3, L13, L9 and R3
ROWS_813 = {'pcResult', 'pinCreate'}  # build 813: P-16 confirmation on the Old number row; middleware lines on the Registration row
ROWS_812 = {'pinNew'}  # build 812: Spanish new-PIN intro
ROWS_811 = {'verifying', 'verifyingBiz', 'pinKycVerifying', 'pcVerifying', 'outcome'}  # build 811: cases 7 and 8 dropped
ROWS_810 = {'verifying', 'verifyingBiz', 'pinKycVerifying', 'pcVerifying', 'idDetailsBusiness'}  # build 810: ops 102 notes
ROWS_809 = {'verifying', 'verifyingBiz', 'pinKycVerifying', 'pcVerifying', 'outcome'}  # build 809: later-DUI notes
ROWS_808 = {'verifying', 'verifyingBiz', 'pinKycVerifying', 'pcVerifying', 'idDetails', 'rekycRescan', 'outcome'}  # build 808: passport QA notes
ROWS_807 = {'verifying', 'verifyingBiz', 'pinKycVerifying', 'pcVerifying', 'pinKycDoc', 'pcDoc'}  # build 807: passport DUI notes
ROWS_806 = {'declaration', 'verifying', 'verifyingBiz', 'pinKycVerifying', 'pcVerifying', 'outcome'}  # build 806: expiry notes
ROWS_805 = {'welcome', 'pcIntro', 'pcDoc', 'pcVerifying', 'pcPhone', 'pcResult', 'document', 'documentBusiness', 'netkiDui', 'netkiPassport', 'netkiBusiness', 'verifying', 'verifyingBiz'}  # build 805: footer/animation (welcome) and the shortened bar titles
LEFT_ROWS = ['register', 'rekycLogin', 'phone', 'pinCreate', 'rekycPick', 'rekycPin', 'rekycResume', 'rekycRescan', 'contact', 'address', 'account', 'idDetails', 'idDetailsBusiness', 'document', 'documentBusiness', 'fundsPersonal', 'fundsBusiness', 'pep', 'declaration', 'loginPhone', 'loginPin', 'unlock', 'accounts', 'acctMixed', 'docsUpdate', 'pinPhone', 'pinKycIntro', 'pinKycDoc', 'pinNew', 'pcIntro', 'pcDoc', 'pcPhone']  # build 802: form screens, title and intro left
BADGE_ROWS = ['verifying', 'verifyingBiz', 'outcome', 'reviewStatus', 'pinKycVerifying', 'pinDone', 'pinLimit', 'pcVerifying', 'pcResult', 'pcLimit']
ENG_IDS = {  # master asset id -> engineering copy asset id
    'eadd4342fbcc5a0f52847ac8069b27a9': 'e6a3ef54ef9c29e89b2068d18f047405', '328bbdf7e3073f672966f9cd6d0c9be0': 'a8b7c4b5bb5c9d764b5b992752b6d072',
    'f5f6552d327d9b6a3561fd185958db83': 'c70d27e4d7ac5681ec8b92807314c0f2', 'b35c0b504106c56e922ca006f87dd9be': '9ef8e8c14a01ba4f482fd8bb31e14960',
    'dba2d46a80c6c54bbecd336d65111c4b': 'de781817caa6ed373d37e457a80f9fac', '1f18c26276d643b5bdffeb27dfb67688': 'f43d60887534cca07c5e75293360b36e',
    '6c03ff43e622ec0d674b7aa0e916436c': 'aa3d9351c5a3cd91c1e57496b8f1d808', '5a99ecce35b1e2e129a9ca838c8c6c8a': '393e307e60d2a4bc43fef7b424c42dcf', '8eb02897db1b04e33a7bc31e8db489b7': '4ba59c59a0981fd74c40d57e241332ee',
    '5d40c2f9f1116303b80fa2caa7c16059': '9fac05ffba36d7f454b39d54a11724bc',
    '48a41a07ef6e241a6cf12266f386ed9a': 'df19df59d7ded09e3c91f10d96bbf5e9',  # splash26/welcome_dots.svg
    'c42500cfed54a086c9c38caf28f42a4e': '69342808856893e939e51cbfc8044fe6',
    '04400cb4052d49a621e3937443e6e06b': '41509f09ae0d0069f509bf4f1f23d457',  # error_illus_cloud_behind_alpha@3x.png (845)
    '88267c5336f5df165145e5dfae4c03a6': '0be65df18d9296f54e9069152b41089c',
    '1e76fd4b3b7c51d5d3e0ffcf780b675b': 'f3fafd2f3794a9e5afc56b0cd1f5f4f3',
    '7e0cf371f4b4ee771771802a898dc5b5': 'a7d44c3c9d872b2fa4c2acb68f367f92',
    'c932375c14ae3a277bc77f21bed61fd5': '007d6f9ca284972989b8caf1b3496319',
    'fbf93d40747b0df14d3d7971741c485e': '2fca87173331e9ed722cdfffef8eb725',
    '35095e9bd484924c46de3b2288965fae': '859b4a4f8157e75c3acc7492f1d9c455',
    '9704200e7c8aa20e4639ab3a96d1cb24': '742325b98027838da42ee5e627ef59e1',
    '2fe8d38ea9242dfb2c01557612c2fb30': '556b6bfe2821590ec37ead00c1f9414e',
    '3a187590bceb924acf61277af85a8652': 'aa6e3468cb3de59e585a8ca11575576b',
    '6bcb523a0357f3a4870eb81b43f9b316': '0dfcbe6efa11e71cf864bba69b5af90c',
    '73f25fbb5bd66a849c7d2b260cf9bf3d': '29be18a447295cac0299eeb08ce6ca00',
    '323b964d9fc68488eca16bdda38702b3': 'c51fb19022c08aa629e660caffa98590',
    '6d28eb9ef10b440bbcbd095072dc6d22': '91b35c2008ce9fa66292ac6433793cb2',
    'cd37e0207ba5b87b93b6ac28aed560b3': '8935e8978aa7295daeef8d5f5f932c00',
    '9ecedd055e109e498b9ce24d95e0e8c5': 'abe3ee319bc5b87cbd63e401a01eb244',
    '2c6288655c210692e13328f10802ffd0': 'a383af119619f0795a3a096e76b46f2d',
    '8bec8892c87a4b19f01db5ac3ec2e1a2': 'b1f8d4210a3ce820971985f43341e7e8',
}

# ---- new copy since build 812: the list for the translation check (build 813) ----------------------
# copy_registry.js (test rig) extracts every user-facing string of the boards, keyed; the baseline is the registry of build 812
# (copy/base_812.json, from the frozen boards in copy/boards_812). At each build the current registry is compared with the baseline;
# every key that differs is listed in Main as NEW_COPY with the build it last changed in (copy/log.json remembers that across
# builds). copy/checked.json holds the keys the translation reviewer has signed off, with the texts checked: those drop off the list
# until the text changes again. jump_boards.js maps each board to the JUMP rows that show it, for the Go buttons.
SUITE = '/home/claude/suite'
COPY_BASE = 812
COPY_DIR = HERE + '/copy'

def node_json(script, src):
    env = dict(os.environ); env['CHIVO_SRC'] = src
    return json.loads(subprocess.check_output(['node', SUITE + '/' + script], env=env, cwd=SUITE))

def texts(v): return (v.get('en'), v.get('es'), v.get('xx'))

# Build 867 (Jeff, Dec 29, 2026: "please add this", of the bar title Verificación): texts that changed after the copy review
# sheet (build 780) and before the baseline of this list (812) are listed too, under the build they changed in. The baseline
# cannot show them, because it already holds their new words. They are the bar titles shortened at build 805: "Identity Check" /
# "Verificación" (was "Validating Your Identity" / "Validando tu identidad") under four keys, and "Change Number" under two,
# where only the English changed (was "Change Phone Number"; "Cambia tu número" stayed). The one other text that changed
# between 792 and 812 and not since, the Spanish intro of Create a New PIN, came from the copy review itself (812).
# Found at 867 by running copy_registry.js on src (the boards at 792) against base_812.json.
# key: (the build it changed in, which language changed). They are not written to copy/log.json, which files a text under
# the build of the branch that changed it. A key that changes again is listed like any changed key.
COPY_BEFORE_BASE = {
    'Document.bar': (805, 'both'), 'DocumentBusiness.bar': (805, 'both'), 'Netki.outBar': (805, 'both'), 'Verifying.title': (805, 'both'),
    'PhoneChange.bar': (805, 'en'), 'PhoneChangeResult.bar': (805, 'en'),
}

def copy_entries():
    base = json.load(open(COPY_DIR + '/base_%d.json' % COPY_BASE, encoding='utf-8'))
    cur = node_json('copy_registry.js', OUT)
    logp = COPY_DIR + '/log.json'
    log = json.load(open(logp, encoding='utf-8')) if os.path.exists(logp) else {}
    chkp = COPY_DIR + '/checked.json'
    checked = json.load(open(chkp, encoding='utf-8')) if os.path.exists(chkp) else {}
    gone = [k for k in COPY_BEFORE_BASE if k not in cur or k not in base]
    if gone: raise SystemExit('copy_entries: COPY_BEFORE_BASE names keys that the boards or the baseline do not have: ' + ', '.join(gone))
    newlog, entries = {}, []
    for k, v in cur.items():
        b = base.get(k)
        same = b is not None and texts(b) == texts(v)
        if same and k not in COPY_BEFORE_BASE: continue
        if same:
            build, st = COPY_BEFORE_BASE[k]
        else:
            prev = log.get(k)
            build = prev['build'] if prev and texts(prev) == texts(v) else BUILD
            newlog[k] = {'en': v.get('en'), 'es': v.get('es'), 'xx': v.get('xx'), 'build': build}
            if b is None: st = 'new'
            else:
                en_ch, es_ch = b.get('en') != v.get('en'), b.get('es') != v.get('es')
                st = 'both' if en_ch and es_ch else 'en' if en_ch else 'es' if es_ch else 'xx'
        c = checked.get(k)
        if c and texts(c) == texts(v): continue
        e = {'k': k, 'b': k.split('.')[0], 'st': st, 'build': build}
        for lang in ('en', 'es', 'xx'):
            if v.get(lang) is not None: e[lang] = v[lang]
        entries.append(e)
    json.dump(newlog, open(logp, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    entries.sort(key=lambda e: (-e['build'], e['b'], e['k']))
    return entries, cur

# Builds 813 to 867 put this list into Main as the NEW COPY tab of the CHANGE LOG panel, with a dot on the CHANGE LOG pill, a
# sentence in the pill's tooltip and a paragraph on card 6 of the testing guide (copy_flag; the function is in the repository's
# history, build.py at 83cad32). Jeff, Dec 29, 2026, 8:05 PM ET: "wait i dont need a new copy pill. i dont want that. i only want
# tht on the copy approval artifict you creted". Asked which, he chose the English and Spanish copy review sheet, and to remove
# the whole tab. Since build 868 the list is written to copy/new_copy.json for that sheet and Main holds none of it: the panel is
# the change log alone, as the passes before 813 leave it.


def finalize_main(t):
    b = 'Main'
    t = rx(t, r"var BUILD_LINE = 'build 792 · [^']*';", "var BUILD_LINE = 'build %d · %s';" % (BUILD, STAMP), b, 'build line', n=1)
    entries = ''.join("  { en: '%s',\n    es: '%s' },\n" % (en.replace("'", "\\'"), es.replace("'", "\\'")) for en, es in [(LOG_877_EN, LOG_877_ES), (LOG_876_EN, LOG_876_ES), (LOG_875_EN, LOG_875_ES), (LOG_874_EN, LOG_874_ES), (LOG_873_EN, LOG_873_ES), (LOG_872_EN, LOG_872_ES), (LOG_871_EN, LOG_871_ES), (LOG_870_EN, LOG_870_ES), (LOG_869_EN, LOG_869_ES), (LOG_868_EN, LOG_868_ES), (LOG_867_EN, LOG_867_ES), (LOG_866_EN, LOG_866_ES), (LOG_865_EN, LOG_865_ES), (LOG_864_EN, LOG_864_ES), (LOG_863_EN, LOG_863_ES), (LOG_862_EN, LOG_862_ES), (LOG_861_EN, LOG_861_ES), (LOG_860_EN, LOG_860_ES), (LOG_859_EN, LOG_859_ES), (LOG_858_EN, LOG_858_ES), (LOG_857_EN, LOG_857_ES), (LOG_856_EN, LOG_856_ES), (LOG_855_EN, LOG_855_ES), (LOG_854_EN, LOG_854_ES), (LOG_853_EN, LOG_853_ES), (LOG_852_EN, LOG_852_ES), (LOG_851_EN, LOG_851_ES), (LOG_850_EN, LOG_850_ES), (LOG_849_EN, LOG_849_ES), (LOG_848_EN, LOG_848_ES), (LOG_847_EN, LOG_847_ES), (LOG_846_EN, LOG_846_ES), (LOG_845_EN, LOG_845_ES), (LOG_844_EN, LOG_844_ES), (LOG_843_EN, LOG_843_ES), (LOG_842_EN, LOG_842_ES), (LOG_841_EN, LOG_841_ES), (LOG_840_EN, LOG_840_ES), (LOG_839_EN, LOG_839_ES), (LOG_838_EN, LOG_838_ES), (LOG_837_EN, LOG_837_ES), (LOG_836_EN, LOG_836_ES), (LOG_835_EN, LOG_835_ES), (LOG_834_EN, LOG_834_ES), (LOG_833_EN, LOG_833_ES), (LOG_832_EN, LOG_832_ES), (LOG_831_EN, LOG_831_ES), (LOG_830_EN, LOG_830_ES), (LOG_829_EN, LOG_829_ES), (LOG_828_EN, LOG_828_ES), (LOG_827_EN, LOG_827_ES), (LOG_826_EN, LOG_826_ES), (LOG_825_EN, LOG_825_ES), (LOG_824_EN, LOG_824_ES), (LOG_823_EN, LOG_823_ES), (LOG_822_EN, LOG_822_ES), (LOG_821_EN, LOG_821_ES), (LOG_820_EN, LOG_820_ES), (LOG_819_EN, LOG_819_ES), (LOG_818_EN, LOG_818_ES), (LOG_817_EN, LOG_817_ES), (LOG_816_EN, LOG_816_ES), (LOG_815_EN, LOG_815_ES), (LOG_814_EN, LOG_814_ES), (LOG_813_EN, LOG_813_ES), (LOG_812_EN, LOG_812_ES), (LOG_811_EN, LOG_811_ES), (LOG_810_EN, LOG_810_ES), (LOG_809_EN, LOG_809_ES), (LOG_808_EN, LOG_808_ES), (LOG_807_EN, LOG_807_ES), (LOG_806_EN, LOG_806_ES), (LOG_805_EN, LOG_805_ES), (LOG_804_EN, LOG_804_ES), (LOG_803_EN, LOG_803_ES), (LOG_802_EN, LOG_802_ES), (LOG_801_EN, LOG_801_ES), (LOG_800_EN, LOG_800_ES), (LOG_799_EN, LOG_799_ES), (LOG_798_EN, LOG_798_ES), (LOG_797_EN, LOG_797_ES), (LOG_796_EN, LOG_796_ES), (LOG_795_EN, LOG_795_ES), (LOG_794_EN, LOG_794_ES), (LOG_793_EN, LOG_793_ES)])
    t = rep(t, 'var CHANGELOG = [\n', 'var CHANGELOG = [\n' + entries, b, 'change log entries', n=1)
    # Every screen changed in 793; the badge screens again in 794.
    FORM_ROWS = ['account', 'idDetails', 'idDetailsBusiness', 'contact', 'address', 'document', 'documentBusiness', 'fundsPersonal', 'fundsBusiness', 'pep', 'declaration', 'pinKycDoc', 'pcDoc', 'register', 'rekycLogin', 'docsUpdate', 'phone', 'loginPhone', 'pinPhone', 'pcPhone']
    t = rx(t, r'(var CHANGED_IN = \{[^\n]*\})', lambda m: re.sub(r'(\w+): \d+', lambda k: '%s: %d' % (k.group(1), 877 if k.group(1) in ROWS_877 else 876 if k.group(1) in ROWS_876 else 875 if k.group(1) in ROWS_875 else 874 if k.group(1) in ROWS_874 else 873 if k.group(1) in ROWS_873 else 872 if k.group(1) in ROWS_872 else 871 if k.group(1) in ROWS_871 else 870 if k.group(1) in ROWS_870 else 869 if k.group(1) in ROWS_869 else 868 if k.group(1) in ROWS_868 else 867 if k.group(1) in ROWS_867 else 866 if k.group(1) in ROWS_866 else 865 if k.group(1) in ROWS_865 else 864 if k.group(1) in ROWS_864 else 863 if k.group(1) in ROWS_863 else 862 if k.group(1) in ROWS_862 else 861 if k.group(1) in ROWS_861 else 860 if k.group(1) in ROWS_860 else 859 if k.group(1) in ROWS_859 else 858 if k.group(1) in ROWS_858 else 857 if k.group(1) in ROWS_857 else 856 if k.group(1) in ROWS_856 else 855 if k.group(1) in ROWS_855 else 854 if k.group(1) in ROWS_854 else 853 if k.group(1) in ROWS_853 else 852 if k.group(1) in ROWS_852 else 851 if k.group(1) in ROWS_851 else 850 if k.group(1) in ROWS_850 else 849 if k.group(1) in ROWS_849 else 848 if k.group(1) in ROWS_848 else 847 if k.group(1) in ROWS_847 else 846 if k.group(1) in ROWS_846 else 845 if k.group(1) in ROWS_845 else 844 if k.group(1) in ROWS_844 else 843 if k.group(1) in ROWS_843 else 842 if k.group(1) in ROWS_842 else 841 if k.group(1) in ROWS_841 else 840 if k.group(1) in ROWS_840 else 839 if k.group(1) in ROWS_839 else 838 if k.group(1) in ROWS_838 else 837 if k.group(1) in ROWS_837 else 836 if k.group(1) in ROWS_836 else 835 if k.group(1) in ROWS_835 else 834 if k.group(1) in ROWS_834 else 833 if k.group(1) in ROWS_833 else 832 if k.group(1) in ROWS_832 else 831 if k.group(1) in ROWS_831 else 830 if k.group(1) in ROWS_830 else 829 if k.group(1) in ROWS_829 else 828 if k.group(1) in ROWS_828 else 827 if k.group(1) in ROWS_827 else 826 if k.group(1) in ROWS_826 else 825 if k.group(1) in ROWS_825 else 824 if k.group(1) in ROWS_824 else 823 if k.group(1) in ROWS_823 else 822 if k.group(1) not in ROWS_822_EXCEPT else 821 if k.group(1) in ROWS_821 else 820 if k.group(1) in ROWS_820 else 819 if k.group(1) in ROWS_819 else 818 if k.group(1) in ROWS_818 else 817 if k.group(1) in ROWS_817 else 816 if k.group(1) in ROWS_816 else 815 if k.group(1) in ROWS_815 else 814 if k.group(1) in ROWS_814 else 813 if k.group(1) in ROWS_813 else 812 if k.group(1) in ROWS_812 else 811 if k.group(1) in ROWS_811 else 810 if k.group(1) in ROWS_810 else 809 if k.group(1) in ROWS_809 else 808 if k.group(1) in ROWS_808 else 807 if k.group(1) in ROWS_807 else 806 if k.group(1) in ROWS_806 else 805 if k.group(1) in ROWS_805 else 802 if k.group(1) in LEFT_ROWS else 801 if k.group(1) == 'account' else 800 if k.group(1) in ('register', 'rekycLogin', 'declaration', 'docsUpdate', 'fundsPersonal', 'pep') else 797 if k.group(1) in FORM_ROWS else (794 if k.group(1) in BADGE_ROWS else 793)), m.group(1)), b, 'CHANGED_IN', n=1)
    return t

def eng_main(t):
    b = 'Main (eng)'
    t = rep(t, "var BUILD_LINE = 'build %d · " % BUILD, "var BUILD_LINE = 'build %d ENG COPY · " % BUILD, b, 'eng build line', n=1)
    t = rep(t, 'var CHANGELOG = [\n', "var CHANGELOG = [\n"
            "  { en: 'ENG COPY · This is the engineering team’s admin-access copy of the onboarding prototype. Last synced with the master at build %d (%s): everything below is the master’s own change log. It is not updated automatically. The live master prototype is Product’s; questions and comments go there.',\n"
            "    es: 'COPIA ING · Esta es la copia del prototipo de onboarding con acceso de administrador del equipo de ingeniería. Última sincronización con el maestro: compilación %d (%s); todo lo que sigue es la lista de cambios del maestro. No se actualiza automáticamente. El prototipo maestro vigente es de Producto; las preguntas y los comentarios van ahí.' },\n" % (BUILD, SYNC_EN, BUILD, SYNC_ES), b, 'eng change log entry', n=1)
    hook = 'data-splash="fade" ' if SPLASH or SPLASH26 else ''
    # build 873: these lines keep their place about the centre of the screen and scale with Welcome's dots (data-wclip); the transform origin is the centre of the 390 × 844 design, 422px from its top
    at = lambda y: 'data-wclip="1" style="position: absolute; left: 0; right: 0; top: calc(%dpx' % y + W_UP_873 + '; transform-origin: 50%% %dpx; margin: 0;' % (422 - y)
    t = rep(t, '<p aria-hidden="true" ' + hook + at(468) + ' text-align: center; color: #A7AEC7; font-size: {{buildFont}}; line-height: 16px; white-space: nowrap">{{buildLine}}</p>',
            '<!-- Engineering copy only: the yellow line says which build this copy is; the line under it says when it was last synced with the master. -->\n'
            '<p aria-hidden="true" ' + hook + at(468) + ' text-align: center; color: #F9AE00; font-size: 13px; line-height: 18px; font-weight: 600; letter-spacing: 0.14em; text-transform: uppercase; white-space: nowrap">{{engLabel}}</p>\n'
            '<p aria-hidden="true" ' + hook + at(490) + ' text-align: center; color: #A7AEC7; font-size: {{buildFont}}; line-height: 16px; white-space: nowrap">{{buildLine}}</p>', b, 'eng build lines', n=1)
    t = rep(t, "buildLine: en ? BUILD_LINE : buildLineEs(BUILD_LINE), buildFont: L('12px', '11px'),",
            "buildLine: en ? 'Last Synced: ' + BUILD_LINE.split(' · ').slice(1).join(' · ') : 'Última sincronización: ' + buildLineEs(BUILD_LINE.split(' · ').slice(1).join(' · ')), engLabel: L('ENG COPY: BUILD %d', 'COPIA ING: COMPILACIÓN %d'), buildFont: L('12px', '11px')," % (BUILD, BUILD), b, 'eng build vals', n=1)
    return t

def eng_ids(t):
    for a, c in ENG_IDS.items(): t = t.replace('/_blob/' + a, '/_blob/' + c)
    return t

def build_all():
    main()
    # master: build line, change log, NEW tags
    entries, registry = copy_entries()
    rows = node_json('jump_boards.js', OUT)
    json.dump(registry, open(COPY_DIR + '/registry_%d.json' % BUILD, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    # build 868: the list no longer goes into Main; it is kept beside the registry, for the copy review sheet (rows: the JUMP rows of each board)
    json.dump({'build': BUILD, 'base': COPY_BASE, 'entries': entries, 'rows': rows}, open(COPY_DIR + '/new_copy.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    p = OUT + '/Main.dc.html'; t = open(p, encoding='utf-8').read(); t = finalize_main(t); open(p, 'w', encoding='utf-8').write(t)
    early_n = sum(1 for e in entries if e['build'] <= COPY_BASE)
    print('new copy since %d: %d entries' % (COPY_BASE, len(entries)) + (' (%d of them from before it: COPY_BEFORE_BASE)' % early_n if early_n else ''), [e['k'] for e in entries][:12])
    # engineering copy: same boards with its own asset ids, Main with the ENG COPY lines
    if os.path.exists(OUTENG): shutil.rmtree(OUTENG)
    os.makedirs(OUTENG)
    for f in sorted(os.listdir(OUT)):
        t = open(OUT + '/' + f, encoding='utf-8').read()
        if f == 'Main.dc.html': t = eng_main(t)
        open(OUTENG + '/' + f, 'w', encoding='utf-8').write(eng_ids(t))
    c = json.load(open(SRC + '/canvas.json.eng', encoding='utf-8'))
    # build 825: the canvas texts quoted L9's old title (the Accounts board label and the flow note). The master's canvas.json gets the same two
    # replacements by hand (it is not generated; the published file is kept as prototype/canvas.master.json).
    old825, new825, n825 = 'Which account do you want to verify?', 'Choose an Account to Verify', 0
    for v in c['boards'].values():
        if old825 in v.get('title', ''): v['title'] = v['title'].replace(old825, new825); n825 += 1
    if old825 in c['notes']['flow']['text']: c['notes']['flow']['text'] = c['notes']['flow']['text'].replace(old825, new825); n825 += 1
    assert n825 == 2, n825
    c['title'] = 'Chivo onboarding prototype – ENGINEERING COPY (last synced at build %d, %s)' % (BUILD, SYNC_EN)
    c['notes']['engcopy']['text'] = 'ENGINEERING COPY · last synced with the master at build %d (%s) · engineering admin-access version only · not updated automatically. The live master prototype is Product’s.' % (BUILD, SYNC_EN)
    open(OUTENG + '/canvas.json', 'w', encoding='utf-8').write(json.dumps(c, indent=2, ensure_ascii=False) + '\n')
    open(HERE + '/build.log', 'w').write('\n'.join(log) + '\n')
    print('master + eng written; log lines', len(log))


# ---- badge pass: the designer's exact check badges (shape, weight, inner edge) ----------------------
AMBER = '#D98E00'
def badge_svg(size, color=GREEN, glyph='check'):
    """The designer's badge: circle with a soft-light top highlight and a 25% inner shadow at the bottom edge,
    a white glyph with its own drop shadow. Sizes from the Figma: L 104.4 (R14), M 58 (R20), S 29 (checklist rows)."""
    spec = {
        'L': dict(box=107, x=0.9, d=104.4, r=52.2, a=0.9, b=0.45, sw=10.8, check='M31.0675 52.5055L45.7555 67.1935L75.1315 34.1455', cx=53.1, dot=34, s0=46, s1=72, ring=True),
        'M': dict(box=60, x=1, d=58, r=29, a=1, b=0.5, sw=6, check='M17.7598 29.1697L25.9198 37.3297L42.2398 18.9697', cx=30, dot=19, s0=26, s1=41, ring=False),
        'S': dict(box=31, x=1, d=29, r=14.5, a=1, b=0.5, sw=3, check='M9.37988 14.5849L13.4599 18.6649L21.6199 9.48486', cx=15.5, dot=9.5, s0=13.5, s1=21, ring=False),
    }[size]
    fid = 'chivoBadge%s%s' % (size, 'G' if color == GREEN else 'A')
    if glyph == 'check':
        path = '<path d="%s" stroke-width="%s" stroke-linecap="round" stroke="#FFFFFF"></path>' % (spec['check'], spec['sw'])
    else:  # "i": a dot over a stem, as the amber notices draw it
        path = ('<path d="M%s %sv0.1" stroke-width="%s" stroke-linecap="round" stroke="#FFFFFF"></path>'
                '<path d="M%s %sV%s" stroke-width="%s" stroke-linecap="round" stroke="#FFFFFF"></path>') % (spec['cx'], spec['dot'], spec['sw'], spec['cx'], spec['s0'], spec['s1'], spec['sw'])
    ring = ('<rect x="%s" y="%s" width="%s" height="%s" rx="%s" stroke="%s" stroke-width="9"></rect>' % (spec['x'] + 4.5, 4.5, spec['d'] - 9, spec['d'] - 9, spec['r'] - 4.5, color)) if spec['ring'] else ''
    a, b = spec['a'], spec['b']
    defs = (
        '<defs>'
        '<filter id="%(f)s-c" x="-10%%" y="-10%%" width="120%%" height="130%%" color-interpolation-filters="sRGB">'
        '<feFlood flood-opacity="0" result="bg"></feFlood>'
        '<feColorMatrix in="SourceAlpha" type="matrix" values="0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 127 0" result="ha"></feColorMatrix>'
        '<feOffset dy="%(a)s"></feOffset><feGaussianBlur stdDeviation="%(b)s"></feGaussianBlur><feComposite in2="ha" operator="out"></feComposite>'
        '<feColorMatrix type="matrix" values="0 0 0 0 1 0 0 0 0 1 0 0 0 0 1 0 0 0 1 0"></feColorMatrix><feBlend mode="soft-light" in2="bg" result="hl"></feBlend>'
        '<feBlend mode="normal" in="SourceGraphic" in2="bg" result="shape"></feBlend>'
        '<feColorMatrix in="SourceAlpha" type="matrix" values="0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 127 0" result="ha2"></feColorMatrix>'
        '<feOffset dy="%(a2)s"></feOffset><feGaussianBlur stdDeviation="%(b2)s"></feGaussianBlur><feComposite in2="ha2" operator="arithmetic" k2="-1" k3="1"></feComposite>'
        '<feColorMatrix type="matrix" values="0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0.25 0"></feColorMatrix><feBlend mode="normal" in2="shape" result="inner"></feBlend>'
        '<feBlend mode="normal" in="inner" in2="hl"></feBlend>'
        '</filter>'
        '<filter id="%(f)s-g" filterUnits="userSpaceOnUse" x="0" y="0" width="%(box)s" height="%(box2)s" color-interpolation-filters="sRGB">'
        '<feFlood flood-opacity="0" result="bg"></feFlood>'
        '<feColorMatrix in="SourceAlpha" type="matrix" values="0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 127 0" result="ha"></feColorMatrix>'
        '<feOffset dy="%(a2)s"></feOffset><feGaussianBlur stdDeviation="%(b2)s"></feGaussianBlur><feComposite in2="ha" operator="out"></feComposite>'
        '<feColorMatrix type="matrix" values="0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0.25 0"></feColorMatrix><feBlend mode="normal" in2="bg" result="sh"></feBlend>'
        '<feBlend mode="normal" in="SourceGraphic" in2="sh"></feBlend>'
        '</filter>'
        '</defs>') % dict(f=fid, a=a, b=b, a2=(a * 2 if size == 'L' else a), b2=(b * 2 if size == 'L' else b), box=spec['box'], box2=spec['box'] + 4)
    return ('<svg width="%d" height="%d" viewBox="0 0 %d %d" fill="none" aria-hidden="true" style="display: block; flex: none">%s'
            '<g filter="url(#%s-c)"><rect x="%s" width="%s" height="%s" rx="%s" fill="%s"></rect>%s<g filter="url(#%s-g)">%s</g></g></svg>'
            % (spec['box'], spec['box'], spec['box'], spec['box'], defs, fid, spec['x'], spec['d'], spec['d'], spec['r'], color, ring, fid, path))

def badges(t, b):
    # Big result badges (152px disc): verified, problem, expired.
    t = rep(t, '<div style="width: 104px; height: 104px; border-radius: 999px; background: ' + GREEN + '; box-shadow: 0 1px 1px rgba(0,0,0,0.12); display: flex; align-items: center; justify-content: center">'
               '<svg width="62" height="62" viewBox="0 0 24 24" fill="none" stroke="#FFFFFF" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"><path d="M4.5 12.4l4.9 4.9L19.5 6.4"></path></svg></div>',
            badge_svg('L'), b, 'badge L green', atleast=0)
    t = rx(t, r'<div style="width: 104px; height: 104px; border-radius: 999px; background: #D98E00; box-shadow: 0 1px 1px rgba\(0,0,0,0.12\); display: flex; align-items: center; justify-content: center">\n<svg width="56" height="56" viewBox="0 0 24 24" fill="none" stroke="#FFFFFF" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"><path d="M12 11v6"></path><path d="M12 7.2v.1"></path></svg>\n</div>',
           badge_svg('L', AMBER, 'info'), b, 'badge L amber', atleast=0)
    # Medium badges (84px disc): approved, review, PIN reset done, phone changed, limit reached.
    t = rx(t, r'<div style="width: 58px; height: 58px; border-radius: 999px; background: ' + GREEN + r'; box-shadow: 0 1px 1px rgba\(0,0,0,0.12\); display: flex; align-items: center; justify-content: center">\n<svg width="32" height="32"[^<]*<path d="M5 12.5l4.5 4.5L19 7.5"></path></svg>\n</div>',
           badge_svg('M'), b, 'badge M green', atleast=0)
    t = rx(t, r'<div style="width: 58px; height: 58px; border-radius: 999px; background: #D98E00; box-shadow: 0 1px 1px rgba\(0,0,0,0.12\); display: flex; align-items: center; justify-content: center">\n<svg width="32" height="32"[^<]*<path d="M12 11v6"></path><path d="M12 7.2v.1"></path></svg>\n</div>',
           badge_svg('M', AMBER, 'info'), b, 'badge M amber', atleast=0)
    t = rx(t, r'<div style="width: 60px; height: 60px; border-radius: 999px; background: #D98E00; display: flex; align-items: center; justify-content: center">\n<svg width="32" height="32"[^<]*<path d="M12 11v6"></path><path d="M12 7.2v.1"></path></svg>\n</div>',
           badge_svg('M', AMBER, 'info'), b, 'badge M amber (review status)', atleast=0)
    t = rep(t, '<div aria-hidden="true" style="width: 96px; height: 96px; border-radius: 999px; background: ' + GREEN_PALE + '; display: flex; align-items: center; justify-content: center">\n'
               '<div style="width: 68px; height: 68px; border-radius: 999px; background: ' + GREEN + '; display: flex; align-items: center; justify-content: center">\n'
               '<svg width="36" height="36" viewBox="0 0 24 24" fill="none" stroke="#FFFFFF" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"><path d="M5 12.5l4.5 4.5L19 7.5"></path></svg>\n</div>',
            '<div aria-hidden="true" style="width: 84px; height: 84px; border-radius: 999px; background: ' + GREEN_PALE + '; display: flex; align-items: center; justify-content: center">\n' + badge_svg('M'), b, 'badge M green (96 disc)', atleast=0)
    t = rep(t, '<div aria-hidden="true" style="width: 96px; height: 96px; border-radius: 999px; background: rgba(217,142,0,0.17); display: flex; align-items: center; justify-content: center">\n'
               '<div style="width: 68px; height: 68px; border-radius: 999px; background: #D98E00; display: flex; align-items: center; justify-content: center">\n'
               '<svg width="36" height="36" viewBox="0 0 24 24" fill="none" stroke="#FFFFFF" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"><path d="M12 11v6"></path><path d="M12 7.2v.1"></path></svg>\n</div>',
            '<div aria-hidden="true" style="width: 84px; height: 84px; border-radius: 999px; background: rgba(217,142,0,0.17); display: flex; align-items: center; justify-content: center">\n' + badge_svg('M', AMBER, 'info'), b, 'badge M amber (96 disc)', atleast=0)
    # Checklist rows (29px).
    t = rep(t, '<span aria-hidden="true" style="flex: none; width: 29px; height: 29px; border-radius: 999px; background: ' + GREEN + '; box-shadow: 0 1px 1px rgba(0,0,0,0.12); display: flex; align-items: center; justify-content: center"><svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="#FFFFFF" stroke-width="3.2" stroke-linecap="round" stroke-linejoin="round"><path d="M4.5 12.4l4.9 4.9L19.5 6.4"></path></svg></span>',
            '<span aria-hidden="true" style="flex: none; width: 31px; height: 31px; margin: -1px; display: flex">' + badge_svg('S') + '</span>', b, 'badge S green', atleast=0)
    t = rep(t, '<span aria-hidden="true" style="flex: none; width: 29px; height: 29px; border-radius: 999px; background: #D98E00; box-shadow: 0 1px 1px rgba(0,0,0,0.12); display: flex; align-items: center; justify-content: center"><svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="#FFFFFF" stroke-width="3.2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 7v6"></path><path d="M12 16.5v.1"></path></svg></span>',
            '<span aria-hidden="true" style="flex: none; width: 31px; height: 31px; margin: -1px; display: flex">' + badge_svg('S', AMBER, 'info') + '</span>', b, 'badge S amber', atleast=0)
    # The in-progress row keeps its spinner but gets the same inner edge.
    t = rep(t, 'width: 29px; height: 29px; border-radius: 999px; background: rgba(18,26,58,0.08); display: flex; align-items: center; justify-content: center"><svg class="chivo-spin"',
            'width: 29px; height: 29px; border-radius: 999px; background: rgba(18,26,58,0.08); box-shadow: inset 0 -1px 1px rgba(18,26,58,0.12); display: flex; align-items: center; justify-content: center"><svg class="chivo-spin"', b, 'badge S in progress', atleast=0)
    return t

if __name__ == '__main__' and 'all' in sys.argv:
    build_all()
