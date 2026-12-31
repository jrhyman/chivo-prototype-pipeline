#!/usr/bin/env python3
"""Chivo 4.0 post-KYC prototype (standalone).

The standalone is the master plus the post-KYC work: build.py makes the master's boards (out/, outeng/), and this
script lays the post-KYC passes over a copy of out/ and writes outpk/, the files of the standalone artifact.
Nothing here is in the master: a slice enters the master only when its passes are moved into build.py as a
numbered build. This file touches nothing that build.py reads, so the master's builds are not affected by it.

Run in prototype/:   python3 postkyc.py
Test:                cd ../suite && CHIVO_SRC=../prototype/outpk node s_journeys.js   (and the other suites)
Records:             the Project "Chivo", claude/chivo-postkyc-*.md
"""
import os, re, json, shutil, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import build as B   # the master's pipeline; importing it builds nothing
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'pk'))
import profile_pages as PP   # the Profile section: Profile's rows and every page under them
import history_board as HB   # History and the opened transaction: a board of its own (post-KYC build 25)
import send_board as SB      # Send, from Home to Request Received: a board of its own (post-KYC build 26; build 27: Bitcoin to an address and by Lightning)
import convert_board as CB   # Convert, the tab between Home and Profile: a board of its own (post-KYC build 28)
import jumps as J            # the JUMP rows of the standalone's own boards

PK, OUTPK, OUTPK_RIG = HERE + '/pk', HERE + '/outpk', HERE + '/outpk_rig'
PK_BUILD = 28
PK_STAMP = 'Dec 31, 2026 · 11:33 AM PT · 19:33 GMT'
PK_DATE_EN, PK_DATE_ES = 'Dec 31, 2026', '31 dic 2026'
PK_ARTIFACT = '50e41bd1-59eb-460f-98d7-05296156c9c5'   # the standalone: https://claude.ai/artifact/AzMEDNFMZrva7yXk97MBcp (a Design artifact, created Dec 29, 2026; its assets are copies of the master's, ids in pk/ids.json)
PK_TITLE = 'Chivo 4.0 – Post-KYC prototype (standalone)'   # the artifact's title; canvas.json carries the same
PK_CREATED = '2026-12-30T01:26:00Z'
GOLD = '#F9AE00'    # the master's gold on every screen (Jeff's Figma file has #F7AD29)

notes = []
def rep(t, a, b, what, n=1):
    c = t.count(a)
    if c != n: raise SystemExit('postkyc: expected %d of %r, found %d' % (n, what, c))
    notes.append('%s ×%d' % (what, c))
    return t.replace(a, b)

# ---- icons: the SVG files exported from Jeff's Figma frame, placed inline as the boards do ----------------------
def svg(name, uid, style=''):
    """An icon file as inline markup: the drawing is untouched; ids nothing refers to are dropped, the rest are made
    unique in the board, and self-closing tags are written out (the boards' own convention)."""
    s = open('%s/icons/%s.svg' % (PK, name), encoding='utf-8').read().strip()
    refs = set(re.findall(r'url\(#([^)]+)\)', s))
    s = re.sub(r' id="([^"]+)"', lambda m: (' id="pk%s_%s"' % (uid, m.group(1))) if m.group(1) in refs else '', s)
    s = re.sub(r'url\(#([^)]+)\)', lambda m: 'url(#pk%s_%s)' % (uid, m.group(1)), s)
    head = ' preserveAspectRatio="none" overflow="visible" style="display: block;"'
    assert head in s, name
    s = s.replace(head, ' aria-hidden="true" style="display: block; flex: none; overflow: visible%s"' % style)
    s = s.replace(' xmlns="http://www.w3.org/2000/svg"', '')
    s = re.sub(r'<(\w+)([^<>]*?)\s*/>', r'<\1\2></\1>', s)
    return re.sub(r'>\s*\n\s*<', '><', s)

def icon_scan():
    """The scan icon: Google's Material icon "QR code scanner", four corner marks around a QR code, the most commonly understood
    one (Jeff, Dec 30, 2026: "I think we should use whatever is the most commonly understood icon"). The drawing is the one on
    Jeff's Figma page beside the Home frame, labelled "Google Materials Icons" (file Chivo Visual Design, node 933:23). Its export,
    pk/icons/scan_material.svg, also holds the button's own tile; only the icon's path is used, in white, 26px wide.
    icon_scan_frame() below is the icon of his frame, which builds 1 to 15 had: to go back, call it in home_pk."""
    s = open(PK + '/icons/scan_material.svg', encoding='utf-8').read()
    d = re.search(r'<path id="Vector" d="([^"]+)" fill="#121A3A"', s).group(1)
    assert re.fullmatch(r'[MLHVZ0-9. ]+', d), 'scan_material.svg: unexpected path data'
    return ('<svg aria-hidden="true" width="26" height="26" viewBox="10 9 28.8 28.8" fill="none" style="display: block; flex: none">'
            '<path d="%s" fill="#FFFFFF"></path></svg>' % d)

def icon_scan_frame():
    """The scan icon as the frame builds it: the four corners (a 20px drawing at 3.5, 3.5 of a 27px box), three small
    squares and two dots."""
    d = re.search(r' d="([^"]+)"', open(PK + '/icons/scan_corners.svg', encoding='utf-8').read()).group(1)
    sq = '<rect x="%s" y="%s" width="2.35" height="2.35" rx="0.275" stroke="#FFFFFF" stroke-width="1.25"></rect>'
    return ('<svg aria-hidden="true" width="27" height="27" viewBox="0 0 27 27" fill="none" style="display: block; flex: none">'
            '<path transform="translate(3.5 3.5)" d="%s" stroke="#FFFFFF" stroke-width="2" stroke-linecap="round"></path>' % d
            + sq % ('9.125', '9.125') + sq % ('9.125', '15.425') + sq % ('15.425', '9.125')
            + '<circle cx="16.5" cy="15.5" r="1" fill="#FFFFFF"></circle><circle cx="18.5" cy="18.5" r="1" fill="#FFFFFF"></circle></svg>')

# Refresh: Claude's drawing (the frame has no Refresh), in the frame's 2px round strokes. Since post-KYC build 18 its two arrows point
# clockwise (builds 1 to 17 had the mirror image): the icon is the loader of the list and turns clockwise, as the master's spinner does, so
# the arrows point the way it turns. The drawing looks the same after half a turn, so it can come to rest after any half turn.
ICON_REFRESH = ('<svg aria-hidden="true" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="#121A3A" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" style="display: block; flex: none">'
                '<path d="M4 11a8 8 0 0 1 14.4-4.2L20 8.5"></path><path d="M20 4v4.5h-4.5"></path><path d="M20 13a8 8 0 0 1-14.4 4.2L4 15.5"></path><path d="M4 20v-4.5h4.5"></path></svg>')

# The track of the tab bar: a step darker than the screen's ground (#EAECF5), so that the white pill of the current tab stands out
# (Jeff, Dec 29, on post-KYC build 6: "lets darken the track slighly"). It was white at 50%, lighter than the ground.
TRACK = os.environ.get('PK_TRACK', '#DFE2EC')

def tabbar(cur, home_click, profile_click, dim='', convert_click=None):
    """The floating tab bar of the frame: a pill 350 × 65 at 20, 764; the current tab has a pill (107 × 57) behind it.
    That pill is white, with the icon and the label in navy, since post-KYC build 4 (Jeff, Dec 29, of three versions on
    the real screen: "i think 3 is the right direction"); the frame has it gold and build 3 had it navy. The three tabs are
    evenly spaced (the frame has Profile 7px to the left of that). Since post-KYC build 28 the Convert tab opens the board Convert (convert_click),
    and that board has the bar too, with Convert as the current tab."""
    def tab(key, left, icon, click):
        on = key == cur
        # The other two tabs: label and icon in the muted text grey, Regular (the master's rule since build 854; the frame has them navy, Medium).
        st = ('position: absolute; left: %spx; top: 4px; width: 107px; height: 57px; box-sizing: border-box; border-radius: 100px; border: 0; padding: 8px 0 0; '
              'background: %s; color: %s; font-size: 12px; font-weight: %d; line-height: 15px; letter-spacing: 0.02em; %scursor: pointer; '
              'display: flex; flex-direction: column; align-items: center; gap: 4px'
              % (left, '#FFFFFF' if on else 'transparent', '#121A3A' if on else '#5C6279', 700 if on else 400, 'box-shadow: 0 1px 1px rgba(27,39,87,0.25); ' if on else ''))
        return '<button type="button"%s%s style="%s">%s<span>{{t.%s}}</span></button>' % (
            ' aria-current="page"' if on else '', (' onClick="{{%s}}"' % click) if click else '', st, icon if on else icon.replace('#121A3A', '#5C6279'), key)
    return ('<!-- Tab bar (post-KYC draft, after Jeff\'s Figma frame 05_Hola-Juan): a floating pill; the current tab has a white pill behind it, with its icon and label in navy. -->\n'
            '<nav aria-label="{{t.navMain}}" style="position: absolute; left: 20px; top: 764px; width: 350px; height: 65px; border-radius: 100px; background: ' + TRACK + '; box-shadow: 0 1px 1px rgba(27,39,87,0.25)%s">\n' % (('; ' + dim) if dim else '')
            + tab('home', '4', svg('tab_home', 'th'), home_click) + '\n'
            + tab('convert', '121.5', svg('tab_convert', 'tc'), convert_click) + '\n'
            + tab('profile', '239', svg('tab_profile', 'tp'), profile_click) + '\n</nav>')

PILL = ('z-index: 30; height: 28px; padding: 0 10px; border-radius: 999px; border: 1px solid #F9AE00; background: rgba(8, 6, 40, 0.9); color: #F9AE00; '
        'font-size: 10px; font-weight: 600; letter-spacing: 0.08em; cursor: pointer')

def move_pill(t, handler, pos, tip_at=None):
    """Move one of a board's own test pills: pos replaces its 'left|right: …; top: …'."""
    tags = [m.group(0) for m in re.finditer(r'<button type="button" onClick="\{\{%s\}\}"[^>]*>' % handler, t) if 'rgba(8, 6, 40, 0.9)' in m.group(0)]
    if len(tags) != 1: raise SystemExit('postkyc: pill %s: %d found' % (handler, len(tags)))
    new, c = re.subn(r'style="position: absolute; (?:left|right): \d+px; top: \d+px;', ('style="position: absolute; %s;' % pos) if pos else 'style="position: relative;', tags[0])
    if c != 1: raise SystemExit('postkyc: pill %s: position not found' % handler)
    new = re.sub(r' data-tip-at="[^"]*"', '', new)
    if tip_at: new = new.replace(' style="', ' data-tip-at="%s" style="' % tip_at, 1)
    notes.append('pill %s → %s' % (handler, pos or 'in the group'))
    return t.replace(tags[0], new)

# ---- The tray "Turn On Notifications": two paragraphs, and a second sentence that says what to tap -----------------------------------
# Jeff, Dec 30, on post-KYC build 17: 'After you tap "Continue", when your phone asks for permission tap "Allow".', as a paragraph of its own.
# The comma after "permission" and the typographic quotes are Claude's. The sentence is the same in the tray's three places (Home, the ID check,
# the application under review), each of which keeps its own first sentence; it was the master's "When your phone asks, tap Allow." (build 870).
# The signed-off onboarding copy names buttons bare ("Tap Open Settings"); the app's own wording after log in quotes one, in step 4 of
# Withdraw Cash at an ATM (tap “Scan ATM QR”). Which way the whole app goes is Jeff's to say.
# The Spanish is Claude's draft, for the reviewers. The two names it quotes are checked against the board's own labels.
TRAY_EN = 'After you tap “Continue”, when your phone asks for permission, tap “Allow”.'
TRAY_ES = 'Después de tocar “Continuar”, cuando tu teléfono te pida permiso, toca “Permitir”.'

def tray_pk(t, name):
    for lab in ("cont: 'Continue'", "cont: 'Continuar'", "iosAllow: 'Allow'", "andAllow: 'Allow'", "iosAllow: 'Permitir'", "andAllow: 'Permitir'"):
        if lab not in t: raise SystemExit('postkyc: %s: the tray names a button that the board does not have: %s' % (name, lab))
    t = rep(t, "notifNext: ' When your phone asks, tap Allow.'", "notifNext: '%s'" % TRAY_EN, name + ': tray sentence en')
    t = rep(t, "notifNext: ' Cuando tu teléfono pregunte, toca Permitir.'", "notifNext: '%s'" % TRAY_ES, name + ': tray sentence es')
    p = '<p style="margin: 0; font-size: 14px; line-height: 18px; letter-spacing: 0.02em">{{notifBody}}</p>'
    t = rep(t, p, p.replace('{{notifBody}}', '{{t.notifBody}}') + '\n' + p.replace('margin: 0;', 'margin: 10px 0 0;').replace('{{notifBody}}', '{{t.notifNext}}'), name + ': tray, two paragraphs')
    # The value that joined the two sentences into one paragraph is no longer used.
    t, c = re.subn(r'\n[ \t]*notifBody: T\.notifBody \+ T\.notifNext,(?=\n)', '', t)
    if c != 1: raise SystemExit('postkyc: %s: tray value: %d found' % (name, c))
    notes.append(name + ': tray value removed')
    return t

# ---- Home ------------------------------------------------------------------------------------------------------
# The DEV row Draft: what on Home comes from where, and what still waits for Jeff. One case per line (\n inside the note).
# The DEV row Amounts and name: what engineering builds on Home (Jeff's decisions of Dec 30 on the seven points that were Claude's).
AMOUNTS_EN = ('The total is the exact balance, with cents: the dollars plus the dollar value of the Bitcoin. It is never rounded to whole dollars'
              '\\n“$” means US dollars and “BTC” marks Bitcoin. No “USD” tag on this screen'
              '\\nBitcoin: the Bitcoin amount leads and its dollar value sits under it, in the balance card and in the rows of the list. A dollar row shows the amount alone'
              '\\nGreeting: the first name the app greets with on Home today (Personal) or the business name (Business). The prototype takes the first word of its sample name, which is a stand-in and not a rule for a person with two given names'
              '\\nThe profile circle shows the profile photo once one is set on Profile and the initials until then; it opens Profile'
              '\\nScan: Google’s Material icon “QR code scanner”'
              '\\nDemo: $10.35, 0.00032170 BTC worth $32.17, four sample rows; the photo is a drawn figure')
AMOUNTS_ES = ('El total es el saldo exacto, con centavos: los dólares más el valor en dólares del Bitcoin. Nunca se redondea a dólares enteros'
              '\\n“$” significa dólares de EE. UU. y “BTC” marca Bitcoin. Ninguna etiqueta “USD” en esta pantalla'
              '\\nBitcoin: la cantidad de Bitcoin va primero y su valor en dólares debajo, en la tarjeta de saldos y en las filas de la lista. Una fila en dólares muestra solo el monto'
              '\\nSaludo: el nombre con el que la app saluda hoy en Inicio (Personal) o el nombre del negocio (Negocio). El prototipo toma la primera palabra de su nombre de ejemplo, que es un sustituto y no una regla para una persona con dos nombres'
              '\\nEl círculo de perfil muestra la foto de perfil cuando se ha elegido una en Perfil y las iniciales hasta entonces; abre Perfil'
              '\\nEscanear: el ícono “QR code scanner” de Material, de Google'
              '\\nDemo: $10.35, 0.00032170 BTC que valen $32.17, cuatro filas de ejemplo; la foto es una figura dibujada')
# The DEV row Refresh (post-KYC build 18): what engineering builds for the Refresh icon of the list. The turn, its speed, its direction and the
# rest position are Claude's; that the icon is the loader is Jeff's (Dec 30).
REFRESH_EN = ('A tap on Refresh reloads the list of transactions. The icon is the loader: it turns clockwise, the way its arrows point, one turn a second at an even speed, for as long as the request runs. The list stays on screen meanwhile'
              '\\nWhen the answer arrives, the icon finishes the half turn it is in and stops, so it always comes to rest level'
              '\\nA tap while it turns does nothing. The button stays named Refresh, and the card is marked busy for a screen reader while it turns'
              '\\nDemo: nothing reloads; the icon turns one and a half times (1.5 s)'
              '\\nNot captured: whether Refresh also reloads the two balances and the total, and what the app shows when the reload fails')
REFRESH_ES = ('Un toque en Actualizar recarga la lista de transacciones. El ícono es el indicador de carga: gira en el sentido del reloj, el de sus flechas, una vuelta por segundo a velocidad constante, mientras dura la solicitud. La lista sigue en pantalla mientras tanto'
              '\\nCuando llega la respuesta, el ícono termina la media vuelta en la que está y se detiene, así que siempre queda derecho'
              '\\nUn toque mientras gira no hace nada. El botón sigue llamándose Actualizar, y la tarjeta se marca como ocupada para un lector de pantalla mientras gira'
              '\\nDemo: no se recarga nada; el ícono da una vuelta y media (1.5 s)'
              '\\nSin capturas: si Actualizar también recarga los dos saldos y el total, y qué muestra la app cuando la recarga falla')
DRAFT_EN = ('POST-KYC DRAFT, not approved. From Jeff’s Figma frame 05_Hola-Juan: the navy bar, the scan button, the total, Receive and Send side by side, the white Transactions card and its rows, the floating tab bar'
            '\\nJeff, Dec 29, on post-KYC builds 2 and 3: Receive and Send are not gold; they are the app’s white button with the outline, because Home has no single main action. The current tab is a white pill with a navy icon and label, not the frame’s gold. The Confirm Your Email reminder sits under the bar, above the balances, and pushes the rest down while it shows. The test pills of this screen are one group behind one pill'
            '\\nJeff, Dec 29, on post-KYC build 1: the greeting is quieter, one line at the size of every bar title; the total and the pills are smaller; the Bitcoin pill shows the Bitcoin amount, with its dollar value under it, because a dollar figure beside the Bitcoin coin read as Bitcoin'
            '\\nJeff, Dec 30, on the seven points that were Claude’s: the profile circle stays in place of the frame’s back arrow and shows the photo once one is set; the total keeps its cents (“it must show the exact balance inclusive of cents”); no USD on the screen; Refresh stays an icon beside View All; the greeting keeps the first name; the Bitcoin rows of the list lead with the Bitcoin amount; the scan icon is the most commonly understood one, Google’s Material icon. The account line under the greeting is where the master has it'
            '\\nJeff, Dec 29, on post-KYC build 6: the track of the tab bar is slightly darker; the reminder’s close button is in its top right corner; with no transactions the line sits under the heading and a drawing fills the card (ROWS pill); outside El Salvador the message ends with Chivo Support and the Support numbers, not a link to ChivoWallet.com/abroad. Receive and Send are not drawn outside El Salvador, which makes the room for the three numbers (Jeff: “7 is perfect”)'
            '\\nJeff, Dec 29, on post-KYC build 7: the balances are two rows in one card, the amount of each currency right-aligned with its unit and the dollar value of the Bitcoin under its amount (“agree lets go with 2 rows”); the pills are gone. The tray Turn On Notifications has the text he approved. The group of test pills is named TEST STATES'
            '\\nJeff, Dec 30, on post-KYC build 17: the Refresh icon turns as the loader when it is tapped (“on the transaction refresh tap we should have that animation spin as a loader”). Claude’s in it, not reviewed: the icon’s arrows now point clockwise, the way it turns; one turn a second; it comes to rest level (row Refresh). The tray Turn On Notifications is two paragraphs, and the second is his sentence that names Continue and Allow'
            '\\nJeff, Dec 31: with no transactions the drawing is the Maquilishuat, the national tree with its pink blossom (“for no transactions lets swap out the tree”). The National Palace, which stood there since post-KYC build 6, is on Settings: master build 876 put it on Politically Exposed Person, and a new user would have seen it there and again on Home minutes later. Claude’s, unreviewed: Settings takes the palace in return, so that no drawing shows twice after log in'
            '\\nBy the master’s rules where the frame differs: Receive and Send 60px tall; View All as a semibold underlined link; the two tabs that are not current in the muted grey, Regular. The current tab’s label is Bold (the frame asks for Extra Bold, which the prototype does not load), and the three tabs are evenly spaced')
DRAFT_ES = ('BORRADOR POST-KYC, sin aprobar. Del marco de Figma de Jeff 05_Hola-Juan: la barra azul marino, el botón de escanear, el total, Recibir y Enviar lado a lado, la tarjeta blanca de Transacciones con sus filas, la barra de pestañas flotante'
            '\\nJeff, 29 dic, sobre las compilaciones post-KYC 2 y 3: Recibir y Enviar no son dorados; son el botón blanco con contorno de la app, porque Inicio no tiene una única acción principal. La pestaña actual es una píldora blanca con ícono y etiqueta en azul marino, no el dorado del marco. El aviso Confirma tu correo va bajo la barra, sobre los saldos, y empuja el resto hacia abajo mientras se muestra. Las píldoras de prueba de esta pantalla son un grupo tras una píldora'
            '\\nJeff, 29 dic, sobre la compilación post-KYC 1: el saludo es más discreto, una línea al tamaño de todos los títulos de barra; el total y las píldoras son más pequeños; la píldora de Bitcoin muestra la cantidad de Bitcoin, con su valor en dólares debajo, porque una cifra en dólares junto a la moneda de Bitcoin se leía como Bitcoin'
            '\\nJeff, 30 dic, sobre los siete puntos que eran de Claude: el círculo de perfil se queda en lugar de la flecha de regreso del marco y muestra la foto cuando hay una; el total conserva sus centavos (“it must show the exact balance inclusive of cents”); sin USD en la pantalla; Actualizar sigue como ícono junto a Ver todas; el saludo conserva el nombre de pila; las filas de Bitcoin de la lista empiezan con la cantidad de Bitcoin; el ícono de escanear es el más conocido, el de Material de Google. La línea de cuenta bajo el saludo va donde la tiene el maestro'
            '\\nJeff, 29 dic, sobre la compilación post-KYC 6: el carril de la barra de pestañas es un poco más oscuro; el botón de cerrar del aviso va en su esquina superior derecha; sin transacciones la línea va bajo el título y un dibujo llena la tarjeta (píldora FILAS); fuera de El Salvador el mensaje termina con Soporte Chivo y los números de Soporte, no con un enlace a ChivoWallet.com/abroad. Recibir y Enviar no se dibujan fuera de El Salvador, lo que da el espacio para los tres números (Jeff: “7 is perfect”)'
            '\\nJeff, 29 dic, sobre la compilación post-KYC 7: los saldos son dos filas en una tarjeta, la cantidad de cada moneda alineada a la derecha con su unidad y el valor en dólares del Bitcoin bajo su cantidad (“agree lets go with 2 rows”); las píldoras desaparecen. La bandeja Activa las notificaciones tiene el texto que aprobó. El grupo de píldoras de prueba se llama ESTADOS DE PRUEBA'
            '\\nJeff, 30 dic, sobre la compilación post-KYC 17: el ícono de Actualizar gira como indicador de carga cuando se toca (“on the transaction refresh tap we should have that animation spin as a loader”). De Claude, sin revisar: las flechas del ícono ahora apuntan en el sentido del reloj, el del giro; una vuelta por segundo; queda derecho al detenerse (fila Actualizar). La bandeja Activa las notificaciones tiene dos párrafos, y el segundo es su oración que nombra Continuar y Permitir'
            '\\nJeff, 31 dic: sin transacciones el dibujo es el maquilishuat, el árbol nacional con su flor rosada (“for no transactions lets swap out the tree”). El Palacio Nacional, que estaba ahí desde la compilación post-KYC 6, queda en Configuración: la compilación 876 del maestro lo puso en Persona expuesta políticamente, y un usuario nuevo lo habría visto ahí y otra vez en Inicio minutos después. De Claude, sin revisar: Configuración recibe el palacio a cambio, para que ninguna ilustración se repita después de iniciar sesión'
            '\\nSegún las reglas del maestro donde el marco difiere: Recibir y Enviar de 60px de alto; Ver todas como enlace seminegrita subrayado; las dos pestañas que no son la actual en gris atenuado, Regular. La etiqueta de la pestaña actual va en Bold (el marco pide Extra Bold, que el prototipo no carga), y las tres pestañas tienen el mismo espacio entre sí')
# The drawing of the empty state. Since post-KYC build 24 it is the Maquilishuat, the national tree with its pink blossom (Jeff, Dec 31, in the
# illustrations chat: "for no transactions lets swap out the tree"): pk/illus/maquilishuat_illus_alpha_tight@3x.png, the placed file Settings had
# from build 22 on, in its own slot of 300 by 263 (PP.ILLUS['maquilishuat']). The Centro Histórico drawing, the National Palace, which stood here
# from build 6 to build 23, is on Settings since (PP.ILLUS['centro-historico']): master build 876 put the palace on Politically Exposed Person, and
# a new user would have seen it there and again on Home minutes later. pk/make_illus.py makes both placed files from the masters in
# illustrations/sun-series. A key is the file's md5: it stands in for a master asset id, render.js draws it from the file, and pk/ids.json maps
# it to the standalone's own asset.
ILLUS_EMPTY = PP.ILLUS['maquilishuat'][0]
assert PP.ILLUS['maquilishuat'][1:] == (300, 263), 'pk/home_body.html writes the slot of the empty state out: 300 by 263'

def support_rows():
    """The three Chivo Support rows exactly as the master builds them (the account-row build since 844), taken from a built board
    so that they stay the master's own."""
    t = open(B.OUT + '/PhoneChangeResult.dc.html', encoding='utf-8').read()
    a = t.index('<div style="display: flex; flex-direction: column; gap: 16px">\n<a href="tel:')
    e = t.index('</a>\n</div>', a) + len('</a>\n</div>')
    blk = t[a:e]
    assert blk.count('data-support-row') == 3 and blk.count('<div') == 1, 'support rows'
    return blk

def home_pk(t):
    a0, a1 = t.index('<!-- Header: solid navy. -->'), t.index('<!-- Prototype only: where the app thinks the user is. -->')
    old = t[a0:a1]
    # The email reminder keeps the master's own content, copy and box (white, a soft edge); it sits under the bar, above the balances.
    nudge = re.search(r'<sc-if value="\{\{showNudge\}\}" hint-placeholder-val="\{\{ false \}\}">\n(.*?)\n</sc-if>', old, re.S).group(1)
    nudge, c = re.subn(r'^<div role="region" aria-label="\{\{t\.nudgeTitle\}\}" style="[^"]*"',
                       '<div role="region" aria-label="{{t.nudgeTitle}}" style="flex: none; margin: 12px 20px 0; padding: 8px 2px 4px 14px; border-radius: 12px; background: #FFFFFF; box-shadow: 0 1px 1px rgba(27,39,87,0.25); display: flex; align-items: flex-start; gap: 4px"', nudge)
    assert c == 1
    # The close button sits in the box's top right corner (Jeff, Dec 29: "move the X close button to the top right"): its mark is level with
    # the title's line and as far from the right edge as the text is from the left one; the tap area stays 44px. The text takes the full width.
    nudge = nudge.replace('padding: 8px 2px 4px 14px; border-radius: 12px; background: #FFFFFF; box-shadow: 0 1px 1px rgba(27,39,87,0.25); display: flex; align-items: flex-start; gap: 4px"',
                          'position: relative; padding: 8px 14px 4px 14px; border-radius: 12px; background: #FFFFFF; box-shadow: 0 1px 1px rgba(27,39,87,0.25); display: flex; align-items: flex-start"')
    for a, b_ in (('<span style="font-size: 15px; line-height: 20px; font-weight: 600">{{t.nudgeTitle}}</span>', '<span style="padding-right: 30px; font-size: 15px; line-height: 20px; font-weight: 600">{{t.nudgeTitle}}</span>'),
                  ('onClick="{{nudgeDismiss}}" style="flex: none; width: 44px; height: 44px; border: 0; background: transparent; display: flex; align-items: center; justify-content: center; cursor: pointer; padding: 0">',
                   'onClick="{{nudgeDismiss}}" style="position: absolute; top: 0; right: 0; width: 44px; height: 44px; border: 0; background: transparent; display: flex; align-items: flex-start; justify-content: flex-end; cursor: pointer; padding: 9px 10px 0 0">')):
        assert nudge.count(a) == 1, a
        nudge = nudge.replace(a, b_)
    assert 'position: relative; padding: 8px 14px 4px 14px' in nudge
    body = open(PK + '/home_body.html', encoding='utf-8').read()
    parts = {'ICON_SCAN': icon_scan(), 'PHOTO': PP.PHOTO, 'COIN_USD': svg('coin_usd', 'cu', '; width: 28px; height: 28.7px'), 'COIN_BTC': svg('coin_btc', 'cb', '; width: 28px; height: 28.7px'),
             'ICON_RECEIVE': svg('btn_receive', 'br'), 'ICON_SEND': svg('btn_send', 'bs'), 'ICON_REFRESH': ICON_REFRESH,
             'TX_ROW': HB.row(svg('tx_arrow', 'tx')), 'NUDGE': nudge, 'TABBAR': tabbar('home', None, 'openProfile', '{{dim}}', 'openConvert'),
             'SUPPORT': support_rows(), 'ILLUS_EMPTY': ILLUS_EMPTY}
    for k, v in parts.items():
        assert body.count('@@%s@@' % k) == 1, k
        body = body.replace('@@%s@@' % k, v)
    assert '@@' not in body
    t = t[:a0] + body + t[a1:]
    notes.append('Home: header to tab bar replaced (%d → %d chars)' % (len(old), len(body)))

    # The list's scrollbar, as the frame draws it: 4px, light blue, round.
    t = rep(t, '</style>\n</helmet>', '@supports not selector(::-webkit-scrollbar){[data-pk-scroll]{scrollbar-width:thin;scrollbar-color:#D3D6E3 transparent}}[data-pk-scroll]::-webkit-scrollbar{width:4px}[data-pk-scroll]::-webkit-scrollbar-button{display:none}[data-pk-scroll]::-webkit-scrollbar-track{background:transparent}[data-pk-scroll]::-webkit-scrollbar-thumb{background:#D3D6E3;border-radius:2px}\n@keyframes chivoSpin{to{transform:rotate(360deg)}}\n</style>\n</helmet>', 'Home: scrollbar rule, and the keyframes of the master’s spinner for Refresh')

    # The board's own test pills are one group (Jeff, Dec 29: "all of the pills all over the place are very confusing lets group
    # them all toghere"): the pill STATES, under the scan button, opens them as one column at the right, and they are closed when
    # the screen opens. Closed, they stay in the page with display none, so the rig still finds every pill by its label.
    for hnd in ('toggleRegion', 'toggleEmail', 'toggleNotif', 'togglePlatform', 'back'):
        t = move_pill(t, hnd, None, 'side')
    t = rep(t, '<!-- Prototype only: BACK steps to the screen that led here. -->',
            '<!-- Prototype only: the transaction list or its empty state. -->\n'
            '<button type="button" onClick="{{toggleTx}}" aria-label="Demo: sample transactions or none" data-tip="Simulates the transaction list.&#10;ROWS: 4: sample transactions.&#10;ROWS: 0: an account with no transactions yet." data-tip-es="Simula la lista de transacciones.&#10;FILAS: 4: transacciones de muestra.&#10;FILAS: 0: una cuenta sin transacciones todavía." data-tip-at="side" style="position: relative; ' + PILL + '">{{txLabel}}</button>\n'
            '<!-- Prototype only: BACK steps to the screen that led here. -->', 'Home: ROWS pill')
    b0, b1 = t.index('<!-- Prototype only: where the app thinks the user is. -->'), t.index('<!-- Notification step:')
    t = (t[:b0]
         + '<!-- Prototype only: TEST STATES opens and closes the group of this screen\'s test pills (the column below it). -->\n'
         + '<button type="button" onClick="{{toggleStates}}" aria-expanded="{{statesOpen}}" aria-label="Prototype only: show or hide the test states of this screen" data-tip="Opens the test controls of this screen as one column: region, email, notifications, phone type, transactions and back. Tap again to close it." data-tip-es="Abre los controles de prueba de esta pantalla como una columna: región, correo, notificaciones, tipo de teléfono, transacciones y atrás. Toca de nuevo para cerrarla." style="position: absolute; right: 12px; top: 97px; ' + PILL + '">{{statesLabel}}</button>\n'
         + '<div data-pk-states="1" style="position: absolute; right: 12px; top: 131px; z-index: 30; display: {{statesDisplay}}; flex-direction: column; align-items: flex-end; gap: 6px">\n'
         + t[b0:b1].rstrip('\n') + '\n</div>\n\n' + t[b1:])
    notes.append('Home: test pills grouped behind STATES')

    # Copy.
    t = rep(t, "balances: 'Your balances',", "balances: 'Your balances', total: 'Your total balance:', openProfile: 'Open your profile',", 'Home: STR en')
    t = rep(t, "balances: 'Tus saldos',", "balances: 'Tus saldos', total: 'Tu saldo total:', openProfile: 'Abrir tu perfil',", 'Home: STR es')
    t = rep(t, "viewAll: 'Ver todo'", "viewAll: 'Ver todas'", 'Home: Ver todas')
    # Outside El Salvador (Jeff, Dec 29): "For more information contact Chivo Support", then the Support rows. The comma and the colon are the
    # house form of the line that stands before the rows ("If you have questions, contact Chivo Support:"); the row labels are the master's.
    t = rep(t, "abroadBody2: 'Your account and balance are not affected. For more information and next steps, go to ChivoWallet.com/abroad.', abroadLink: 'Go Now', ",
            "abroadBody2: 'Your account and balance are not affected. For more information, contact Chivo Support:', sv: 'El Salvador', us: 'United States', intl: 'International', ", 'Home: abroad en')
    t = rep(t, "abroadBody2: 'Tu cuenta y tu saldo no se ven afectados. Para más información y los próximos pasos, visita ChivoWallet.com/abroad.', abroadLink: 'Ir ahora', ",
            "abroadBody2: 'Tu cuenta y tu saldo no se ven afectados. Para más información, contacta a Soporte Chivo:', sv: 'El Salvador', us: 'Estados Unidos', intl: 'Internacional', ", 'Home: abroad es')
    # The tray's text (Jeff, Dec 29: "approved") is the master's since build 870; post-KYC build 8 had it as its own replacement. Since post-KYC
    # build 18 its second sentence is the standalone's again (tray_pk, at the end of this pass).
    t = rep(t, 'Only the Profile tab, the email nudge, the abroad button and the test pills do anything;', 'Only the Profile tab, the email nudge, the Support numbers outside El Salvador and the test pills do anything;', 'Home: top comment')

    # Script: the amounts as numbers for the total, the greeting's name, the list or its empty state.
    t = rep(t, "    var st = this.state || {}, notif = this.notif(), platform = st.platform || 'ios', here = region !== 'abroad';\n",
            "    var st = this.state || {}, notif = this.notif(), platform = st.platform || 'ios', here = region !== 'abroad';\n"
            "    // Post-KYC Home (draft): the total is the dollars plus the dollar value of the Bitcoin.\n"
            "    var pkUsd = region === 'abroad' ? (this.props.usdAbroad ?? '$10.35') : (this.props.usd || '$10.35'), pkBtcUsd = this.props.btcUsd ?? '$32.17';\n"
            "    var pkNum = function (v) { return parseFloat(String(v).replace(/[^0-9.]/g, '')) || 0; };\n"
            "    var pkTotal = '$' + (pkNum(pkUsd) + pkNum(pkBtcUsd)).toFixed(2).replace(/\\B(?=(\\d{3})+(?!\\d))/g, ',');\n"
            "    var pkNoTx = !!st.noTx;\n"
            "    // A long amount gets a smaller size so that it stays inside its pill (109px for the number; a Bitcoin amount has eight decimals).\n"
            "    var pkFit = function (v) { return v.length > 12 ? '15px' : (v.length > 10 ? '17px' : '20px'); };\n", 'Home: locals')
    t = rep(t, "      firstName: firstName, lastName: lastName, greetName: greet, initials: initials(greet),\n",
            "      firstName: firstName, lastName: lastName, greetName: greet, initials: initials(greet),\n"
            "      // Post-KYC Home (draft). Greeting: the first name (Personal) or the business name on up to two lines (Business).\n"
            "      headName: biz ? greet : greet.split(/\\s+/)[0],\n"
            "      total: pkTotal, totalSize: pkTotal.length > 11 ? '30px' : (pkTotal.length > 9 ? '34px' : '40px'),\n"
            "      usdNum: pkUsd.replace('$', ''), btcUsdNum: pkBtcUsd.replace('$', ''), usdSize: pkFit(pkUsd.replace('$', '')), btcSize: pkFit(btc),\n"
            "      here: here, balPad: here ? '20px' : '12px',\n"
            "      // Test pills: TEST STATES opens this screen's own test controls as one column; closed when the screen opens.\n"
            "      statesOpen: !!st.statesOpen, statesDisplay: st.statesOpen ? 'flex' : 'none',\n"
            "      statesLabel: (lang === 'es' ? 'ESTADOS DE PRUEBA' : 'TEST STATES') + (st.statesOpen ? ' ▴' : ' ▾'),\n"
            "      toggleStates: function () { self.setState({ statesOpen: !st.statesOpen }); },\n"
            "      // ROWS pill: the sample transactions, or an account with none yet.\n"
            "      hasTx: !pkNoTx, noTx: pkNoTx,\n"
            "      txLabel: (lang === 'es' ? 'FILAS: ' : 'ROWS: ') + (pkNoTx ? '0' : '4'),\n"
            "      toggleTx: function () { self.setState({ noTx: !pkNoTx }); },\n"
            "      // Refresh (post-KYC build 18; Jeff, Dec 30: “on the transaction refresh tap we should have that animation spin as a loader”): the icon is the\n"
            "      // loader and turns while the list reloads. Nothing reloads here, so it turns one and a half times (1.5 s) and comes to rest: the drawing looks\n"
            "      // the same after half a turn. The state is cleared a moment after the animation has ended, so the icon never jumps.\n"
            "      refreshing: !!st.refreshing, refreshAnim: st.refreshing ? 'chivoSpin 1s linear 1.5' : 'none',\n"
            "      tapRefresh: function () { self.pkRefresh(); },\n"
            "      // The profile circle: the profile photo once one is set on Profile (the flow player holds it), the initials until then.\n"
            "      hasPhoto: this.props.photo === 'on', noPhoto: this.props.photo !== 'on',\n", 'Home: values')
    t = rep(t, '"displayName":{"editor":null},"profile":{"editor":null},', '"displayName":{"editor":null},"photo":{"editor":null},"profile":{"editor":null},"receive":{"editor":null},', 'Home: photo and receive props')
    # Post-KYC build 17: Receive opens Receive Bitcoin (the flow player's handler, prop receive), at once or, when the notification step is due,
    # once that step is answered (the master's rule: Allow, Don't Allow and Not Now all go on to Send or Receive). Send was a placeholder until
    # post-KYC build 26, which draws it (pk/send_board.py: home adds its handler).
    t = rep(t, "      tapMoney: function () { if (here && notif === 'ask' && !st.asked) self.setState({ notifOpen: true }); },\n",
            "      // Post-KYC build 17: Receive goes on to Receive Bitcoin, at once or after the notification step. Since build 26 Send has its own handler too (pk/send_board.py: home),\n"
            "      // and the master's shared one, tapMoney, is gone: nothing uses it.\n"
            "      tapReceive: function () { if (!here) return; if (notif === 'ask' && !st.asked) self.setState({ notifOpen: true, pkAfter: 'receive' }); else self.pkReceive(); },\n", 'Home: Receive')
    t = rep(t, "      notifClose: function () { self.setState({ notifOpen: false, asked: true }); self.tellAsked(true); },\n", "      notifClose: function () { self.setState({ notifOpen: false, asked: true }); self.tellAsked(true); self.pkAfter(); },\n", 'Home: after Not Now')
    t = rep(t, "      osAllow: function () { self.setNotif('granted', { osOpen: false, asked: true }); },\n", "      osAllow: function () { self.setNotif('granted', { osOpen: false, asked: true }); self.pkAfter(); },\n", 'Home: after Allow')
    t = rep(t, "      osDeny: function () { self.setNotif('denied', { osOpen: false, asked: true }); }\n", "      osDeny: function () { self.setNotif('denied', { osOpen: false, asked: true }); self.pkAfter(); }\n", 'Home: after Don’t Allow')
    t = rep(t, '  componentDidMount() { this.report(); }\n',
            '  // Post-KYC build 17: what the notification step was opened for goes on once the step is answered. Receive → Receive Bitcoin (prop receive).\n'
            '  pkReceive() { if (typeof this.props.receive === \'function\') this.props.receive(); }\n'
            '  pkAfter() { var a = this.state && this.state.pkAfter; if (a) this.setState({ pkAfter: null }); if (a === \'receive\') this.pkReceive(); }\n'
            '  // Post-KYC build 18: Refresh. One tap starts it; a tap while it turns does nothing. The app turns the icon until the answer arrives.\n'
            '  pkRefresh() { var self = this; if ((this.state || {}).refreshing) return; this.setState({ refreshing: true }); this.refreshTimer = setTimeout(function () { self.refreshTimer = null; self.setState({ refreshing: false }); }, 1600); }\n'
            '  componentWillUnmount() { if (this.refreshTimer) { clearTimeout(this.refreshTimer); this.refreshTimer = null; } }\n'
            '  componentDidMount() { this.report(); }\n', 'Home: methods')
    # The list (Jeff, Dec 30): a Bitcoin row leads with the Bitcoin amount and carries its dollar value under it, as the balance card does
    # ("agreed make the change"; builds 1 to 15 had the frame's order, dollars first), and no figure carries a USD tag: "$" means dollars and
    # "BTC" marks Bitcoin ("Agreed"). The sign is on the amount that moved. Since post-KYC build 25 the rows are the newest four of the sample
    # transactions that History lists (pk/history_board.py: TXS, pkTxRow), each row is a button that opens its transaction, and View All opens
    # History; builds 16 to 24 wrote the four rows out here.
    t = HB.home(t, rep)
    # Post-KYC build 26: Send opens the board Send, and the balances follow what was sent in the session.
    t = SB.home(t, rep)
    # Post-KYC build 28: the Convert tab opens the board Convert.
    t = CB.home(t, rep)

    # DEV notes.
    t = rep(t, "      { k: L('Rule', 'Regla'), v: L('Placeholder of the app’s home screen.",
            "      { k: L('Draft', 'Borrador'), v: L('" + DRAFT_EN + "', '" + DRAFT_ES + "') },\n"
            "      { k: L('Amounts and name', 'Montos y nombre'), v: L('" + AMOUNTS_EN + "', '" + AMOUNTS_ES + "') },\n"
            "      { k: L('Refresh', 'Actualizar'), v: L('" + REFRESH_EN + "', '" + REFRESH_ES + "') },\n"
            "      { k: L('Rule', 'Regla'), v: L('Placeholder of the app’s home screen.", 'Home: DEV draft row')
    t = rep(t, "The label under the greeting names the open account; no switching inside the app. Greeting: the person’s name (Personal) or the company name (Business)",
            "The line under the greeting names the open account; no switching inside the app. Greeting: one line, the first name (Personal) or the company name on up to two lines (Business)", 'Home: DEV account en')
    t = rep(t, "La etiqueta bajo el saludo nombra la cuenta abierta; no se cambia de cuenta dentro de la app. Saludo: nombre de la persona (Personal) o del negocio (Negocio)",
            "La línea bajo el saludo nombra la cuenta abierta; no se cambia de cuenta dentro de la app. Saludo: una línea, el nombre de pila (Personal) o el nombre del negocio en hasta dos líneas (Negocio)", 'Home: DEV account es')
    t = rep(t, "Outside El Salvador the greeting, name and USD balance stay readable and nothing else responds. A message links to ChivoWallet.com/abroad",
            "Outside El Salvador the greeting, the name, the total and both balances stay readable, the Bitcoin balance too, and nothing else responds. Receive and Send are not drawn. The message takes the place of the transactions and ends with the Chivo Support numbers, the only thing there that responds", 'Home: DEV region en')
    t = rep(t, "Fuera de El Salvador el saludo, el nombre y el saldo en USD siguen legibles y nada más responde. Un mensaje enlaza a ChivoWallet.com/abroad",
            "Fuera de El Salvador el saludo, el nombre, el total y los dos saldos siguen legibles, también el de Bitcoin, y nada más responde. Recibir y Enviar no se dibujan. El mensaje ocupa el lugar de las transacciones y termina con los números de Soporte Chivo, lo único que responde ahí", 'Home: DEV region es')
    t = rep(t, " Compliance approves the list of supported regions. Not decided: what the abroad page says'", " Compliance approves the list of supported regions'", 'Home: DEV should en')
    t = rep(t, " Cumplimiento aprueba la lista de regiones admitidas. Sin decidir: qué dice la página para el exterior'", " Cumplimiento aprueba la lista de regiones admitidas'", 'Home: DEV should es')
    t = rep(t, "Not decided: what other screens show abroad; whether the abroad link opens in the app or the system browser'", "Not decided: what other screens show abroad'", 'Home: DEV not built en')
    t = rep(t, "Sin decidir: qué muestran las demás pantallas en el exterior; si el enlace del exterior abre en la app o en el navegador del sistema'", "Sin decidir: qué muestran las demás pantallas en el exterior'", 'Home: DEV not built es')
    t = rep(t, "Profile tab → Profile · Profile.dc.html\\nSend or Receive → the notification screen when it is due (row Notifications). Otherwise nothing happens in the prototype: they are the existing wallet’s functions",
            "Profile tab or the profile circle → Profile · Profile.dc.html\\nReceive → Receive Bitcoin · Profile.dc.html (page receive; a first draft), after the notification screen when that is due (row Notifications). That Receive opens this screen is an assumption: no capture shows it\\nSend → Choose an Option · Send.dc.html (a first draft), after the notification screen when that is due\\nRefresh → the list reloads and the icon turns meanwhile (row Refresh)\\nView All → History · History.dc.html (a first draft)\\nA row of Transactions → that transaction · History.dc.html (page tx; a first draft)\\nConvert tab → Convert · Convert.dc.html (a first draft)\\nThe scan button → nothing happens yet (row Not built)", 'Home: DEV next en')
    t = rep(t, "Pestaña Perfil → Perfil · Profile.dc.html\\nEnviar o Recibir → la pantalla de notificaciones cuando corresponde (fila Notificaciones). Si no, no pasa nada en el prototipo: son funciones de la billetera existente",
            "Pestaña Perfil o el círculo de perfil → Perfil · Profile.dc.html\\nRecibir → Recibir Bitcoin · Profile.dc.html (página receive; un primer borrador), después de la pantalla de notificaciones cuando corresponde (fila Notificaciones). Que Recibir abra esta pantalla es una suposición: ninguna captura lo muestra\\nEnviar → Elige una opción · Send.dc.html (un primer borrador), después de la pantalla de notificaciones cuando corresponde\\nActualizar → la lista se recarga y el ícono gira mientras tanto (fila Actualizar)\\nVer todas → Historial · History.dc.html (un primer borrador)\\nUna fila de Transacciones → esa transacción · History.dc.html (página tx; un primer borrador)\\nPestaña Convertir → Convertir · Convert.dc.html (un primer borrador)\\nEl botón de escanear → todavía no pasa nada (fila No construido)", 'Home: DEV next es')
    t = rep(t, "Send and Receive are the existing wallet’s and are not part of this prototype, so here every answer returns to Home", "Here every answer goes on to what was tapped: Receive Bitcoin after Receive, Send after Send", 'Home: DEV notifications en')
    t = rep(t, "Enviar y Recibir son de la billetera existente y no son parte de este prototipo, así que aquí toda respuesta vuelve a Inicio", "Aquí toda respuesta sigue a lo que se tocó: Recibir Bitcoin después de Recibir, Enviar después de Enviar", 'Home: DEV notifications es')
    t = rep(t, "Send, Receive and Convert are the existing wallet’s functions and are not rebuilt. This work touches them only through the notification step and the region rule", "Send, Receive and Convert are the existing wallet’s functions. Drawn so far, as first drafts: Receive Bitcoin (JUMP M1); Send, in dollars and in Bitcoin, to a contact, a DUI or a phone number, and Bitcoin to an address or by Lightning (M2, M5 to M9, M11, M12); History and an opened transaction (M3, M4); the notice after a send (M10); Convert, dollars to Bitcoin and Bitcoin to dollars (M13 to M16)\\nCaptured on Dec 30 and not drawn yet: Bank Withdrawal\\nNot captured, so not drawn and not simulated: what the scan button opens; what Receive opens; what Refresh reloads besides the list, and what it shows when it fails", 'Home: DEV not built en')
    t = rep(t, "Enviar, Recibir y Convertir son funciones de la billetera existente y no se reconstruyen. Este trabajo solo las toca por el paso de notificaciones y la regla de región", "Enviar, Recibir y Convertir son funciones de la billetera existente. Dibujados hasta ahora, como primeros borradores: Recibir Bitcoin (IR A M1); Enviar, en dólares y en Bitcoin, a un contacto, un DUI o un número de celular, y Bitcoin a una dirección o por Lightning (M2, M5 a M9, M11, M12); Historial y una transacción abierta (M3, M4); el aviso después de un envío (M10); Convertir, de dólares a Bitcoin y de Bitcoin a dólares (M13 a M16)\\nCapturado el 30 de diciembre y todavía sin dibujar: Retiro bancario\\nSin capturas, así que no se dibuja ni se simula: qué abre el botón de escanear; qué abre Recibir; qué recarga Actualizar además de la lista y qué muestra cuando falla", 'Home: DEV not built es')
    t = rep(t, "Live in the prototype: the Confirm your email nudge, the Profile tab, and the notification step on Send and Receive'", "Live in the prototype: the Confirm your email nudge, the Profile tab, the notification step on Send and Receive, Receive, which opens Receive Bitcoin, Send, which opens Send, Refresh, whose icon turns as the loader, View All, which opens History, the rows of Transactions, each of which opens its transaction, and the Convert tab, which opens Convert'", 'Home: DEV rule en')
    t = rep(t, "En el prototipo funcionan: el aviso Confirma tu correo, la pestaña Perfil y el paso de notificaciones en Enviar y Recibir'", "En el prototipo funcionan: el aviso Confirma tu correo, la pestaña Perfil, el paso de notificaciones en Enviar y Recibir, Recibir, que abre Recibir Bitcoin, Enviar, que abre Enviar, Actualizar, cuyo ícono gira como indicador de carga, Ver todas, que abre Historial, las filas de Transacciones, que abren cada una su transacción, y la pestaña Convertir, que abre Convertir'", 'Home: DEV rule es')
    # The reminder's sentence is left as the master has it (post-KYC build 12 tried the break points of the page Email Address here and took them
    # out again): an address of up to about 50 characters moves to the second line whole, which reads better than a break at a dot; a longer one
    # still breaks inside a word. To fix that case the address needs a box of its own in the sentence (an inline block that wraps inside only
    # when it is wider than the line), not break points.
    # The tray "Turn On Notifications" lost its handle with master build 869 (it was this file's own pass in post-KYC builds 6 and 7).
    t = rep(t, "Continue goes to the phone's own prompt; Not now closes it. -->",
            "Continue goes to the phone's own prompt; Not now or a tap outside closes it. No handle: a tray is not dragged. -->", 'Home: tray comment')
    return tray_pk(t, 'Home')

# ---- Profile: the floating tab bar, and the panel ends above it ----------------------------------------------------
def profile_pk(t):
    t = rep(t, 'top: 144px; left: 0; right: 0; bottom: 70px; background: #FFFFFF; border-radius: 30px 30px 0 0; box-sizing: border-box;',
            'top: 144px; left: 0; right: 0; bottom: 95px; background: #FFFFFF; border-radius: 30px 30px 12px 12px; box-shadow: 0 1px 1px rgba(27,39,87,0.25); box-sizing: border-box;', 'Profile: panel')
    # The email field (Jeff, Dec 29: "this field does not look active and doesnt follow the design patterns of other active file.ds"): when the
    # edit card opens the field takes the cursor, so it shows the gold ring of every active field, as the phone number field does; empty, it
    # shows the example address of the registration's email field.
    t = rep(t, '  componentDidMount() { this.report(); }\n  componentDidUpdate() { this.report(); }\n',
            '  // The email field takes the cursor when the edit card opens (once per opening).\n'
            '  focusEdit() { var on = this.editing(); if (on && !this._wasEditing) setTimeout(function () { if (typeof document === \'undefined\') return; var el = document.getElementById(\'pemail\'); if (el) el.focus(); }, 0); this._wasEditing = on; }\n'
            '  componentDidMount() { this.report(); this.focusEdit(); }\n  componentDidUpdate() { this.report(); this.focusEdit(); }\n', 'Profile: focus')
    t = rep(t, 'spellCheck="false" value="{{draft}}" onChange="{{onDraft}}"', 'spellCheck="false" placeholder="{{t.emailPh}}" value="{{draft}}" onChange="{{onDraft}}"', 'Profile: placeholder')
    t = rep(t, "editTitle: 'Email address', ", "editTitle: 'Email address', emailPh: 'name@example.com', ", 'Profile: STR en')
    t = rep(t, "editTitle: 'Correo electrónico', ", "editTitle: 'Correo electrónico', emailPh: 'nombre@ejemplo.com', ", 'Profile: STR es')
    a0 = t.index('<!-- Tab bar as on Home; Profile is current. Home returns to Home; Convert does nothing. -->')
    a1 = t.index('</nav>', a0) + len('</nav>')
    t = t[:a0] + tabbar('profile', 'back', None, '', 'openConvert') + t[a1:]
    notes.append('Profile: tab bar replaced')
    t = rep(t, "      { k: L('Rule', 'Regla'), v: L('The account’s email: view, add, change.",
            "      { k: L('Draft', 'Borrador'), v: L('POST-KYC DRAFT (post-KYC build %d): Profile and every page under it are drawn here in the 4.0 patterns from the app’s own screens (rows Section, Section rules and Section: not captured). The layout is Jeff’s choice of Dec 30 (white cards as on Home, the email on a page of its own, plain rows); the pages have not been reviewed one by one', "
            "'BORRADOR POST-KYC (compilación post-KYC %d): Perfil y todas las páginas bajo él se dibujan aquí en los patrones 4.0 a partir de las pantallas de la app (filas Sección, Reglas de la sección y Sección: sin capturas). El diseño es la elección de Jeff del 30 de diciembre (tarjetas blancas como en Inicio, el correo en su propia página, filas simples); las páginas no se han revisado una por una') },\n"
            "      { k: L('Rule', 'Regla'), v: L('The account’s email: view, add, change." % (PK_BUILD, PK_BUILD), 'Profile: DEV draft row')
    # The notes that the section makes untrue.
    t = rep(t, "Every other Profile row is out of scope for the first release. The phone number row is read-only; a number is changed with the Change phone flow, from Log in\\nIn scope for the first release, not shown here: the switch that turns biometric login on and off (see the Biometric offer). Its design is handled separately, with the post-KYC prototype",
            "The phone number is read-only; a number is changed with Change Number in Settings, which opens the flow of that name at its identity check\\nSend, Receive and Convert, and what the row Section: not captured lists", 'Profile: DEV not built en')
    t = rep(t, "Las demás filas de Perfil quedan fuera del primer lanzamiento. La fila del número de celular es de solo lectura; un número se cambia con el flujo Cambio de número, desde Iniciar sesión\\nEn alcance para el primer lanzamiento, no se muestra aquí: el interruptor que activa y desactiva el inicio con biometría (ver la Oferta de biometría). Su diseño se maneja aparte, con el prototipo posterior al KYC",
            "El número de celular es de solo lectura; un número se cambia con Cambiar número en Configuración, que abre el flujo Cambia tu número en su verificación de identidad\\nEnviar, Recibir y Convertir, y lo que lista la fila Sección: sin capturas", 'Profile: DEV not built es')
    t = rep(t, "Only the email card, the Home tab and Log out work; the other rows are placeholders. -->", "Since post-KYC build 10 the app's Profile menu and the pages under it are layers of this board, and since build 11 the email card is on one of them, Email Address (pk/profile_pages.py). -->", 'Profile: top comment')
    # The two legal rows of More Information open the pages the master links to: stop if the master no longer links to them (post-KYC build 20).
    for b in ('PrivacyRegister', 'PrivacyLogin', 'AbroadWeb'):
        src = open(B.OUT + '/%s.dc.html' % b, encoding='utf-8').read()
        for u in (PP.PRIVACY_URL, PP.TERMS_URL):
            if src.count('href="%s"' % u) != 1: raise SystemExit('postkyc: %s no longer links to %s' % (b, u))
    t = PP.apply(t, rep, support_rows(), open(B.OUT + '/BiometricOffer.dc.html', encoding='utf-8').read(), svg('coin_btc', 'cq', '; width: 36px; height: 36.9px'), PK_BUILD)
    # Post-KYC build 28: the Convert tab opens the board Convert (after PP.apply, which writes the board's props and its last values).
    return CB.profile(t, rep)

# ---- Main: opens on Home, the row of five at the top on Home, the standalone's label and change log ---------------------
# The standalone's own change-log entries, newest first; the master's log follows them.
PK_LOG = [
    ('POST-KYC 28 · ' + PK_STAMP + ' · CONVERT, A FIRST DRAFT, FROM THE TAB TO REQUEST RECEIVED (Jeff, Dec 31: “We now have many more screen shots for the post KYC flows. Can you please carefully analyze them and then begins to add them into our post KYC prorotype?”). The fourth batch from the app’s captures of Dec 30, on a board of its own. The Convert tab, between Home and Profile, now opens Convert: the notice that 3 minutes must pass between two conversions and that the final price may vary, the balance that can be converted, the amount, which is typed, what it buys, and the price. The round button between the two turns them round, so the same screen converts dollars to Bitcoin and Bitcoin to dollars. Continue opens Confirm Conversion, with the two amounts and the sentence about the quote; Confirm opens the PIN, the master’s screen with one more purpose; a correct PIN opens Request Received. View History then shows the notice Review Previous Operation, which names the conversion, and both balances on Home have changed. History lists the conversion as the app lists one today, in one row named by the currency that was given: “Conversion · Dollars” with a plus although the dollars left, “Conversion · Bitcoin” with a minus. That is finding 1 of the board (High) and is Jeff’s to decide; it is drawn as it is so that the decision is made on what the app does. JUMP M13 to M16 open the four screens. The app is drawn as it works today; Claude’s calls are in the DEV row Draft of each screen: the tab’s screen has no back arrow, as Profile has none (the app draws one); the conversion goes on at the sixth digit of the PIN, as on every PIN screen of 4.0 (the app has a Confirm button under its keypad); amounts read “$2.00” and Bitcoin has eight decimals (the app: “2.00 USD” and up to twenty decimals). Not captured: a conversion asked for sooner than 3 minutes after the one before, an amount above the balance, a quote that expired, every error, and the opened conversion of Bitcoin to dollars, which is drawn as the mirror of the captured one. First drafts, not reviewed.',
     'POST-KYC 28 · ' + PK_STAMP + ' · CONVERTIR, UN PRIMER BORRADOR, DE LA PESTAÑA A SOLICITUD RECIBIDA (Jeff, 31 dic: “We now have many more screen shots for the post KYC flows. Can you please carefully analyze them and then begins to add them into our post KYC prorotype?”). El cuarto lote de las capturas de la app del 30 de diciembre, en un tablero propio. La pestaña Convertir, entre Inicio y Perfil, ahora abre Convertir: el aviso de que deben pasar 3 minutos entre dos conversiones y de que el precio final puede variar, el saldo que se puede convertir, el monto, que se escribe, lo que compra, y el precio. El botón redondo entre los dos los invierte, así que la misma pantalla convierte dólares a Bitcoin y Bitcoin a dólares. Continuar abre Confirmar conversión, con los dos montos y la oración sobre la cotización; Confirmar abre el PIN, la pantalla del maestro con un propósito más; un PIN correcto abre Solicitud recibida. Ver historial muestra entonces el aviso Revisa la operación anterior, que nombra la conversión, y los dos saldos de Inicio han cambiado. Historial lista la conversión como la app lista una hoy, en una fila nombrada por la moneda que se entregó: “Conversión · Dólares” con un signo más aunque los dólares salieron, “Conversión · Bitcoin” con un signo menos. Es el hallazgo 1 del tablero (alto) y le toca decidir a Jeff; se dibuja como es para que la decisión se tome sobre lo que la app hace. IR A M13 a M16 abren las cuatro pantallas. La app se dibuja como funciona hoy; las decisiones de Claude están en la fila Borrador de DEV de cada pantalla: la pantalla de la pestaña no tiene flecha de regreso, como Perfil no la tiene (la app dibuja una); la conversión sale al sexto dígito del PIN, como en toda pantalla de PIN de 4.0 (la app tiene un botón Confirm bajo su teclado); los montos dicen “$2.00” y el Bitcoin tiene ocho decimales (la app: “2.00 USD” y hasta veinte decimales). Sin capturas: una conversión pedida antes de 3 minutos de la anterior, un monto mayor que el saldo, una cotización vencida, todo error, y la conversión de Bitcoin a dólares abierta, que se dibuja como el espejo de la capturada. Primeros borradores, sin revisar.'),
    ('POST-KYC 27 · Dec 31, 2026 · 10:41 AM PT · 18:41 GMT · BITCOIN SENT TO AN ADDRESS OR BY LIGHTNING, FIRST DRAFTS (Jeff, Dec 31: “We now have many more screen shots for the post KYC flows. Can you please carefully analyze them and then begins to add them into our post KYC prorotype?”). The third batch from the app’s captures of Dec 30, on the board Send. When Bitcoin is sent, Send to also lists Bitcoin, an address, and Lightning, an invoice; either is put into a field of several lines, and Next comes on. An address goes on to the amount like every other send. An invoice says its own amount, so it goes straight to Confirm Send. Then the PIN, Request Received and the notice on History, as before. Afterwards the two differ, as they do in the app: Bitcoin sent to the address is a transfer to a Chivo user, because the one address that was captured belonged to one; Bitcoin sent by Lightning is a Withdrawal that stays Pending, and its details carry the invoice as To and as Destination address, the app’s own name of the route as Bank / provider, and the button Refresh Withdrawal Details. The sample has one such payment, the eleventh transaction, after Load More. JUMP M11 and M12 open Confirm Send for an address and for an invoice. A test pill on the screen that asks who gets it, FILL: VALID, writes a sample into the field; the sample address and the sample invoice are made up and no wallet takes them. The app is drawn as it works today; Claude’s calls are in the DEV row Draft of each screen. Not captured: an address outside Chivo, an invoice with no amount, and every error. First drafts, not reviewed.',
     'POST-KYC 27 · Dec 31, 2026 · 10:41 AM PT · 18:41 GMT · BITCOIN ENVIADO A UNA DIRECCIÓN O POR LIGHTNING, PRIMEROS BORRADORES (Jeff, 31 dic: “We now have many more screen shots for the post KYC flows. Can you please carefully analyze them and then begins to add them into our post KYC prorotype?”). El tercer grupo a partir de las capturas de la app del 30 de diciembre, en el tablero Send. Cuando se envía Bitcoin, Enviar a también lista Bitcoin, una dirección, y Lightning, una factura; cualquiera de las dos se pone en un campo de varias líneas, y Siguiente se enciende. Una dirección sigue al monto como todo otro envío. Una factura dice su propio monto, así que va directo a Confirmar envío. Luego el PIN, Solicitud recibida y el aviso en Historial, como antes. Después las dos difieren, como en la app: Bitcoin enviado a la dirección es una transferencia a un usuario Chivo, porque la única dirección capturada era de uno; Bitcoin enviado por Lightning es un Retiro que queda Pendiente, y sus detalles llevan la factura como Para y como Dirección de destino, el nombre propio de la app para la ruta como Banco / proveedor, y el botón Actualizar detalles del retiro. La muestra tiene un pago así, la undécima transacción, después de Cargar más. IR A M11 y M12 abren Confirmar envío para una dirección y para una factura. Una píldora de prueba en la pantalla que pregunta quién lo recibe, LLENAR: VÁLIDO, escribe una muestra en el campo; la dirección y la factura de muestra son inventadas y ninguna billetera las acepta. La app se dibuja como funciona hoy; las decisiones de Claude están en la fila DEV Borrador de cada pantalla. Sin capturas: una dirección fuera de Chivo, una factura sin monto, y todo error. Primeros borradores, sin revisar.'),
    ('POST-KYC 26 · Dec 31, 2026 · 9:47 AM PT · 17:47 GMT · SEND, A FIRST DRAFT, FROM HOME TO REQUEST RECEIVED (Jeff, Dec 31: “We now have many more screen shots for the post KYC flows. Can you please carefully analyze them and then begins to add them into our post KYC prorotype?”). The second batch from the app’s captures of Dec 30. Send on Home opens Choose an Option, dollars or Bitcoin; then who gets it, a DUI or a phone number that is typed or a saved contact from a tray; the amount, on the keypad; Confirm Send, with a note; the PIN, on the master’s PIN screen; and Request Received. View History then shows the app’s notice, Review Previous Operation, on top of History until it is dismissed, and the send is a new row on Home and in History, with the balance lower by the amount. The flow is a board of its own, Send; its JUMP rows are M2 and M5 to M9, and M10 is History with the notice. Send Dollars, the amount page that build 17 drew on the Profile board, lives on the new board: a saved contact of Chivo Contacts opens it there. The app is drawn as it works today, in the 4.0 patterns; Claude’s calls are in the DEV row Draft of each screen. Not drawn yet: Bitcoin sent to an address or by Lightning, which come next. Not captured, so they do nothing: the scan button, send by NIT and by passport, and every error. First drafts, not reviewed.',
     'POST-KYC 26 · Dec 31, 2026 · 9:47 AM PT · 17:47 GMT · ENVIAR, UN PRIMER BORRADOR, DE INICIO A SOLICITUD RECIBIDA (Jeff, 31 dic: “We now have many more screen shots for the post KYC flows. Can you please carefully analyze them and then begins to add them into our post KYC prorotype?”). El segundo grupo a partir de las capturas de la app del 30 de diciembre. Enviar en Inicio abre Elige una opción, dólares o Bitcoin; luego quién lo recibe, un DUI o un número de celular que se escribe o un contacto guardado de una bandeja; el monto, en el teclado; Confirmar envío, con una nota; el PIN, en la pantalla del PIN del maestro; y Solicitud recibida. Ver historial muestra entonces el aviso de la app, Revisa la operación anterior, arriba de Historial hasta que se descarta, y el envío es una fila nueva en Inicio y en Historial, con el saldo reducido en el monto. El flujo es un tablero propio, Send; sus filas de IR A son M2 y M5 a M9, y M10 es Historial con el aviso. Enviar dólares, la página del monto que la compilación 17 dibujó en el tablero Profile, vive en el tablero nuevo: un contacto guardado de Contactos Chivo la abre ahí. La app se dibuja como funciona hoy, en los patrones 4.0; las decisiones de Claude están en la fila DEV Borrador de cada pantalla. Todavía sin dibujar: Bitcoin enviado a una dirección o por Lightning, que siguen. Sin capturas, así que no hacen nada: el botón de escanear, enviar por NIT y por pasaporte, y todo error. Primeros borradores, sin revisar.'),
    ('POST-KYC 25 · Dec 31, 2026 · 8:53 AM PT · 16:53 GMT · HISTORY AND AN OPENED TRANSACTION, FIRST DRAFTS (Jeff, Dec 31: “We now have many more screen shots for the post KYC flows. Can you please carefully analyze them and then begins to add them into our post KYC prorotype?”). The first two screens drawn from the app’s captures of Dec 30. On Home, View All opens History: the transactions under the date of their day, a filter (All, Dollars, Bitcoin), a line that says the list is being refreshed when the screen opens, and Load More at the end. A row, on Home and in History, opens its transaction: who or which account the money left and which it reached, then the details as the app lists them; a bank withdrawal ends with Refresh Withdrawal Details. The two screens are a board of their own, History, and the JUMP rows M3 and M4. They are drawn in the 4.0 patterns, with Home’s row and Home’s rule for amounts; the transactions are made up. What is Claude’s call and what was not captured is named in the DEV rows of the two screens. Send, Convert and Bank Withdrawal follow.',
     'POST-KYC 25 · Dec 31, 2026 · 8:53 AM PT · 16:53 GMT · HISTORIAL Y UNA TRANSACCIÓN ABIERTA, PRIMEROS BORRADORES (Jeff, 31 dic: “We now have many more screen shots for the post KYC flows. Can you please carefully analyze them and then begins to add them into our post KYC prorotype?”). Las dos primeras pantallas dibujadas a partir de las capturas de la app del 30 de diciembre. En Inicio, Ver todas abre Historial: las transacciones bajo la fecha de su día, un filtro (Todas, Dólares, Bitcoin), una línea que dice que la lista se está actualizando al abrirse la pantalla, y Cargar más al final. Una fila, en Inicio y en Historial, abre su transacción: quién o qué cuenta entregó el dinero y quién o cuál lo recibió, y luego los detalles como los lista la app; un retiro bancario termina con Actualizar detalles del retiro. Las dos pantallas son un tablero propio, History, y las filas M3 y M4 de IR A. Están dibujadas en los patrones 4.0, con la fila de Inicio y la regla de Inicio para los montos; las transacciones son inventadas. Lo que es decisión de Claude y lo que no se capturó se nombra en las filas DEV de las dos pantallas. Siguen Enviar, Convertir y Retiro bancario.'),
    ('POST-KYC 24 · Dec 31, 2026 · 7:50 AM PT · 15:50 GMT · HOME WITH NO TRANSACTIONS HAS THE MAQUILISHUAT, SETTINGS THE NATIONAL PALACE (Jeff, Dec 31). The two drawings changed places. On Home, while the account has no transactions, the drawing is the Maquilishuat, the national tree with its pink blossom (“for no transactions lets swap out the tree”); the National Palace, which stood there, is on Settings, under its five rows. The reason is master build 876, which put the National Palace on Politically Exposed Person: a new user would have seen it there and again on Home minutes later. After log in no drawing shows twice. Nothing else changes.',
     'POST-KYC 24 · Dec 31, 2026 · 7:50 AM PT · 15:50 GMT · INICIO SIN TRANSACCIONES TIENE EL MAQUILISHUAT, CONFIGURACIÓN EL PALACIO NACIONAL (Jeff, 31 dic). Las dos ilustraciones cambiaron de lugar. En Inicio, mientras la cuenta no tiene transacciones, la ilustración es el maquilishuat, el árbol nacional con su flor rosada (“for no transactions lets swap out the tree”); el Palacio Nacional, que estaba ahí, queda en Configuración, bajo sus cinco filas. El motivo es la compilación 876 del maestro, que puso el Palacio Nacional en Persona expuesta políticamente: un usuario nuevo lo habría visto ahí y otra vez en Inicio minutos después. Después de iniciar sesión ninguna ilustración se repite. Nada más cambia.'),
    ('POST-KYC 23 · Dec 30, 2026 · 2:21 PM PT · 22:21 GMT · EMAIL ADDRESS HAS THE TOROGOZ, MORE INFORMATION THE PALM (Jeff, Dec 30). The two drawings are where the first proposal had them: the torogoz on Email Address, while the address is shown and not while it is edited, and the palm on More Information, under its five rows (“Ok leave the bird”). Builds 21 and 22 had the palm on Email Address and no drawing on More Information. The torogoz is also the drawing of Submitting Your Registration (R20); after log in no drawing shows twice. Nothing else changes.',
     'POST-KYC 23 · Dec 30, 2026 · 2:21 PM PT · 22:21 GMT · CORREO ELECTRÓNICO TIENE AL TOROGOZ, MÁS INFORMACIÓN LA PALMERA (Jeff, 30 dic). Las dos ilustraciones quedan donde las tenía la primera propuesta: el torogoz en Correo electrónico, mientras se muestra la dirección y no mientras se edita, y la palmera en Más información, bajo sus cinco filas (“Ok leave the bird”). Las compilaciones 21 y 22 tenían la palmera en Correo electrónico y ninguna ilustración en Más información. El torogoz es también la ilustración de Enviando tu registro (R20); después de iniciar sesión ninguna ilustración se repite. Nada más cambia.'),
    ('POST-KYC 22 · Dec 30, 2026 · 2:04 PM PT · 22:04 GMT · SETTINGS: THE MAQUILISHUAT WITH ITS PINK BLOSSOM (Jeff, Dec 30). The tree on Settings is the drawing with the pink blossom, which replaced the white one as N117 on the illustration sheet this afternoon (“lets update it everywhere including the master prototype and the POST KYC porotype where it appears”). Build 21 had placed the white tree. Nothing else changes.',
     'POST-KYC 22 · Dec 30, 2026 · 2:04 PM PT · 22:04 GMT · CONFIGURACIÓN: EL MAQUILISHUAT CON SU FLOR ROSADA (Jeff, 30 dic). El árbol de Configuración es el dibujo con la flor rosada, que esta tarde reemplazó al blanco como N117 en la hoja de ilustraciones (“lets update it everywhere including the master prototype and the POST KYC porotype where it appears”). La compilación 21 había colocado el árbol blanco. Nada más cambia.'),
    ('POST-KYC 21 · Dec 30, 2026 · 1:52 PM PT · 21:52 GMT · ROWS THAT LEAVE THE APP SAY SO, AUTOMATIC CONVERSION EXPLAINS EACH CHOICE, THE ATM STEPS IN TWO PLACES, AND THREE DRAWINGS (Jeff, Dec 30). A row that opens chivowallet.com shows the arrow leaving a box in place of the chevron, and a second line, “Opens chivowallet.com”: Top Up Your Chivo on Profile, Privacy Policy and Terms & Conditions on More Information (“lets go with A”). Automatic Conversion: one line on top says what the page is for, each choice says what it does on a second line, and the box under the choices is gone (“yes agree proposed”). What each choice converts is written from the app’s one sentence and is still to be confirmed. Withdraw Cash at an ATM: the five steps are rows under two headings, At the ATM and On your phone, and each step is shorter because the place is said once (“new wording”); the three steps of the tray Top Up at an ATM are rows of the same kind. One drawing to a page, none shown twice after log in: the Maquilishuat on Settings, the Izalco volcano on ATMs, the palm on Email Address, where it shows while the address is displayed and not while it is edited (“why not use the palm so we dont repeat the bird”). Automatic Conversion has no drawing (“ok dont use it”). More Information has none yet.',
     'POST-KYC 21 · Dec 30, 2026 · 1:52 PM PT · 21:52 GMT · LAS FILAS QUE SALEN DE LA APP LO DICEN, CONVERSIÓN AUTOMÁTICA EXPLICA CADA OPCIÓN, LOS PASOS DEL CAJERO EN DOS LUGARES, Y TRES ILUSTRACIONES (Jeff, 30 dic). Una fila que abre chivowallet.com muestra la flecha que sale de un cuadro en lugar de la flecha de avance, y una segunda línea, “Abre chivowallet.com”: Recarga tu Chivo en Perfil, Política de Privacidad y Términos y Condiciones en Más información (“lets go with A”). Conversión automática: una línea arriba dice para qué es la página, cada opción dice lo que hace en una segunda línea, y el cuadro bajo las opciones ya no está (“yes agree proposed”). Lo que convierte cada opción está escrito a partir de la única frase de la app y falta confirmarlo. Retira efectivo en un cajero: los cinco pasos son filas bajo dos encabezados, En el cajero y En tu teléfono, y cada paso es más corto porque el lugar se dice una sola vez (“new wording”); los tres pasos de la bandeja Recarga en un cajero son filas del mismo tipo. Una ilustración por página, ninguna repetida después de iniciar sesión: el maquilishuat en Configuración, el volcán de Izalco en Cajeros, la palmera en Correo electrónico, donde se muestra mientras se ve la dirección y no mientras se edita (“why not use the palm so we dont repeat the bird”). Conversión automática no tiene ilustración (“ok dont use it”). Más información aún no tiene.'),
    ('POST-KYC 20 · Dec 30, 2026 · 1:14 PM PT · 21:14 GMT · MORE INFORMATION: THE TWO LEGAL ROWS OPEN THEIR PAGES; SUPPORT HAS THE SURFER (Jeff, Dec 30). On More Information the rows Privacy Policy and Terms & Conditions open the pages that the registration’s privacy notice links to, chivowallet.com/politica-de-privacidad.html and chivowallet.com/terminos-y-condiciones.html (“you can add the links to T&C and Privacy Policy that the master prototype uses”). Its other three rows still do nothing: where they lead was not captured. Support shows the surfer, N3 on the illustration sheet, in the room under the three numbers (“let’s go ahead and add the surfing illustration here”).',
     'POST-KYC 20 · Dec 30, 2026 · 1:14 PM PT · 21:14 GMT · MÁS INFORMACIÓN: LAS DOS FILAS LEGALES ABREN SUS PÁGINAS; SOPORTE TIENE AL SURFISTA (Jeff, 30 dic). En Más información, las filas Política de Privacidad y Términos y Condiciones abren las páginas a las que enlaza el aviso de privacidad del registro, chivowallet.com/politica-de-privacidad.html y chivowallet.com/terminos-y-condiciones.html (“you can add the links to T&C and Privacy Policy that the master prototype uses”). Sus otras tres filas siguen sin hacer nada: no se capturó adónde llevan. Soporte muestra al surfista, N3 en la hoja de ilustraciones, en el espacio bajo los tres números (“let’s go ahead and add the surfing illustration here”).'),
    ('POST-KYC 19 · Dec 30, 2026 · 1:09 PM PT · 21:09 GMT · ATM: THE STEP NUMBERS CENTRED, AND NO “MORE INFORMATION” LINK (Jeff, Dec 30). In a numbered list of steps the number in its circle sits in the middle of its step’s text, however many lines the text takes (“the numbers and circles should be centered with the text to the right”); it was level with the first line. This is on Withdraw Cash at an ATM (A6) and in the tray Top Up at an ATM. The page ATMs (A5) no longer has the link More Information under its two rows (“lets remove more information from the atm page”). Other ways to set out the list were sent to Jeff as pictures; none of them is built.',
     'POST-KYC 19 · Dec 30, 2026 · 1:09 PM PT · 21:09 GMT · CAJERO: LOS NÚMEROS DE LOS PASOS CENTRADOS, Y SIN EL ENLACE “MÁS INFORMACIÓN” (Jeff, 30 dic). En una lista numerada de pasos, el número en su círculo va en el centro del texto de su paso, por muchas líneas que ocupe (“the numbers and circles should be centered with the text to the right”); antes iba a la altura de la primera línea. Esto vale en Retira efectivo en un cajero (A6) y en la bandeja Recarga en un cajero. La página Cajeros (A5) ya no tiene el enlace Más información bajo sus dos filas (“lets remove more information from the atm page”). Otras formas de presentar la lista se enviaron a Jeff como imágenes; ninguna está construida.'),
    ('POST-KYC 18 · Dec 30, 2026 · 12:34 PM PT · 20:34 GMT · REFRESH TURNS AS THE LOADER, THE NOTIFICATION TRAY SAYS WHAT TO TAP, AND PROFILE HAS NO TERMS LINK (Jeff, Dec 30). On Home a tap on Refresh, beside Transactions, turns its icon while the list reloads (“on the transaction refresh tap we should have that animation spin as a loader”): clockwise, one turn a second, and it comes to rest level; a tap while it turns does nothing. The icon’s two arrows now point clockwise, the way it turns. In the prototype nothing reloads: it turns one and a half times. The tray Turn On Notifications is two paragraphs, and the second reads “After you tap “Continue”, when your phone asks for permission, tap “Allow”.” It read “When your phone asks, tap Allow.” The sentence changes in the tray’s other two places as well, the ID check and the application under review; each place keeps its own first sentence. Its Spanish is a draft for the reviewers. Profile no longer has the link Terms & Conditions under Log Out (“we can remove T&C from profile since people already accepted it”); the terms stay a row of More Information, where they can still be read. DEV on Home has a row Refresh and names what Home does not simulate: View All, a transaction row, the scan button, the Convert tab.',
     'POST-KYC 18 · Dec 30, 2026 · 12:34 PM PT · 20:34 GMT · ACTUALIZAR GIRA COMO INDICADOR DE CARGA, LA BANDEJA DE NOTIFICACIONES DICE QUÉ TOCAR, Y PERFIL YA NO TIENE EL ENLACE DE TÉRMINOS (Jeff, 30 dic). En Inicio, un toque en Actualizar, junto a Transacciones, hace girar su ícono mientras la lista se recarga (“on the transaction refresh tap we should have that animation spin as a loader”): en el sentido del reloj, una vuelta por segundo, y queda derecho al detenerse; un toque mientras gira no hace nada. Las dos flechas del ícono ahora apuntan en el sentido del reloj, el del giro. En el prototipo no se recarga nada: da una vuelta y media. La bandeja Activa las notificaciones tiene dos párrafos, y el segundo dice “Después de tocar “Continuar”, cuando tu teléfono te pida permiso, toca “Permitir”.” Decía “Cuando tu teléfono pregunte, toca Permitir.” La oración cambia también en los otros dos lugares de la bandeja, la verificación de identidad y la solicitud en revisión; cada lugar conserva su primera oración. Su español es un borrador para el equipo revisor. Perfil ya no tiene el enlace Términos y Condiciones bajo Cerrar sesión (“we can remove T&C from profile since people already accepted it”); los términos siguen como una fila de Más información, donde se pueden leer. DEV en Inicio tiene una fila Actualizar y nombra lo que Inicio no simula: Ver todas, una fila de transacción, el botón de escanear, la pestaña Convertir.'),
    ('POST-KYC 17 · Dec 30, 2026 · 9:32 AM PT · 17:32 GMT · RECEIVE BITCOIN AND SEND DOLLARS, FIRST DRAFTS (JUMP M1 and M2; Jeff has not reviewed them). The two screens of the app’s captures that were still not drawn, in the 4.0 patterns. Receive Bitcoin: the QR code and the address in one box with Copy, the choice Dollars or Bitcoin, Receive With Lightning, Request Amount. Receive on Home opens it, and Top Up at an ATM now shows its three steps over it, as the app does, so Done leaves the person on their code. Send Dollars: the available balance, the amount, the recipient, the keypad of the PIN screen with a decimal point, Continue, Change Recipient. A saved contact in Chivo Contacts opens it. Not captured, so they do nothing here: the Dollars side of Receive, Receive With Lightning, Request Amount, everything after Continue, and what Send on Home opens. The code is a drawing that does not scan and the address is made up.',
     'POST-KYC 17 · Dec 30, 2026 · 9:32 AM PT · 17:32 GMT · RECIBIR BITCOIN Y ENVIAR DÓLARES, PRIMEROS BORRADORES (IR A M1 y M2; Jeff no los ha revisado). Las dos pantallas de las capturas de la app que faltaba dibujar, en los patrones 4.0. Recibir Bitcoin: el código QR y la dirección en un recuadro con Copiar, la elección Dólares o Bitcoin, Recibir con Lightning, Solicitar monto. Recibir en Inicio la abre, y Recargar en un cajero ahora muestra sus tres pasos sobre ella, como en la app, así que Listo deja a la persona en su código. Enviar dólares: el saldo disponible, el monto, el destinatario, el teclado de la pantalla del PIN con un punto decimal, Continuar, Cambiar destinatario. La abre un contacto guardado en Contactos Chivo. Sin capturas, así que aquí no hacen nada: el lado Dólares de Recibir, Recibir con Lightning, Solicitar monto, todo lo que sigue a Continuar y lo que abre Enviar en Inicio. El código es un dibujo que no se puede escanear y la dirección es inventada.'),
    ('POST-KYC 16 · Dec 30, 2026 · 9:01 AM PT · 17:01 GMT · HOME: THE SEVEN OPEN POINTS, DECIDED (Jeff, Dec 30, line by line). The profile circle stays and shows the profile photo once one is set on Profile. The total stays exact, with cents (“it must show the exact balance inclusive of cents”). No USD tag on the screen: “$” means dollars, “BTC” marks Bitcoin. Refresh stays an icon. The greeting keeps the first name. In the list a Bitcoin row leads with the Bitcoin amount, with its dollar value under it, as the balance card does (“agreed make the change”). The scan icon is Google’s Material icon for scanning a QR code (“whatever is the most commonly understood icon”); it was the icon of his Figma frame.',
     'POST-KYC 16 · Dec 30, 2026 · 9:01 AM PT · 17:01 GMT · INICIO: LOS SIETE PUNTOS ABIERTOS, DECIDIDOS (Jeff, 30 dic, línea por línea). El círculo de perfil se queda y muestra la foto de perfil cuando se ha elegido una en Perfil. El total sigue exacto, con centavos (“it must show the exact balance inclusive of cents”). Ninguna etiqueta USD en la pantalla: “$” significa dólares, “BTC” marca Bitcoin. Actualizar sigue como ícono. El saludo conserva el nombre de pila. En la lista, una fila de Bitcoin empieza con la cantidad de Bitcoin, con su valor en dólares debajo, como la tarjeta de saldos (“agreed make the change”). El ícono de escanear es el de Material de Google para escanear un código QR (“whatever is the most commonly understood icon”); era el ícono de su marco de Figma.'),
    ('POST-KYC 15 · Dec 30, 2026 · 8:45 AM PT · 16:45 GMT · SETTINGS: THE ROW READS “CHANGE NUMBER” (Jeff, Dec 30: “yes”). In Settings the row that opens the Change Number flow reads “Change Number” in English. It read “Change Phone”, while its Spanish already read “Cambiar número” and the flow it opens is the one called Change Number. Copy only, English only.',
     'POST-KYC 15 · Dec 30, 2026 · 8:45 AM PT · 16:45 GMT · CONFIGURACIÓN: LA FILA DICE “CHANGE NUMBER” EN INGLÉS (Jeff, 30 dic: “yes”). En Configuración, la fila que abre el flujo para cambiar el número dice “Change Number” en inglés. Decía “Change Phone”; el español ya decía “Cambiar número”, y el flujo que abre se llama Change Number en inglés. Solo textos, solo en inglés.'),
    ('POST-KYC 14 · Dec 30, 2026 · 7:55 AM PT · 15:55 GMT · TWO NAMES AS THE REVIEWED SCREENS HAVE THEM. Profile’s link and the row of More Information read “Terms & Conditions” / “Términos y Condiciones”, and the row Privacy Policy reads “Política de Privacidad” in Spanish: the wording of the registration screens, which the reviewers signed off. They read “Terms and Conditions” / “Términos y condiciones” and “Política de privacidad”. Found while the standalone’s new Spanish was listed for the copy review sheet (Jeff: “add all new spanish to the review sheet”). Copy only.',
     'POST-KYC 14 · Dec 30, 2026 · 7:55 AM PT · 15:55 GMT · DOS NOMBRES COMO LOS TIENEN LAS PANTALLAS REVISADAS. El enlace de Perfil y la fila de Más información dicen “Terms & Conditions” / “Términos y Condiciones”, y la fila de la política de privacidad dice “Política de Privacidad”: la redacción de las pantallas de registro, que el equipo revisor aprobó. Decían “Terms and Conditions” / “Términos y condiciones” y “Política de privacidad”. Se encontró al listar el español nuevo del prototipo independiente para la hoja de revisión de textos (Jeff: “add all new spanish to the review sheet”). Solo textos.'),
    ('POST-KYC 13 · Dec 30, 2026 · 7:48 AM PT · 15:48 GMT · SETTINGS: THE CHOSEN LANGUAGE IN NAVY (Jeff, on the walk-through of the open points of build 10: “agreed”). In Settings the ES / EN switch shows the chosen language in navy with white letters, the fill of a ticked box and of the switch above it. It was gold, the loudest thing on a screen that has no main action. Welcome keeps its gold, where the switch sits on navy. Decided the same morning, with nothing to build: Support is the three Chivo Support numbers (“its these numbers. done for now.”); on ATMs the link More Information opens the page More Information (“good for now”); the Face ID / fingerprint switch stays navy with the gold ring, and engineering may use the phone’s own switch tinted navy, without the ring. The DEV rows say so.',
     'POST-KYC 13 · Dec 30, 2026 · 7:48 AM PT · 15:48 GMT · CONFIGURACIÓN: EL IDIOMA ELEGIDO EN AZUL MARINO (Jeff, sobre el repaso de los puntos abiertos de la compilación 10: “agreed”). En Configuración el interruptor ES / EN muestra el idioma elegido en azul marino con letras blancas, el relleno de una casilla marcada y del interruptor de arriba. Era dorado, lo más llamativo en una pantalla que no tiene acción principal. Bienvenida conserva su dorado, porque ahí el interruptor está sobre azul marino. Decidido la misma mañana, sin nada que construir: Soporte son los tres números de Soporte Chivo (“its these numbers. done for now.”); en Cajeros el enlace Más información abre la página Más información (“good for now”); el interruptor de Face ID o huella sigue en azul marino con el anillo dorado, e ingeniería puede usar el interruptor del propio teléfono teñido de azul marino, sin el anillo. Las filas DEV lo dicen.'),
    ('POST-KYC 12 · Dec 30, 2026 · 7:43 AM PT · 15:43 GMT · A LONG EMAIL ADDRESS BREAKS AT THE @ AND AT A DOT (Jeff: “yes lets do this”). On the page Email Address an address that does not fit on one line breaks after the @ and before a dot, and no longer in the middle of a word. On Profile’s row it stays on one line, cut with an ellipsis. Also: on Profile the version line reads “v4.00 Compilación ###” in Spanish, as Welcome’s footer does since master build 872 (Jeff: “use the spanish word when spanish is selected.”); the entry of build 11 names the link on Home’s reminder as it reads, Change Email (Jeff: “lets fix it”); the labels on the canvas say what is drawn. The standalone now stands on master build 872. Nothing else changed.',
     'POST-KYC 12 · Dec 30, 2026 · 7:43 AM PT · 15:43 GMT · UN CORREO LARGO SE CORTA EN LA @ Y EN UN PUNTO (Jeff: “yes lets do this”). En la página Correo electrónico una dirección que no cabe en una línea se corta después de la @ y antes de un punto, y ya no en medio de una palabra. En la fila de Perfil queda en una sola línea, recortada con puntos suspensivos. Además: en Perfil la línea de versión dice “v4.00 Compilación ###” en español, como el pie de Bienvenida desde la compilación 872 del máster (Jeff: “use the spanish word when spanish is selected.”); la entrada de la compilación 11 nombra el enlace del aviso de Inicio como se lee, Cambiar correo (Jeff: “lets fix it”); las etiquetas del lienzo dicen lo que está dibujado. El prototipo independiente ahora parte de la compilación 872 del máster. Nada más cambió.'),
    ('POST-KYC 11 · Dec 30, 2026 · 7:06 AM PT · 15:06 GMT · PROFILE, A LIGHTER LAYOUT (Jeff, of build 10: “all of the light blue buttons does feel very heavy and crowded”; of the three alternatives shown: “i think card short is the right way since eveyrthing else is a tap away too”). Profile is white cards on the light page, as Home: one card for the account (the photo, the name, the phone number, the email), one for ATM, Top Up Your Chivo and Automatic Conversion, one for Settings, More Information and Support. The email is one row with its state; it opens a page of its own, Email Address (JUMP row A10), where Edit and Resend Link are, and Change Email on the reminder of Home opens that page. The photo is the way to change it: tap the circle with the small camera. Change Photo is no longer a row. On the pages under Profile a menu is plain rows with a hairline between them (Settings, More Information, ATMs, Chivo Contacts); the grey row stays for the Support numbers. In Settings the Face ID / fingerprint switch is a row and Language is the ES / EN switch of Welcome. The standalone now stands on master build 871. Nothing else changed: every page does what it did.',
     'POST-KYC 11 · Dec 30, 2026 · 7:06 AM PT · 15:06 GMT · PERFIL, UN DISEÑO MÁS LIGERO (Jeff, de la compilación 10: “all of the light blue buttons does feel very heavy and crowded”; de las tres alternativas mostradas: “i think card short is the right way since eveyrthing else is a tap away too”). Perfil son tarjetas blancas sobre la página clara, como Inicio: una tarjeta para la cuenta (la foto, el nombre, el número de celular, el correo), una para Cajero, Recarga tu Chivo y Conversión automática, y una para Configuración, Más información y Soporte. El correo es una fila con su estado; abre su propia página, Correo electrónico (fila A10 de IR A), donde están Editar y Reenviar enlace, y Cambiar correo en el aviso de Inicio abre esa página. La foto es la forma de cambiarla: toca el círculo con la cámara pequeña. Cambiar foto ya no es una fila. En las páginas bajo Perfil un menú son filas simples con una línea fina entre ellas (Configuración, Más información, Cajeros, Contactos Chivo); la fila gris queda para los números de Soporte. En Configuración el interruptor de Face ID o huella es una fila e Idioma es el interruptor ES / EN de Bienvenida. El prototipo independiente ahora parte de la compilación 871 del máster. Nada más cambió: cada página hace lo que hacía.'),
    ('POST-KYC 10 · Dec 29, 2026 · 8:00 PM PT · 04:00 GMT · THE PROFILE SECTION, a first pass (Jeff: “it is now time for you to attempt to add to this post KYC prototype all the profile section and all of the pages from there”). Profile has the app’s rows: Change Photo, ATM, Top Up Your Chivo, Automatic Conversion, Settings, More Information, Support, then Log Out, Terms and Conditions and the version. New pages, JUMP rows A2 to A9: Settings (Change PIN, Change Phone, Contacts, the Face ID / fingerprint switch, Language), Automatic Conversion, More Information, ATMs, Withdraw Cash at an ATM, Scan ATM, Chivo Contacts, Support. Trays: Profile Photo and the ATM top-up steps. Change PIN and Change Phone open the identity check of Reset Your PIN and of Change Number. The switch asks for the PIN and then the phone’s own Face ID or fingerprint check to turn on, and nothing to turn off; it is the same setting the biometric offer sets. A reskin of the app’s own screens in the 4.0 patterns; what the app’s captures do not show does nothing here and is listed in the DEV notes. Not reviewed.',
     'POST-KYC 10 · Dec 29, 2026 · 8:00 PM PT · 04:00 GMT · LA SECCIÓN DE PERFIL, una primera pasada (Jeff: “it is now time for you to attempt to add to this post KYC prototype all the profile section and all of the pages from there”). Perfil tiene las filas de la app: Cambiar foto, Cajero, Recarga tu Chivo, Conversión automática, Configuración, Más información, Soporte, luego Cerrar sesión, Términos y condiciones y la versión. Páginas nuevas, filas A2 a A9 de IR A: Configuración (Cambiar PIN, Cambiar número, Contactos, el interruptor de Face ID o huella, Idioma), Conversión automática, Más información, Cajeros, Retira efectivo en un cajero, Escanear cajero, Contactos Chivo, Soporte. Bandejas: Foto de perfil y los pasos de recarga en cajero. Cambiar PIN y Cambiar número abren la verificación de identidad de Restablece tu PIN y de Cambia tu número. El interruptor pide el PIN y luego la verificación de Face ID o huella del propio teléfono para activarse, y nada para desactivarse; es el mismo ajuste que fija la oferta de biometría. Es un cambio de apariencia de las pantallas de la app a los patrones 4.0; lo que las capturas de la app no muestran no hace nada aquí y está en las notas DEV. Sin revisar.'),
    ('POST-KYC 9 · Dec 29, 2026 · 7:39 PM PT · 03:39 GMT · Home outside El Salvador: the Bitcoin row is no longer greyed out. The balance is shown in full; what cannot be used there is not drawn (Receive, Send) or does not respond (Jeff: “do not grey out the bitcoing. we want it to be there. just not accesible”). The standalone now stands on master build 870, which has the new text of the notification trays.',
     'POST-KYC 9 · Dec 29, 2026 · 7:39 PM PT · 03:39 GMT · Inicio fuera de El Salvador: la fila de Bitcoin ya no se atenúa. El saldo se muestra completo; lo que no se puede usar ahí no se dibuja (Recibir, Enviar) o no responde (Jeff: “do not grey out the bitcoing. we want it to be there. just not accesible”). El prototipo independiente ahora parte de la compilación 870 del máster, que trae el texto nuevo de las bandejas de notificaciones.'),
    ('POST-KYC 8 · Dec 29, 2026 · 7:31 PM PT · 03:31 GMT · Home. The balances are two rows in one card: the coin, the name, and the amount with its unit, right-aligned, with the dollar value of the Bitcoin under its amount (Jeff, of four layouts: “agree lets go with 2 rows”). The two pills are gone. The tray Turn On Notifications reads “Know the moment money arrives, and get security alerts for your account. When your phone asks, tap Allow.” (Jeff: “approved”). The pill that opens this screen’s test pills is named TEST STATES (Jeff: “i like that use it”). The standalone now stands on master build 869, which took the handle off every tray.',
     'POST-KYC 8 · Dec 29, 2026 · 7:31 PM PT · 03:31 GMT · Inicio. Los saldos son dos filas en una tarjeta: la moneda, el nombre y la cantidad con su unidad, alineada a la derecha, con el valor en dólares del Bitcoin bajo su cantidad (Jeff, de cuatro diseños: “agree lets go with 2 rows”). Las dos píldoras desaparecen. La bandeja Activa las notificaciones dice “Entérate en cuanto te llegue dinero y recibe alertas de seguridad de tu cuenta. Cuando tu teléfono pregunte, toca Permitir.” (Jeff: “approved”). La píldora que abre las píldoras de prueba de esta pantalla se llama ESTADOS DE PRUEBA (Jeff: “i like that use it”). El prototipo independiente ahora parte de la compilación 869 del máster, que quitó el tirador de todas las bandejas.'),
    ('POST-KYC 7 · Dec 29, 2026 · 7:15 PM PT · 03:15 GMT · Home and Profile, from Jeff’s review. The tab bar’s track is slightly darker, so the white pill of the current tab stands out (Jeff: “lets darken the track slighly”). The close button of the Confirm Your Email reminder sits in its top right corner. With no transactions, the line “No transactions.” sits under the heading and the Centro Histórico drawing fills the card (Jeff: “lets move up the text and add in the illutration of centro historico”). Outside El Salvador the message ends “For more information, contact Chivo Support:” with the three Support numbers, in place of the gold button to ChivoWallet.com/abroad (Jeff: “For more information contact Chivo Support and then insert the standard chivo support button desing pattern”); Receive and Send are not drawn there, which makes the room. On Profile the email field takes the cursor when its card opens, with the gold ring of every active field, and shows the example address of the registration when it is empty (Jeff: “this field does not look active”).',
     'POST-KYC 7 · Dec 29, 2026 · 7:15 PM PT · 03:15 GMT · Inicio y Perfil, de la revisión de Jeff. El carril de la barra de pestañas es un poco más oscuro, para que destaque la píldora blanca de la pestaña actual (Jeff: “lets darken the track slighly”). El botón de cerrar del aviso Confirma tu correo va en su esquina superior derecha. Sin transacciones, la línea “Sin transacciones.” va bajo el título y el dibujo del Centro Histórico llena la tarjeta (Jeff: “lets move up the text and add in the illutration of centro historico”). Fuera de El Salvador el mensaje termina “Para más información, contacta a Soporte Chivo:” con los tres números de Soporte, en lugar del botón dorado a ChivoWallet.com/abroad (Jeff: “For more information contact Chivo Support and then insert the standard chivo support button desing pattern”); Recibir y Enviar no se dibujan ahí, lo que da el espacio. En Perfil el campo del correo recibe el cursor cuando se abre su tarjeta, con el anillo dorado de todo campo activo, y muestra el correo de ejemplo del registro cuando está vacío (Jeff: “this field does not look active”).'),
    ('POST-KYC 6 · Dec 29, 2026 · 6:15 PM PT · 02:15 GMT · Home, the tray “Turn On Notifications” (the panel that slides up at the first tap on Receive or Send): the handle at its top edge is gone, because a handle says the tray can be dragged and no tray can (Jeff: “the line or grip was wrong because it means that the user can drag which you cant”). The title stays 35px under the tray’s top edge, and Not Now or a tap outside still closes it. Only this tray changed here; the master draws the same handle on 19 trays, and those wait for a master build.',
     'POST-KYC 6 · Dec 29, 2026 · 6:15 PM PT · 02:15 GMT · Inicio, la bandeja “Activa las notificaciones” (el panel que sube al primer toque en Recibir o Enviar): el tirador de su borde superior desaparece, porque un tirador dice que la bandeja se puede arrastrar y ninguna se puede (Jeff: “the line or grip was wrong because it means that the user can drag which you cant”). El título sigue a 35 px del borde superior de la bandeja, y Ahora no o un toque fuera la cierran como antes. Aquí solo cambió esta bandeja; el máster dibuja el mismo tirador en 19 bandejas, que esperan una compilación del máster.'),
    ('POST-KYC 5 · Dec 29, 2026 · 6:04 PM PT · 02:04 GMT · Home. The Confirm Your Email reminder sits at the top, under the bar and above the balances, and pushes the rest down while it shows (Jeff: “at the top below the header and before the balances”); it was inside the Transactions card. The test pills of this screen are one group: the pill STATES, under the scan button, opens REGION, EMAIL, PUSH, OS, ROWS and BACK as one column, and they are closed when the screen opens (Jeff: “all of the pills all over the place are very confusing lets group them all toghere”).',
     'POST-KYC 5 · Dec 29, 2026 · 6:04 PM PT · 02:04 GMT · Inicio. El aviso Confirma tu correo va arriba, bajo la barra y sobre los saldos, y empuja el resto hacia abajo mientras se muestra (Jeff: “at the top below the header and before the balances”); estaba dentro de la tarjeta de Transacciones. Las píldoras de prueba de esta pantalla son un solo grupo: la píldora ESTADOS, bajo el botón de escanear, abre REGIÓN, CORREO, PUSH, SO, FILAS y ATRÁS como una columna, y están cerradas cuando abre la pantalla (Jeff: “all of the pills all over the place are very confusing lets group them all toghere”).'),
    ('POST-KYC 4 · Dec 29, 2026 · 5:59 PM PT · 01:59 GMT · Tab bar, on Home and Profile: the current tab is a white pill with its icon and label in navy (Jeff, of the three versions shown: “i think 3 is the right direction”). It was navy in build 3 and gold in the Figma frame.',
     'POST-KYC 4 · Dec 29, 2026 · 5:59 PM PT · 01:59 GMT · Barra de pestañas, en Inicio y Perfil: la pestaña actual es una píldora blanca con su ícono y su etiqueta en azul marino (Jeff, de las tres versiones mostradas: “i think 3 is the right direction”). Era azul marino en la compilación 3 y dorada en el marco de Figma.'),
    ('POST-KYC 3 · Dec 29, 2026 · 5:45 PM PT · 01:45 GMT · Home: Receive and Send are the app’s white button with the outline, not gold, because Home has no single main action (Jeff: “i dont think we should have the send and receive buttons be the gold color”). The current tab of the tab bar is navy, not gold, on Home and Profile: gold is the button colour and nothing that is selected turns gold. The list of transactions scrolls only when it is longer than the card.',
     'POST-KYC 3 · Dec 29, 2026 · 5:45 PM PT · 01:45 GMT · Inicio: Recibir y Enviar son el botón blanco con contorno de la app, no dorado, porque Inicio no tiene una única acción principal (Jeff: “i dont think we should have the send and receive buttons be the gold color”). La pestaña actual de la barra de pestañas es azul marino, no dorada, en Inicio y Perfil: el dorado es el color de los botones y nada seleccionado se vuelve dorado. La lista de transacciones solo se desplaza cuando es más larga que la tarjeta.'),
    ('POST-KYC 2 · Dec 29, 2026 · 5:39 PM PT · 01:39 GMT · Home, after Jeff’s first look at it. The greeting is one line at the size of every bar title, with the account under it (the name was too large). The total and the two pills are smaller and the Transactions card starts higher, so four rows show. The Bitcoin pill shows the Bitcoin amount, with its dollar value under it: a dollar figure beside the Bitcoin coin read as Bitcoin. Receive and Send are 60px tall and View All is an underlined link, by the master’s rules.',
     'POST-KYC 2 · Dec 29, 2026 · 5:39 PM PT · 01:39 GMT · Inicio, tras la primera revisión de Jeff. El saludo va en una línea, al tamaño de todos los títulos de barra, con la cuenta debajo (el nombre era demasiado grande). El total y las dos píldoras son más pequeños y la tarjeta de Transacciones empieza más arriba, así que se ven cuatro filas. La píldora de Bitcoin muestra la cantidad de Bitcoin, con su valor en dólares debajo: una cifra en dólares junto a la moneda de Bitcoin se leía como Bitcoin. Recibir y Enviar miden 60px de alto y Ver todas es un enlace subrayado, según las reglas del maestro.'),
    ('POST-KYC 1 · Dec 29, 2026 · 5:26 PM PT · 01:26 GMT · STANDALONE POST-KYC PROTOTYPE, on master build 866. This is not the master: it is where the app after log in is redrawn in the 4.0 patterns before it is merged. It opens on Home. New in this build: Home after Jeff’s Figma frame (05_Hola-Juan) with Claude’s draft changes (see DEV on Home), and the floating tab bar on Home and Profile. Everything else is the master at build 866; the entries below the post-KYC ones are the master’s own change log.',
     'POST-KYC 1 · Dec 29, 2026 · 5:26 PM PT · 01:26 GMT · PROTOTIPO POST-KYC INDEPENDIENTE, sobre la compilación 866 del maestro. Este no es el maestro: aquí se redibuja la app después del inicio de sesión con los patrones de 4.0 antes de integrarla. Abre en Inicio. Nuevo en esta compilación: Inicio según el marco de Figma de Jeff (05_Hola-Juan) con los cambios en borrador de Claude (ver DEV en Inicio), y la barra de pestañas flotante en Inicio y Perfil. Todo lo demás es el maestro en la compilación 866; las entradas bajo las de post-KYC son la lista de cambios del maestro.'),
]

# The section M · MONEY of the JUMP menu, in this order: a row keeps its number when a later build adds rows (M3 and M4 are History's since build 25,
# so the rows of Send that build 26 added follow them, and M2 is where Send starts). M13 to M16 are Convert's, since build 28.
M_ORDER = ['moneyReceive', 'moneySend', 'history', 'historyTx', 'sendWho', 'sendAmount', 'sendConfirm', 'sendPin', 'sendDone', 'historyNotice', 'sendAddr', 'sendLn', 'convert', 'convertConfirm', 'convertPin', 'convertDone']

def main_pk(t, opens_on_home=True):
    q = lambda s: s.replace("'", "\\'")
    t = rep(t, "var rowLow = s.screen === 'welcome' || (s.screen === 'netki' && !s.netkiApp) || s.screen === 'home';", "var rowLow = s.screen === 'welcome' || (s.screen === 'netki' && !s.netkiApp);   // post-KYC: Home has a title bar now, so the row sits at the top there too", 'Main: row at the top on Home')
    if opens_on_home:   # the published standalone; the copy for the rig (outpk_rig) opens on Welcome, where every test and render starts
        # Opens on Home, logged in, with a confirmed email (the EMAIL pill shows the reminder) and without the testing guide. All four are values of the starting state only.
        m = re.search(r"^    this\.state = \{ lang: 'en', screen: 'welcome', .*$", t, re.M)
        line = m.group(0)
        for a, b_, what in (("screen: 'welcome', path: null,", "screen: 'home', path: null,", 'opens on Home'),
                            ("tourOpen: (props.devOverlay ?? true) ? firstVisit() : false,", "tourOpen: false,", 'no testing guide at the start'),
                            ("kyc: (props.kyc ?? 'pre'),", "kyc: (props.kyc ?? 'post'),", 'starts logged in'),
                            ("emailOver: null, emailAddrOver: '',", "emailOver: 'confirmed', emailAddrOver: '',", 'starts with a confirmed email')):
            if line.count(a) != 1: raise SystemExit('postkyc: Main start state: %s' % what)
            line = line.replace(a, b_); notes.append('Main: ' + what)
        t = t[:m.start()] + line + t[m.end():]
    t = rep(t, 'var CHANGELOG = [\n', 'var CHANGELOG = [\n' + ''.join("  { en: '%s',\n    es: '%s' },\n" % (q(en), q(es)) for en, es in PK_LOG), 'Main: change log entries')
    hook = 'data-splash="fade" ' if B.SPLASH or B.SPLASH26 else ''
    t = rep(t, '<p aria-hidden="true" ' + hook + 'style="position: absolute; left: 0; right: 0; top: 468px; margin: 0; text-align: center; color: #A7AEC7; font-size: {{buildFont}}; line-height: 16px; white-space: nowrap">{{buildLine}}</p>',
            '<!-- Post-KYC standalone only: the yellow line says which standalone build this is; the line under it names the master build it stands on. -->\n'
            '<p aria-hidden="true" ' + hook + 'style="position: absolute; left: 0; right: 0; top: 468px; margin: 0; text-align: center; color: #F9AE00; font-size: 13px; line-height: 18px; font-weight: 600; letter-spacing: 0.14em; text-transform: uppercase; white-space: nowrap">{{pkLabel}}</p>\n'
            '<p aria-hidden="true" ' + hook + 'style="position: absolute; left: 0; right: 0; top: 490px; margin: 0; text-align: center; color: #A7AEC7; font-size: {{buildFont}}; line-height: 16px; white-space: nowrap">{{buildLine}}</p>', 'Main: label on Welcome')
    t = rep(t, "buildLine: en ? BUILD_LINE : buildLineEs(BUILD_LINE), buildFont: L('12px', '11px'),",
            "buildLine: en ? 'On master ' + BUILD_LINE : 'Sobre el maestro: ' + buildLineEs(BUILD_LINE), pkLabel: L('POST-KYC STANDALONE: BUILD %d', 'POST-KYC INDEPENDIENTE: COMPILACIÓN %d'), buildFont: L('12px', '11px')," % (PK_BUILD, PK_BUILD), 'Main: label values')
    t = PP.main(t, rep, B.BUILD)
    # The standalone's own boards, after PP.main, which makes the section M · MONEY: Send first (it adds pkSent, what was sent in the session), then History.
    t = SB.main(t, rep, B.BUILD, J)
    t = HB.main(t, rep, B.BUILD, J)
    # Post-KYC build 28: Convert, after Send, whose list of the session (pkSent) and whose handler for a new transaction it uses, and after History.
    t = CB.main(t, rep, B.BUILD, J)
    t = J.order(t, M_ORDER)
    return t

PASSES = {'Home': home_pk, 'Profile': profile_pk, 'Main': main_pk, 'PinEnter': lambda t: CB.pinenter(SB.pinenter(PP.pinenter(t, rep), rep), rep),
          'Verifying': lambda t: tray_pk(t, 'Verifying'), 'Outcome': lambda t: tray_pk(t, 'Outcome')}

def canvas_pk():
    c = json.load(open(HERE + '/canvas.master.json', encoding='utf-8'))
    c['title'] = PK_TITLE
    c['createdOnFiles'] = {'v': 1, 'at': PK_CREATED}
    b = c['boards']
    b['Main.dc.html']['title'] = 'POST-KYC STANDALONE: opens on Home (plays the whole flow; JUMP reaches every screen of the master)'
    b['Home.dc.html']['title'] = 'POST-KYC DRAFT · Home after Jeff’s Figma frame 05_Hola-Juan, with Claude’s draft changes (see DEV)'
    b['Profile.dc.html']['title'] = 'POST-KYC DRAFT · Profile and the pages under it: Email Address, Settings, Automatic Conversion, More Information, ATMs, Chivo Contacts, Support; and the first draft of Receive Bitcoin (see DEV)'
    # Post-KYC build 25: the standalone's own boards stand in a second row, under Home (the master's boards keep their places). History is the first.
    home = b['Home.dc.html']
    assert not any(v['x'] == home['x'] and v['y'] == 964 for v in b.values()), 'the place under Home is taken'
    b[HB.BOARD + '.dc.html'] = {'h': 844, 'is_interactive': True, 'radius': 28, 'title': 'POST-KYC DRAFT · History: the list behind View All on Home, and an opened transaction (first drafts; see DEV)', 'w': 390, 'x': home['x'], 'y': 964}
    c['order'].insert(c['order'].index('Home.dc.html') + 1, HB.BOARD + '.dc.html')
    # Post-KYC build 26: Send stands beside History, one place to the right (the master's boards are 470 apart).
    assert not any(v['x'] == home['x'] + 470 and v['y'] == 964 for v in b.values()), 'the place beside History is taken'
    b[SB.BOARD + '.dc.html'] = {'h': 844, 'is_interactive': True, 'radius': 28, 'title': 'POST-KYC DRAFT · Send: Choose an Option, who gets it, the amount, Confirm Send, Request Received (first drafts; see DEV). The PIN step is the board PinEnter', 'w': 390, 'x': home['x'] + 470, 'y': 964}
    c['order'].insert(c['order'].index(HB.BOARD + '.dc.html') + 1, SB.BOARD + '.dc.html')
    # Post-KYC build 28: Convert stands beside Send, one more place to the right.
    assert not any(v['x'] == home['x'] + 940 and v['y'] == 964 for v in b.values()), 'the place beside Send is taken'
    b[CB.BOARD + '.dc.html'] = {'h': 844, 'is_interactive': True, 'radius': 28, 'title': 'POST-KYC DRAFT · Convert: the tab’s screen, Confirm Conversion, Request Received (first drafts; see DEV). The PIN step is the board PinEnter', 'w': 390, 'x': home['x'] + 940, 'y': 964}
    c['order'].insert(c['order'].index(SB.BOARD + '.dc.html') + 1, CB.BOARD + '.dc.html')
    c['notes']['flow']['text'] = ('POST-KYC STANDALONE · post-KYC build %d on master build %d (%s). Not the master. Drawn so far: Home, Profile with the pages under it, and first drafts of Receive Bitcoin, Send, Convert, History and an opened transaction; all drafts. '
                                  'Every other board is the master’s, unchanged.  ·  ' % (PK_BUILD, B.BUILD, PK_DATE_EN)) + c['notes']['flow']['text']
    return c

def ids_pk(t, ids):
    for a, c in ids.items(): t = t.replace('/_blob/' + a, '/_blob/' + c)
    return t

def build_pk():
    B.build_all()   # the master, exactly as build.py makes it
    ids = json.load(open(PK + '/ids.json', encoding='utf-8')) if os.path.exists(PK + '/ids.json') else {}
    for d in (OUTPK, OUTPK_RIG):
        if os.path.exists(d): shutil.rmtree(d)
        os.makedirs(d)
    for f in sorted(os.listdir(B.OUT)):
        src = open(B.OUT + '/' + f, encoding='utf-8').read()
        name = f[:-8]
        t = PASSES[name](src) if name in PASSES else src
        left = sorted(set(re.findall(r'/_blob/([0-9a-f]{32})', t)) - set(ids)) if ids else []
        if left: raise SystemExit('postkyc: %s uses assets with no id in pk/ids.json: %s' % (f, left))
        open(OUTPK + '/' + f, 'w', encoding='utf-8').write(ids_pk(t, ids))
        # outpk_rig: the same boards with the master's asset ids (render.js knows those) and Main opening on Welcome (the rig starts there). Not published, not tracked.
        open(OUTPK_RIG + '/' + f, 'w', encoding='utf-8').write(main_pk(src, opens_on_home=False) if name == 'Main' else t)
    # Post-KYC build 25: History is a board of the standalone's own, not a pass over one of the master's. It takes the head and the base styles of a built board.
    assert not os.path.exists(B.OUT + '/%s.dc.html' % HB.BOARD), 'the master has a board named %s now' % HB.BOARD
    coin = lambda name, uid: svg(name, uid, '; width: 44px; height: 45.1px')
    t = HB.board(open(B.OUT + '/PinDone.dc.html', encoding='utf-8').read(), svg('tx_arrow', 'hx'), ICON_REFRESH,
                 (coin('coin_usd', 'hfu'), coin('coin_btc', 'hfb'), coin('coin_usd', 'htu'), coin('coin_btc', 'htb')), PK_BUILD)
    left = sorted(set(re.findall(r'/_blob/([0-9a-f]{32})', t)) - set(ids)) if ids else []
    if left: raise SystemExit('postkyc: %s uses assets with no id in pk/ids.json: %s' % (HB.BOARD, left))
    open(OUTPK + '/%s.dc.html' % HB.BOARD, 'w', encoding='utf-8').write(ids_pk(t, ids))
    open(OUTPK_RIG + '/%s.dc.html' % HB.BOARD, 'w', encoding='utf-8').write(t)
    notes.append('%s: board written (%d chars)' % (HB.BOARD, len(t)))
    # Post-KYC build 26: Send, a board of the standalone's own too. Its contacts are the sample names of Chivo Contacts (Profile board), and of the sample transactions.
    assert not os.path.exists(B.OUT + '/%s.dc.html' % SB.BOARD), 'the master has a board named %s now' % SB.BOARD
    prof = open(OUTPK_RIG + '/Profile.dc.html', encoding='utf-8').read()
    if json.dumps(SB.CONTACTS, ensure_ascii=False).replace('"', "'") not in prof: raise SystemExit('postkyc: the contacts of Send are not the sample contacts of Chivo Contacts any more')
    if not all(x['who'] in SB.CONTACTS for x in HB.TXS if 'who' in x): raise SystemExit('postkyc: a sample transaction names someone who is not a sample contact')
    coin = lambda name, uid: svg(name, uid, '; width: 36px; height: 36.9px')
    scan = icon_scan().replace('fill="#FFFFFF"', 'fill="#121A3A"').replace('width="26" height="26"', 'width="24" height="24"')
    assert 'fill="#121A3A"' in scan and 'width="24" height="24"' in scan
    t = SB.board(open(B.OUT + '/PinDone.dc.html', encoding='utf-8').read(), (coin('coin_usd', 'scu'), coin('coin_btc', 'scb')), scan, open(B.OUT + '/Contact.dc.html', encoding='utf-8').read(), PK_BUILD)
    left = sorted(set(re.findall(r'/_blob/([0-9a-f]{32})', t)) - set(ids)) if ids else []
    if left: raise SystemExit('postkyc: %s uses assets with no id in pk/ids.json: %s' % (SB.BOARD, left))
    open(OUTPK + '/%s.dc.html' % SB.BOARD, 'w', encoding='utf-8').write(ids_pk(t, ids))
    open(OUTPK_RIG + '/%s.dc.html' % SB.BOARD, 'w', encoding='utf-8').write(t)
    notes.append('%s: board written (%d chars)' % (SB.BOARD, len(t)))
    # Post-KYC build 28: Convert, a board of the standalone's own too. Its coins are Home's, at Home's size; its tab bar is the one of Home and Profile, with Convert current.
    assert not os.path.exists(B.OUT + '/%s.dc.html' % CB.BOARD), 'the master has a board named %s now' % CB.BOARD
    coin = lambda name, uid: svg(name, uid, '; width: 28px; height: 28.7px')
    t = CB.board(open(B.OUT + '/PinDone.dc.html', encoding='utf-8').read(), (coin('coin_usd', 'vfu'), coin('coin_btc', 'vfb'), coin('coin_usd', 'vtu'), coin('coin_btc', 'vtb')),
                 tabbar('convert', 'goHome', 'goProfile'), PK_BUILD)
    left = sorted(set(re.findall(r'/_blob/([0-9a-f]{32})', t)) - set(ids)) if ids else []
    if left: raise SystemExit('postkyc: %s uses assets with no id in pk/ids.json: %s' % (CB.BOARD, left))
    open(OUTPK + '/%s.dc.html' % CB.BOARD, 'w', encoding='utf-8').write(ids_pk(t, ids))
    open(OUTPK_RIG + '/%s.dc.html' % CB.BOARD, 'w', encoding='utf-8').write(t)
    notes.append('%s: board written (%d chars)' % (CB.BOARD, len(t)))
    open(OUTPK + '/canvas.json', 'w', encoding='utf-8').write(json.dumps(canvas_pk(), indent=2, ensure_ascii=False) + '\n')
    open(HERE + '/postkyc.log', 'w', encoding='utf-8').write('\n'.join(notes) + '\n')
    print('post-KYC build %d on master build %d: %d edits; boards written to %s%s' % (PK_BUILD, B.BUILD, len(notes), OUTPK, '' if ids else '  (asset ids: the master\'s; pk/ids.json is missing)'))

if __name__ == '__main__':
    build_pk()
