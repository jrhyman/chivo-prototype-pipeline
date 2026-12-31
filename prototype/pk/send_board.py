"""Send: the board Send.dc.html of the post-KYC standalone (post-KYC build 26, Dec 31, 2026).

The second batch from the second Miro board ("SCREENSHOTS - POST KYC - IN APP FLOWS", Ben's map of the recordings of Dec 30), after History
(pk/history_board.py). Jeff, Dec 31, 2026, 10:45 AM ET, in the UI chat: "We now have many more screen shots for the post KYC flows. Can you
please carefully analyze them and then begins to add them into our post KYC prorotype?"

  page ''         Choose an Option: dollars or Bitcoin
  page 'who'      who gets it: a DUI or a phone number that is typed, a saved contact (a tray) or, for Bitcoin, an address or a Lightning invoice
  page 'amount'   the amount, on the in-app keypad (first drawn in post-KYC build 17 as a page of the Profile board; it lives here now).
                  A Lightning invoice says its own amount, so that send has no such page
  page 'confirm'  Confirm Send: the recipient, the amount, a note
  page 'pin'      the master's PIN screen, with one more purpose (PinEnter, purpose send)
  page 'done'     Request Received

Then History, with the notice Review Previous Operation on top, and the new transaction (pk/history_board.py).

Rules of the reskin (claude/chivo-postkyc-plan.md): the capture is the functional spec and nothing that was not captured is invented; where
the app and a 4.0 decision differ the 4.0 decision wins and the case goes to Jeff. Every call of Claude's is named in the DEV rows.

Post-KYC build 27 (the third batch): Bitcoin sent to an address or by Lightning, from the rows "Send BTC via Bitcoin address" and "Via Lightning".
In the captures the address belonged to a Chivo user, and the app listed that send as a transfer to that user, Approved; the Lightning payment
was listed as a Withdrawal, Pending (pk/history_board.py). An address outside Chivo was not captured.

Not captured (the board lists them for Jan 4): the scan button, send by QR, by NIT and by passport; every error.

Nothing of the captures is repeated: they hold testers' names, document numbers and phone numbers. The contacts are the sample names of
Chivo Contacts, the sample address and the sample invoice are made up (three of their letters are ones no wallet takes), and whatever a
reviewer types stays in the browser.
"""
import json, re
from history_board import SAMPLE_INVOICE, PROVIDER_OUT, made_up

BOARD = 'Send'
PAGES = ['', 'who', 'amount', 'confirm', 'pin', 'done']
CONTACTS = ['Ana Sofía Rivas', 'Carlos Menjívar', 'Elena Portillo', 'Jorge Alvarenga', 'Rosa Campos']   # Chivo Contacts' sample names (Profile board); the build checks that they agree
RATE = 100000      # dollars for one Bitcoin in the sample: Home's Bitcoin balance, 0.00032170 BTC, is $32.17
SAMPLE_ADDRESS = made_up('bc1q', 58, 2702)   # the shape of the app's own addresses, 62 characters; made up, as the sample invoice is (pk/history_board.py)
assert all(c in SAMPLE_ADDRESS[4:] for c in 'bio') and len(SAMPLE_ADDRESS) == 62

GOLD = ('flex: none; height: 60px; padding: 0; border-radius: 12px; border: 0; background: #F9AE00; color: #121A3A; font-family: inherit; font-size: 18px; font-weight: 600; letter-spacing: 0.01em; cursor: pointer; '
        'box-shadow: 0 1px 1px rgba(0,0,0,0.25), inset 0.5px 1px 0 rgba(255,255,255,0.75); text-shadow: 0 1px 0 rgba(255,255,255,0.5)')
WHITE = ('flex: none; height: 60px; padding: 0; box-sizing: border-box; border-radius: 12px; border: 1.5px solid rgba(18,26,58,0.5); background: #FFFFFF; color: #121A3A; font-family: inherit; font-size: 18px; '
         'font-weight: 600; letter-spacing: 0.01em; cursor: pointer; box-shadow: 0 1px 1px rgba(0,0,0,0.16)')
LINK = ('align-self: center; height: 44px; margin: 8px 0 -8px; padding: 0 14px; border: 0; background: transparent; font-family: inherit; font-size: 15px; font-weight: 600; color: #121A3A; '
        'text-decoration: underline; text-decoration-thickness: 1.5px; text-underline-offset: 3px; cursor: pointer')
# A field of the master: Document number, the phone number, Search saved contacts.
FIELD = ('flex: none; height: 56px; box-sizing: border-box; border-radius: 999px; border: 1px solid rgba(18,26,58,0.12); background: #EDEEF4; padding: 0 24px; font-family: inherit; font-size: 18px; color: #121A3A; '
         'box-shadow: inset 0 1px 1px rgba(16,40,95,0.22), 0 1px 1px #FFFFFF')
# The master's field of several lines (Address, the street address): the same ground and the same 18px, with 16px corners. A long string breaks anywhere.
AREA = ('flex: none; width: 100%; box-sizing: border-box; border-radius: 16px; border: 1px solid rgba(18,26,58,0.10); background: #EDEEF4; box-shadow: inset 0 1px 1px rgba(16,40,95,0.22), 0 1px 1px #FFFFFF; '
        'padding: 16px 20px; font-family: inherit; font-size: 18px; line-height: 1.4; color: {{navy}}; resize: none; overflow-wrap: anywhere; word-break: break-all')
# The list of Document type on Document Verification: the master's pattern for a short list in a form.
SELECT = ('width: 100%; height: 56px; box-sizing: border-box; appearance: none; -webkit-appearance: none; border-radius: 12px; border: 1px solid rgba(18,26,58,0.10); background: linear-gradient(180deg, #F3F4F8 0%, #DCDFEA 100%); '
          'padding: 0 44px 0 20px; font-family: inherit; font-size: 18px; font-weight: 500; letter-spacing: 0.02em; color: {{navy}}; cursor: pointer; box-shadow: 0 1px 0.5px rgba(16,39,95,0.25)')
SELECT_CHEV = ('<svg aria-hidden="true" width="14" height="9" viewBox="0 0 14 9" fill="none" stroke="#1B2757" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" style="position: absolute; right: 20px; top: 24px; pointer-events: none">'
               '<path d="M1 1l5.68 6.19L12.35 1"></path></svg>')
# A key of the keypad: the master's key since build 863 (60px, 12px corners, the 1.5px outline); the height follows the master's variable for short phones.
KEY = ('height: var(--kh, 60px); padding: 0; box-sizing: border-box; border: 1.5px solid rgba(18,26,58,0.5); border-radius: 12px; background: #FFFFFF; box-shadow: 0 1px 1px rgba(0,0,0,0.16); '
       'color: {{navy}}; font-family: inherit; font-size: 24px; font-weight: 600; letter-spacing: 0.01em; cursor: pointer')
PILL = ('z-index: 30; height: 28px; padding: 0 10px; border-radius: 999px; border: 1px solid #F9AE00; background: rgba(8, 6, 40, 0.9); color: #F9AE00; '
        'font-size: 10px; font-weight: 600; letter-spacing: 0.08em; cursor: pointer')
GREY = '#5C6279'      # the master's second text colour
BACK = ('<svg aria-hidden="true" width="27" height="27" viewBox="0 0 27 27" fill="none" stroke="#FFFFFF" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"><path d="M16.3125 7.3125L10.125 13.5L16.3125 19.6875"></path></svg>')
HIDDEN = 'position: absolute; width: 1px; height: 1px; margin: -1px; padding: 0; border: 0; overflow: hidden; clip: rect(0 0 0 0); white-space: nowrap'
PANEL = 'position: absolute; top: 144px; left: 0; right: 0; bottom: 0; background: #FFFFFF; border-radius: 30px 30px 0 0; box-sizing: border-box; padding: 35px 20px 20px; display: flex; flex-direction: column'
# The flag of El Salvador and the globe of an unknown code, as the phone number screen draws them.
FLAG_SV = ('<svg aria-hidden="true" width="21" height="14" viewBox="0 0 21 14" style="flex: none; border-radius: 2px"><rect width="21" height="14" fill="#0F47AF"></rect><rect y="4.67" width="21" height="4.66" fill="#FFFFFF"></rect>'
           '<path d="M10.5 5.1 12.7 8.9H8.3z" fill="#E3B23C"></path></svg>')
GLOBE = ('<svg aria-hidden="true" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="{{navy}}" stroke-width="1.8" stroke-linecap="round" style="flex: none"><circle cx="12" cy="12" r="9"></circle><path d="M3 12h18"></path>'
         '<path d="M12 3c3.2 3 3.2 15 0 18"></path><path d="M12 3c-3.2 3-3.2 15 0 18"></path></svg>')
CSS = ('/* Send (post-KYC build 26). A field that is being typed in has the gold ring of the Profile section; the list of the tray has the thin scrollbar of Home\'s list. */\n'
       'input:focus,select:focus,textarea:focus{outline:2px solid #F9AE00;outline-offset:1px}\n'
       '@supports not selector(::-webkit-scrollbar){[data-pk-scroll]{scrollbar-width:thin;scrollbar-color:#D3D6E3 transparent}}\n'
       '[data-pk-scroll]::-webkit-scrollbar{width:4px}[data-pk-scroll]::-webkit-scrollbar-button{display:none}[data-pk-scroll]::-webkit-scrollbar-track{background:transparent}'
       '[data-pk-scroll]::-webkit-scrollbar-thumb{background:#D3D6E3;border-radius:2px}\n')

# ---- Copy -------------------------------------------------------------------------------------------------------------------------------
# Titles and buttons in title case in English, sentence case in Spanish; the wording is the app's unless a copy rule of the master asks
# otherwise (the changes are listed in the record). The Spanish is a draft: the app's own Spanish was not captured.
STR_EN = ("back: 'Back', close: 'Close', barSend: 'Send', barUsd: 'Send Dollars', barBtc: 'Send Bitcoin', barConfirm: 'Confirm Send',\n"
          "    chooseTitle: 'Choose an Option', dollars: 'Dollars', bitcoin: 'Bitcoin', cont: 'Continue',\n"
          "    scanUsd: 'Scan Dollar QR', scanBtc: 'Scan Bitcoin QR', sendTo: 'Send to', kDui: 'DUI', kPhone: 'Phone', kNit: 'NIT', kPassport: 'Passport', kBtc: 'Bitcoin', kLightning: 'Lightning',\n"
          "    docDui: 'DUI number', docNit: 'NIT number', docPassport: 'Passport number', docBtc: 'Bitcoin address', docLightning: 'Lightning invoice', codeAria: 'Country code', phoneField: 'Phone number',\n"
          "    next: 'Next', chooseContact: 'Choose a Contact', manage: 'Manage Contacts', search: 'Search saved contacts', clearSearch: 'Clear search', noContacts: 'No saved contact matches.',\n"
          "    avail: 'Available:', sendingTo: 'Sending to:', change: 'Change Recipient', keyPoint: 'Decimal point', keyDel: 'Delete last digit', amtUsd: 'Amount in dollars', amtBtc: 'Amount in Bitcoin',\n"
          "    unitBtc: 'Enter Amount in Bitcoin', unitUsd: 'Enter Amount in Dollars',\n"
          "    confirmLead: 'Confirm you want to send to:', note: 'Add a note (optional)', confirm: 'Confirm', cancel: 'Cancel', pinIntro: 'Enter your PIN to send {a} to {w}.',\n"
          "    doneTitle: 'Request Received', doneBody: 'The service received the request. Check your history for its final status.', viewHistory: 'View History', backHome: 'Back to Home'")
STR_ES = ("back: 'Atrás', close: 'Cerrar', barSend: 'Enviar', barUsd: 'Enviar dólares', barBtc: 'Enviar Bitcoin', barConfirm: 'Confirmar envío',\n"
          "    chooseTitle: 'Elige una opción', dollars: 'Dólares', bitcoin: 'Bitcoin', cont: 'Continuar',\n"
          "    scanUsd: 'Escanear QR de dólares', scanBtc: 'Escanear QR de Bitcoin', sendTo: 'Enviar a', kDui: 'DUI', kPhone: 'Celular', kNit: 'NIT', kPassport: 'Pasaporte', kBtc: 'Bitcoin', kLightning: 'Lightning',\n"
          "    docDui: 'Número de DUI', docNit: 'Número de NIT', docPassport: 'Número de pasaporte', docBtc: 'Dirección de Bitcoin', docLightning: 'Factura Lightning', codeAria: 'Código de país', phoneField: 'Número de celular',\n"
          "    next: 'Siguiente', chooseContact: 'Elegir un contacto', manage: 'Administrar contactos', search: 'Buscar contactos guardados', clearSearch: 'Borrar búsqueda', noContacts: 'Ningún contacto guardado coincide.',\n"
          "    avail: 'Disponible:', sendingTo: 'Enviar a:', change: 'Cambiar destinatario', keyPoint: 'Punto decimal', keyDel: 'Borrar el último dígito', amtUsd: 'Monto en dólares', amtBtc: 'Monto en Bitcoin',\n"
          "    unitBtc: 'Ingresar el monto en Bitcoin', unitUsd: 'Ingresar el monto en dólares',\n"
          "    confirmLead: 'Confirma que quieres enviar a:', note: 'Agrega una nota (opcional)', confirm: 'Confirmar', cancel: 'Cancelar', pinIntro: 'Ingresa tu PIN para enviar {a} a {w}.',\n"
          "    doneTitle: 'Solicitud recibida', doneBody: 'El servicio recibió la solicitud. Revisa tu historial para ver su estado final.', viewHistory: 'Ver historial', backHome: 'Volver a Inicio'")


def _panel(flag, page, body, more=''):
    return ('<sc-if value="{{%s}}" hint-placeholder-val="{{ %s }}">\n<div data-pk-page="%s" style="%s%s">\n%s\n</div>\n</sc-if>'
            % (flag, 'true' if page == 'choose' else 'false', page, PANEL, more, body))


def _radio(key, on, pick, coin):
    """One of the two currencies: the master's radio row (its look comes from the base styles: button[role=radio]) with Home's coin."""
    return ('<button type="button" role="radio" aria-checked="{{%s}}" onClick="{{%s}}" data-pk-cur="%s" style="display: flex; align-items: center; justify-content: space-between; gap: 12px; box-sizing: border-box; height: 72px; '
            'padding: 0 18px 0 16px; font-family: inherit; font-size: 18px; font-weight: 600; letter-spacing: 0.01em; color: {{navy}}; text-align: left; cursor: pointer">'
            '<span style="display: flex; align-items: center; gap: 14px">%s<span>{{t.%s}}</span></span><span aria-hidden="true" style="flex: none; border-radius: 999px"></span></button>'
            % (on, pick, key, coin, 'dollars' if key == 'usd' else 'bitcoin'))


def _select(flag, sid, options):
    """The kind of ID. Its options are written out: a list tag takes nothing but options."""
    return ('<sc-if value="{{%s}}" hint-placeholder-val="{{ %s }}">\n<div style="position: relative; flex: none; margin-top: 8px">\n'
            '<select id="%s" value="{{kind}}" onChange="{{onKind}}" data-pk-kind="1" style="%s">\n%s\n</select>\n%s\n</div>\n</sc-if>'
            % (flag, 'true' if flag == 'isUsd' else 'false', sid, SELECT, '\n'.join('<option value="%s">{{t.%s}}</option>' % o for o in options), SELECT_CHEV))


def template(coins, icon_scan, success, icons):
    """The board's markup. coins: (dollars, Bitcoin) as inline markup, 36px wide; icon_scan: Home's scan icon in navy; success: the master's check mark
    (PIN reset done); icons: the close, search and clear icons of the master's list tray."""
    key = lambda click, label, more='': '<button type="button" onClick="{{%s}}"%s style="%s">%s</button>' % (click, more, KEY, label)
    keys = ''.join(key('ak%d' % n, str(n)) + '\n' for n in range(1, 10))
    keys += key('akPoint', '<span aria-hidden="true" style="display: block; width: 6px; height: 6px; margin: 16px auto 0; border-radius: 999px; background: {{navy}}"></span>', ' aria-label="{{t.keyPoint}}" data-pk-key="point"') + '\n'
    keys += key('ak0', '0') + '\n'
    keys += ('<button type="button" onClick="{{akDel}}" aria-label="{{t.keyDel}}" data-pk-key="del" style="height: var(--kh, 60px); padding: 0; border: 0; border-radius: 12px; background: transparent; display: flex; align-items: center; justify-content: center; cursor: pointer">'
             '<svg aria-hidden="true" width="28" height="28" viewBox="0 0 24 24" fill="none" stroke="{{navy}}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M21 4H8l-7 8 7 8h13a2 2 0 0 0 2-2V6a2 2 0 0 0-2-2z"></path><path d="M18 9l-6 6"></path><path d="M12 9l6 6"></path></svg></button>')
    L = []
    L.append('<!-- POST-KYC DRAFT (post-KYC build 26, Dec 31, 2026; build 27: Bitcoin to an address and by Lightning): Send, from Send on Home to Request Received. Drawn in the 4.0 patterns from\n'
             '     the app\'s captures of Dec 30 (Miro board "SCREENSHOTS - POST KYC - IN APP FLOWS", section SEND: Choose an option, Send dollars and Send Bitcoin, to a contact, via DUI, via phone,\n'
             '     via Bitcoin address and via Lightning). First drafts: Jeff has not reviewed them. Built by pk/send_board.py. The page pin is the master\'s PIN screen (PinEnter, purpose send). -->')
    L.append('<div data-lang="{{lang}}" style="width: var(--fw, 390px); height: var(--fh, 844px); position: relative; overflow: hidden; font-family: \'Articulat CF\', system-ui, sans-serif; background: #EAECF5; color: {{navy}}">')
    L.append('')
    L.append('<!-- The bar: the name of the flow. Request Received has no way back, so no arrow. Not drawn under the PIN screen, which has its own bar. -->')
    L.append('<sc-if value="{{hasBar}}" hint-placeholder-val="{{ true }}">')
    L.append('<div style="position: absolute; top: 0; left: 0; right: 0; height: 125px; background: {{navy}}">')
    L.append('<div style="position: relative; display: flex; align-items: center; gap: 12px; padding: 51px 20px 0">')
    L.append('<sc-if value="{{hasBack}}" hint-placeholder-val="{{ true }}">')
    L.append('<button type="button" aria-label="{{t.back}}" onClick="{{goBack}}" style="width: 45px; height: 45px; flex: none; border-radius: 12px; border: 0; background: rgba(255,255,255,0.12); box-shadow: 0 1px 1px rgba(27,39,87,0.25); display: flex; align-items: center; justify-content: center; cursor: pointer; padding: 0">' + BACK + '</button>')
    L.append('</sc-if>')
    L.append('<h1 style="flex: 1; margin: 0; padding-right: {{titlePad}}; text-align: center; color: #FFFFFF; font-size: 20px; line-height: 44px; font-weight: 400; letter-spacing: 0.01em; white-space: nowrap">{{barTitle}}</h1>')
    L.append('</div>\n</div>')
    L.append('</sc-if>')
    L.append('')
    # ---- page '': Choose an Option
    L.append('<!-- ===== Choose an Option: dollars or Bitcoin. One is always chosen, Dollars when the screen opens; Continue goes on. ===== -->')
    L.append(_panel('pgChoose', 'choose', '\n'.join([
        '<h2 id="pkChooseTitle" style="margin: 0 0 20px; font-size: 24px; line-height: 28px; font-weight: 600">{{t.chooseTitle}}</h2>',
        '<div role="radiogroup" aria-labelledby="pkChooseTitle" style="flex: none; display: flex; flex-direction: column; gap: 16px">',
        _radio('usd', 'usdOn', 'pickUsd', coins[0]),
        _radio('btc', 'btcOn', 'pickBtc', coins[1]),
        '</div>',
        '<div style="flex: 1; min-height: 20px"></div>',
        '<button type="button" onClick="{{chooseNext}}" data-btn="primary" style="%s">{{t.cont}}</button>' % GOLD,
    ])))
    L.append('')
    # ---- page 'who'
    L.append('<!-- ===== Who gets it: scan their code, type an ID of theirs, or choose a saved contact. ===== -->')
    L.append(_panel('pgWho', 'who', '\n'.join([
        '<!-- Scan: what it opens was not captured, so it does nothing here. The white button with the scan icon of Home. -->',
        '<button type="button" data-pk-scan="1" style="%s; display: flex; align-items: center; justify-content: center; gap: 9px">%s{{scanLabel}}</button>' % (WHITE, icon_scan),
        '<!-- The kind of ID: the labelled list of Document Verification (Document type). In the app the word DUI opens a tray, Send to, with a radio card per kind. -->',
        '<label for="{{kindFor}}" style="flex: none; margin-top: 24px; font-size: 16px; line-height: 24px; font-weight: 600; letter-spacing: 0.02em">{{t.sendTo}}</label>',
        _select('isUsd', 'pkKindUsd', [('dui', 'kDui'), ('phone', 'kPhone'), ('nit', 'kNit'), ('passport', 'kPassport')]),
        _select('isBtc', 'pkKindBtc', [('dui', 'kDui'), ('phone', 'kPhone'), ('nit', 'kNit'), ('passport', 'kPassport'), ('btcaddr', 'kBtc'), ('lightning', 'kLightning')]),
        '<!-- The ID itself. A DUI is written 00000000-0, as the master writes it; a NIT 0000-000000-000-0. -->',
        '<sc-if value="{{kindDoc}}" hint-placeholder-val="{{ true }}">',
        '<input id="pkDoc" type="text" inputMode="{{docMode}}" autoCapitalize="characters" autoComplete="off" aria-label="{{docAria}}" placeholder="{{docPh}}" value="{{docShown}}" onChange="{{onDoc}}" data-pk-field="doc" style="%s; margin-top: 12px">' % FIELD,
        '</sc-if>',
        '<!-- A Bitcoin address or a Lightning invoice (post-KYC build 27): the master\'s field of several lines, which grows with what it holds, so that the whole string can be checked.\n'
        '     In the app it is pasted from the clipboard; the address field is two lines high and the invoice field one. -->',
        '<sc-if value="{{kindDest}}" hint-placeholder-val="{{ false }}">',
        '<textarea id="pkDest" rows="{{destRows}}" autoCapitalize="off" autoCorrect="off" autoComplete="off" spellCheck="false" aria-label="{{docAria}}" placeholder="{{docPh}}" value="{{doc}}" onChange="{{onDoc}}" data-pk-field="dest" style="%s; margin-top: 12px"></textarea>' % AREA,
        '</sc-if>',
        '<!-- A phone number: the two fields of Your Phone Number, the country code (typed) and the number. In the app: a flag with +503 that opens a tray, Select your country. -->',
        '<sc-if value="{{kindPhone}}" hint-placeholder-val="{{ false }}">',
        '<div style="flex: none; margin-top: 12px; display: flex; gap: 10px">',
        '<label for="pkCode" style="flex: none; width: 104px; height: 56px; box-sizing: border-box; display: flex; align-items: center; gap: 6px; padding: 0 12px 0 18px; border-radius: 999px; background: #EDEEF4; border: 1px solid rgba(18,26,58,0.12); box-shadow: inset 0 1px 1px rgba(16,40,95,0.22), 0 1px 1px #FFFFFF; cursor: text">',
        '<sc-if value="{{flagSv}}" hint-placeholder-val="{{ true }}">' + FLAG_SV + '</sc-if>',
        '<sc-if value="{{flagEmojiOn}}" hint-placeholder-val="{{ false }}"><span aria-hidden="true" style="flex: none; font-size: 17px; line-height: 1">{{flagEmoji}}</span></sc-if>',
        '<sc-if value="{{flagGlobe}}" hint-placeholder-val="{{ false }}">' + GLOBE + '</sc-if>',
        '<span style="display: flex; align-items: center"><span aria-hidden="true" style="font-size: 18px; color: {{navy}}">+</span>'
        '<input id="pkCode" type="tel" autoComplete="off" aria-label="{{t.codeAria}}" value="{{code}}" onChange="{{onCode}}" data-pk-field="code" style="width: {{codeWidth}}; min-width: 12px; height: 24px; box-sizing: border-box; border: 0; padding: 0; margin: 0; background: transparent; font-family: inherit; font-size: 18px; color: {{navy}}"></span>',
        '</label>',
        '<input id="pkPhone" type="tel" autoComplete="off" aria-label="{{t.phoneField}}" placeholder="{{t.phoneField}}" value="{{phoneShown}}" onChange="{{onPhone}}" data-pk-field="phone" style="%s; flex: 1; min-width: 0; padding: 0 22px">' % FIELD.replace('flex: none; ', ''),
        '</div>',
        '</sc-if>',
        '<div style="flex: 1; min-height: 20px"></div>',
        '<!-- Next is off until the ID is complete. The saved contacts are the other way: a link, under the main button. -->',
        '<button type="button" disabled="{{nextOff}}" onClick="{{whoNext}}" data-btn="primary" style="%s">{{t.next}}</button>' % GOLD,
        '<button type="button" onClick="{{trayOpenTap}}" data-pk-choose-contact="1" style="%s">{{t.chooseContact}}</button>' % LINK,
    ])))
    L.append('<!-- Prototype only: FILL writes a sample value that passes into the field: a DUI, a phone number, a made-up Bitcoin address or a made-up Lightning invoice. The master\'s pill of that name. -->')
    L.append('<sc-if value="{{fillOn}}" hint-placeholder-val="{{ false }}">')
    L.append('<button type="button" onClick="{{fill}}" aria-label="Demo: fill the field with a sample value that passes" data-tip="Fills the field with a sample value that passes: a DUI, a phone number, a made-up Bitcoin address or a made-up Lightning invoice." '
             'data-tip-es="Llena el campo con un valor de muestra que pasa: un DUI, un número de celular, una dirección de Bitcoin inventada o una factura Lightning inventada." data-pk-fill="1" style="position: absolute; right: 12px; top: 97px; ' + PILL + '">{{fillLabel}}</button>')
    L.append('</sc-if>')
    L.append('<!-- The tray Choose a Contact: the master\'s list tray (Select Your Country on Contact Details): the title beside the round close button, the search, the list; no handle.\n'
             '     The saved contacts show at once and the search narrows them. Manage Contacts, at the foot, opens Chivo Contacts. A tap outside closes the tray too. The tray is as tall as that one\n'
             '     (720px of 844), whatever the list holds, so it does not jump while a search is typed. -->')
    L.append('<sc-if value="{{trayOpen}}" hint-placeholder-val="{{ false }}">')
    L.append('<button type="button" aria-label="{{t.close}}" onClick="{{trayClose}}" data-pk-backdrop="1" style="position: absolute; left: 0; top: 0; width: var(--fw, 390px); height: var(--fh, 844px); z-index: 20; border: 0; padding: 0; background: rgba(12, 11, 48, 0.5); cursor: default"></button>')
    L.append('<div role="dialog" aria-modal="true" aria-labelledby="pkTrayTitle" data-pk-tray="contacts" style="position: absolute; left: 0; right: 0; bottom: 0; z-index: 21; height: calc(var(--fh, 844px) - 124px); background: #FFFFFF; border-radius: 30px 30px 0 0; display: flex; flex-direction: column; padding: 27px 20px 0; box-sizing: border-box">')
    L.append('<div style="flex: none; display: flex; align-items: center; gap: 12px; margin-bottom: 16px">')
    L.append('<h2 id="pkTrayTitle" style="flex: 1; margin: 0; font-size: 24px; line-height: 28px; font-weight: 600">{{t.chooseContact}}</h2>')
    L.append('<button type="button" aria-label="{{t.close}}" onClick="{{trayClose}}" data-pk-tray-close="1" style="flex: none; width: 44px; height: 44px; border-radius: 999px; border: 0; background: #EAECF5; display: flex; align-items: center; justify-content: center; cursor: pointer; padding: 0">' + icons[0] + '</button>')
    L.append('</div>')
    L.append('<div style="position: relative; flex: none; margin-bottom: 8px">')
    L.append(icons[1])
    L.append('<input id="pkSearch" type="search" aria-label="{{t.search}}" placeholder="{{t.search}}" autoComplete="off" value="{{query}}" onChange="{{onQuery}}" data-pk-field="search" style="width: 100%; height: 52px; box-sizing: border-box; border-radius: 999px; border: 1px solid rgba(18,26,58,0.10); '
             'background: #EDEEF4; box-shadow: inset 0 1px 1px rgba(16,40,95,0.22), 0 1px 1px #FFFFFF; padding: 0 48px 0 46px; font-family: inherit; font-size: 18px; color: {{navy}}; -webkit-appearance: none; appearance: none">')
    L.append('<sc-if value="{{hasQuery}}" hint-placeholder-val="{{ false }}">')
    L.append('<button type="button" aria-label="{{t.clearSearch}}" onClick="{{clearQuery}}" style="position: absolute; right: 4px; top: 4px; width: 44px; height: 44px; border: 0; background: transparent; display: flex; align-items: center; justify-content: center; cursor: pointer; padding: 0">' + icons[2] + '</button>')
    L.append('</sc-if>')
    L.append('</div>')
    L.append('<div role="listbox" aria-label="{{t.chooseContact}}" data-pk-scroll="1" style="flex: 1 1 0; min-height: 0; overflow-y: auto; margin: 0 -20px; padding: 0 20px">')
    L.append('<sc-for list="{{contactList}}" as="c" hint-placeholder-count="5">')
    L.append('<button type="button" role="option" aria-selected="false" onClick="{{c.pick}}" data-pk-contact="1" style="width: 100%; min-height: 56px; display: flex; align-items: center; gap: 14px; border: 0; border-bottom: 1px solid #DFE2EC; background: transparent; padding: 0 4px; '
             'font-family: inherit; color: {{navy}}; text-align: left; cursor: pointer"><span aria-hidden="true" style="width: 36px; height: 36px; flex: none; border-radius: 999px; background: #EAECF5; display: flex; align-items: center; justify-content: center; '
             'font-size: 13px; font-weight: 600">{{c.initials}}</span><span style="flex: 1; min-width: 0; font-size: 16px; line-height: 20px; font-weight: 500">{{c.name}}</span></button>')
    L.append('</sc-for>')
    L.append('<sc-if value="{{noContacts}}" hint-placeholder-val="{{ false }}">\n<p role="status" style="margin: 24px 4px 0; font-size: 15px; line-height: 1.45; color: %s">{{t.noContacts}}</p>\n</sc-if>' % GREY)
    L.append('</div>')
    L.append('<div style="flex: none; display: flex; flex-direction: column; padding: 0 0 20px">')
    L.append('<button type="button" onClick="{{manage}}" data-pk-manage="1" style="%s">{{t.manage}}</button>' % LINK)
    L.append('</div>')
    L.append('</div>')
    L.append('</sc-if>')
    L.append('')
    # ---- page 'amount'
    L.append('<!-- ===== The amount: the balance that can be sent, the amount as typed, the recipient; the keypad of the PIN screen with a decimal point; Continue; Change Recipient.\n'
             '     When Bitcoin is sent the amount is typed in dollars with the Bitcoin amount under it; the link under the recipient turns the two round. ===== -->')
    L.append(_panel('pgAmount', 'amount', '\n'.join([
        '<div style="flex: 1 1 0; min-height: 0"></div>',
        '<p data-pk-avail="1" style="flex: none; margin: 0; text-align: center; font-size: 14px; line-height: 18px">{{t.avail}}<span style="margin-left: 5px; font-weight: 600">{{availText}}</span></p>',
        '<!-- The amount, as typed. The real field is visually hidden and takes a keyboard; the keypad writes to the same value. -->',
        '<input id="pkAmount" type="text" inputMode="none" autoComplete="off" aria-label="{{amtAria}}" value="{{amt}}" onChange="{{onAmt}}" style="%s">' % HIDDEN,
        '<label for="pkAmount" style="flex: none; display: flex; justify-content: center; align-items: center; height: 58px; margin-top: 4px; cursor: text">'
        '<span aria-hidden="true" data-pk-amount="1" style="font-size: {{amtSize}}; line-height: 58px; font-weight: 400; letter-spacing: -0.01em; color: {{amtInk}}; white-space: nowrap">{{amtText}}</span></label>',
        '<sc-if value="{{isBtc}}" hint-placeholder-val="{{ false }}">',
        '<p data-pk-other="1" style="flex: none; margin: 0 0 4px; text-align: center; font-size: 14px; line-height: 18px; color: %s">{{otherText}}</p>' % GREY,
        '</sc-if>',
        '<!-- The recipient follows the words on their line; a Bitcoin address, which is one long string, stands under them on lines of its own. -->',
        '<p data-pk-to="1" style="flex: none; margin: 4px 0 0; text-align: center; font-size: 14px; line-height: 18px"><span style="white-space: nowrap">{{t.sendingTo}}</span><span style="display: {{toShow}}; margin-left: {{toGap}}; font-weight: 600; overflow-wrap: anywhere">{{whoText}}</span></p>',
        '<sc-if value="{{isBtc}}" hint-placeholder-val="{{ false }}">',
        '<button type="button" onClick="{{toggleUnit}}" data-pk-unit="1" style="%s">{{unitLabel}}</button>' % LINK.replace('margin: 8px 0 -8px', 'margin: 2px 0 -8px'),
        '</sc-if>',
        '<div style="flex: 1 1 0; min-height: 16px"></div>',
        '<div data-keypad data-pk-keypad="amount" style="flex: none; display: grid; grid-template-columns: repeat(3, 1fr); gap: 10px">\n' + keys + '\n</div>',
        '<!-- Continue is off while the amount is zero. Not captured: an amount above the balance; here Continue stays off for it. -->',
        '<button type="button" disabled="{{amtOff}}" onClick="{{amtNext}}" data-btn="primary" style="%s; margin-top: 20px">{{t.cont}}</button>' % GOLD,
        '<!-- Change Recipient leads back, so it is a link (a second button in the app). -->',
        '<button type="button" onClick="{{changeWho}}" style="%s">{{t.change}}</button>' % LINK,
    ])))
    L.append('')
    # ---- page 'confirm'
    L.append('<!-- ===== Confirm Send: who gets it, how much, and a note that is optional. For a DUI, a phone number or an address the app shows what was typed and no name. A Lightning invoice\n'
             '     comes here straight from the page who, with the amount it says. ===== -->')
    L.append(_panel('pgConfirm', 'confirm', '\n'.join([
        '<p style="flex: none; margin: 0; text-align: center; font-size: 14px; line-height: 18px">{{t.confirmLead}}</p>',
        '<!-- A name, a DUI or a phone number is large. An address is smaller, and an invoice is in the small text of a long value, in the light box: both whole, as the app shows them. -->',
        '<p data-pk-who="1" style="flex: none; margin: 6px 0 0; padding: {{whoPad}}; border-radius: 12px; background: {{whoBg}}; text-align: {{whoAlign}}; font-size: {{whoSize}}; line-height: {{whoLine}}; font-weight: {{whoWeight}}; overflow-wrap: anywhere">{{whoText}}</p>',
        '<p data-pk-sum="1" style="flex: none; margin: 10px 0 0; text-align: center; font-size: {{sumSize}}; line-height: 58px; font-weight: 400; letter-spacing: -0.01em; white-space: nowrap">{{sumText}}</p>',
        '<sc-if value="{{isBtc}}" hint-placeholder-val="{{ false }}">',
        '<p data-pk-other="1" style="flex: none; margin: 0; text-align: center; font-size: 14px; line-height: 18px; color: %s">{{sumOther}}</p>' % GREY,
        '</sc-if>',
        '<input id="pkNote" type="text" autoComplete="off" aria-label="{{t.note}}" placeholder="{{t.note}}" value="{{note}}" onChange="{{onNote}}" data-pk-field="note" style="%s; margin-top: 24px">' % FIELD,
        '<div style="flex: 1; min-height: 20px"></div>',
        '<!-- Confirm goes on to the PIN: nothing is sent before it. Cancel ends the send, so it is a link (a second button in the app). -->',
        '<button type="button" onClick="{{confirmNext}}" data-btn="primary" style="%s">{{t.confirm}}</button>' % GOLD,
        '<button type="button" onClick="{{cancel}}" data-pk-cancel="1" style="%s">{{t.cancel}}</button>' % LINK,
    ])))
    L.append('')
    # ---- page 'pin'
    L.append('<!-- ===== The PIN: the master\'s PIN screen with one more purpose (PinEnter, purpose send; pk/send_board.py: pinenter). The send goes out at the sixth digit, as in the app. ===== -->')
    L.append('<sc-if value="{{pgPin}}" hint-placeholder-val="{{ false }}">\n<div data-pk-page="pin" style="position: absolute; left: 0; top: 0; width: var(--fw, 390px); height: var(--fh, 844px); z-index: 6">\n'
             '<dc-import name="PinEnter" lang="{{lang}}" langPill="{{noPill}}" navy="{{navy}}" purpose="send" bar="{{barTitle}}" summary="{{pinSummary}}" next="{{pinNext}}" back="{{pinBack}}" forgot="{{pinForgot}}" hint-size="390px,844px">\n</dc-import>\n</div>\n</sc-if>')
    L.append('')
    # ---- page 'done'
    L.append('<!-- ===== Request Received: the master\'s check mark, the heading and the sentence, as PIN reset done; then what was sent, in the light box of things that are not tappable.\n'
             '     The screen says that the request was received, not that the money arrived: the sentence sends the person to History. ===== -->')
    L.append(_panel('pgDone', 'done', '\n'.join([
        '<div aria-hidden="true" style="width: 84px; height: 84px; flex: none">' + success + '</div>',
        '<h2 style="flex: none; margin: 24px 0 0; font-size: 24px; line-height: 28px; font-weight: 600">{{t.doneTitle}}</h2>',
        '<p style="flex: none; margin: 14px 0 0; font-size: 14px; line-height: 18px; letter-spacing: 0.02em">{{t.doneBody}}</p>',
        '<div data-pk-receipt="1" style="flex: none; align-self: stretch; margin-top: 24px; border-radius: 12px; background: #EAECF5; padding: 18px 16px; display: flex; flex-direction: column; align-items: center">',
        '<span data-pk-sum="1" style="font-size: 28px; line-height: 34px; font-weight: 600; white-space: nowrap">{{sumText}}</span>',
        '<sc-if value="{{isBtc}}" hint-placeholder-val="{{ false }}"><span style="font-size: 14px; line-height: 18px; color: %s">{{sumOther}}</span></sc-if>' % GREY,
        '<span data-pk-who="1" style="margin-top: 10px; font-size: {{rcSize}}; line-height: {{rcLine}}; font-weight: {{rcWeight}}; overflow-wrap: anywhere">{{whoText}}</span>',
        '<sc-if value="{{hasNote}}" hint-placeholder-val="{{ false }}"><span data-pk-note="1" style="margin-top: 4px; font-size: 14px; line-height: 18px; color: %s; overflow-wrap: anywhere">{{noteShown}}</span></sc-if>' % GREY,
        '</div>',
        '<div style="flex: 1; min-height: 20px"></div>',
        '<button type="button" onClick="{{viewHistory}}" data-btn="primary" style="%s; align-self: stretch">{{t.viewHistory}}</button>' % GOLD,
        '<button type="button" onClick="{{backHome}}" style="%s">{{t.backHome}}</button>' % LINK,
    ]), '; align-items: center; text-align: center'))
    L.append('')
    L.append('<!-- Prototype only: language pill for a board opened on its own; hidden in the flow. -->')
    L.append('<sc-if value="{{langPill}}" hint-placeholder-val="{{ false }}">')
    L.append('<button type="button" onClick="{{toggleLang}}" aria-label="Prototype only: switch language" data-tip="Switches this screen between English and Spanish." data-tip-es="Cambia esta pantalla entre inglés y español." data-tip-at="above left" '
             'style="position: absolute; left: 12px; bottom: 12px; ' + PILL + '">{{langLabel}}</button>')
    L.append('</sc-if>')
    L.append('</div>')
    return '\n'.join(L)


PROPS = ('{"lang":{"editor":"enum","options":["en","es"],"default":"en","section":"Language"},"langPill":{"editor":null},"navy":{"editor":"color","options":["#121A3A","#101A3C"],"default":"#121A3A","section":"Theme"},'
         '"page":{"editor":"enum","options":["","who","amount","confirm","pin","done"],"default":"","section":"Flow"},"from":{"editor":"enum","options":["home","contacts"],"default":"home","section":"Flow"},'
         '"to":{"editor":"text","default":"","section":"Flow"},"via":{"editor":"enum","options":["","btcaddr","lightning"],"default":"","section":"Flow"},"usd":{"editor":"text","default":"$10.35","section":"Sample data"},"btc":{"editor":"text","default":"0.00032170","section":"Sample data"},'
         '"sent":{"editor":null},"onPage":{"editor":null},"onSent":{"editor":null},"history":{"editor":null},"home":{"editor":null},"manage":{"editor":null},"changePin":{"editor":null},"back":{"editor":null},"report":{"editor":null},'
         '"$preview":{"width":390,"height":844}}')

SCRIPT = r'''// Copy, both languages (the Spanish is a draft: the app's own Spanish was not captured).
var STR = {
  en: { %(str_en)s },
  es: { %(str_es)s }
};
var PAGES = %(pages)s;
// The sample contacts of Chivo Contacts (Profile board), and the sample price: Home's Bitcoin balance, 0.00032170 BTC, is $32.17.
var CONTACTS = %(contacts)s;
var RATE = %(rate)d;
function initials(name) { return (name || '').trim().split(/\s+/).slice(0, 2).map(function (w) { return w.charAt(0).toUpperCase(); }).join(''); }
function pkNum(v) { return parseFloat(String(v == null ? '' : v).replace(/[^0-9.]/g, '')) || 0; }
function usdText(cents) { var p = (cents / 100).toFixed(2).split('.'); return '$' + p[0].replace(/\B(?=(\d{3})+(?!\d))/g, ',') + '.' + p[1]; }
function btcText(sats) { return (sats / 1e8).toFixed(8) + ' BTC'; }
// The amount as typed: digits and one decimal point, two decimals at most for dollars and eight for Bitcoin, six digits before the point. Every input (keypad, keyboard, paste) goes through this.
function amtClean(v, dec) { v = String(v == null ? '' : v).replace(/[^0-9.]/g, ''); var i = v.indexOf('.'); if (i >= 0) v = v.slice(0, i + 1) + v.slice(i + 1).replace(/\./g, '').slice(0, dec); var p = v.split('.'); p[0] = p[0].replace(/^0+(?=\d)/, '').slice(0, 6); if (p.length > 1 && p[0] === '') p[0] = '0'; return p.length > 1 ? p[0] + '.' + p[1] : p[0]; }
// A DUI and a NIT as the master writes them (Document Verification): 00000000-0 and 0000-000000-000-0. Digits only are stored.
function fmtDui(d) { return d.length > 8 ? d.slice(0, 8) + '-' + d.slice(8) : d; }
function fmtNit(d) { return [d.slice(0, 4), d.slice(4, 10), d.slice(10, 13), d.slice(13, 14)].filter(function (x) { return x; }).join('-'); }
// A phone number: the country code is typed, as on Your Phone Number. That screen knows every country (the real app should use libphonenumber for all of it);
// here the three codes of the app's own list are enough: [country, fewest digits, most digits]. Any other code takes 6 to 12 digits, as there.
var PHONES = { '503': ['SV', 8, 8], '1': ['US', 10, 10], '52': ['MX', 10, 10] };
function phoneLimits(code) { var p = PHONES[code]; return p ? [p[1], p[2]] : [6, 12]; }
function phoneFmt(code, d) {
  if (!d) return '';
  if (code === '1') { if (d.length <= 3) return '(' + d; if (d.length <= 6) return '(' + d.slice(0, 3) + ') ' + d.slice(3); return '(' + d.slice(0, 3) + ') ' + d.slice(3, 6) + '-' + d.slice(6); }
  if (code === '52') { if (d.length <= 2) return d; if (d.length <= 6) return d.slice(0, 2) + ' ' + d.slice(2); return d.slice(0, 2) + ' ' + d.slice(2, 6) + ' ' + d.slice(6); }
  if (code === '503') return d.length <= 4 ? d : d.slice(0, 4) + '-' + d.slice(4);
  return d.replace(/(\d{3})(?=\d)/g, '$1 ');
}
function flagOf(iso) { return iso ? String.fromCodePoint(127397 + iso.charCodeAt(0), 127397 + iso.charCodeAt(1)) : ''; }
// ---- Post-KYC build 27: Bitcoin to an address or by Lightning. What the app itself checks was not captured; these are the shapes the demo takes.
// An address: "bc1" and 25 to 59 letters and digits, or "1" or "3" and 25 to 34. An invoice: "ln", the network, and 40 characters or more.
function isAddr(v) { return /^(bc1[a-z0-9]{25,59}|[13][a-zA-Z0-9]{25,34})$/i.test(String(v || '')); }
function isInvoice(v) { return /^ln(bc|tb|bcrt)[a-z0-9]{40,}$/i.test(String(v || '')); }
// A Lightning invoice says its own amount, after "ln" and the network: digits and one letter, m, u, n or p (a thousandth, a millionth, a billionth, a trillionth of a
// Bitcoin), then "1". "lnbc20u1…" asks for 0.00002000 BTC. In satoshis, rounded; 0 when the invoice names no amount.
function lnSats(v) { var m = /^ln(?:bc|tb|bcrt)(\d+)([munp])1/i.exec(String(v || '')); if (!m) return 0; return Math.round(parseInt(m[1], 10) * { m: 1e5, u: 100, n: 0.1, p: 0.0001 }[m[2].toLowerCase()]); }
// An address or an invoice where it is only named, not read: its first ten and its last six characters.
function pkShort(v) { v = String(v || ''); return v.length > 24 ? v.slice(0, 10) + '…' + v.slice(-6) : v; }
// The samples that FILL writes and that a page opened by JUMP shows. Made up: each holds three letters that no address and no invoice can hold, so no wallet takes it.
var SAMPLE_ADDRESS = '%(address)s', SAMPLE_INVOICE = '%(invoice)s', PROVIDER_OUT = '%(provider)s';
class Component extends DCLogic {
  // Send (post-KYC build %(build)d). In the flow the flow player holds the page (props page, onPage), so that JUMP, SCREEN NAME and the back arrow agree; opened on its own, the board
  // holds it. What belongs to one send is the board's own: cur usd | btc; kind, doc, code, number: the ID being typed; who: the recipient once it is set ({ type: contact | dui | phone |
  // btcaddr | lightning }; an invoice carries its amount, sats); prop via: a page opened by JUMP for an address or an invoice, which then shows the sample one;
  // amt: the amount as typed, in unit usd | btc; note; tray: Choose a Contact is open; query: its search; sent: the transaction this send made.
  constructor(props) { super(props); this.state = { cur: 'usd', kind: 'dui', doc: '', code: '503', number: '', who: null, amt: '', unit: 'usd', note: '', tray: false, query: '', sent: null }; this.lastReport = ''; }
  held() { return typeof this.props.onPage === 'function'; }
  pg() { var s = this.state || {}; var p = this.held() ? (this.props.page || '') : (s.pg != null ? s.pg : (this.props.page || '')); return PAGES.indexOf(p) >= 0 ? p : ''; }
  go(p) { if (this.held()) this.props.onPage(p); else this.setState({ pg: p }); }
  // Opened from Chivo Contacts (a tap on a saved contact, as in the app): the amount for that contact, in dollars; the way back is Chivo Contacts.
  viaContacts() { return (this.props.from || 'home') === 'contacts'; }
  // The way in by JUMP for Bitcoin to an address or by Lightning (prop via), while no recipient was set in this visit.
  jumped() { var s = this.state || {}, v = this.props.via; return !s.who && !this.viaContacts() && (v === 'btcaddr' || v === 'lightning') ? v : ''; }
  cur() { var s = this.state || {}; return !this.viaContacts() && (s.cur === 'btc' || this.jumped()) ? 'btc' : 'usd'; }
  // The recipient. A page opened without one (JUMP, or the board on its own) names the first sample contact, or the sample address or invoice.
  who() {
    var s = this.state || {}, j = this.jumped();
    if (s.who) return s.who;
    if (j === 'lightning') return { type: 'lightning', value: SAMPLE_INVOICE, sats: lnSats(SAMPLE_INVOICE) };
    if (j === 'btcaddr') return { type: 'btcaddr', value: SAMPLE_ADDRESS };
    return { type: 'contact', name: this.props.to || CONTACTS[0] };
  }
  whoText() { var w = this.who(); return w.type === 'dui' ? 'DUI ' + fmtDui(w.value) : (w.type === 'phone' ? '+' + w.code + ' ' + phoneFmt(w.code, w.number) : (w.type === 'btcaddr' || w.type === 'lightning' ? w.value : w.name)); }
  // The recipient where a sentence only names it (the PIN screen): an address or an invoice by its two ends.
  whoShort() { var w = this.who(); return w.type === 'btcaddr' || w.type === 'lightning' ? pkShort(w.value) : this.whoText(); }
  // The amount in cents and, for Bitcoin, in satoshis (hundred-millionths), with the balance it comes out of. A page after the amount that is opened without one (JUMP) shows $1.00.
  sums() {
    var s = this.state || {}, btc = this.cur() === 'btc', p = this.pg(), raw = s.amt || ((p === 'confirm' || p === 'pin' || p === 'done') ? '1' : ''), n = parseFloat(raw) || 0, cents, sats = 0;
    var w = this.who();
    if (btc && w.type === 'lightning' && (p === 'confirm' || p === 'pin' || p === 'done')) { sats = w.sats; cents = Math.round(sats * RATE / 1e6); }   // the invoice's own amount
    else if (!btc) cents = Math.round(n * 100);
    else if (s.unit === 'btc' && s.amt) { sats = Math.round(n * 1e8); cents = Math.round(sats * RATE / 1e6); }
    else { cents = Math.round(n * 100); sats = Math.round(cents * 1e6 / RATE); }
    var availC = Math.round(pkNum(this.props.usd || '$10.35') * 100), availS = Math.round(pkNum(this.props.btc || '0.00032170') * 1e8);
    return { btc: btc, cents: cents, sats: sats, availC: availC, availS: availS, ok: btc ? (sats > 0 && sats <= availS) : (cents > 0 && cents <= availC) };
  }
  // The transaction this send makes, in the shape of the sample transactions (pk/history_board.py): the flow player keeps it for Home and History. Sent by DUI, by phone number or
  // to an address, it names a sample person, as the app names the Chivo user once the money has gone (the one address that was captured was a Chivo user's). Sent by Lightning it is
  // a Withdrawal that is Pending, with the invoice as its destination, as the app lists it. It is dated the sample's day, a minute after the one before.
  make() {
    var s = this.state || {}, m = this.sums(), w = this.who(), n = ((this.props.sent && this.props.sent.length) || 0) + 1, min = 4 + n, note = String(s.note || '').trim(), ln = w.type === 'lightning';
    var tx = { id: 's' + n, day: [2026, 10, 26], t: [16 + Math.floor(min / 60), min %% 60], kind: ln ? 'withdrawal' : 'sent', cur: m.btc ? 'btc' : 'usd', amt: m.btc ? (m.sats / 1e8).toFixed(8) : (m.cents / 100).toFixed(2), st: ln ? 'pending' : 'approved',
      via: w.type, after: m.btc ? (Math.max(0, m.availS - m.sats) / 1e8).toFixed(8) : (Math.max(0, m.availC - m.cents) / 100).toFixed(2), note: [note, note], txid: String(700000110 + n), ref: String((ln ? 20000110 : 9000110) + n) };
    if (ln) { tx.dest = w.value; tx.provider = PROVIDER_OUT; }
    else tx.who = w.type === 'contact' ? w.name : (w.type === 'dui' ? CONTACTS[3] : (w.type === 'phone' ? CONTACTS[4] : CONTACTS[2]));
    if (m.btc) tx.usd = (m.cents / 100).toFixed(2);
    return tx;
  }
  sendNow() { var tx = this.make(); this.setState({ sent: tx }); if (typeof this.props.onSent === 'function') this.props.onSent(tx); this.go('done'); }
  // Back to the page who from a page that JUMP opened for an address or an invoice: the page then shows that kind with the sample in its field.
  toWho() { var j = this.jumped(); if (j) this.setState({ cur: 'btc', kind: j, doc: this.who().value }); this.go('who'); }
  back() {
    var p = this.pg();
    if (p === 'who') return this.go('');
    if (p === 'amount' && !this.viaContacts()) return this.toWho();
    if (p === 'confirm') return this.who().type === 'lightning' ? this.toWho() : this.go('amount');   // an invoice has no amount page
    if (p === 'pin') return this.go('confirm');
    if (typeof this.props.back === 'function') this.props.back(); else if (p === 'amount') this.go('who');
  }
  // A JUMP row for an address or an invoice (prop via) starts a send of its own: the recipient of an earlier visit is put away, so that the row shows its sample.
  syncVia() { var v = this.props.via || ''; if (v === this.lastVia) return; this.lastVia = v; if (v && (this.state || {}).who) this.setState({ who: null, amt: '', unit: 'usd', note: '' }); }
  componentDidMount() { this.syncVia(); this.report(); }
  componentDidUpdate() { this.syncVia(); this.report(); }
  report() {
    if (typeof this.props.report !== 'function') return;
    var es = ((this.state && this.state.langOverride) || this.props.lang || 'en') === 'es';
    var L = function (a, b) { return es ? b : a; };
    var T = STR[es ? 'es' : 'en'], p = this.pg(), btc = this.cur() === 'btc', flow = btc ? T.barBtc : T.barUsd, via = this.viaContacts(), rows;
    var draft = L('POST-KYC DRAFT (post-KYC build %(build)d): a first draft that Jeff has not reviewed. Drawn in the 4.0 patterns from the app’s captures of Dec 30 (the Miro board “SCREENSHOTS - POST KYC - IN APP FLOWS”, section SEND)', 'BORRADOR POST-KYC (compilación post-KYC %(build)d): un primer borrador que Jeff no ha revisado. Dibujado en los patrones 4.0 a partir de las capturas de la app del 30 de diciembre (el tablero de Miro “SCREENSHOTS - POST KYC - IN APP FLOWS”, sección SEND)');
    if (p === '') rows = [
      { k: L('Screen', 'Pantalla'), v: L('Send: Choose an Option', 'Enviar: Elige una opción') + ' · Send.dc.html' },
      { k: L('Draft', 'Borrador'), v: draft + L(': Choose an option, Dollars and Bitcoin\nClaude’s calls, not decided: the two choices are the master’s radio rows, with Home’s coins (the app: two cards with a check mark); the bar reads Send and the heading Choose an Option, as in the app', ': Choose an option, Dollars y Bitcoin\nDecisiones de Claude, sin decidir: las dos opciones son las filas de opción del maestro, con las monedas de Inicio (la app: dos tarjetas con una marca de verificación); la barra dice Enviar y el encabezado Elige una opción, como en la app') },
      { k: L('Rule', 'Regla'), v: L('Send on Home opens this screen\nDollars or Bitcoin: one is always chosen, Dollars when the screen opens\nContinue goes on with the chosen currency. The bar names it from there on: Send Dollars or Send Bitcoin', 'Enviar en Inicio abre esta pantalla\nDólares o Bitcoin: siempre hay una elegida, Dólares al abrirse la pantalla\nContinuar sigue con la moneda elegida. La barra la nombra desde ahí: Enviar dólares o Enviar Bitcoin') },
      { k: L('Opens from', 'Se abre desde'), v: L('Home → Send, after the notification step when that is due (Home, row Notifications)', 'Inicio → Enviar, después del paso de notificaciones cuando corresponde (Inicio, fila Notificaciones)') },
      { k: L('Back', 'Atrás'), v: L('Back → Home · Home.dc.html', 'Atrás → Inicio · Home.dc.html') },
      { k: L('Next', 'Siguiente'), v: L('Continue → who gets it (page who)', 'Continuar → quién lo recibe (página who)') }
    ];
    else if (p === 'who') rows = [
      { k: L('Screen', 'Pantalla'), v: flow + L(': who gets it', ': quién lo recibe') + ' · Send.dc.html (' + L('page who', 'página who') + ')' + ((this.state || {}).tray ? L(' (the tray Choose a Contact is open)', ' (con la bandeja Elegir un contacto abierta)') : '') },
      { k: L('Draft', 'Borrador'), v: draft + L(': Send dollars and Send Bitcoin (3 ways to send), Send to (the kinds of ID), Choose a contact, Search results, the phone number steps and, since build 27, Paste address and Paste invoice\nClaude’s calls, not decided: the kind of ID is the labelled list of Document Verification (Document type), the 4.0 pattern for a short list in a form; in the app the word DUI opens a tray, Send to, with a radio card per kind and Close\nA phone number is the two fields of Your Phone Number, the country code (typed) and the number; in the app a flag with +503 opens a tray, Select your country, with a search\nA DUI is written 00000000-0, with the hyphen put in, as Document Verification writes it; the app’s field has no format\nNext is the gold button and Choose a Contact the link under it; the scan button is white, with Home’s scan icon (the app: Scan and Next filled, Choose a contact outlined)\nThe tray is the master’s list tray, as Select Your Country: the title beside the close button, the search, the list. The saved contacts show at once. The app’s tray also has a link, Manage, and two buttons above the list, Find / refresh phone contacts and Refresh saved contacts; here Manage Contacts stands under the list and opens Chivo Contacts, where those two are, one tap away\nA Bitcoin address and a Lightning invoice go into the master’s field of several lines, the one of the street address, which grows with what it holds, so that the whole string can be checked; in the app the address field is two lines high and the invoice field one, which shows only the invoice’s end. The hint in the field reads Bitcoin address or Lightning invoice (the app: “Bitcoin”, “Lightning”)',
        ': Send dollars y Send Bitcoin (3 formas de enviar), Send to (los tipos de ID), Choose a contact, Search results, los pasos del número de celular y, desde la compilación 27, Paste address y Paste invoice\nDecisiones de Claude, sin decidir: el tipo de ID es la lista con etiqueta de Verificación de documento (Tipo de documento), el patrón 4.0 para una lista corta en un formulario; en la app la palabra DUI abre una bandeja, Send to, con una tarjeta de opción por tipo y Close\nUn número de celular son los dos campos de Tu número de celular, el código de país (escrito) y el número; en la app una bandera con +503 abre una bandeja, Select your country, con una búsqueda\nUn DUI se escribe 00000000-0, con el guion puesto, como lo escribe Verificación de documento; el campo de la app no tiene formato\nSiguiente es el botón dorado y Elegir un contacto el enlace debajo; el botón de escanear es blanco, con el ícono de escanear de Inicio (la app: Scan y Next rellenos, Choose a contact con contorno)\nLa bandeja es la bandeja de lista del maestro, como Selecciona tu país: el título junto al botón de cerrar, la búsqueda, la lista. Los contactos guardados se muestran de inmediato. La bandeja de la app también tiene un enlace, Manage, y dos botones sobre la lista, Find / refresh phone contacts y Refresh saved contacts; aquí Administrar contactos está bajo la lista y abre Contactos Chivo, donde están esos dos, a un toque\nUna dirección de Bitcoin y una factura Lightning van en el campo de varias líneas del maestro, el de la dirección de residencia, que crece con lo que contiene, para que se pueda revisar la cadena entera; en la app el campo de la dirección tiene dos líneas de alto y el de la factura una, que muestra solo el final de la factura. La indicación en el campo dice Dirección de Bitcoin o Factura Lightning (la app: “Bitcoin”, “Lightning”)') },
      { k: L('Rule', 'Regla'), v: L('Three ways to say who gets the money: scan their QR code, type an ID of theirs, or choose a saved contact\nSend to: DUI, Phone, NIT or Passport; when Bitcoin is sent, also Bitcoin (an address) and Lightning (an invoice). DUI when the screen opens\nDUI: nine digits. Phone: the country code, 503 when the screen opens, and the number, 8 digits for El Salvador\nNext is off until the ID is complete\nBitcoin: the address of whoever gets it, pasted or typed. Next goes on to the amount\nLightning: the invoice of whoever gets it. An invoice says its own amount, so Next goes straight to Confirm Send\nChoose a Contact opens the tray: the saved contacts, a search that narrows the list as it is typed, Manage Contacts. A tap on a contact goes on to the amount; the close button, or a tap outside the tray, closes it\nThe app does not say whose DUI, number or address it is before the money is sent: the name first shows in History',
        'Tres formas de decir quién recibe el dinero: escanear su código QR, escribir un ID suyo o elegir un contacto guardado\nEnviar a: DUI, Celular, NIT o Pasaporte; cuando se envía Bitcoin, también Bitcoin (una dirección) y Lightning (una factura). DUI al abrirse la pantalla\nDUI: nueve dígitos. Celular: el código de país, 503 al abrirse la pantalla, y el número, 8 dígitos para El Salvador\nSiguiente está apagado hasta que el ID está completo\nBitcoin: la dirección de quien lo recibe, pegada o escrita. Siguiente sigue al monto\nLightning: la factura de quien lo recibe. Una factura dice su propio monto, así que Siguiente va directo a Confirmar envío\nElegir un contacto abre la bandeja: los contactos guardados, una búsqueda que reduce la lista mientras se escribe, Administrar contactos. Un toque en un contacto sigue al monto; el botón de cerrar, o un toque fuera de la bandeja, la cierra\nLa app no dice de quién es el DUI, el número o la dirección antes de enviar el dinero: el nombre aparece por primera vez en Historial') },
      { k: L('Not captured', 'Sin capturas'), v: L('What the scan button opens (the board lists it for Jan 4), so it does nothing here\nSend by NIT and by passport (also for Jan 4): the list has them and the field takes them, and Next stays off\nWhat the app says about a DUI or a number that no Chivo user has, and every error\nWhere the way back from Manage leads: here Chivo Contacts returns to Settings, where that page lives\nWhat the app checks in an address or an invoice, and what it says of one it cannot use: here Next comes on for anything in the shape of one\nAn invoice that names no amount, or more than the Bitcoin balance holds: here Next stays off for it\nAn address outside Chivo: the one address that was captured belonged to a Chivo user',
        'Qué abre el botón de escanear (el tablero lo anota para el 4 de enero), así que aquí no hace nada\nEnviar por NIT y por pasaporte (también para el 4 de enero): la lista los tiene y el campo los acepta, y Siguiente sigue apagado\nQué dice la app de un DUI o un número que ningún usuario Chivo tiene, y todo error\nAdónde lleva el regreso desde Manage: aquí Contactos Chivo vuelve a Configuración, donde vive esa página\nQué revisa la app en una dirección o una factura, y qué dice de una que no puede usar: aquí Siguiente se enciende para cualquier cosa con la forma de una\nUna factura que no nombra un monto, o que nombra más de lo que tiene el saldo de Bitcoin: aquí Siguiente sigue apagado para ella\nUna dirección fuera de Chivo: la única dirección capturada era de un usuario Chivo') },
      { k: 'Demo', v: L('Any complete DUI or phone number, and anything in the shape of a Bitcoin address, is taken as a Chivo user’s. The contacts are the sample names of Chivo Contacts. What is typed stays in this browser\nThe pill FILL: VALID writes a sample into the field: a DUI, a phone number, a Bitcoin address, or a Lightning invoice for 0.00002000 BTC. The address and the invoice are made up: each holds three letters that none can hold, so no wallet takes it', 'Cualquier DUI o número de celular completo, y cualquier cosa con la forma de una dirección de Bitcoin, se toma como de un usuario Chivo. Los contactos son los nombres de ejemplo de Contactos Chivo. Lo que se escribe se queda en este navegador\nLa píldora LLENAR: VÁLIDO escribe una muestra en el campo: un DUI, un número de celular, una dirección de Bitcoin, o una factura Lightning por 0.00002000 BTC. La dirección y la factura son inventadas: cada una tiene tres letras que ninguna puede tener, así que ninguna billetera la acepta') },
      { k: L('Back', 'Atrás'), v: L('Back → Choose an Option', 'Atrás → Elige una opción') },
      { k: L('Next', 'Siguiente'), v: L('Next, or a contact of the tray → the amount (page amount)\nNext with a Lightning invoice → Confirm Send (page confirm)\nManage Contacts → Chivo Contacts · Profile.dc.html (page contacts)', 'Siguiente, o un contacto de la bandeja → el monto (página amount)\nSiguiente con una factura Lightning → Confirmar envío (página confirm)\nAdministrar contactos → Contactos Chivo · Profile.dc.html (página contacts)') }
    ];
    else if (p === 'amount') rows = [
      { k: L('Screen', 'Pantalla'), v: flow + L(': the amount', ': el monto') + ' · Send.dc.html (' + L('page amount', 'página amount') + ')' },
      { k: L('Draft', 'Borrador'), v: L('POST-KYC DRAFT (post-KYC build %(build)d): a first draft that Jeff has not reviewed. First drawn in post-KYC build 17, as a page of the Profile board, from the first board’s one capture (“Send dollars”); on this board since build 26, with what the captures of Dec 30 add: Continue goes on, and Bitcoin has its own amount\nClaude’s calls, not decided: the balance as a plain line over the amount, as “Your total balance:” on Home (a pill in the app), and written “$10.35”, not “10.35 USD”, by Home’s rule; the amount on the white panel (in the app it sits in the header); Change Recipient as a link, because it leads back (a second button in the app)\nBitcoin: the amount is typed in dollars with the Bitcoin amount under it, as in the app; the link Enter Amount in Bitcoin turns the two round (the app: a button, “Enter BTC”)',
        'BORRADOR POST-KYC (compilación post-KYC %(build)d): un primer borrador que Jeff no ha revisado. Dibujado por primera vez en la compilación post-KYC 17, como página del tablero Profile, a partir de la única captura del primer tablero (“Send dollars”); en este tablero desde la compilación 26, con lo que agregan las capturas del 30 de diciembre: Continuar sigue, y Bitcoin tiene su propio monto\nDecisiones de Claude, sin decidir: el saldo como una línea simple sobre el monto, como “Tu saldo total:” en Inicio (una píldora en la app), y escrito “$10.35”, no “10.35 USD”, por la regla de Inicio; el monto sobre el panel blanco (en la app está en el encabezado); Cambiar destinatario como un enlace, porque lleva atrás (un segundo botón en la app)\nBitcoin: el monto se escribe en dólares con la cantidad de Bitcoin debajo, como en la app; el enlace Ingresar el monto en Bitcoin los invierte (la app: un botón, “Enter BTC”)') },
      { k: L('Rule', 'Regla'), v: L('Amount: typed on the in-app keypad, the keys of the PIN screen plus a decimal point. The system keyboard does not open\nIt shows as it is typed, with “$” in front: digits, one decimal point, two decimals at most; “$0.00” in grey until something is typed\nAvailable is the balance of the currency that is sent, exact, as on Home; a Bitcoin balance carries its dollar value\nBitcoin: the amount is typed in dollars and the Bitcoin amount shows under it, at the price of the moment. Enter Amount in Bitcoin lets the Bitcoin amount be typed, to eight decimals, with its dollar value under it\nContinue is off while the amount is zero\nSending to names the recipient: the contact, or the DUI, the phone number or the Bitcoin address as typed. Change Recipient returns to the step before\nA Lightning invoice says its own amount and does not come to this screen',
        'Monto: se escribe en el teclado de la app, las teclas de la pantalla del PIN más un punto decimal. El teclado del sistema no se abre\nSe muestra tal como se escribe, con “$” delante: dígitos, un punto decimal, dos decimales como máximo; “$0.00” en gris hasta que se escribe algo\nDisponible es el saldo de la moneda que se envía, exacto, como en Inicio; un saldo de Bitcoin lleva su valor en dólares\nBitcoin: el monto se escribe en dólares y la cantidad de Bitcoin se muestra debajo, al precio del momento. Ingresar el monto en Bitcoin permite escribir la cantidad de Bitcoin, hasta ocho decimales, con su valor en dólares debajo\nContinuar está apagado mientras el monto es cero\nEnviar a nombra al destinatario: el contacto, o el DUI, el número de celular o la dirección de Bitcoin como se escribió. Cambiar destinatario vuelve al paso anterior\nUna factura Lightning dice su propio monto y no llega a esta pantalla') },
      { k: L('Opens from', 'Se abre desde'), v: L('Send Dollars or Send Bitcoin → Next, or a contact of the tray\nChivo Contacts → a saved contact, as in the app’s first capture: Send Dollars to that contact. The back arrow and Change Recipient then return to Chivo Contacts', 'Enviar dólares o Enviar Bitcoin → Siguiente, o un contacto de la bandeja\nContactos Chivo → un contacto guardado, como en la primera captura de la app: Enviar dólares a ese contacto. La flecha de regreso y Cambiar destinatario vuelven entonces a Contactos Chivo') },
      { k: L('Not captured', 'Sin capturas'), v: L('What the app does with an amount above the balance or above a limit, and every error. Here Continue stays off above the balance, so the sample balance cannot fall below zero\nThe button under Continue: the captures cut it off. It is drawn as Change Recipient, as the first board has it\nWhat “Enter BTC” does to an amount that is already typed: here the amount starts again', 'Qué hace la app con un monto mayor que el saldo o que un límite, y todo error. Aquí Continuar sigue apagado por encima del saldo, así que el saldo de ejemplo no puede bajar de cero\nEl botón bajo Continuar: las capturas lo cortan. Se dibuja como Cambiar destinatario, como lo tiene el primer tablero\nQué hace “Enter BTC” con un monto ya escrito: aquí el monto empieza de nuevo') },
      { k: 'Demo', v: L('The price is the sample’s: 1 BTC = $100,000, the price behind Home’s Bitcoin balance. Opened by JUMP, the screen names the first sample contact\nNot built: the keypad’s pressed state, sound and vibration (the PIN screen’s row Keypad)', 'El precio es el de la muestra: 1 BTC = $100,000, el precio detrás del saldo de Bitcoin de Inicio. Abierta con IR A, la pantalla nombra el primer contacto de ejemplo\nNo construido: el estado presionado del teclado, el sonido y la vibración (fila Teclado de la pantalla del PIN)') },
      { k: L('Back', 'Atrás'), v: via ? L('Back → Chivo Contacts · Profile.dc.html (opened from a saved contact)', 'Atrás → Contactos Chivo · Profile.dc.html (abierta desde un contacto guardado)') : L('Back → who gets it (page who)', 'Atrás → quién lo recibe (página who)') },
      { k: L('Next', 'Siguiente'), v: L('Continue → Confirm Send (page confirm)', 'Continuar → Confirmar envío (página confirm)') }
    ];
    else if (p === 'confirm') rows = [
      { k: L('Screen', 'Pantalla'), v: L('Confirm Send', 'Confirmar envío') + ' · Send.dc.html (' + L('page confirm', 'página confirm') + ')' },
      { k: L('Draft', 'Borrador'), v: draft + L(': Confirm send, to a contact, a DUI, a phone number, a Bitcoin address and a Lightning invoice, in dollars and in Bitcoin\nClaude’s calls, not decided: the amount with cents, “$1.00” (the app: “$1” and a chip, USD); a Bitcoin amount leads with “≈ $1.00” under it, by Home’s rule (the app: the amount, a chip BTC, “≈ $1.00 USD”); a DUI reads “DUI 00000000-0” and a phone number “+503 7000-0000” (the app: “DUI: …”, and the digits of the number run together); Cancel is a link (a second button in the app)\nA Bitcoin address is shown whole, one size smaller than a name. A Lightning invoice is shown whole too, as the app shows it, in the small text of a long value, in the light box (the app: at the size of a name, ten lines; Ben’s finding 18 asks whether it should be shown at all). Its amount has eight decimals, as every Bitcoin amount (the app: eleven, “0.00002000000 BTC”), and leads, with its dollar value under it (the app: the dollar value large, the Bitcoin amount in a chip)', ': Confirm send, a un contacto, un DUI, un número de celular, una dirección de Bitcoin y una factura Lightning, en dólares y en Bitcoin\nDecisiones de Claude, sin decidir: el monto con centavos, “$1.00” (la app: “$1” y una etiqueta, USD); una cantidad de Bitcoin va primero con “≈ $1.00” debajo, por la regla de Inicio (la app: la cantidad, una etiqueta BTC, “≈ $1.00 USD”); un DUI dice “DUI 00000000-0” y un número de celular “+503 7000-0000” (la app: “DUI: …”, y los dígitos del número corridos); Cancelar es un enlace (un segundo botón en la app)\nUna dirección de Bitcoin se muestra entera, un tamaño menor que un nombre. Una factura Lightning también se muestra entera, como la muestra la app, en el texto pequeño de un valor largo, en el recuadro claro (la app: al tamaño de un nombre, diez líneas; el hallazgo 18 de Ben pregunta si debe mostrarse). Su monto tiene ocho decimales, como toda cantidad de Bitcoin (la app: once, “0.00002000000 BTC”), y va primero, con su valor en dólares debajo (la app: el valor en dólares grande, la cantidad de Bitcoin en una etiqueta)') },
      { k: L('Rule', 'Regla'), v: L('Who gets the money, how much, and a note, which is optional\nFor a contact the name. For a DUI, a phone number or a Bitcoin address only what was typed: the app shows no name before the money is sent\nA Lightning invoice comes here from the screen before, with the amount it names; that amount cannot be changed here\nConfirm goes on to the PIN. Nothing is sent before the PIN', 'Quién recibe el dinero, cuánto, y una nota, que es opcional\nPara un contacto, el nombre. Para un DUI, un número de celular o una dirección de Bitcoin solo lo que se escribió: la app no muestra ningún nombre antes de enviar el dinero\nUna factura Lightning llega aquí desde la pantalla anterior, con el monto que nombra; ese monto no se puede cambiar aquí\nConfirmar sigue al PIN. Nada se envía antes del PIN') },
      { k: L('Not captured', 'Sin capturas'), v: L('Where Cancel leads: here it ends the send and returns to Home\nHow long a note may be', 'Adónde lleva Cancelar: aquí termina el envío y vuelve a Inicio\nQué largo puede tener una nota') },
      { k: L('Back', 'Atrás'), v: this.who().type === 'lightning' ? L('Back → who gets it (page who): an invoice has no amount screen', 'Atrás → quién lo recibe (página who): una factura no tiene pantalla de monto') : L('Back → the amount (page amount)', 'Atrás → el monto (página amount)') },
      { k: L('Next', 'Siguiente'), v: L('Confirm → Enter Your PIN · PinEnter.dc.html (purpose send)\nCancel → Home · Home.dc.html', 'Confirmar → Ingresa tu PIN · PinEnter.dc.html (propósito send)\nCancelar → Inicio · Home.dc.html') }
    ];
    else if (p === 'pin') rows = [
      { k: L('Screen', 'Pantalla'), v: flow + L(': Enter Your PIN', ': Ingresa tu PIN') + ' · PinEnter.dc.html (' + L('purpose send', 'propósito send') + '), ' + L('over', 'sobre') + ' Send.dc.html (' + L('page pin', 'página pin') + ')' },
      { k: L('Draft', 'Borrador'), v: draft + L(': Enter PIN\nThe master’s PIN screen, with one more purpose\nClaude’s calls, not decided: under the heading the screen says what the PIN is for, in a sentence, “Enter your PIN to send $1.00 to …” (the app: one line, “1 USD · NAME”, with the title in the bar); Forgot Your PIN? is on the screen, as on every PIN screen of 4.0, and opens the PIN reset at its identity check, as Change PIN in Settings does (the app’s screen has no such link)\nIn that sentence a Bitcoin address or a Lightning invoice is named by its first ten and last six characters; Confirm Send has just shown it whole (the app: whole here too, eight lines for an invoice)', ': Enter PIN\nLa pantalla del PIN del maestro, con un propósito más\nDecisiones de Claude, sin decidir: bajo el encabezado la pantalla dice para qué es el PIN, en una oración, “Ingresa tu PIN para enviar $1.00 a …” (la app: una línea, “1 USD · NOMBRE”, con el título en la barra); ¿Olvidaste tu PIN? está en la pantalla, como en toda pantalla de PIN de 4.0, y abre el restablecimiento de PIN en su verificación de identidad, como Cambiar PIN en Configuración (la pantalla de la app no tiene ese enlace)\nEn esa oración una dirección de Bitcoin o una factura Lightning se nombra por sus primeros diez y últimos seis caracteres; Confirmar envío la acaba de mostrar entera (la app: entera aquí también, ocho líneas para una factura)') },
      { k: L('Rule', 'Regla'), v: L('The PIN is asked for every send\nThe send goes out when the sixth digit is entered: there is no button\nA wrong PIN, the count of wrong PINs and the lock are the PIN screen’s own: 5 wrong PINs lock the PIN, and the reset is then the only way on', 'El PIN se pide en cada envío\nEl envío sale al ingresar el sexto dígito: no hay botón\nUn PIN incorrecto, el conteo de PIN incorrectos y el bloqueo son los de la pantalla del PIN: 5 PIN incorrectos bloquean el PIN, y el restablecimiento es entonces el único camino') },
      { k: L('Not captured', 'Sin capturas'), v: L('A wrong PIN on this screen, and what the app shows while the send is on its way', 'Un PIN incorrecto en esta pantalla, y qué muestra la app mientras el envío está en camino') },
      { k: 'Demo', v: L('000000 is the wrong PIN; any other 6 digits pass', '000000 es el PIN incorrecto; cualquier otro de 6 dígitos pasa') },
      { k: L('Back', 'Atrás'), v: L('Back → Confirm Send (page confirm)', 'Atrás → Confirmar envío (página confirm)') },
      { k: L('Next', 'Siguiente'), v: L('The sixth digit → Request Received (page done)\nForgot Your PIN? → the PIN reset, at its identity check · PhoneChange.dc.html', 'El sexto dígito → Solicitud recibida (página done)\n¿Olvidaste tu PIN? → el restablecimiento de PIN, en su verificación de identidad · PhoneChange.dc.html') }
    ];
    else rows = [
      { k: L('Screen', 'Pantalla'), v: flow + L(': Request Received', ': Solicitud recibida') + ' · Send.dc.html (' + L('page done', 'página done') + ')' },
      { k: L('Draft', 'Borrador'), v: draft + L(': Request received\nClaude’s calls, not decided: the check mark is the master’s, from PIN reset done, with the heading and the sentence under it, and what was sent in a light box below (the app: a dark card with the amount, the name and the note, then a check mark, then the sentence); View History is the gold button and Back to Home the link (the app: two buttons); the bar keeps the name of the flow and has no back arrow (the app: “Request received” in the bar, no arrow)', ': Request received\nDecisiones de Claude, sin decidir: la marca de verificación es la del maestro, de PIN restablecido, con el encabezado y la oración debajo, y lo enviado en un recuadro claro más abajo (la app: una tarjeta oscura con el monto, el nombre y la nota, luego una marca de verificación, luego la oración); Ver historial es el botón dorado y Volver a Inicio el enlace (la app: dos botones); la barra mantiene el nombre del flujo y no tiene flecha de regreso (la app: “Request received” en la barra, sin flecha)') },
      { k: L('Rule', 'Regla'), v: L('The request was handed over. The screen does not say that the money arrived: the sentence sends the person to History for the final status\nIt shows what was sent: the amount, the recipient, and the note when there is one\nView History opens History, where the notice Review Previous Operation stands on top until it is dismissed\nBack to Home returns to Home', 'La solicitud se entregó. La pantalla no dice que el dinero llegó: la oración envía a la persona a Historial para ver el estado final\nMuestra lo que se envió: el monto, el destinatario, y la nota cuando la hay\nVer historial abre Historial, donde el aviso Revisa la operación anterior queda arriba hasta que se descarta\nVolver a Inicio vuelve a Inicio') },
      { k: 'Demo', v: L('The send is added to the sample: a new row on Home and in History, dated the sample’s day, and the balance falls by the amount. Sent by DUI, by phone number or to an address, the transaction names a sample person. Sent by Lightning it is a Withdrawal that is Pending, as the app lists it. It lasts until the prototype is loaded again\nOpened by JUMP, the screen shows a sample send, and nothing is added', 'El envío se agrega a la muestra: una fila nueva en Inicio y en Historial, con la fecha del día de la muestra, y el saldo baja en el monto. Enviado por DUI, por número de celular o a una dirección, la transacción nombra a una persona de ejemplo. Enviado por Lightning es un Retiro Pendiente, como lo lista la app. Dura hasta que el prototipo se carga de nuevo\nAbierta con IR A, la pantalla muestra un envío de ejemplo, y no se agrega nada') },
      { k: L('Next', 'Siguiente'), v: L('View History → History · History.dc.html, with the notice on top\nBack to Home → Home · Home.dc.html', 'Ver historial → Historial · History.dc.html, con el aviso arriba\nVolver a Inicio → Inicio · Home.dc.html') }
    ];
    var key = JSON.stringify(rows);
    if (key === this.lastReport) return;
    this.lastReport = key;
    this.props.report(rows);
  }
  renderVals() {
    var self = this, s = this.state || {};
    var lang = s.langOverride || this.props.lang || 'en', es = lang === 'es'; var T = STR[lang];
    var navy = this.props.navy ?? '#121A3A';
    var pg = this.pg(), btc = this.cur() === 'btc', m = this.sums(), sent = pg === 'done' ? s.sent : null;
    // ---- Who: the kind of ID and what is typed for it.
    var kinds = btc ? ['dui', 'phone', 'nit', 'passport', 'btcaddr', 'lightning'] : ['dui', 'phone', 'nit', 'passport'];
    var kind = kinds.indexOf(s.kind) >= 0 ? s.kind : 'dui', doc = s.doc || '', code = s.code == null ? '503' : s.code, number = s.number || '';
    var lim = phoneLimits(code), iso = PHONES[code] ? PHONES[code][0] : '';
    // Next: a DUI of nine digits, a number as long as its country's, something in the shape of an address, or an invoice that names an amount the Bitcoin balance covers.
    // NIT and Passport were not captured: Next stays off for them.
    var lnAmt = kind === 'lightning' ? lnSats(doc) : 0;
    var ready = kind === 'dui' ? doc.length === 9 : (kind === 'phone' ? (!!code && number.length >= lim[0] && number.length <= lim[1]) : (kind === 'btcaddr' ? isAddr(doc) : (kind === 'lightning' ? (isInvoice(doc) && lnAmt > 0 && lnAmt <= m.availS) : false)));
    var docShown = kind === 'dui' ? fmtDui(doc) : (kind === 'nit' ? fmtNit(doc) : doc);
    // A recipient is set: on to the amount, or, for an invoice, which says its amount, straight to Confirm Send.
    var setWho = function (w) { self.setState({ who: w, amt: '', unit: 'usd', note: '', tray: false, query: '' }); self.go(w.type === 'lightning' ? 'confirm' : 'amount'); };
    var dest = kind === 'btcaddr' || kind === 'lightning';
    // How a recipient is set on Confirm Send and on Request Received: a name large, an address smaller, an invoice in the small text of a long value.
    var wt = this.who().type, look = wt === 'lightning' ? 2 : (wt === 'btcaddr' ? 1 : 0);
    var q = (s.query || '').trim().toLowerCase();
    var shown = CONTACTS.filter(function (n) { return !q || n.toLowerCase().indexOf(q) >= 0; });
    // ---- The amount.
    var amt = s.amt || '', unit = btc && s.unit === 'btc' ? 'btc' : 'usd', dec = unit === 'btc' ? 8 : 2;
    var parts = amt.split('.');
    var amtText = unit === 'btc' ? (amt || '0') + ' BTC' : (amt ? '$' + parts[0].replace(/\B(?=(\d{3})+(?!\d))/g, ',') + (parts.length > 1 ? '.' + parts[1] : '') : '$0.00');
    var amtKey = function (ch) { return function () { self.setState({ amt: amtClean(amt + ch, dec) }); }; };
    // ---- What is sent, on Confirm Send and on Request Received: the transaction once it is made.
    var sumText = sent ? (sent.cur === 'btc' ? sent.amt + ' BTC' : usdText(Math.round(pkNum(sent.amt) * 100))) : (btc ? btcText(m.sats) : usdText(m.cents));
    var sumOther = '≈ ' + (sent && sent.usd ? usdText(Math.round(pkNum(sent.usd) * 100)) : usdText(m.cents));
    var whoText = this.whoText(), note = s.note || '', noteShown = sent ? sent.note[0] : note.trim();
    var vals = {
      navy: navy, t: T, lang: lang,
      langPill: this.props.langPill !== false, langLabel: (es ? 'IDIOMA: ' : 'LANG: ') + lang.toUpperCase(), noPill: false,
      toggleLang: function () { self.setState({ langOverride: lang === 'en' ? 'es' : 'en' }); },
      pgChoose: pg === '', pgWho: pg === 'who', pgAmount: pg === 'amount', pgConfirm: pg === 'confirm', pgPin: pg === 'pin', pgDone: pg === 'done',
      barTitle: pg === '' ? T.barSend : (pg === 'confirm' ? T.barConfirm : (btc ? T.barBtc : T.barUsd)),
      hasBar: pg !== 'pin', hasBack: pg !== 'done', titlePad: pg === 'done' ? '0' : '57px', goBack: function () { self.back(); },
      isUsd: !btc, isBtc: btc,
      // Choose an Option
      usdOn: btc ? 'false' : 'true', btcOn: btc ? 'true' : 'false',
      pickUsd: function () { self.setState({ cur: 'usd', unit: 'usd' }); }, pickBtc: function () { self.setState({ cur: 'btc', unit: 'usd' }); },
      chooseNext: function () { self.go('who'); },
      // Who
      scanLabel: btc ? T.scanBtc : T.scanUsd, kindFor: btc ? 'pkKindBtc' : 'pkKindUsd', kind: kind,
      onKind: function (e) { var k = e.target.value; if (k !== kind) self.setState({ kind: k, doc: '' }); },
      kindDoc: kind !== 'phone' && !dest, kindPhone: kind === 'phone', kindDest: dest,
      // The field of several lines is as high as what it holds: two lines when empty, ten at most (about thirty characters fit a line).
      doc: doc, destRows: String(Math.min(10, Math.max(2, Math.ceil(doc.length / 30)))),
      // Prototype only: FILL. A number for the code that is typed, or El Salvador's when the demo has none for it.
      fillOn: pg === 'who' && !s.tray && (kind === 'dui' || kind === 'phone' || dest), fillLabel: es ? 'LLENAR: VÁLIDO' : 'FILL: VALID',
      fill: function () {
        if (kind === 'dui') self.setState({ doc: '012345678' });
        else if (kind === 'phone') { var f = { '503': '70001234', '1': '2105550123' }[code]; self.setState(f ? { number: f } : { code: '503', number: '70001234' }); }
        else if (kind === 'btcaddr') self.setState({ doc: SAMPLE_ADDRESS });
        else if (kind === 'lightning') self.setState({ doc: SAMPLE_INVOICE });
      },
      docShown: docShown, docMode: kind === 'dui' || kind === 'nit' ? 'numeric' : 'text',
      docAria: kind === 'dui' ? T.docDui : (kind === 'nit' ? T.docNit : (kind === 'passport' ? T.docPassport : (kind === 'btcaddr' ? T.docBtc : T.docLightning))),
      docPh: kind === 'dui' ? '00000000-0' : (kind === 'nit' ? '0000-000000-000-0' : (kind === 'passport' ? T.docPassport : (kind === 'btcaddr' ? T.docBtc : T.docLightning))),
      onDoc: function (e) { var v = String(e.target.value || ''); self.setState({ doc: kind === 'dui' ? v.replace(/\D/g, '').slice(0, 9) : (kind === 'nit' ? v.replace(/\D/g, '').slice(0, 14) : (kind === 'passport' ? v.toUpperCase().replace(/[^A-Z0-9]/g, '').slice(0, 9) : v.replace(/\s+/g, '').slice(0, kind === 'lightning' ? 1500 : 90))) }); },
      code: code, codeWidth: (Math.max(code.length, 1) * 9.5 + 3) + 'px', flagSv: iso === 'SV', flagEmojiOn: !!iso && iso !== 'SV', flagEmoji: iso && iso !== 'SV' ? flagOf(iso) : '', flagGlobe: !iso,
      onCode: function (e) { var c = String(e.target.value || '').replace(/\D/g, '').slice(0, 3); self.setState({ code: c, number: number.slice(0, phoneLimits(c)[1]) }); },
      phoneShown: phoneFmt(code, number),
      onPhone: function (e) { self.setState({ number: String(e.target.value || '').replace(/\D/g, '').slice(0, lim[1]) }); },
      nextOff: !ready,
      whoNext: function () { if (!ready) return; setWho(kind === 'dui' ? { type: 'dui', value: doc } : (kind === 'phone' ? { type: 'phone', code: code, number: number } : (kind === 'btcaddr' ? { type: 'btcaddr', value: doc } : { type: 'lightning', value: doc, sats: lnAmt }))); },
      trayOpen: pg === 'who' && !!s.tray, trayOpenTap: function () { self.setState({ tray: true, query: '' }); }, trayClose: function () { self.setState({ tray: false, query: '' }); },
      query: s.query || '', hasQuery: !!s.query, onQuery: function (e) { self.setState({ query: e.target.value || '' }); }, clearQuery: function () { self.setState({ query: '' }); },
      contactList: shown.map(function (n) { return { name: n, initials: initials(n), pick: function () { setWho({ type: 'contact', name: n }); } }; }), noContacts: shown.length === 0,
      manage: function () { if (typeof self.props.manage === 'function') self.props.manage(); },
      // The amount
      availText: btc ? btcText(m.availS) + ' ≈ ' + usdText(Math.round(m.availS * RATE / 1e6)) : usdText(m.availC),
      amt: amt, amtText: amtText, amtInk: amt ? navy : '#5C6279', amtSize: unit === 'btc' ? '36px' : '48px', amtAria: unit === 'btc' ? T.amtBtc : T.amtUsd,
      otherText: unit === 'btc' ? usdText(m.cents) : btcText(m.sats),
      unitLabel: unit === 'btc' ? T.unitUsd : T.unitBtc, toggleUnit: function () { self.setState({ unit: unit === 'btc' ? 'usd' : 'btc', amt: '' }); },
      whoText: whoText, amtOff: !m.ok,
      onAmt: function (e) { self.setState({ amt: amtClean(e.target.value, dec) }); },
      akPoint: amtKey('.'), akDel: function () { self.setState({ amt: amt.slice(0, -1) }); },
      amtNext: function () { if (m.ok) self.go('confirm'); },
      changeWho: function () { if (self.viaContacts()) { if (typeof self.props.back === 'function') self.props.back(); } else self.toWho(); },
      // Confirm Send
      sumText: sumText, sumSize: (sent ? sent.cur === 'btc' : btc) ? '32px' : '48px', sumOther: sumOther,
      whoSize: ['22px', '18px', '14px'][look], whoLine: ['28px', '24px', '20px'][look], whoWeight: look === 2 ? '500' : '600', whoPad: look === 2 ? '12px 16px' : '0', whoBg: look === 2 ? '#EAECF5' : 'transparent', whoAlign: look === 2 ? 'left' : 'center',
      rcSize: ['16px', '14px', '13px'][look], rcLine: ['20px', '18px', '18px'][look], rcWeight: look === 2 ? '500' : '600',
      toShow: look ? 'block' : 'inline', toGap: look ? '0' : '5px',
      note: note, onNote: function (e) { self.setState({ note: e.target.value }); },
      confirmNext: function () { self.go('pin'); },
      cancel: function () { if (typeof self.props.home === 'function') self.props.home(); else self.go(''); },
      // The PIN: what it is for, in a sentence; a correct PIN sends.
      pinSummary: T.pinIntro.replace('{a}', btc ? btcText(m.sats) : usdText(m.cents)).replace('{w}', this.whoShort()),
      pinNext: function () { self.sendNow(); }, pinBack: function () { self.go('confirm'); },
      pinForgot: function () { if (typeof self.props.changePin === 'function') self.props.changePin(); },
      // Request Received
      hasNote: !!noteShown, noteShown: noteShown,
      viewHistory: function () { if (typeof self.props.history === 'function') self.props.history(); },
      backHome: function () { if (typeof self.props.home === 'function') self.props.home(); else self.go(''); }
    };
    '0123456789'.split('').forEach(function (ch) { vals['ak' + ch] = amtKey(ch); });
    return vals;
  }
}
'''


def board(base, coins, icon_scan, contact, build):
    """The whole file. base: the built PinDone board of the master, whose head, base styles and check mark this board takes; contact: the built Contact board, whose
    list tray (Select Your Country) gives the tray Choose a Contact its three icons."""
    a, b = base.index('<helmet>'), base.index('</helmet>')
    helmet = base[a:b]
    assert helmet.count('</style>') == 1 and base.count('<helmet>') == 1
    assert 'button[role=radio][aria-checked="true"] > span[aria-hidden]' in helmet, 'the base styles no longer hold the radio row'
    helmet = helmet.replace('</style>', CSS + '</style>')
    m = re.findall(r'<svg width="84" height="84" viewBox="0 0 100 100" fill="none" aria-hidden="true" data-icon="success".*?</svg>', base, re.S)
    assert len(m) == 1, 'the check mark of PIN reset done'
    i = contact.index('<sc-if value="{{pickerOpen}}"')
    assert 'role="dialog"' in contact[i:i + 400] and 'padding: 27px 20px 0;' in contact[i:i + 600], 'the list tray of Contact Details'
    icons = re.findall(r'<svg.*?</svg>', contact[i:], re.S)[:3]
    assert len(icons) == 3 and 'M6 6l12 12' in icons[0] and '<circle cx="11" cy="11" r="7">' in icons[1] and 'M6 6l12 12' in icons[2] and 'left: 16px; top: 16px' in icons[1], 'the icons of the list tray'
    head = ('<!doctype html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n<title>Chivo – Send (post-KYC draft)</title>\n<script src="./support.js"></script>\n</head>\n<body>\n<x-dc>\n')
    assert base.startswith('<!doctype html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n<title>') and '<script src="./support.js"></script>\n</head>\n<body>\n<x-dc>\n<helmet>' in base, 'the head of a board changed'
    script = SCRIPT % {'str_en': STR_EN, 'str_es': STR_ES, 'pages': json.dumps(PAGES), 'contacts': json.dumps(CONTACTS, ensure_ascii=False), 'rate': RATE, 'build': build,
                       'address': SAMPLE_ADDRESS, 'invoice': SAMPLE_INVOICE, 'provider': PROVIDER_OUT}
    t = (head + helmet + '</helmet>\n' + template(coins, icon_scan, m[0], icons) + '\n</x-dc>\n'
         + "<script type=\"text/x-dc\" data-dc-script data-props='" + PROPS + "'>\n" + script + '</script>\n</body>\n</html>\n')
    json.loads(PROPS)
    assert "'" not in PROPS
    return t


# ---- The master's PIN screen: one more purpose ------------------------------------------------------------------------------------------
def pinenter(t, rep):
    """PinEnter, purpose send: the bar names the flow (prop bar), the line under the heading says what the PIN is for (prop summary), and a correct PIN reads
    "PIN confirmed." for the moment it shows. It runs after the Profile section's pass, which added the purpose bio; that purpose gets the same line (it read "Welcome back.")."""
    t = rep(t, '"options":["login","rekyc","add","bio"]', '"options":["login","rekyc","add","bio","send"]', 'PinEnter: purpose send')
    t = rep(t, '"account":{"editor":"text","default":"","section":"Flow"},', '"account":{"editor":"text","default":"","section":"Flow"},"bar":{"editor":"text","default":"","section":"Flow"},"summary":{"editor":"text","default":"","section":"Flow"},', 'PinEnter: props bar and summary')
    t = rep(t, "      barTitle: this.props.purpose === 'bio' ? T.barBio : ", "      barTitle: this.props.purpose === 'send' ? (this.props.bar || T.barSend) : this.props.purpose === 'bio' ? T.barBio : ", 'PinEnter: bar, purpose send')
    t = rep(t, "      intro: this.props.purpose === 'bio' ? T.introBio : ", "      intro: this.props.purpose === 'send' ? (this.props.summary || '') : this.props.purpose === 'bio' ? T.introBio : ", 'PinEnter: intro, purpose send')
    t = rep(t, "(s.msg === 'ok' ? ((this.rekyc() || this.add()) ? T.okLegacy : T.ok) : '')", "(s.msg === 'ok' ? ((this.rekyc() || this.add() || this.props.purpose === 'send' || this.props.purpose === 'bio') ? T.okLegacy : T.ok) : '')", 'PinEnter: PIN confirmed, purposes send and bio')
    t = rep(t, "h2: 'Enter Your PIN', barBio: 'Settings', ", "h2: 'Enter Your PIN', barSend: 'Send', barBio: 'Settings', ", 'PinEnter: STR en, send')
    t = rep(t, "h2: 'Ingresa tu PIN', barBio: 'Configuración', ", "h2: 'Ingresa tu PIN', barSend: 'Enviar', barBio: 'Configuración', ", 'PinEnter: STR es, send')
    return t


# ---- Home: Send opens the flow; the balances follow what was sent ------------------------------------------------------------------------
def home(t, rep):
    """Home's script. Send goes on to the board Send (prop send), at once or after the notification step, as Receive does. The Bitcoin balance and its dollar
    value fall back to the sample when the flow player passes none (it passes them once Bitcoin was sent)."""
    t = rep(t, '  pkReceive() { if (typeof this.props.receive === \'function\') this.props.receive(); }\n',
            '  pkReceive() { if (typeof this.props.receive === \'function\') this.props.receive(); }\n'
            '  // Post-KYC build 26: Send → Choose an Option (prop send; the board Send).\n'
            '  pkSend() { if (typeof this.props.send === \'function\') this.props.send(); }\n', 'Home: pkSend')
    t = rep(t, "if (a === 'receive') this.pkReceive(); }", "if (a === 'receive') this.pkReceive(); else if (a === 'send') this.pkSend(); }", 'Home: after the notification step, Send')
    t = rep(t, "      tapReceive: function () {",
            "      // Post-KYC build 26: Send goes on to Choose an Option, at once or after the notification step.\n"
            "      tapSend: function () { if (!here) return; if (notif === 'ask' && !st.asked) self.setState({ notifOpen: true, pkAfter: 'send' }); else self.pkSend(); },\n"
            "      tapReceive: function () {", 'Home: Send')
    t = rep(t, "    var btc = this.props.btc ?? '0.00032170';\n", "    var btc = this.props.btc || '0.00032170';\n", 'Home: btc falls back')
    t = rep(t, "pkBtcUsd = this.props.btcUsd ?? '$32.17';", "pkBtcUsd = this.props.btcUsd || '$32.17';", 'Home: btcUsd falls back, total')
    t = rep(t, "      btcUsd: this.props.btcUsd ?? '$32.17',\n", "      btcUsd: this.props.btcUsd || '$32.17',\n", 'Home: btcUsd falls back')
    t = rep(t, '"receive":{"editor":null},', '"receive":{"editor":null},"send":{"editor":null},', 'Home: send prop')
    return t


# ---- The flow player ------------------------------------------------------------------------------------------------------------------
# JUMP rows, in the section M · MONEY: key, state, English label and row, Spanish label and row. M2 is where Send starts (it was Send Dollars, the amount page on the Profile board).
JROWS = [('moneySend', "sendPage: '', sendFrom: 'home', sendTo: '', sendVia: ''", 'Send: Choose an Option (first draft)', 'Send', 'Enviar: Elige una opción (primer borrador)', 'Enviar'),
         ('sendWho', "sendPage: 'who', sendFrom: 'home', sendTo: '', sendVia: ''", 'Send: who gets it (first draft)', 'Send: who', 'Enviar: quién lo recibe (primer borrador)', 'Enviar: quién'),
         ('sendAmount', "sendPage: 'amount', sendFrom: 'home', sendTo: '', sendVia: ''", 'Send: the amount (first draft)', 'Send: amount', 'Enviar: el monto (primer borrador)', 'Enviar: monto'),
         ('sendConfirm', "sendPage: 'confirm', sendFrom: 'home', sendTo: '', sendVia: ''", 'Send: Confirm Send (first draft)', 'Send: confirm', 'Enviar: Confirmar envío (primer borrador)', 'Enviar: confirmar'),
         ('sendPin', "sendPage: 'pin', sendFrom: 'home', sendTo: '', sendVia: ''", 'Send: Enter Your PIN (first draft)', 'Send: PIN', 'Enviar: Ingresa tu PIN (primer borrador)', 'Enviar: PIN'),
         ('sendDone', "sendPage: 'done', sendFrom: 'home', sendTo: '', sendVia: ''", 'Send: Request Received (first draft)', 'Send: done', 'Enviar: Solicitud recibida (primer borrador)', 'Enviar: listo'),
         # Post-KYC build 27: Confirm Send for Bitcoin to an address and by Lightning, each with its sample (prop via of the board).
         ('sendAddr', "sendPage: 'confirm', sendFrom: 'home', sendTo: '', sendVia: 'btcaddr'", 'Send Bitcoin to an address: Confirm Send (first draft)', 'Send: address', 'Enviar Bitcoin a una dirección: Confirmar envío (primer borrador)', 'Enviar: dirección'),
         ('sendLn', "sendPage: 'confirm', sendFrom: 'home', sendTo: '', sendVia: 'lightning'", 'Send Bitcoin by Lightning: Confirm Send (first draft)', 'Send: Lightning', 'Enviar Bitcoin por Lightning: Confirmar envío (primer borrador)', 'Enviar: Lightning')]
HELPERS = ("// ---- Post-KYC build 26: what Send adds in this session. pkSent holds the transactions that were sent, newest first, in the shape of the sample transactions\n"
           "// (pk/history_board.py); Home and History list them before the sample, and a balance is what the newest one of its currency left. Nothing is stored: a reload starts again.\n"
           "// Since post-KYC build 28 the list also holds the conversions (pk/convert_board.py). A conversion changes both balances: after is the balance of the currency its row names,\n"
           "// and also holds the balance of the other one.\n"
           "var PK_NO_SENT = [];\n"
           "function pkAfter(sent, cur) { for (var i = 0; i < sent.length; i++) { if (sent[i].cur === cur) return sent[i].after; if (sent[i].also && sent[i].also.cur === cur) return sent[i].also.after; } return ''; }\n")


def main(t, rep, build, jumps):
    """The flow player: the screen 'send', which holds the page of the board; Home's handler; what was sent, and the balances after it; the JUMP rows."""
    anchor = '<!-- Profile: the email on the account (edit, resend, status) and Log out. Opened from the Profile tab on Home and from Change email on the nudge. -->\n'
    t = rep(t, anchor,
            '<!-- Post-KYC build 26: Send, from Send on Home to Request Received (the board Send; pk/send_board.py). Its PIN step is the board PinEnter, inside it. -->\n'
            '<sc-if value="{{screenSend}}" hint-placeholder-val="{{ false }}">\n'
            '<div style="position: absolute; left: 0; top: 0; width: var(--fw, 390px); height: var(--fh, 844px)">\n'
            '<dc-import name="Send" lang="{{lang}}" langPill="{{noLangPill}}" navy="{{navy}}" page="{{sendPage}}" from="{{sendFrom}}" to="{{sendTo}}" via="{{sendVia}}" usd="{{homeUsd}}" btc="{{homeBtc}}" sent="{{pkSent}}" '
            'onPage="{{sendSetPage}}" onSent="{{sendDone}}" history="{{sendHistory}}" home="{{sendHome}}" manage="{{sendManage}}" changePin="{{profileChangePin}}" back="{{sendBack}}" report="{{devReport}}" hint-size="390px,844px"></dc-import>\n'
            '</div>\n</sc-if>\n' + anchor, 'Main: the screen Send')
    t = rep(t, 'receive="{{homeReceive}}"', 'receive="{{homeReceive}}" send="{{homeSend}}" btc="{{homeBtc}}" btcUsd="{{homeBtcUsd}}"', 'Main: Home send prop and the Bitcoin balance')
    t = rep(t, 'var JUMPS = {\n', HELPERS + 'var JUMPS = {\n', 'Main: what was sent')
    t = rep(t, "      homeUsd: (s.acctCur && s.acctCur.usd) || '',\n",
            "      // Post-KYC build 26: once dollars were sent, the dollar balance is what the newest send left; the same for Bitcoin, whose dollar value follows the sample price.\n"
            "      homeUsd: pkAfter(s.pkSent || PK_NO_SENT, 'usd') ? '$' + pkAfter(s.pkSent || PK_NO_SENT, 'usd') : ((s.acctCur && s.acctCur.usd) || ''),\n"
            "      homeBtc: pkAfter(s.pkSent || PK_NO_SENT, 'btc'), homeBtcUsd: pkAfter(s.pkSent || PK_NO_SENT, 'btc') ? '$' + (parseFloat(pkAfter(s.pkSent || PK_NO_SENT, 'btc')) * %d).toFixed(2) : '',\n" % RATE, 'Main: balances after a send')
    t = rep(t, "      screenProfile: scr === 'profile',\n",
            "      screenProfile: scr === 'profile',\n"
            "      // Post-KYC build 26: Send. The flow player holds the page of the board ('' Choose an Option, who, amount, confirm, pin, done) and the way in ('home': Send on Home;\n"
            "      // 'contacts': a saved contact of Chivo Contacts, which opens the amount for that contact), so that JUMP, SCREEN NAME and the back arrow agree. The board holds the send itself.\n"
            "      screenSend: scr === 'send',\n"
            "      // Since build 27, sendVia: a JUMP row opened Confirm Send for Bitcoin to an address ('btcaddr') or by Lightning ('lightning'); the board then shows its sample.\n"
            "      // It ends when the person is back on the page who or on Choose an Option, where a recipient is chosen anew.\n"
            "      sendPage: s.sendPage || '', sendFrom: s.sendFrom || 'home', sendTo: s.sendTo || '', sendVia: s.sendVia || '', pkSent: s.pkSent || PK_NO_SENT,\n"
            "      homeSend: function () { self.setState({ screen: 'send', sendPage: '', sendFrom: 'home', sendTo: '', sendVia: '', childRows: null }); },\n"
            "      profileSend: function (name) { self.setState({ screen: 'send', sendPage: 'amount', sendFrom: 'contacts', sendTo: name || '', sendVia: '', profileEdit: false, childRows: null }); },\n"
            "      sendSetPage: function (p) { self.setState({ sendPage: p || '', sendVia: (!p || p === 'who') ? '' : (s.sendVia || ''), childRows: null }); },\n"
            "      sendBack: function () { if (s.sendFrom === 'contacts') self.setState({ screen: 'profile', profileEdit: false, profilePage: 'contacts', sendPage: '', childRows: null }); else self.setState({ screen: 'home', sendPage: '', childRows: null }); },\n"
            "      // A send that went out: kept for Home and History, and History shows the notice Review Previous Operation for it until it is dismissed.\n"
            "      sendDone: function (tx) { self.setState({ pkSent: [tx].concat(s.pkSent || PK_NO_SENT), pkNotice: tx.id, pkNoticeDemo: false }); },\n"
            "      // View History on Request Received. Opened by JUMP that screen made no send, so History shows the notice for a sample one.\n"
            "      sendHistory: function () { self.setState({ screen: 'history', historyPage: '', historyTx: null, historyFrom: 'home', historyEmpty: false, sendPage: '', pkNoticeDemo: !s.pkNotice, childRows: null }); },\n"
            "      sendHome: function () { self.setState({ screen: 'home', sendPage: '', childRows: null }); },\n"
            "      sendManage: function () { self.setState({ screen: 'profile', profileEdit: false, profilePage: 'contacts', sendPage: '', childRows: null }); },\n", 'Main: Send handlers')
    t = jumps.add(t, rep, [(k, "screen: 'send', kyc: 'post', " + st, en, enr, es, esr) for k, st, en, enr, es, esr in JROWS], build, 'Send')
    t = rep(t, "  if (s.screen === 'profile') { for (var pk in JUMPS)",
            "  if (s.screen === 'send') { var sp = s.sendPage || ''; if (sp === 'confirm' && s.sendVia) return s.sendVia === 'lightning' ? 'sendLn' : 'sendAddr'; return sp === 'who' ? 'sendWho' : (sp === 'amount' ? 'sendAmount' : (sp === 'confirm' ? 'sendConfirm' : (sp === 'pin' ? 'sendPin' : (sp === 'done' ? 'sendDone' : 'moneySend')))); }\n"
            "  if (s.screen === 'profile') { for (var pk in JUMPS)", 'Main: where, Send')
    return t
