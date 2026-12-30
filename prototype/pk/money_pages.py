"""The money pages of the post-KYC standalone: Receive Bitcoin and Send Dollars. First drafts, post-KYC build 17 (Dec 30, 2026).

They are the two screens on the Miro board "AFTER KYC - IN APP UX" that the standalone had not drawn: one capture each, and each one
screen of a flow whose other steps were never captured. Drawn here in the master's patterns; Jeff has not reviewed them.

For now they are layers of the Profile board, like the pages under Profile: Send Dollars opens from a saved contact of Chivo Contacts
and Receive Bitcoin lies under the top-up steps of ATMs, both pages of that board, and Home opens Receive Bitcoin through the flow
player. profile_pages.py builds the board and calls this module. When Send, Receive and Convert are captured whole and drawn, they
move to a board of their own.

Nothing of the captures is repeated: the QR code is a drawing that does not scan, the address is made up and cannot be a real one,
the contacts are the sample names of Chivo Contacts, the balance is the sample balance of Home.
"""
import random

PAGES = ['receive', 'send']

# ---- The QR code: a drawing ------------------------------------------------------------------------------------------
QR_N = 33      # modules per side: the size of a version 4 code, about what an address needs

def _modules(n=QR_N, seed=1730):
    """A grid that looks like a QR code and is not one: the three finder squares, the timing lines and the small alignment square
    are where a real code has them; every other module is random (a fixed seed, so every build draws the same picture). It holds
    no data and no error correction, so a scanner reads nothing from it. The middle is left empty for the coin."""
    rnd = random.Random(seed)
    g = [[rnd.random() < 0.48 for _ in range(n)] for _ in range(n)]
    def finder(r, c):
        for i in range(-1, 8):
            for j in range(-1, 8):
                rr, cc = r + i, c + j
                if 0 <= rr < n and 0 <= cc < n:
                    g[rr][cc] = (0 <= i <= 6 and 0 <= j <= 6) and (i in (0, 6) or j in (0, 6) or (2 <= i <= 4 and 2 <= j <= 4))
    finder(0, 0); finder(0, n - 7); finder(n - 7, 0)
    for k in range(8, n - 8):
        g[6][k] = g[k][6] = (k % 2 == 0)
    a = n - 7
    for i in range(-2, 3):
        for j in range(-2, 3):
            g[a + i][a + j] = max(abs(i), abs(j)) != 1
    m = n // 2
    for i in range(-4, 5):
        for j in range(-4, 5):
            g[m + i][m + j] = False
    return g

def qr_svg(px=200):
    g = _modules()
    d = []
    for r, row in enumerate(g):
        c = 0
        while c < QR_N:
            if row[c]:
                e = c
                while e < QR_N and row[e]: e += 1
                d.append('M%d %dh%dv1h-%dz' % (c, r, e - c, e - c))
                c = e
            else:
                c += 1
    return ('<svg aria-hidden="true" width="%d" height="%d" viewBox="0 0 %d %d" shape-rendering="crispEdges" style="display: block">'
            '<path d="%s" fill="#121A3A"></path></svg>' % (px, px, QR_N, QR_N, ''.join(d)))

def address(seed=412):
    """A made-up string in the shape of the app's Bitcoin addresses (62 characters, "bc1q" first). Three of its letters are b, i and o,
    which the address format never uses after "bc1", so no wallet accepts it as an address."""
    rnd = random.Random(seed)
    s = [rnd.choice('qpzry9x8gf2tvdw0s3jn54khce6mua7l') for _ in range(58)]
    s[7], s[26], s[45] = 'o', 'i', 'b'
    return 'bc1q' + ''.join(s)

CHECK = ('<svg aria-hidden="true" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="#1E5E23" stroke-width="3" stroke-linecap="round" stroke-linejoin="round" '
         'style="display: block; flex: none"><path d="M5 12.5l4.5 4.5L19 7.5"></path></svg>')
HIDDEN = 'position: absolute; width: 1px; height: 1px; margin: -1px; padding: 0; border: 0; overflow: hidden; clip: rect(0 0 0 0); white-space: nowrap'
# A key of the keypad: the master's key since build 863 (the app's white button: 60px, 12px corners, the 1.5px outline).
KEY = ('height: 60px; padding: 0; box-sizing: border-box; border: 1.5px solid rgba(18,26,58,0.5); border-radius: 12px; background: #FFFFFF; box-shadow: 0 1px 1px rgba(0,0,0,0.16); '
       'color: {{navy}}; font-family: inherit; font-size: 24px; font-weight: 600; letter-spacing: 0.01em; cursor: pointer')

def template(PP, coin):
    """The two pages. PP is profile_pages (its page frame and button styles); coin is Home's Bitcoin coin as inline markup."""
    P = {}
    def seg(key, on):
        # One half of the Dollars / Bitcoin choice. The chosen half is navy with white letters: the chosen state on a white screen with no
        # main action (post-KYC build 13). Only the Bitcoin side was captured, so the Dollars half does not answer.
        return ('<button type="button" aria-pressed="%s" data-pk-seg="%s" style="flex: 1; min-width: 0; height: 44px; padding: 0; border: 0; border-radius: 9px; background: %s; color: %s; '
                'font-family: inherit; font-size: 15px; font-weight: 600; letter-spacing: 0.01em; cursor: pointer">{{t.%s}}</button>'
                % ('true' if on else 'false', key, '#243374' if on else 'transparent', '#FFFFFF' if on else '#121A3A', key))
    P['receive'] = PP.page('pgReceive', 'recvBar', '\n'.join([
        '<!-- RECEIVE BITCOIN, a first draft (post-KYC build 17), from the app\'s one capture of "Receive BTC". The code and the address are one unit, in the light box of the email card: the QR code on white, the address, Copy. -->',
        '<div data-pk-box="receive" style="flex: none; border-radius: 12px; background: #EAECF5; padding: 16px 16px 4px; display: flex; flex-direction: column; align-items: center">',
        '<!-- The QR code: in the prototype a drawing that does not scan. Home\'s Bitcoin coin sits in its middle. -->',
        '<div role="img" aria-label="{{t.recvQr}}" style="position: relative; flex: none; width: 232px; height: 232px; box-sizing: border-box; padding: 16px; border-radius: 12px; background: #FFFFFF; box-shadow: 0 1px 1px rgba(27,39,87,0.25)">'
        + qr_svg(200) + '<span aria-hidden="true" style="position: absolute; left: 98px; top: 97.5px; display: block; width: 36px; height: 36.9px">' + coin + '</span></div>',
        '<!-- The address: two lines of equal length, for the eye only; it is copied as one string. -->',
        '<p data-pk-addr="1" style="margin: 14px 0 0; text-align: center; font-size: 14px; line-height: 20px; font-weight: 500; letter-spacing: 0.02em"><span style="display: block">{{addr1}}</span><span style="display: block">{{addr2}}</span></p>',
        '<!-- Copy: a link, as Edit and Resend Link of the email card. For three seconds after a tap it reads "Address copied." in its own place, so nothing on the screen moves; the hidden line says it to a screen reader. -->',
        '<button type="button" onClick="{{recvCopy}}" data-pk-copy="1" style="height: 44px; padding: 0 14px; border: 0; background: transparent; display: flex; align-items: center; gap: 6px; color: {{copyInk}}; font-family: inherit; font-size: 15px; font-weight: 600; cursor: pointer">'
        '<sc-if value="{{recvCopied}}" hint-placeholder-val="{{ false }}">' + CHECK + '</sc-if><span style="text-decoration: {{copyDeco}}; text-decoration-thickness: 1.5px; text-underline-offset: 3px">{{copyLabel}}</span></button>',
        '<span role="status" aria-live="polite" style="%s">{{copySaid}}</span>' % HIDDEN,
        '</div>',
        '<!-- Dollars or Bitcoin: two halves on a light track, the chosen one navy. -->',
        '<div role="group" aria-label="{{t.recvCur}}" style="flex: none; margin-top: 20px; display: flex; gap: 2px; padding: 3px; border-radius: 12px; background: #EAECF5; box-shadow: inset 0 1px 1px rgba(16,40,95,0.18)">'
        + seg('segUsd', False) + seg('segBtc', True) + '</div>',
        '<!-- Not captured, so they do nothing here: Receive With Lightning and Request Amount. Neither is the screen\'s main action, so nothing here is gold. -->',
        '<button type="button" style="%s">{{t.recvLightning}}</button>' % PP.LINK,
        '<div style="flex: 1; min-height: 12px"></div>',
        '<button type="button" style="%s">{{t.recvRequest}}</button>' % PP.WHITE,
    ]), back='receiveBack')

    key = lambda click, label, more='': '<button type="button" onClick="{{%s}}"%s style="%s">%s</button>' % (click, more, KEY, label)
    keys = ''.join(key('ak%d' % n, str(n)) + '\n' for n in range(1, 10))
    # The decimal point: the key of the digits, with a dot at the height of a full stop.
    keys += key('akPoint', '<span aria-hidden="true" style="display: block; width: 6px; height: 6px; margin: 16px auto 0; border-radius: 999px; background: {{navy}}"></span>', ' aria-label="{{t.keyPoint}}" data-pk-key="point"') + '\n'
    keys += key('ak0', '0') + '\n'
    keys += ('<button type="button" onClick="{{akDel}}" aria-label="{{t.keyDel}}" data-pk-key="del" style="height: 60px; padding: 0; border: 0; border-radius: 12px; background: transparent; display: flex; align-items: center; justify-content: center; cursor: pointer">'
             '<svg aria-hidden="true" width="28" height="28" viewBox="0 0 24 24" fill="none" stroke="{{navy}}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M21 4H8l-7 8 7 8h13a2 2 0 0 0 2-2V6a2 2 0 0 0-2-2z"></path><path d="M18 9l-6 6"></path><path d="M12 9l6 6"></path></svg></button>')
    P['send'] = PP.page('pgSend', 'sendBar', '\n'.join([
        '<!-- SEND DOLLARS, a first draft (post-KYC build 17), from the app\'s one capture of "Send dollars". The balance that can be sent, the amount and the recipient, centred as the total of Home; the keypad of the PIN screen with a decimal point; Continue; Change Recipient. -->',
        '<div style="flex: 1 1 0; min-height: 0"></div>',
        '<p style="flex: none; margin: 0; text-align: center; font-size: 14px; line-height: 18px">{{t.sendAvail}}<span style="margin-left: 5px; font-weight: 600">{{sendAvailAmt}}</span></p>',
        '<!-- The amount, as typed. The real field is visually hidden and takes a keyboard; the keypad writes to the same value. -->',
        '<input id="pkAmount" type="text" inputMode="none" autoComplete="off" aria-label="{{t.sendAmount}}" value="{{amt}}" onChange="{{onAmt}}" style="%s">' % HIDDEN,
        '<label for="pkAmount" style="flex: none; display: flex; justify-content: center; align-items: center; height: 58px; margin-top: 4px; cursor: text">'
        '<span aria-hidden="true" data-pk-amount="1" style="font-size: 48px; line-height: 58px; font-weight: 400; letter-spacing: -0.01em; color: {{amtInk}}; white-space: nowrap">{{amtText}}</span></label>',
        '<p style="flex: none; margin: 4px 0 0; text-align: center; font-size: 14px; line-height: 18px">{{t.sendTo}}<span style="margin-left: 5px; font-weight: 600">{{sendToName}}</span></p>',
        '<div style="flex: 1 1 0; min-height: 16px"></div>',
        '<!-- The keypad: the keys of the PIN screen (60px, 12px corners, the 1.5px outline, 10px apart) and a decimal point where that screen has a gap. -->',
        '<div data-keypad data-pk-keypad="amount" style="flex: none; display: grid; grid-template-columns: repeat(3, 1fr); gap: 10px">\n' + keys + '\n</div>',
        '<!-- Continue is off while the amount is zero. What follows it was not captured, so it does nothing here. -->',
        '<button type="button" disabled="{{sendOff}}" data-btn="primary" style="%s; margin-top: 20px">{{t.sendCont}}</button>' % PP.GOLD,
        '<!-- Change Recipient leads back to the list, so it is a link (a second button in the app). -->',
        '<button type="button" onClick="{{goContacts}}" style="%s">{{t.sendChange}}</button>' % PP.LINK,
    ]), back='goContacts')
    return P

# A row of Chivo Contacts: since build 17 the whole row is a button that opens Send Dollars to that contact (in the app a tap on a contact does).
def contact_row(PP, chev):
    return ('<li style="display: flex; border-bottom: 1px solid #EAECF5"><button type="button" onClick="{{c.open}}" data-pk-contact="1" style="display: flex; align-items: center; gap: 14px; width: 100%%; min-height: 56px; box-sizing: border-box; padding: 0; border: 0; '
            'background: transparent; text-align: left; color: {{navy}}; font-family: inherit; cursor: pointer"><span aria-hidden="true" style="width: 36px; height: 36px; flex: none; border-radius: 999px; background: #EAECF5; display: flex; align-items: center; justify-content: center; '
            'font-size: 13px; font-weight: 600">{{c.initials}}</span><span style="%s">{{c.name}}</span>' % PP.LLABEL + chev + '</button></li>')

STR_EN = ("recvBar: 'Receive Bitcoin', recvQr: 'QR code of your Bitcoin address', recvCopy: 'Copy', recvCopied: 'Address copied.', recvCur: 'Currency to receive', segUsd: 'Dollars', segBtc: 'Bitcoin', recvLightning: 'Receive With Lightning', recvRequest: 'Request Amount',\n"
          "    sendBar: 'Send Dollars', sendAvail: 'Available:', sendAmount: 'Amount in dollars', sendTo: 'Sending to:', sendCont: 'Continue', sendChange: 'Change Recipient', keyPoint: 'Decimal point', keyDel: 'Delete last digit',\n    ")
STR_ES = ("recvBar: 'Recibir Bitcoin', recvQr: 'Código QR de tu dirección de Bitcoin', recvCopy: 'Copiar', recvCopied: 'Dirección copiada.', recvCur: 'Moneda a recibir', segUsd: 'Dólares', segBtc: 'Bitcoin', recvLightning: 'Recibir con Lightning', recvRequest: 'Solicitar monto',\n"
          "    sendBar: 'Enviar dólares', sendAvail: 'Disponible:', sendAmount: 'Monto en dólares', sendTo: 'Enviar a:', sendCont: 'Continuar', sendChange: 'Cambiar destinatario', keyPoint: 'Punto decimal', keyDel: 'Borrar el último dígito',\n    ")

LOCALS = r'''    // ---- Money pages (post-KYC build 17, first drafts): Receive Bitcoin and Send Dollars. ----
    // The address is made up: three of its letters (b, i, o) never occur in a Bitcoin address after "bc1", so no wallet accepts it.
    var ADDR = '%(addr)s', addrHalf = Math.ceil(ADDR.length / 2);
    var recvCopied = !!s.recvCopied;
    // The amount as typed: digits and one decimal point, two decimals at most, six digits before the point. Every input (keypad, keyboard, paste) goes through this.
    var amt = s.amt || '';
    var amtClean = function (v) { v = String(v == null ? '' : v).replace(/[^0-9.]/g, ''); var i = v.indexOf('.'); if (i >= 0) v = v.slice(0, i + 1) + v.slice(i + 1).replace(/\./g, '').slice(0, 2); var p = v.split('.'); p[0] = p[0].replace(/^0+(?=\d)/, '').slice(0, 6); if (p.length > 1 && p[0] === '') p[0] = '0'; return p.length > 1 ? p[0] + '.' + p[1] : p[0]; };
    var amtParts = amt.split('.');
    var amtText = amt ? '$' + amtParts[0].replace(/\B(?=(\d{3})+(?!\d))/g, ',') + (amtParts.length > 1 ? '.' + amtParts[1] : '') : '$0.00';
    var amtKey = function (ch) { return function () { self.setState({ amt: amtClean(amt + ch) }); }; };
'''
VALUES = r'''      // ---- Money pages (post-KYC build 17, first drafts) ----
      pgReceive: pg === 'receive', pgSend: pg === 'send',
      // Receive Bitcoin: the address on two lines of equal length (for the eye only), and Copy, which reads "Address copied." for three seconds.
      addr1: ADDR.slice(0, addrHalf), addr2: ADDR.slice(addrHalf),
      recvCopied: recvCopied, copyLabel: recvCopied ? T.recvCopied : T.recvCopy, copySaid: recvCopied ? T.recvCopied : '', copyInk: recvCopied ? '#1E5E23' : navy, copyDeco: recvCopied ? 'none' : 'underline',
      recvCopy: function () { self.copied(); },
      // Back: to ATMs when Top Up at an ATM opened the screen, else to Home (the flow player's back).
      receiveBack: function () { if (s.recvVia === 'atm') self.go('atm'); else if (typeof self.props.back === 'function') self.props.back(); else self.go(''); },
      // Send Dollars: the dollar balance of Home, the contact that was tapped (the first sample contact when the page is opened by JUMP), the amount.
      sendAvailAmt: this.props.usd || '$10.35', sendToName: s.sendTo || CONTACTS[0],
      amt: amt, amtText: amtText, amtInk: amt ? navy : '#5C6279', sendOff: !(parseFloat(amt) > 0),
      onAmt: function (e) { self.setState({ amt: amtClean(e.target.value) }); },
      ak0: amtKey('0'), ak1: amtKey('1'), ak2: amtKey('2'), ak3: amtKey('3'), ak4: amtKey('4'), ak5: amtKey('5'), ak6: amtKey('6'), ak7: amtKey('7'), ak8: amtKey('8'), ak9: amtKey('9'),
      akPoint: amtKey('.'), akDel: function () { self.setState({ amt: amt.slice(0, -1) }); },
'''
METHODS = r'''  // Money pages (post-KYC build 17). Copy: the link reads "Address copied." for three seconds. Nothing is put on the clipboard in the prototype.
  copied() { var self = this; if (this.copyTimer) clearTimeout(this.copyTimer); this.setState({ recvCopied: true }); this.copyTimer = setTimeout(function () { self.copyTimer = null; self.setState({ recvCopied: false }); }, 3000); }
  // What belongs to one visit of a money page is dropped when the page is left, however it is left (a back arrow, JUMP): the copied line, the way
  // the screen was reached and the top-up steps over it; the typed amount.
  moneySync() { var p = this.pg(), was = this._moneyPg; this._moneyPg = p; if (was === undefined || was === p) return; var st = this.state || {};
    if (was === 'receive' && (st.recvCopied || st.recvVia || st.atmTray)) { if (this.copyTimer) { clearTimeout(this.copyTimer); this.copyTimer = null; } this.setState({ recvCopied: false, recvVia: null, atmTray: false }); }
    if (was === 'send' && st.amt) this.setState({ amt: '' }); }
  // DEV rows of the money pages: they take the place of Profile's rows while one of the two shows.
  moneyRows(pg, L) {
    var st = this.state || {};
    if (pg === 'receive') return [
      { k: L('Screen', 'Pantalla'), v: L('Receive Bitcoin', 'Recibir Bitcoin') + ' · Profile.dc.html (' + L('page receive', 'página receive') + ')' + (st.atmTray ? L(' (the top-up steps open over it)', ' (con los pasos de recarga abiertos encima)') : '') },
      { k: L('Draft', 'Borrador'), v: L('POST-KYC DRAFT (post-KYC build %(build)d): a first draft that Jeff has not reviewed. Drawn in the 4.0 patterns from the one capture of this screen in the app (“Receive BTC”). The part of the screen below that capture was not captured and is not drawn\nClaude’s calls, not decided: the names (the bar reads “Receive Bitcoin” and the two halves “Dollars” and “Bitcoin”, as Home and Send Dollars name them; the app reads “Receive BTC”, “USD” and “BTC”); the address on two lines of equal length; Copy as a link that confirms in its own place; Home’s Bitcoin coin in the middle of the code',
        'BORRADOR POST-KYC (compilación post-KYC %(build)d): un primer borrador que Jeff no ha revisado. Dibujado en los patrones 4.0 a partir de la única captura de esta pantalla en la app (“Receive BTC”). La parte de la pantalla bajo esa captura no se capturó y no se dibuja\nDecisiones de Claude, sin decidir: los nombres (la barra dice “Recibir Bitcoin” y las dos mitades “Dólares” y “Bitcoin”, como los nombran Inicio y Enviar dólares; la app dice “Receive BTC”, “USD” y “BTC”); la dirección en dos líneas de igual largo; Copiar como un enlace que confirma en su propio lugar; la moneda de Bitcoin de Inicio en el centro del código') },
      { k: L('Rule', 'Regla'), v: L('The code and the address are one unit, in one light box: the QR code on white, the address under it, then Copy\nThe address is shown on two lines of equal length. That is for the eye only: it is copied, shared and read out as one string\nCopy puts the address on the clipboard. For three seconds the link reads “Address copied.” in its own place, so nothing on the screen moves; a toast would do the same job\nDollars or Bitcoin: the chosen half is navy with white letters, the chosen state on a white screen that has no main action. The bar title names what is chosen\nReceive With Lightning is a link and Request Amount a white button. Neither is the screen’s main action, so nothing on this screen is gold',
        'El código y la dirección son una unidad, en un recuadro claro: el código QR sobre blanco, la dirección debajo y luego Copiar\nLa dirección se muestra en dos líneas de igual largo. Eso es solo para la vista: se copia, se comparte y se lee como una sola cadena\nCopiar pone la dirección en el portapapeles. Durante tres segundos el enlace dice “Dirección copiada.” en su propio lugar, así que nada se mueve en la pantalla; un aviso emergente cumpliría la misma función\nDólares o Bitcoin: la mitad elegida es azul marino con letras blancas, el estado elegido en una pantalla blanca sin acción principal. El título de la barra nombra lo elegido\nRecibir con Lightning es un enlace y Solicitar monto un botón blanco. Ninguno es la acción principal de la pantalla, así que nada aquí es dorado') },
      { k: L('Opens from', 'Se abre desde'), v: L('Home → Receive, after the notification step when that is due (Home, row Notifications). That Receive on Home opens this screen, and with Bitcoin chosen, is an assumption: no capture shows what Receive on Home opens\nProfile → ATM → Top Up at an ATM: the three steps come up as a tray over this screen, as in the app. Done, or a tap outside the tray, leaves the person on their code, to present it at the ATM',
        'Inicio → Recibir, después del paso de notificaciones cuando corresponde (Inicio, fila Notificaciones). Que Recibir en Inicio abra esta pantalla, y con Bitcoin elegido, es una suposición: ninguna captura muestra qué abre Recibir en Inicio\nPerfil → Cajero → Recargar en un cajero: los tres pasos aparecen como una bandeja sobre esta pantalla, como en la app. Listo, o un toque fuera de la bandeja, deja a la persona en su código, para presentarlo en el cajero') },
      { k: L('Not captured', 'Sin capturas'), v: L('So these do nothing here: the Dollars half; Receive With Lightning; Request Amount; whatever the screen holds below the capture', 'Así que aquí no hacen nada: la mitad Dólares; Recibir con Lightning; Solicitar monto; lo que la pantalla tenga bajo la captura') },
      { k: 'Demo', v: L('The code is a drawing and does not scan. The address is a made-up string with letters a Bitcoin address never has, so no wallet accepts it. Copy puts nothing on the clipboard', 'El código es un dibujo y no se puede escanear. La dirección es una cadena inventada con letras que una dirección de Bitcoin nunca tiene, así que ninguna billetera la acepta. Copiar no pone nada en el portapapeles') },
      { k: L('Back', 'Atrás'), v: L('Back → Home · Home.dc.html; when Top Up at an ATM opened the screen → ATMs', 'Atrás → Inicio · Home.dc.html; cuando la abrió Recargar en un cajero → Cajeros') }
    ];
    return [
      { k: L('Screen', 'Pantalla'), v: L('Send Dollars', 'Enviar dólares') + ' · Profile.dc.html (' + L('page send', 'página send') + ')' },
      { k: L('Draft', 'Borrador'), v: L('POST-KYC DRAFT (post-KYC build %(build)d): a first draft that Jeff has not reviewed. Drawn in the 4.0 patterns from the one capture of this screen in the app (“Send dollars”). Nothing after Continue was captured\nClaude’s calls, not decided: the balance as a plain line over the amount, as “Your total balance:” on Home (a pill in the app), and written “$10.35”, not “10.35 USD”, by Home’s rule; the amount on the white panel (in the app it sits in the header); Change Recipient as a link, because it leads back (a second button in the app); Continue off until an amount is typed',
        'BORRADOR POST-KYC (compilación post-KYC %(build)d): un primer borrador que Jeff no ha revisado. Dibujado en los patrones 4.0 a partir de la única captura de esta pantalla en la app (“Send dollars”). No se capturó nada después de Continuar\nDecisiones de Claude, sin decidir: el saldo como una línea simple sobre el monto, como “Tu saldo total:” en Inicio (una píldora en la app), y escrito “$10.35”, no “10.35 USD”, por la regla de Inicio; el monto sobre el panel blanco (en la app está en el encabezado); Cambiar destinatario como un enlace, porque lleva atrás (un segundo botón en la app); Continuar apagado hasta que se escribe un monto') },
      { k: L('Rule', 'Regla'), v: L('Amount: typed on the in-app keypad, the keys of the PIN screen plus a decimal point. The system keyboard does not open\nIt shows as it is typed, with “$” in front: digits, one decimal point, two decimals at most; “$0.00” in grey until something is typed\nAvailable is the dollar balance, exact, with cents, as on Home\nContinue is off while the amount is zero\nSending to names the contact that was tapped. Change Recipient returns to the list',
        'Monto: se escribe en el teclado de la app, las teclas de la pantalla del PIN más un punto decimal. El teclado del sistema no se abre\nSe muestra tal como se escribe, con “$” delante: dígitos, un punto decimal, dos decimales como máximo; “$0.00” en gris hasta que se escribe algo\nDisponible es el saldo en dólares, exacto, con centavos, como en Inicio\nContinuar está apagado mientras el monto es cero\nEnviar a nombra el contacto que se tocó. Cambiar destinatario vuelve a la lista') },
      { k: L('Opens from', 'Se abre desde'), v: L('Chivo Contacts → a saved contact, as in the app’s capture\nSend on Home: what it opens was not captured, so after the notification step it still does nothing', 'Contactos Chivo → un contacto guardado, como en la captura de la app\nEnviar en Inicio: no se capturó qué abre, así que después del paso de notificaciones todavía no hace nada') },
      { k: L('Not captured', 'Sin capturas'), v: L('Everything after Continue (the review, the confirmation, the result), so Continue does nothing here\nWhat the app does with an amount above the balance or above a limit, and every error\nWhere Change Recipient leads in the app: here it returns to Chivo Contacts', 'Todo lo que sigue a Continuar (la revisión, la confirmación, el resultado), así que Continuar no hace nada aquí\nQué hace la app con un monto mayor que el saldo o que un límite, y todo error\nAdónde lleva Cambiar destinatario en la app: aquí vuelve a Contactos Chivo') },
      { k: 'Demo', v: L('The contacts are sample names and the balance is Home’s sample balance. Opened by JUMP, the screen names the first sample contact\nNot built: the keypad’s pressed state, sound and vibration (the PIN screen’s row Keypad)', 'Los contactos son nombres de ejemplo y el saldo es el saldo de ejemplo de Inicio. Abierta con IR A, la pantalla nombra el primer contacto de ejemplo\nNo construido: el estado presionado del teclado, el sonido y la vibración (fila Teclado de la pantalla del PIN)') },
      { k: L('Back', 'Atrás'), v: L('Back → Chivo Contacts', 'Atrás → Contactos Chivo') }
    ];
  }
'''

PAGE_NAMES = "receive: L('Receive Bitcoin', 'Recibir Bitcoin'), send: L('Send Dollars', 'Enviar dólares')"

# JUMP rows, a section of their own (M · MONEY): key, page, English label and row, Spanish label and row.
JROWS = [('moneyReceive', 'receive', 'Receive Bitcoin (first draft)', 'Receive Bitcoin', 'Recibir Bitcoin (primer borrador)', 'Recibir Bitcoin'),
         ('moneySend', 'send', 'Send Dollars (first draft)', 'Send Dollars', 'Enviar dólares (primer borrador)', 'Enviar dólares')]
JSECTION = "{ key: 'money', head: 'MONEY', headEs: 'DINERO', letter: 'M', ids: [%s] }" % ','.join("'%s'" % r[0] for r in JROWS)

def locals_js():
    return LOCALS.replace('%(addr)s', address())

def methods_js(build):
    return METHODS.replace('%(build)d', str(build))
