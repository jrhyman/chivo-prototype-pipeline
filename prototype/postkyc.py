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

PK, OUTPK, OUTPK_RIG = HERE + '/pk', HERE + '/outpk', HERE + '/outpk_rig'
PK_BUILD = 6
PK_STAMP = 'Dec 29, 2026 · 6:15 PM PT · 02:15 GMT'
PK_DATE_EN, PK_DATE_ES = 'Dec 29, 2026', '29 dic 2026'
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
    """The scan icon as the frame builds it: the four corners (a 20px drawing at 3.5, 3.5 of a 27px box), three small
    squares and two dots."""
    d = re.search(r' d="([^"]+)"', open(PK + '/icons/scan_corners.svg', encoding='utf-8').read()).group(1)
    sq = '<rect x="%s" y="%s" width="2.35" height="2.35" rx="0.275" stroke="#FFFFFF" stroke-width="1.25"></rect>'
    return ('<svg aria-hidden="true" width="27" height="27" viewBox="0 0 27 27" fill="none" style="display: block; flex: none">'
            '<path transform="translate(3.5 3.5)" d="%s" stroke="#FFFFFF" stroke-width="2" stroke-linecap="round"></path>' % d
            + sq % ('9.125', '9.125') + sq % ('9.125', '15.425') + sq % ('15.425', '9.125')
            + '<circle cx="16.5" cy="15.5" r="1" fill="#FFFFFF"></circle><circle cx="18.5" cy="18.5" r="1" fill="#FFFFFF"></circle></svg>')

# Refresh: Claude's drawing (the frame has no Refresh), in the frame's 2px round strokes.
ICON_REFRESH = ('<svg aria-hidden="true" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="#121A3A" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" style="display: block; flex: none">'
                '<path d="M20 11a8 8 0 0 0-14.4-4.2L4 8.5"></path><path d="M4 4v4.5h4.5"></path><path d="M4 13a8 8 0 0 0 14.4 4.2L20 15.5"></path><path d="M20 20v-4.5h-4.5"></path></svg>')

def tabbar(cur, home_click, profile_click, dim=''):
    """The floating tab bar of the frame: a pill 350 × 65 at 20, 764; the current tab has a pill (107 × 57) behind it.
    That pill is white, with the icon and the label in navy, since post-KYC build 4 (Jeff, Dec 29, of three versions on
    the real screen: "i think 3 is the right direction"); the frame has it gold and build 3 had it navy. The three tabs are
    evenly spaced (the frame has Profile 7px to the left of that)."""
    def tab(key, left, icon, click):
        on = key == cur
        # The other two tabs: label and icon in the muted text grey, Regular (the master's rule since build 854; the frame has them navy, Medium).
        st = ('position: absolute; left: %spx; top: 4px; width: 107px; height: 57px; box-sizing: border-box; border-radius: 100px; border: 0; padding: 8px 0 0; '
              'background: %s; color: %s; font-size: 12px; font-weight: %d; line-height: 15px; letter-spacing: 0.02em; %scursor: pointer; '
              'display: flex; flex-direction: column; align-items: center; gap: 4px'
              % (left, '#FFFFFF' if on else 'transparent', '#121A3A' if on else '#5C6279', 700 if on else 400, 'box-shadow: 0 1px 1px rgba(27,39,87,0.25); ' if on else ''))
        return '<button type="button"%s%s style="%s">%s<span>{{t.%s}}</span></button>' % (
            ' aria-current="page"' if on else '', (' onClick="{{%s}}"' % click) if click else '', st, icon if on else icon.replace('#121A3A', '#5C6279'), key)
    return ('<!-- Tab bar (post-KYC draft, after Jeff\'s Figma frame 05_Hola-Juan): a floating pill; the current tab has a white pill behind it, with its icon and label in navy. Convert does nothing yet. -->\n'
            '<nav aria-label="{{t.navMain}}" style="position: absolute; left: 20px; top: 764px; width: 350px; height: 65px; border-radius: 100px; background: rgba(255,255,255,0.5); box-shadow: 0 1px 1px rgba(27,39,87,0.25)%s">\n' % (('; ' + dim) if dim else '')
            + tab('home', '4', svg('tab_home', 'th'), home_click) + '\n'
            + tab('convert', '121.5', svg('tab_convert', 'tc'), None) + '\n'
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

# ---- Home ------------------------------------------------------------------------------------------------------
# The DEV row Draft: what on Home comes from where, and what still waits for Jeff. One case per line (\n inside the note).
DRAFT_EN = ('POST-KYC DRAFT, not approved. From Jeff’s Figma frame 05_Hola-Juan: the navy bar, scan, the total with USD, the two balance pills, Receive and Send side by side, the white Transactions card and its rows, the floating tab bar'
            '\\nJeff, Dec 29, on post-KYC builds 2 and 3: Receive and Send are not gold; they are the app’s white button with the outline, because Home has no single main action. The current tab is a white pill with a navy icon and label, not the frame’s gold. The Confirm Your Email reminder sits under the bar, above the balances, and pushes the rest down while it shows. The test pills of this screen are one group behind the pill STATES'
            '\\nJeff, Dec 29, on post-KYC build 1: the greeting is quieter, one line at the size of every bar title; the total and the pills are smaller; the Bitcoin pill shows the Bitcoin amount, with its dollar value under it, because a dollar figure beside the Bitcoin coin read as Bitcoin'
            '\\nClaude’s pass, each point waiting for Jeff: the profile circle in place of the frame’s back arrow (it opens Profile); the account line under the greeting, where the master has it; cents in the total; Refresh as an icon beside View All; the empty state (ROWS pill); the message for users outside El Salvador inside the card'
            '\\nBy the master’s rules where the frame differs: Receive and Send 60px tall; View All as a semibold underlined link; the two tabs that are not current in the muted grey, Regular. The current tab’s label is Bold (the frame asks for Extra Bold, which the prototype does not load), and the three tabs are evenly spaced')
DRAFT_ES = ('BORRADOR POST-KYC, sin aprobar. Del marco de Figma de Jeff 05_Hola-Juan: la barra azul marino, escanear, el total con USD, las dos píldoras de saldo, Recibir y Enviar lado a lado, la tarjeta blanca de Transacciones con sus filas, la barra de pestañas flotante'
            '\\nJeff, 29 dic, sobre las compilaciones post-KYC 2 y 3: Recibir y Enviar no son dorados; son el botón blanco con contorno de la app, porque Inicio no tiene una única acción principal. La pestaña actual es una píldora blanca con ícono y etiqueta en azul marino, no el dorado del marco. El aviso Confirma tu correo va bajo la barra, sobre los saldos, y empuja el resto hacia abajo mientras se muestra. Las píldoras de prueba de esta pantalla son un grupo tras la píldora ESTADOS'
            '\\nJeff, 29 dic, sobre la compilación post-KYC 1: el saludo es más discreto, una línea al tamaño de todos los títulos de barra; el total y las píldoras son más pequeños; la píldora de Bitcoin muestra la cantidad de Bitcoin, con su valor en dólares debajo, porque una cifra en dólares junto a la moneda de Bitcoin se leía como Bitcoin'
            '\\nAporte de Claude, cada punto a la espera de Jeff: el círculo de perfil en lugar de la flecha de regreso del marco (abre Perfil); la línea de cuenta bajo el saludo, donde la tiene el maestro; centavos en el total; Actualizar como ícono junto a Ver todas; el estado vacío (píldora FILAS); el mensaje para usuarios fuera de El Salvador dentro de la tarjeta'
            '\\nSegún las reglas del maestro donde el marco difiere: Recibir y Enviar de 60px de alto; Ver todas como enlace seminegrita subrayado; las dos pestañas que no son la actual en gris atenuado, Regular. La etiqueta de la pestaña actual va en Bold (el marco pide Extra Bold, que el prototipo no carga), y las tres pestañas tienen el mismo espacio entre sí')
def home_pk(t):
    a0, a1 = t.index('<!-- Header: solid navy. -->'), t.index('<!-- Prototype only: where the app thinks the user is. -->')
    old = t[a0:a1]
    # The email reminder keeps the master's own content, copy and box (white, a soft edge); it sits under the bar, above the balances.
    nudge = re.search(r'<sc-if value="\{\{showNudge\}\}" hint-placeholder-val="\{\{ false \}\}">\n(.*?)\n</sc-if>', old, re.S).group(1)
    nudge, c = re.subn(r'^<div role="region" aria-label="\{\{t\.nudgeTitle\}\}" style="[^"]*"',
                       '<div role="region" aria-label="{{t.nudgeTitle}}" style="flex: none; margin: 12px 20px 0; padding: 8px 2px 4px 14px; border-radius: 12px; background: #FFFFFF; box-shadow: 0 1px 1px rgba(27,39,87,0.25); display: flex; align-items: flex-start; gap: 4px"', nudge)
    assert c == 1
    body = open(PK + '/home_body.html', encoding='utf-8').read()
    parts = {'ICON_SCAN': icon_scan(), 'COIN_USD': svg('coin_usd', 'cu', '; width: 32px; height: 32.8px'), 'COIN_BTC': svg('coin_btc', 'cb', '; width: 32px; height: 32.8px'),
             'ICON_RECEIVE': svg('btn_receive', 'br'), 'ICON_SEND': svg('btn_send', 'bs'), 'ICON_REFRESH': ICON_REFRESH,
             'ICON_TX': svg('tx_arrow', 'tx'), 'NUDGE': nudge, 'TABBAR': tabbar('home', None, 'openProfile', '{{dim}}')}
    for k, v in parts.items():
        assert body.count('@@%s@@' % k) == 1, k
        body = body.replace('@@%s@@' % k, v)
    assert '@@' not in body
    t = t[:a0] + body + t[a1:]
    notes.append('Home: header to tab bar replaced (%d → %d chars)' % (len(old), len(body)))

    # The list's scrollbar, as the frame draws it: 4px, light blue, round.
    t = rep(t, '</style>\n</helmet>', '@supports not selector(::-webkit-scrollbar){[data-pk-scroll]{scrollbar-width:thin;scrollbar-color:#D3D6E3 transparent}}[data-pk-scroll]::-webkit-scrollbar{width:4px}[data-pk-scroll]::-webkit-scrollbar-button{display:none}[data-pk-scroll]::-webkit-scrollbar-track{background:transparent}[data-pk-scroll]::-webkit-scrollbar-thumb{background:#D3D6E3;border-radius:2px}\n</style>\n</helmet>', 'Home: scrollbar rule')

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
         + '<!-- Prototype only: STATES opens and closes the group of this screen\'s test pills (the column below it). -->\n'
         + '<button type="button" onClick="{{toggleStates}}" aria-expanded="{{statesOpen}}" aria-label="Prototype only: show or hide the test states of this screen" data-tip="Opens the test controls of this screen as one column: region, email, notifications, phone type, transactions and back. Tap again to close it." data-tip-es="Abre los controles de prueba de esta pantalla como una columna: región, correo, notificaciones, tipo de teléfono, transacciones y atrás. Toca de nuevo para cerrarla." style="position: absolute; right: 12px; top: 97px; ' + PILL + '">{{statesLabel}}</button>\n'
         + '<div data-pk-states="1" style="position: absolute; right: 12px; top: 131px; z-index: 30; display: {{statesDisplay}}; flex-direction: column; align-items: flex-end; gap: 6px">\n'
         + t[b0:b1].rstrip('\n') + '\n</div>\n\n' + t[b1:])
    notes.append('Home: test pills grouped behind STATES')

    # Copy.
    t = rep(t, "balances: 'Your balances',", "balances: 'Your balances', total: 'Your total balance:', openProfile: 'Open your profile',", 'Home: STR en')
    t = rep(t, "balances: 'Tus saldos',", "balances: 'Tus saldos', total: 'Tu saldo total:', openProfile: 'Abrir tu perfil',", 'Home: STR es')
    t = rep(t, "viewAll: 'Ver todo'", "viewAll: 'Ver todas'", 'Home: Ver todas')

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
            "      here: here,\n"
            "      // Test pills: STATES opens this screen's own test controls as one column; closed when the screen opens.\n"
            "      statesOpen: !!st.statesOpen, statesDisplay: st.statesOpen ? 'flex' : 'none',\n"
            "      statesLabel: (lang === 'es' ? 'ESTADOS' : 'STATES') + (st.statesOpen ? ' ▴' : ' ▾'),\n"
            "      toggleStates: function () { self.setState({ statesOpen: !st.statesOpen }); },\n"
            "      // ROWS pill: the sample transactions, or an account with none yet.\n"
            "      hasTx: !pkNoTx, noTx: pkNoTx,\n"
            "      txLabel: (lang === 'es' ? 'FILAS: ' : 'ROWS: ') + (pkNoTx ? '0' : '4'),\n"
            "      toggleTx: function () { self.setState({ noTx: !pkNoTx }); },\n", 'Home: values')
    # A Bitcoin row shows the dollar value with the Bitcoin amount under it, as the frame does (the master had them the other way round).
    t = rep(t, "['received', 'bitcoin', '+0.00006260 BTC', '+$5.00 USD'], ['sent', 'bitcoin', '-0.00006263 BTC', '-$5.00 USD']]",
            "['received', 'bitcoin', '+$5.00 USD', '0.00006260 BTC'], ['sent', 'bitcoin', '-$5.00 USD', '0.00006263 BTC']]", 'Home: sample rows')

    # DEV notes.
    t = rep(t, "      { k: L('Rule', 'Regla'), v: L('Placeholder of the app’s home screen.",
            "      { k: L('Draft', 'Borrador'), v: L('" + DRAFT_EN + "', '" + DRAFT_ES + "') },\n"
            "      { k: L('Rule', 'Regla'), v: L('Placeholder of the app’s home screen.", 'Home: DEV draft row')
    t = rep(t, "The label under the greeting names the open account; no switching inside the app. Greeting: the person’s name (Personal) or the company name (Business)",
            "The line under the greeting names the open account; no switching inside the app. Greeting: one line, the first name (Personal) or the company name on up to two lines (Business)", 'Home: DEV account en')
    t = rep(t, "La etiqueta bajo el saludo nombra la cuenta abierta; no se cambia de cuenta dentro de la app. Saludo: nombre de la persona (Personal) o del negocio (Negocio)",
            "La línea bajo el saludo nombra la cuenta abierta; no se cambia de cuenta dentro de la app. Saludo: una línea, el nombre de pila (Personal) o el nombre del negocio en hasta dos líneas (Negocio)", 'Home: DEV account es')
    t = rep(t, "Outside El Salvador the greeting, name and USD balance stay readable and nothing else responds. A message links to ChivoWallet.com/abroad",
            "Outside El Salvador the greeting, the name, the total and the dollar balance stay readable and nothing else responds. The message takes the place of the transactions and links to ChivoWallet.com/abroad", 'Home: DEV region en')
    t = rep(t, "Fuera de El Salvador el saludo, el nombre y el saldo en USD siguen legibles y nada más responde. Un mensaje enlaza a ChivoWallet.com/abroad",
            "Fuera de El Salvador el saludo, el nombre, el total y el saldo en dólares siguen legibles y nada más responde. El mensaje ocupa el lugar de las transacciones y enlaza a ChivoWallet.com/abroad", 'Home: DEV region es')
    t = rep(t, "Profile tab → Profile · Profile.dc.html\\nSend or Receive", "Profile tab or the profile circle → Profile · Profile.dc.html\\nSend or Receive", 'Home: DEV next en')
    t = rep(t, "Pestaña Perfil → Perfil · Profile.dc.html\\nEnviar o Recibir", "Pestaña Perfil o el círculo de perfil → Perfil · Profile.dc.html\\nEnviar o Recibir", 'Home: DEV next es')
    # The tray "Turn On Notifications": no handle (Jeff, Dec 29: "the line or grip was wrong because it means that the user can drag
    # which you cant"). The title keeps its 35px from the tray's top edge: 12 + 5 + 18 with the handle, 35px of padding without it,
    # which is how the master builds the trays that never had one (the phone number board). The master still draws this handle on 19
    # trays (Contact 1, Declaration 1, Document 5, DocumentBusiness 6, FundsBusiness 1, FundsPersonal 1, Home 1, Outcome 1, Pep 1,
    # Verifying 1); when a master build takes it off, this replacement finds nothing, fails, and is deleted.
    t = rep(t, 'aria-labelledby="notifTitle" style="position: absolute; left: 0; right: 0; bottom: 0; box-sizing: border-box; background: #FFFFFF; border-radius: 30px 30px 0 0; padding: 12px 20px 20px; display: flex; flex-direction: column">\n'
               '<div aria-hidden="true" style="align-self: center; width: 40px; height: 5px; border-radius: 999px; background: #D3D6E2; margin-bottom: 18px"></div>\n',
            'aria-labelledby="notifTitle" style="position: absolute; left: 0; right: 0; bottom: 0; box-sizing: border-box; background: #FFFFFF; border-radius: 30px 30px 0 0; padding: 35px 20px 20px; display: flex; flex-direction: column">\n', 'Home: tray without the handle')
    t = rep(t, "Continue goes to the phone's own prompt; Not now closes it. -->",
            "Continue goes to the phone's own prompt; Not now or a tap outside closes it. No handle: a tray is not dragged. -->", 'Home: tray comment')
    return t

# ---- Profile: the floating tab bar, and the panel ends above it ----------------------------------------------------
def profile_pk(t):
    t = rep(t, 'top: 144px; left: 0; right: 0; bottom: 70px; background: #FFFFFF; border-radius: 30px 30px 0 0; box-sizing: border-box;',
            'top: 144px; left: 0; right: 0; bottom: 95px; background: #FFFFFF; border-radius: 30px 30px 12px 12px; box-shadow: 0 1px 1px rgba(27,39,87,0.25); box-sizing: border-box;', 'Profile: panel')
    a0 = t.index('<!-- Tab bar as on Home; Profile is current. Home returns to Home; Convert does nothing. -->')
    a1 = t.index('</nav>', a0) + len('</nav>')
    t = t[:a0] + tabbar('profile', 'back', None) + t[a1:]
    notes.append('Profile: tab bar replaced')
    t = rep(t, "      { k: L('Rule', 'Regla'), v: L('The account’s email: view, add, change.",
            "      { k: L('Draft', 'Borrador'), v: L('POST-KYC DRAFT (post-KYC build %d): only the tab bar is new here, the floating pill of Home, and the white panel ends above it. The rows of the app’s Profile (Change Photo, ATM, Top Up, Automatic Conversion, Settings, More Information, Support) come with the next build', "
            "'BORRADOR POST-KYC (compilación post-KYC %d): aquí solo es nueva la barra de pestañas, la píldora flotante de Inicio, y el panel blanco termina sobre ella. Las filas del Perfil de la app (Cambiar foto, Cajero, Recargar, Conversión automática, Configuración, Más información, Soporte) llegan con la siguiente compilación') },\n"
            "      { k: L('Rule', 'Regla'), v: L('The account’s email: view, add, change." % (PK_BUILD, PK_BUILD), 'Profile: DEV draft row')
    return t

# ---- Main: opens on Home, the row of five at the top on Home, the standalone's label and change log ---------------------
# The standalone's own change-log entries, newest first; the master's log follows them.
PK_LOG = [
    ('POST-KYC 6 · ' + PK_STAMP + ' · Home, the tray “Turn On Notifications” (the panel that slides up at the first tap on Receive or Send): the handle at its top edge is gone, because a handle says the tray can be dragged and no tray can (Jeff: “the line or grip was wrong because it means that the user can drag which you cant”). The title stays 35px under the tray’s top edge, and Not Now or a tap outside still closes it. Only this tray changed here; the master draws the same handle on 19 trays, and those wait for a master build.',
     'POST-KYC 6 · ' + PK_STAMP + ' · Inicio, la bandeja “Activa las notificaciones” (el panel que sube al primer toque en Recibir o Enviar): el tirador de su borde superior desaparece, porque un tirador dice que la bandeja se puede arrastrar y ninguna se puede (Jeff: “the line or grip was wrong because it means that the user can drag which you cant”). El título sigue a 35 px del borde superior de la bandeja, y Ahora no o un toque fuera la cierran como antes. Aquí solo cambió esta bandeja; el máster dibuja el mismo tirador en 19 bandejas, que esperan una compilación del máster.'),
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

def main_pk(t, opens_on_home=True):
    q = lambda s: s.replace("'", "\\'")
    t = rep(t, "var rowLow = s.screen === 'welcome' || s.screen === 'netki' || s.screen === 'home';", "var rowLow = s.screen === 'welcome' || s.screen === 'netki';   // post-KYC: Home has a title bar now, so the row sits at the top there too", 'Main: row at the top on Home')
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
    return t

PASSES = {'Home': home_pk, 'Profile': profile_pk, 'Main': main_pk}

def canvas_pk():
    c = json.load(open(HERE + '/canvas.master.json', encoding='utf-8'))
    c['title'] = PK_TITLE
    c['createdOnFiles'] = {'v': 1, 'at': PK_CREATED}
    b = c['boards']
    b['Main.dc.html']['title'] = 'POST-KYC STANDALONE: opens on Home (plays the whole flow; JUMP reaches every screen of the master)'
    b['Home.dc.html']['title'] = 'POST-KYC DRAFT · Home after Jeff’s Figma frame 05_Hola-Juan, with Claude’s draft changes (see DEV)'
    b['Profile.dc.html']['title'] = 'POST-KYC DRAFT · Profile: the floating tab bar (the app’s rows come next)'
    c['notes']['flow']['text'] = ('POST-KYC STANDALONE · post-KYC build %d on master build %d (%s). Not the master. Drawn so far: Home, and the tab bar on Profile; both are drafts. '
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
    open(OUTPK + '/canvas.json', 'w', encoding='utf-8').write(json.dumps(canvas_pk(), indent=2, ensure_ascii=False) + '\n')
    open(HERE + '/postkyc.log', 'w', encoding='utf-8').write('\n'.join(notes) + '\n')
    print('post-KYC build %d on master build %d: %d edits; boards written to %s%s' % (PK_BUILD, B.BUILD, len(notes), OUTPK, '' if ids else '  (asset ids: the master\'s; pk/ids.json is missing)'))

if __name__ == '__main__':
    build_pk()
