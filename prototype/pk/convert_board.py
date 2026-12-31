"""Convert: the board Convert.dc.html of the post-KYC standalone (post-KYC build 28, Dec 31, 2026).

The fourth batch from the second Miro board ("SCREENSHOTS - POST KYC - IN APP FLOWS", Ben's map of the recordings of Dec 30), after History
(pk/history_board.py) and Send (pk/send_board.py). Jeff, Dec 31, 2026, 10:45 AM ET, in the UI chat: "We now have many more screen shots for
the post KYC flows. Can you please carefully analyze them and then begins to add them into our post KYC prorotype?"

  page ''         Convert, the screen of the tab between Home and Profile: what is given, what it buys, the price; Continue
  page 'confirm'  Confirm Conversion: the two amounts, at the quote of the moment
  page 'pin'      the master's PIN screen, with one more purpose (PinEnter, purpose convert)
  page 'done'     Request Received

Then History, with the notice Review Previous Operation on top, and the conversion as the app lists it today (pk/history_board.py).

From the board's two rows, 17 captures, all opened at full size: USD to BTC (Convert, the amount typed, Confirm conversion, Enter your PIN,
Request received, Review previous operation, History, Home, and the opened Conversion) and BTC to USD (the swap, the same steps, History, Home).

Rules of the reskin (claude/chivo-postkyc-plan.md): the capture is the functional spec and nothing that was not captured is invented; where
the app and a 4.0 decision differ the 4.0 decision wins and the case goes to Jeff. Every call of Claude's is named in the DEV rows.

What the app lists after a conversion is drawn as the app has it today, and it is Ben's finding 1 (High), for Jeff to decide: dollars
converted to Bitcoin show as "Conversion · Dollars" with a plus, although the dollars left; Bitcoin converted to dollars shows as
"Conversion · Bitcoin" with a minus.

Nothing of the captures is repeated: they hold a tester's name, balances and transaction numbers. The balances are the sample's (Home), and
the price is the sample's, 1 BTC = $100,000.
"""
import json, re
from send_board import RATE, GOLD, LINK, PILL, GREY, BACK, PANEL
from history_board import conv_icon

BOARD = 'Convert'
PAGES = ['', 'confirm', 'pin', 'done']

# A white card of the light page, as on Home and on Profile (pk/profile_pages.py: CARD), with room inside for a form.
CARD = 'flex: none; border-radius: 12px; background: #FFFFFF; box-shadow: 0 1px 1px rgba(27,39,87,0.25); padding: 16px 14px; display: flex; flex-direction: column'
# The amount: the master's field (Document number, the phone number), holding the sign of its currency beside what is typed, as the phone number's field holds the plus of its code.
AMTBOX = ('flex: 1; min-width: 0; height: 56px; box-sizing: border-box; display: flex; align-items: center; gap: 2px; padding: 0 20px; border-radius: 999px; border: 1px solid rgba(18,26,58,0.12); background: #EDEEF4; '
          'box-shadow: inset 0 1px 1px rgba(16,40,95,0.22), 0 1px 1px #FFFFFF; cursor: text')
# What the amount buys: not a field, so the light box of things that are not tappable, as high as the field beside which it stands.
GETBOX = 'flex: 1; min-width: 0; height: 56px; box-sizing: border-box; display: flex; align-items: center; padding: 0 20px; border-radius: 12px; background: #EAECF5; font-size: 18px; font-weight: 600; white-space: nowrap'
NAME = 'flex: none; width: 112px; display: flex; align-items: center; gap: 10px; font-size: 16px; line-height: 20px; font-weight: 600'
CSS = ('/* Convert (post-KYC build 28). The amount field shows the gold ring of a field that is being typed in around its whole pill, not around the text inside it. */\n'
       '[data-pk-amtbox]:focus-within{outline:2px solid #F9AE00;outline-offset:1px}\n'
       '[data-pk-amtbox] input:focus{outline:none}\n')

# ---- Copy -------------------------------------------------------------------------------------------------------------------------------
# Titles and buttons in title case in English, sentence case in Spanish; the wording is the app's unless a copy rule of the master asks
# otherwise (the changes are listed in the record). The Spanish is a draft: the app's own Spanish was not captured.
STR_EN = ("back: 'Back', bar: 'Convert', barConfirm: 'Confirm Conversion', navMain: 'Main', home: 'Home', convert: 'Convert', profile: 'Profile',\n"
          "    notice: 'The minimum time between conversions is 3 minutes.', noticeBold: 'The final price may vary.', avail: 'Available:', dollars: 'Dollars', bitcoin: 'Bitcoin',\n"
          "    amtUsd: 'Amount in dollars', amtBtc: 'Amount in Bitcoin', swap: 'Swap the two currencies', receive: 'I want to receive', rate: '1 BTC is approximately {r}', cont: 'Continue',\n"
          "    youConvert: 'You will convert', equivalent: 'Equivalent to', quoteNote: 'If the quote expires, return to the amount to request a new one.', confirm: 'Confirm', backAmount: 'Back to Amount',\n"
          "    pinIntro: 'Enter your PIN to convert {a} to {b}.',\n"
          "    doneTitle: 'Request Received', doneBody: 'The service received the request. Check your history for its final status.', requested: 'Requested amount', equivTo: 'Equivalent to {a}',\n"
          "    viewHistory: 'View History', backHome: 'Back to Home'")
STR_ES = ("back: 'Atrás', bar: 'Convertir', barConfirm: 'Confirmar conversión', navMain: 'Principal', home: 'Inicio', convert: 'Convertir', profile: 'Perfil',\n"
          "    notice: 'El tiempo mínimo entre conversiones es de 3 minutos.', noticeBold: 'El precio final puede variar.', avail: 'Disponible:', dollars: 'Dólares', bitcoin: 'Bitcoin',\n"
          "    amtUsd: 'Monto en dólares', amtBtc: 'Monto en Bitcoin', swap: 'Intercambiar las dos monedas', receive: 'Quiero recibir', rate: '1 BTC es aproximadamente {r}', cont: 'Continuar',\n"
          "    youConvert: 'Vas a convertir', equivalent: 'Equivale a', quoteNote: 'Si la cotización vence, vuelve al monto para pedir una nueva.', confirm: 'Confirmar', backAmount: 'Volver al monto',\n"
          "    pinIntro: 'Ingresa tu PIN para convertir {a} a {b}.',\n"
          "    doneTitle: 'Solicitud recibida', doneBody: 'El servicio recibió la solicitud. Revisa tu historial para ver su estado final.', requested: 'Monto solicitado', equivTo: 'Equivale a {a}',\n"
          "    viewHistory: 'Ver historial', backHome: 'Volver a Inicio'")


def _panel(flag, page, body, more=''):
    return ('<sc-if value="{{%s}}" hint-placeholder-val="{{ false }}">\n<div data-pk-page="%s" style="%s%s">\n%s\n</div>\n</sc-if>' % (flag, page, PANEL, more, body))


def _coin(flag_usd, flag_btc, usd, btc):
    """The coin of whichever currency a row holds: both are in the markup and one is drawn."""
    return ('<sc-if value="{{%s}}" hint-placeholder-val="{{ %s }}">%s</sc-if><sc-if value="{{%s}}" hint-placeholder-val="{{ %s }}">%s</sc-if>'
            % (flag_usd, 'true' if flag_usd == 'fromUsd' else 'false', usd, flag_btc, 'true' if flag_btc == 'toBtc' else 'false', btc))


def template(coins, success, tabs):
    """The board's markup. coins: Home's two coins, 28px wide, twice (dollars and Bitcoin for the row that is given, and for the row that is received);
    success: the master's check mark (PIN reset done); tabs: the tab bar of Home and Profile with Convert as the current tab."""
    L = []
    L.append('<!-- POST-KYC DRAFT (post-KYC build 28, Dec 31, 2026): Convert, the tab between Home and Profile, from the amount to Request Received. Drawn in the 4.0 patterns from\n'
             '     the app\'s captures of Dec 30 (Miro board "SCREENSHOTS - POST KYC - IN APP FLOWS", section TAB 2 CONVERT: USD to BTC and BTC to USD). First drafts: Jeff has not\n'
             '     reviewed them. Built by pk/convert_board.py. The page pin is the master\'s PIN screen (PinEnter, purpose convert). -->')
    L.append('<div data-lang="{{lang}}" style="width: var(--fw, 390px); height: var(--fh, 844px); position: relative; overflow: hidden; font-family: \'Articulat CF\', system-ui, sans-serif; background: #EAECF5; color: {{navy}}">')
    L.append('')
    L.append('<!-- The bar. Convert is the screen of a tab, so it has no back arrow, as Profile has none (the app draws one); Request Received has no way back. Not drawn under the PIN\n'
             '     screen, which has its own bar. -->')
    L.append('<sc-if value="{{hasBar}}" hint-placeholder-val="{{ true }}">')
    L.append('<div style="position: absolute; top: 0; left: 0; right: 0; height: 125px; background: {{navy}}">')
    L.append('<div style="position: relative; display: flex; align-items: center; gap: 12px; padding: 51px 20px 0">')
    L.append('<sc-if value="{{hasBack}}" hint-placeholder-val="{{ false }}">')
    L.append('<button type="button" aria-label="{{t.back}}" onClick="{{goBack}}" style="width: 45px; height: 45px; flex: none; border-radius: 12px; border: 0; background: rgba(255,255,255,0.12); box-shadow: 0 1px 1px rgba(27,39,87,0.25); display: flex; align-items: center; justify-content: center; cursor: pointer; padding: 0">' + BACK + '</button>')
    L.append('</sc-if>')
    L.append('<h1 style="flex: 1; margin: 0; padding-right: {{titlePad}}; text-align: center; color: #FFFFFF; font-size: 20px; line-height: 44px; font-weight: 400; letter-spacing: 0.01em; white-space: nowrap">{{barTitle}}</h1>')
    L.append('</div>\n</div>')
    L.append('</sc-if>')
    L.append('')
    # ---- page '': Convert
    L.append('<!-- ===== Convert: the screen of the tab. A white card on the light page, as Home and Profile have them: the notice, the balance that can be converted, the amount that is\n'
             '     given, the swap, what it buys, the price. Continue is the main button, 20px above the tab bar. ===== -->')
    L.append('<sc-if value="{{pgAmount}}" hint-placeholder-val="{{ true }}">')
    L.append('<div data-pk-page="amount" style="position: absolute; top: 125px; left: 0; right: 0; bottom: 100px; box-sizing: border-box; padding: 16px 20px 0; display: flex; flex-direction: column">')
    L.append('<div data-pk-card="convert" style="%s">' % CARD)
    L.append('<!-- The notice: the light box of things that are not tappable (pink in the app). Its second sentence stands on a line of its own, semibold, as the app sets it in bold. -->')
    L.append('<p data-pk-note="1" style="flex: none; margin: 0; padding: 12px 14px; border-radius: 12px; background: #EAECF5; text-align: center; font-size: 14px; line-height: 18px; letter-spacing: 0.02em">{{t.notice}}<span style="display: block; font-weight: 600">{{t.noticeBold}}</span></p>')
    L.append('<p data-pk-avail="1" style="flex: none; margin: 16px 0 0; text-align: center; font-size: 14px; line-height: 18px">{{t.avail}}<span style="margin-left: 5px; font-weight: 600">{{availText}}</span></p>')
    L.append('<!-- What is given: the currency, with Home\'s coin, and the amount, which is typed. In the app: a chip, USD or BTC, and a field. -->')
    L.append('<div data-pk-from="1" style="flex: none; margin-top: 12px; display: flex; align-items: center; gap: 10px">')
    L.append('<span style="%s">%s<span>{{fromName}}</span></span>' % (NAME, _coin('fromUsd', 'fromBtc', coins[0], coins[1])))
    L.append('<label for="pkConvAmt" data-pk-amtbox="1" style="%s">' % AMTBOX)
    L.append('<sc-if value="{{fromUsd}}" hint-placeholder-val="{{ true }}"><span aria-hidden="true" style="flex: none; font-size: 18px; color: {{amtInk}}">$</span></sc-if>')
    L.append('<input id="pkConvAmt" type="text" inputMode="decimal" autoComplete="off" aria-label="{{amtAria}}" placeholder="{{amtPh}}" value="{{amt}}" onChange="{{onAmt}}" data-pk-field="amount" '
             'style="flex: 1; min-width: 0; width: 100%; height: 24px; box-sizing: border-box; border: 0; padding: 0; margin: 0; background: transparent; font-family: inherit; font-size: 18px; color: {{navy}}">')
    L.append('<sc-if value="{{fromBtc}}" hint-placeholder-val="{{ false }}"><span aria-hidden="true" style="flex: none; margin-left: 6px; font-size: 14px; font-weight: 500; color: %s">BTC</span></sc-if>' % GREY)
    L.append('</label>')
    L.append('</div>')
    L.append('<!-- The swap: it turns the two round. A round white button on a hairline, with the two arrows of the Convert tab; the white button\'s outline. -->')
    L.append('<div style="flex: none; margin-top: 14px; display: flex; align-items: center; gap: 12px">')
    L.append('<span aria-hidden="true" style="flex: 1; height: 1px; background: #DFE2EC"></span>')
    L.append('<button type="button" aria-label="{{t.swap}}" onClick="{{swap}}" data-pk-swap="1" style="flex: none; width: 44px; height: 44px; box-sizing: border-box; border-radius: 999px; border: 1.5px solid rgba(18,26,58,0.5); background: #FFFFFF; box-shadow: 0 1px 1px rgba(0,0,0,0.16); display: flex; align-items: center; justify-content: center; cursor: pointer; padding: 0">' + conv_icon(20) + '</button>')
    L.append('</div>')
    L.append('<p style="flex: none; margin: 6px 0 0; text-align: center; font-size: 14px; line-height: 18px">{{t.receive}}</p>')
    L.append('<!-- What it buys: worked out from the amount and the price, not typed. -->')
    L.append('<div data-pk-to="1" style="flex: none; margin-top: 8px; display: flex; align-items: center; gap: 10px">')
    L.append('<span style="%s">%s<span>{{toName}}</span></span>' % (NAME, _coin('toUsd', 'toBtc', coins[2], coins[3])))
    L.append('<span data-pk-get="1" aria-live="polite" style="%s; color: {{getInk}}">{{getText}}</span>' % GETBOX)
    L.append('</div>')
    L.append('<p data-pk-rate="1" style="flex: none; margin: 12px 0 0; text-align: center; font-size: 13px; line-height: 18px; color: %s">{{rateText}}</p>' % GREY)
    L.append('</div>')
    L.append('<div style="flex: 1; min-height: 16px"></div>')
    L.append('<!-- Continue is off while the amount is zero. Not captured: an amount above the balance; here Continue stays off for it. -->')
    L.append('<button type="button" disabled="{{contOff}}" onClick="{{contNext}}" data-btn="primary" style="%s">{{t.cont}}</button>' % GOLD)
    L.append('</div>')
    L.append(tabs)
    L.append('</sc-if>')
    L.append('')
    # ---- page 'confirm'
    L.append('<!-- ===== Confirm Conversion: what is given and what it buys, in the light box of things that are not tappable (a dark card in the app\'s header), and the sentence about the quote. ===== -->')
    L.append(_panel('pgConfirm', 'confirm', '\n'.join([
        '<div data-pk-quote="1" style="flex: none; border-radius: 12px; background: #EAECF5; padding: 20px 16px 22px; display: flex; flex-direction: column; align-items: center; text-align: center">',
        '<span style="font-size: 14px; line-height: 18px">{{t.youConvert}}</span>',
        '<span data-pk-give="1" style="margin-top: 2px; font-size: {{amtSize}}; line-height: 42px; font-weight: 400; letter-spacing: -0.01em; white-space: nowrap">{{giveText}}</span>',
        '<span style="margin-top: 12px; font-size: 14px; line-height: 18px">{{t.equivalent}}</span>',
        '<span data-pk-get="1" style="margin-top: 2px; font-size: {{amtSize}}; line-height: 42px; font-weight: 400; letter-spacing: -0.01em; white-space: nowrap">{{getText}}</span>',
        '</div>',
        '<p style="flex: none; margin: 20px 0 0; text-align: center; font-size: 14px; line-height: 18px; letter-spacing: 0.02em">{{t.quoteNote}}</p>',
        '<div style="flex: 1; min-height: 20px"></div>',
        '<!-- Confirm goes on to the PIN: nothing is converted before it. Back to Amount leads back, so it is a link (a second button in the app). -->',
        '<button type="button" onClick="{{confirmNext}}" data-btn="primary" style="%s">{{t.confirm}}</button>' % GOLD,
        '<button type="button" onClick="{{goBack}}" data-pk-back-amount="1" style="%s">{{t.backAmount}}</button>' % LINK,
    ])))
    L.append('')
    # ---- page 'pin'
    L.append('<!-- ===== The PIN: the master\'s PIN screen with one more purpose (PinEnter, purpose convert; pk/convert_board.py: pinenter). The conversion goes on at the sixth digit, as on\n'
             '     every PIN screen of 4.0; the app\'s own screen has a Confirm button under the keypad. ===== -->')
    L.append('<sc-if value="{{pgPin}}" hint-placeholder-val="{{ false }}">\n<div data-pk-page="pin" style="position: absolute; left: 0; top: 0; width: var(--fw, 390px); height: var(--fh, 844px); z-index: 6">\n'
             '<dc-import name="PinEnter" lang="{{lang}}" langPill="{{noPill}}" navy="{{navy}}" purpose="convert" bar="{{t.bar}}" summary="{{pinSummary}}" next="{{pinNext}}" back="{{pinBack}}" forgot="{{pinForgot}}" hint-size="390px,844px">\n</dc-import>\n</div>\n</sc-if>')
    L.append('')
    # ---- page 'done'
    L.append('<!-- ===== Request Received: as after a send (pk/send_board.py): the master\'s check mark, the heading and the sentence, then what was asked for, in the light box.\n'
             '     The screen says that the request was received, not that the conversion is done: the sentence sends the person to History. ===== -->')
    L.append(_panel('pgDone', 'done', '\n'.join([
        '<div aria-hidden="true" style="width: 84px; height: 84px; flex: none">' + success + '</div>',
        '<h2 style="flex: none; margin: 24px 0 0; font-size: 24px; line-height: 28px; font-weight: 600">{{t.doneTitle}}</h2>',
        '<p style="flex: none; margin: 14px 0 0; font-size: 14px; line-height: 18px; letter-spacing: 0.02em">{{t.doneBody}}</p>',
        '<div data-pk-receipt="1" style="flex: none; align-self: stretch; margin-top: 24px; border-radius: 12px; background: #EAECF5; padding: 18px 16px; display: flex; flex-direction: column; align-items: center">',
        '<span style="font-size: 14px; line-height: 18px; color: %s">{{t.requested}}</span>' % GREY,
        '<span data-pk-get="1" style="margin-top: 2px; font-size: 28px; line-height: 34px; font-weight: 600; white-space: nowrap">{{getText}}</span>',
        '<span data-pk-give="1" style="margin-top: 2px; font-size: 14px; line-height: 18px; color: %s">{{equivText}}</span>' % GREY,
        '</div>',
        '<div style="flex: 1; min-height: 20px"></div>',
        '<button type="button" onClick="{{viewHistory}}" data-btn="primary" style="%s; align-self: stretch">{{t.viewHistory}}</button>' % GOLD,
        '<button type="button" onClick="{{backHome}}" style="%s">{{t.backHome}}</button>' % LINK,
    ]), '; align-items: center; text-align: center'))
    L.append('')
    L.append('<!-- Prototype only: language pill for a board opened on its own; hidden in the flow. On the tab\'s screen it stands above Continue, clear of the tab bar. -->')
    L.append('<sc-if value="{{langPill}}" hint-placeholder-val="{{ false }}">')
    L.append('<button type="button" onClick="{{toggleLang}}" aria-label="Prototype only: switch language" data-tip="Switches this screen between English and Spanish." data-tip-es="Cambia esta pantalla entre inglés y español." data-tip-at="above left" '
             'style="position: absolute; left: 12px; bottom: {{pillBottom}}; ' + PILL + '">{{langLabel}}</button>')
    L.append('</sc-if>')
    L.append('</div>')
    return '\n'.join(L)


PROPS = ('{"lang":{"editor":"enum","options":["en","es"],"default":"en","section":"Language"},"langPill":{"editor":null},"navy":{"editor":"color","options":["#121A3A","#101A3C"],"default":"#121A3A","section":"Theme"},'
         '"page":{"editor":"enum","options":["","confirm","pin","done"],"default":"","section":"Flow"},"usd":{"editor":"text","default":"$10.35","section":"Sample data"},"btc":{"editor":"text","default":"0.00032170","section":"Sample data"},'
         '"sent":{"editor":null},"onPage":{"editor":null},"onDone":{"editor":null},"history":{"editor":null},"home":{"editor":null},"profile":{"editor":null},"changePin":{"editor":null},"report":{"editor":null},'
         '"$preview":{"width":390,"height":844}}')

SCRIPT = r'''// Copy, both languages (the Spanish is a draft: the app's own Spanish was not captured).
var STR = {
  en: { %(str_en)s },
  es: { %(str_es)s }
};
var PAGES = %(pages)s;
// The sample price: Home's Bitcoin balance, 0.00032170 BTC, is $32.17.
var RATE = %(rate)d;
function pkNum(v) { return parseFloat(String(v == null ? '' : v).replace(/[^0-9.]/g, '')) || 0; }
function usdText(cents) { var p = (cents / 100).toFixed(2).split('.'); return '$' + p[0].replace(/\B(?=(\d{3})+(?!\d))/g, ',') + '.' + p[1]; }
function btcText(sats) { return (sats / 1e8).toFixed(8) + ' BTC'; }
// The amount as typed: digits and one decimal point, two decimals at most for dollars and eight for Bitcoin, six digits before the point. Typing and pasting both go through this.
function amtClean(v, dec) { v = String(v == null ? '' : v).replace(/[^0-9.]/g, ''); var i = v.indexOf('.'); if (i >= 0) v = v.slice(0, i + 1) + v.slice(i + 1).replace(/\./g, '').slice(0, dec); var p = v.split('.'); p[0] = p[0].replace(/^0+(?=\d)/, '').slice(0, 6); if (p.length > 1 && p[0] === '') p[0] = '0'; return p.length > 1 ? p[0] + '.' + p[1] : p[0]; }
class Component extends DCLogic {
  // Convert (post-KYC build %(build)d). In the flow the flow player holds the page (props page, onPage), so that JUMP, SCREEN NAME and the back arrow agree; opened on its own, the board
  // holds it. What belongs to one conversion is the board's own: dir, the currency that is given (usd: dollars to Bitcoin; btc: Bitcoin to dollars); amt, the amount as typed, in that
  // currency; made, the transaction this conversion made.
  constructor(props) { super(props); this.state = { dir: 'usd', amt: '', made: null }; this.lastReport = ''; }
  held() { return typeof this.props.onPage === 'function'; }
  pg() { var s = this.state || {}; var p = this.held() ? (this.props.page || '') : (s.pg != null ? s.pg : (this.props.page || '')); return PAGES.indexOf(p) >= 0 ? p : ''; }
  go(p) { if (this.held()) this.props.onPage(p); else this.setState({ pg: p }); }
  // The two amounts, in cents and in satoshis (hundred-millionths of a Bitcoin), at the sample price, with the two balances. A page after the amount that is opened without one (JUMP)
  // shows $2.00 converted to Bitcoin.
  sums() {
    var s = this.state || {}, btc = s.dir === 'btc', p = this.pg(), raw = s.amt || (p === '' ? '' : (btc ? '0.00002000' : '2')), n = parseFloat(raw) || 0, cents, sats;
    if (btc) { sats = Math.round(n * 1e8); cents = Math.round(sats * RATE / 1e6); } else { cents = Math.round(n * 100); sats = Math.round(cents * 1e6 / RATE); }
    var availC = Math.round(pkNum(this.props.usd || '$10.35') * 100), availS = Math.round(pkNum(this.props.btc || '0.00032170') * 1e8);
    return { btc: btc, cents: cents, sats: sats, availC: availC, availS: availS, ok: cents > 0 && sats > 0 && (btc ? sats <= availS : cents <= availC) };
  }
  // The transaction this conversion makes, in the shape of the sample transactions (pk/history_board.py), as the app lists a conversion today: one row, named by the currency that was
  // given. Dollars to Bitcoin: Conversion, Dollars, with a plus (the app's own sign, although the dollars left: Ben's finding 1). Bitcoin to dollars: Conversion, Bitcoin, with a minus
  // (out). after: the balance of that currency afterwards; also: the balance of the other one, which the flow player reads for Home. Dated the sample's day, a minute after the one before.
  make() {
    var m = this.sums(), n = ((this.props.sent && this.props.sent.length) || 0) + 1, min = 4 + n;
    var tx = { id: 's' + n, day: [2026, 10, 26], t: [16 + Math.floor(min / 60), min %% 60], kind: 'conversion', st: 'approved', txid: String(700000110 + n) };
    if (m.btc) { tx.cur = 'btc'; tx.out = true; tx.amt = (m.sats / 1e8).toFixed(8); tx.usd = (m.cents / 100).toFixed(2); tx.after = (Math.max(0, m.availS - m.sats) / 1e8).toFixed(8); tx.also = { cur: 'usd', after: ((m.availC + m.cents) / 100).toFixed(2) }; }
    else { tx.cur = 'usd'; tx.amt = (m.cents / 100).toFixed(2); tx.after = (Math.max(0, m.availC - m.cents) / 100).toFixed(2); tx.also = { cur: 'btc', after: ((m.availS + m.sats) / 1e8).toFixed(8) }; }
    return tx;
  }
  // The two amounts once the conversion is made: the balances have changed by then, so the screen keeps what it was made with.
  convertNow() { var m = this.sums(), tx = this.make(); this.setState({ made: { btc: m.btc, cents: m.cents, sats: m.sats } }); if (typeof this.props.onDone === 'function') this.props.onDone(tx); this.go('done'); }
  back() { var p = this.pg(); if (p === 'confirm') return this.go(''); if (p === 'pin') return this.go('confirm'); }
  componentDidMount() { this.report(); }
  componentDidUpdate() { this.report(); }
  report() {
    if (typeof this.props.report !== 'function') return;
    var es = ((this.state && this.state.langOverride) || this.props.lang || 'en') === 'es';
    var L = function (a, b) { return es ? b : a; };
    var p = this.pg(), rows;
    var draft = L('POST-KYC DRAFT (post-KYC build %(build)d): a first draft that Jeff has not reviewed. Drawn in the 4.0 patterns from the app’s captures of Dec 30 (the Miro board “SCREENSHOTS - POST KYC - IN APP FLOWS”, section TAB 2 CONVERT)', 'BORRADOR POST-KYC (compilación post-KYC %(build)d): un primer borrador que Jeff no ha revisado. Dibujado en los patrones 4.0 a partir de las capturas de la app del 30 de diciembre (el tablero de Miro “SCREENSHOTS - POST KYC - IN APP FLOWS”, sección TAB 2 CONVERT)');
    if (p === '') rows = [
      { k: L('Screen', 'Pantalla'), v: L('Convert', 'Convertir') + ' · Convert.dc.html' },
      { k: L('Draft', 'Borrador'), v: draft + L(': Convert, empty and with an amount, in dollars and after the swap in Bitcoin\nClaude’s calls, not decided: the screen is a tab’s screen, so it has the tab bar and no back arrow, as Profile (the app draws a back arrow on it)\nThe form stands in a white card on the light page, as on Home and Profile, with Continue as the main button above the tab bar\nThe notice is the light box of things that are not tappable (a pink box in the app); its second sentence stands on a line of its own, semibold, as the app has it in bold\nThe two currencies are named Dollars and Bitcoin, with Home’s coins (the app: two chips, USD and BTC)\nThe balance reads “Available: $10.35”, as on Send (the app: “Available”, then the amount with “USD” after it), and a Bitcoin balance has eight decimals and its dollar value (the app: eleven decimals)\nWhat the amount buys has eight decimals (the app: ten or eleven), and the price reads “$100,000.00” (the app: the number with “USD” after it, with no sign and no comma)\nThe amount is the master’s field with the sign of its currency inside; the swap is a round white button with the two arrows of the Convert tab',
        ': Convert, vacía y con un monto, en dólares y, después del intercambio, en Bitcoin\nDecisiones de Claude, sin decidir: la pantalla es la de una pestaña, así que tiene la barra de pestañas y no tiene flecha de regreso, como Perfil (la app le dibuja una flecha de regreso)\nEl formulario está en una tarjeta blanca sobre la página clara, como en Inicio y Perfil, con Continuar como botón principal sobre la barra de pestañas\nEl aviso es el recuadro claro de las cosas que no se tocan (un recuadro rosado en la app); su segunda oración va en una línea propia, en seminegrita, como la app la tiene en negrita\nLas dos monedas se llaman Dólares y Bitcoin, con las monedas de Inicio (la app: dos etiquetas, USD y BTC)\nEl saldo dice “Disponible: $10.35”, como en Enviar (la app: “Available” y luego el monto con “USD” después), y un saldo de Bitcoin tiene ocho decimales y su valor en dólares (la app: once decimales)\nLo que compra el monto tiene ocho decimales (la app: diez u once), y el precio dice “$100,000.00” (la app: el número con “USD” después, sin signo y sin coma)\nEl monto es el campo del maestro con el signo de su moneda dentro; el intercambio es un botón blanco redondo con las dos flechas de la pestaña Convertir') },
      { k: L('Rule', 'Regla'), v: L('The Convert tab opens this screen\nThe amount is typed, in the currency that is given: dollars when the screen opens. Digits and one decimal point; two decimals at most for dollars, eight for Bitcoin\nUnder “I want to receive” the screen shows what that amount buys at the price of the moment, and under it the price\nThe swap button turns the two round: the currency that was received is the one given now, and the amount that was shown is the one typed now\nAvailable is the balance of the currency that is given, exact, as on Home; a Bitcoin balance carries its dollar value\nContinue is off while the amount is zero\nThe notice says what holds for every conversion: at least 3 minutes between two of them, and a final price that may differ from the one shown',
        'La pestaña Convertir abre esta pantalla\nEl monto se escribe, en la moneda que se entrega: dólares al abrirse la pantalla. Dígitos y un punto decimal; dos decimales como máximo para dólares, ocho para Bitcoin\nBajo “Quiero recibir” la pantalla muestra lo que ese monto compra al precio del momento, y debajo el precio\nEl botón de intercambio invierte las dos: la moneda que se recibía es ahora la que se entrega, y el monto que se mostraba es ahora el que se escribe\nDisponible es el saldo de la moneda que se entrega, exacto, como en Inicio; un saldo de Bitcoin lleva su valor en dólares\nContinuar está apagado mientras el monto es cero\nEl aviso dice lo que vale para toda conversión: al menos 3 minutos entre dos de ellas, y un precio final que puede diferir del que se muestra') },
      { k: L('Opens from', 'Se abre desde'), v: L('The Convert tab of Home and of Profile', 'La pestaña Convertir de Inicio y de Perfil') },
      { k: L('Not captured', 'Sin capturas'), v: L('What the app does when a conversion is asked for less than 3 minutes after the one before: here nothing stops it\nAn amount above the balance, a smallest or a largest amount, and every error. Here Continue stays off above the balance, so the sample balance cannot fall below zero\nWhere the back arrow of the app’s screen leads\nWhether a tap on the amount opens the phone’s keyboard or a keypad of the app: it is drawn as a field, so the phone’s number keyboard opens',
        'Qué hace la app cuando se pide una conversión menos de 3 minutos después de la anterior: aquí nada la detiene\nUn monto mayor que el saldo, un monto mínimo o máximo, y todo error. Aquí Continuar sigue apagado por encima del saldo, así que el saldo de ejemplo no puede bajar de cero\nAdónde lleva la flecha de regreso de la pantalla de la app\nSi un toque en el monto abre el teclado del teléfono o un teclado de la app: se dibuja como un campo, así que se abre el teclado numérico del teléfono') },
      { k: 'Demo', v: L('The price is the sample’s: 1 BTC = $100,000, the price behind Home’s Bitcoin balance. The balances are Home’s, after whatever was sent or converted since the prototype was loaded', 'El precio es el de la muestra: 1 BTC = $100,000, el precio detrás del saldo de Bitcoin de Inicio. Los saldos son los de Inicio, después de lo que se haya enviado o convertido desde que se cargó el prototipo') },
      { k: L('Next', 'Siguiente'), v: L('Continue → Confirm Conversion (page confirm)\nHome tab → Home · Home.dc.html\nProfile tab → Profile · Profile.dc.html', 'Continuar → Confirmar conversión (página confirm)\nPestaña Inicio → Inicio · Home.dc.html\nPestaña Perfil → Perfil · Profile.dc.html') }
    ];
    else if (p === 'confirm') rows = [
      { k: L('Screen', 'Pantalla'), v: L('Confirm Conversion', 'Confirmar conversión') + ' · Convert.dc.html (' + L('page confirm', 'página confirm') + ')' },
      { k: L('Draft', 'Borrador'), v: draft + L(': Confirm conversion, both ways\nClaude’s calls, not decided: the two amounts stand in the light box of things that are not tappable (the app: a dark card in the header); a dollar amount reads “$2.00” and a Bitcoin amount has eight decimals (the app: “2.00 USD” and eleven decimals); Back to Amount is a link, because it leads back (a second button in the app)',
        ': Confirm conversion, en los dos sentidos\nDecisiones de Claude, sin decidir: los dos montos están en el recuadro claro de las cosas que no se tocan (la app: una tarjeta oscura en el encabezado); un monto en dólares dice “$2.00” y un monto en Bitcoin tiene ocho decimales (la app: “2.00 USD” y once decimales); Volver al monto es un enlace, porque lleva atrás (un segundo botón en la app)') },
      { k: L('Rule', 'Regla'), v: L('What is given and what it buys, at the quote of that moment\nConfirm goes on to the PIN. Nothing is converted before the PIN\nA quote can expire: the sentence sends the person back to the amount for a new one', 'Lo que se entrega y lo que compra, a la cotización de ese momento\nConfirmar sigue al PIN. Nada se convierte antes del PIN\nUna cotización puede vencer: la oración envía a la persona de vuelta al monto por una nueva') },
      { k: L('Not captured', 'Sin capturas'), v: L('How long a quote lasts, and what this screen shows once it has expired', 'Cuánto dura una cotización, y qué muestra esta pantalla cuando ha vencido') },
      { k: 'Demo', v: L('Opened by JUMP, the screen shows $2.00 converted to Bitcoin at the sample price', 'Abierta con IR A, la pantalla muestra $2.00 convertidos a Bitcoin al precio de la muestra') },
      { k: L('Back', 'Atrás'), v: L('Back, or Back to Amount → Convert, with the amount as it was', 'Atrás, o Volver al monto → Convertir, con el monto como estaba') },
      { k: L('Next', 'Siguiente'), v: L('Confirm → Enter Your PIN · PinEnter.dc.html (purpose convert)', 'Confirmar → Ingresa tu PIN · PinEnter.dc.html (propósito convert)') }
    ];
    else if (p === 'pin') rows = [
      { k: L('Screen', 'Pantalla'), v: L('Convert: Enter Your PIN', 'Convertir: Ingresa tu PIN') + ' · PinEnter.dc.html (' + L('purpose convert', 'propósito convert') + '), ' + L('over', 'sobre') + ' Convert.dc.html (' + L('page pin', 'página pin') + ')' },
      { k: L('Draft', 'Borrador'), v: draft + L(': Enter PIN\nThe master’s PIN screen, with one more purpose\nClaude’s calls, not decided: the conversion goes on when the sixth digit is entered, as on every PIN screen of 4.0 and as a send does. In the app this screen has a Confirm button under the keypad, and the conversion goes on when it is tapped\nUnder the heading the screen says what the PIN is for, in a sentence, “Enter your PIN to convert $2.00 to 0.00002000 BTC.” (the app: one line, the two amounts with an arrow between them, the result with twenty decimals)\nForgot Your PIN? is on the screen, as on every PIN screen of 4.0, and opens the PIN reset at its identity check (the app’s screen has no such link)',
        ': Enter PIN\nLa pantalla del PIN del maestro, con un propósito más\nDecisiones de Claude, sin decidir: la conversión sale al ingresar el sexto dígito, como en toda pantalla de PIN de 4.0 y como sale un envío. En la app esta pantalla tiene un botón Confirm bajo el teclado, y la conversión sale cuando se toca\nBajo el encabezado la pantalla dice para qué es el PIN, en una oración, “Ingresa tu PIN para convertir $2.00 a 0.00002000 BTC.” (la app: una línea, los dos montos con una flecha entre ellos, el resultado con veinte decimales)\n¿Olvidaste tu PIN? está en la pantalla, como en toda pantalla de PIN de 4.0, y abre el restablecimiento de PIN en su verificación de identidad (la pantalla de la app no tiene ese enlace)') },
      { k: L('Rule', 'Regla'), v: L('The PIN is asked for every conversion\nThe conversion goes on when the sixth digit is entered: there is no button\nA wrong PIN, the count of wrong PINs and the lock are the PIN screen’s own: 5 wrong PINs lock the PIN, and the reset is then the only way on', 'El PIN se pide en cada conversión\nLa conversión sale al ingresar el sexto dígito: no hay botón\nUn PIN incorrecto, el conteo de PIN incorrectos y el bloqueo son los de la pantalla del PIN: 5 PIN incorrectos bloquean el PIN, y el restablecimiento es entonces el único camino') },
      { k: L('Not captured', 'Sin capturas'), v: L('A wrong PIN on this screen, and what the app shows while the conversion is on its way', 'Un PIN incorrecto en esta pantalla, y qué muestra la app mientras la conversión está en camino') },
      { k: 'Demo', v: L('000000 is the wrong PIN; any other 6 digits pass', '000000 es el PIN incorrecto; cualquier otro de 6 dígitos pasa') },
      { k: L('Back', 'Atrás'), v: L('Back → Confirm Conversion (page confirm)', 'Atrás → Confirmar conversión (página confirm)') },
      { k: L('Next', 'Siguiente'), v: L('The sixth digit → Request Received (page done)\nForgot Your PIN? → the PIN reset, at its identity check · PhoneChange.dc.html', 'El sexto dígito → Solicitud recibida (página done)\n¿Olvidaste tu PIN? → el restablecimiento de PIN, en su verificación de identidad · PhoneChange.dc.html') }
    ];
    else rows = [
      { k: L('Screen', 'Pantalla'), v: L('Convert: Request Received', 'Convertir: Solicitud recibida') + ' · Convert.dc.html (' + L('page done', 'página done') + ')' },
      { k: L('Draft', 'Borrador'), v: draft + L(': Request received, both ways\nClaude’s calls, not decided: the screen is the Request Received of a send: the master’s check mark, the heading, the sentence, and what was asked for in a light box (the app: the amount in a coloured box in the header, “Equivalent to” and the other amount under it, then a check mark and the sentence); View History is the gold button and Back to Home the link (the app: two buttons); the bar keeps the name of the flow (the app: “Request received” in the bar)',
        ': Request received, en los dos sentidos\nDecisiones de Claude, sin decidir: la pantalla es la Solicitud recibida de un envío: la marca de verificación del maestro, el encabezado, la oración, y lo que se pidió en un recuadro claro (la app: el monto en un recuadro de color en el encabezado, “Equivalent to” y el otro monto debajo, luego una marca de verificación y la oración); Ver historial es el botón dorado y Volver a Inicio el enlace (la app: dos botones); la barra conserva el nombre del flujo (la app: “Request received” en la barra)') },
      { k: L('Rule', 'Regla'), v: L('The request was handed over. The screen does not say that the conversion is done: the sentence sends the person to History for the final status\nRequested amount is what will be received; under it, what was given for it\nView History opens History, where the notice Review Previous Operation stands on top until it is dismissed\nBack to Home returns to Home', 'La solicitud se entregó. La pantalla no dice que la conversión está hecha: la oración envía a la persona a Historial para ver el estado final\nMonto solicitado es lo que se recibirá; debajo, lo que se entregó por ello\nVer historial abre Historial, donde el aviso Revisa la operación anterior queda arriba hasta que se descarta\nVolver a Inicio vuelve a Inicio') },
      { k: L('Not captured', 'Sin capturas'), v: L('A conversion that fails, and one whose quote expired on the way', 'Una conversión que falla, y una cuya cotización venció en el camino') },
      { k: 'Demo', v: L('The conversion is added to the sample: both balances change on Home, and Home and History list it as the app lists a conversion today, in one row. It lasts until the prototype is loaded again\nDollars converted to Bitcoin are listed as “Conversion · Dollars” with a plus, although the dollars left; Bitcoin converted to dollars is listed as “Conversion · Bitcoin” with a minus. That is the app today, and it is finding 1 of the board (High): Jeff’s to decide\nWhat arrives is the amount of the quote here. In the app the final amount can differ from the quote (finding 2 of the board), and its notification arrives in Spanish (finding 9)\nOpened by JUMP, the screen shows a sample conversion, and nothing is added',
        'La conversión se agrega a la muestra: los dos saldos cambian en Inicio, e Inicio e Historial la listan como la app lista hoy una conversión, en una fila. Dura hasta que el prototipo se carga de nuevo\nLos dólares convertidos a Bitcoin se listan como “Conversión · Dólares” con un signo más, aunque los dólares salieron; el Bitcoin convertido a dólares se lista como “Conversión · Bitcoin” con un signo menos. Así es la app hoy, y es el hallazgo 1 del tablero (alto): le toca decidir a Jeff\nAquí llega el monto de la cotización. En la app el monto final puede diferir de la cotización (hallazgo 2 del tablero), y su notificación llega en español (hallazgo 9)\nAbierta con IR A, la pantalla muestra una conversión de ejemplo, y no se agrega nada') },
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
    var pg = this.pg(), m = (pg === 'done' && s.made) ? s.made : this.sums(), live = this.sums(), btc = m.btc, amt = s.amt || '', dec = btc ? 8 : 2;
    // What is given and what it buys, as text: a dollar amount with its sign and cents, a Bitcoin amount with eight decimals.
    var giveText = btc ? btcText(m.sats) : usdText(m.cents), getText = btc ? usdText(m.cents) : btcText(m.sats);
    return {
      navy: navy, t: T, lang: lang,
      langPill: this.props.langPill !== false, langLabel: (es ? 'IDIOMA: ' : 'LANG: ') + lang.toUpperCase(), noPill: false,
      toggleLang: function () { self.setState({ langOverride: lang === 'en' ? 'es' : 'en' }); }, pillBottom: pg === '' ? '166px' : '12px',
      pgAmount: pg === '', pgConfirm: pg === 'confirm', pgPin: pg === 'pin', pgDone: pg === 'done',
      barTitle: pg === 'confirm' ? T.barConfirm : T.bar,
      hasBar: pg !== 'pin', hasBack: pg === 'confirm', titlePad: pg === 'confirm' ? '57px' : '0', goBack: function () { self.back(); },
      // Convert: the row that is given and the row that is received.
      fromUsd: !btc, fromBtc: btc, toUsd: btc, toBtc: !btc, fromName: btc ? T.bitcoin : T.dollars, toName: btc ? T.dollars : T.bitcoin,
      availText: btc ? btcText(live.availS) + ' ≈ ' + usdText(Math.round(live.availS * RATE / 1e6)) : usdText(live.availC),
      amt: amt, amtPh: btc ? '0.00000000' : '0.00', amtAria: btc ? T.amtBtc : T.amtUsd, amtInk: amt ? navy : '#5C6279',
      onAmt: function (e) { self.setState({ amt: amtClean(e.target.value, dec) }); },
      getText: getText, getInk: (pg !== '' || amt) ? navy : '#5C6279',
      rateText: T.rate.replace('{r}', usdText(RATE * 100)),
      // The swap: the amount that was shown becomes the amount that is typed.
      swap: function () { var to = btc ? 'usd' : 'btc'; self.setState({ dir: to, amt: (live.cents > 0 && live.sats > 0) ? (to === 'btc' ? (live.sats / 1e8).toFixed(8) : (live.cents / 100).toFixed(2)) : '' }); },
      contOff: !live.ok, contNext: function () { if (live.ok) self.go('confirm'); },
      goHome: function () { if (typeof self.props.home === 'function') self.props.home(); },
      goProfile: function () { if (typeof self.props.profile === 'function') self.props.profile(); },
      // Confirm Conversion
      // The two amounts have one size; a long Bitcoin amount gets a smaller one, so that it stays on its line.
      giveText: giveText, amtSize: Math.max(giveText.length, getText.length) > 16 ? '26px' : '32px',
      confirmNext: function () { self.go('pin'); },
      // The PIN: what it is for, in a sentence; a correct PIN converts.
      pinSummary: T.pinIntro.replace('{a}', giveText).replace('{b}', getText),
      pinNext: function () { self.convertNow(); }, pinBack: function () { self.go('confirm'); },
      pinForgot: function () { if (typeof self.props.changePin === 'function') self.props.changePin(); },
      // Request Received
      equivText: T.equivTo.replace('{a}', giveText),
      viewHistory: function () { if (typeof self.props.history === 'function') self.props.history(); },
      backHome: function () { if (typeof self.props.home === 'function') self.props.home(); else self.go(''); }
    };
  }
}
'''


def board(base, coins, tabs, build):
    """The whole file. base: the built PinDone board of the master, whose head, base styles and check mark this board takes; coins: Home's coins (dollars, Bitcoin,
    dollars, Bitcoin); tabs: the tab bar with Convert current (postkyc.py: tabbar)."""
    a, b = base.index('<helmet>'), base.index('</helmet>')
    helmet = base[a:b]
    assert helmet.count('</style>') == 1 and base.count('<helmet>') == 1
    helmet = helmet.replace('</style>', CSS + '</style>')
    m = re.findall(r'<svg width="84" height="84" viewBox="0 0 100 100" fill="none" aria-hidden="true" data-icon="success".*?</svg>', base, re.S)
    assert len(m) == 1, 'the check mark of PIN reset done'
    assert tabs.count('aria-current="page"') == 1 and 'onClick="{{goHome}}"' in tabs and 'onClick="{{goProfile}}"' in tabs and '{{t.convert}}' in tabs, 'the tab bar of Convert'
    head = ('<!doctype html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n<title>Chivo – Convert (post-KYC draft)</title>\n<script src="./support.js"></script>\n</head>\n<body>\n<x-dc>\n')
    assert base.startswith('<!doctype html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n<title>') and '<script src="./support.js"></script>\n</head>\n<body>\n<x-dc>\n<helmet>' in base, 'the head of a board changed'
    script = SCRIPT % {'str_en': STR_EN, 'str_es': STR_ES, 'pages': json.dumps(PAGES), 'rate': RATE, 'build': build}
    t = (head + helmet + '</helmet>\n' + template(coins, m[0], tabs) + '\n</x-dc>\n'
         + "<script type=\"text/x-dc\" data-dc-script data-props='" + PROPS + "'>\n" + script + '</script>\n</body>\n</html>\n')
    json.loads(PROPS)
    assert "'" not in PROPS
    return t


# ---- The master's PIN screen: one more purpose ------------------------------------------------------------------------------------------
def pinenter(t, rep):
    """PinEnter, purpose convert: as the purpose send (pk/send_board.py: pinenter, which runs before this): the bar names the flow (prop bar), the line under the heading
    says what the PIN is for (prop summary), and a correct PIN reads "PIN confirmed." for the moment it shows."""
    t = rep(t, '"options":["login","rekyc","add","bio","send"]', '"options":["login","rekyc","add","bio","send","convert"]', 'PinEnter: purpose convert')
    t = rep(t, "      barTitle: this.props.purpose === 'send' ? (this.props.bar || T.barSend) : ", "      barTitle: (this.props.purpose === 'send' || this.props.purpose === 'convert') ? (this.props.bar || T.barSend) : ", 'PinEnter: bar, purpose convert')
    t = rep(t, "      intro: this.props.purpose === 'send' ? (this.props.summary || '') : ", "      intro: (this.props.purpose === 'send' || this.props.purpose === 'convert') ? (this.props.summary || '') : ", 'PinEnter: intro, purpose convert')
    t = rep(t, "this.props.purpose === 'send' || this.props.purpose === 'bio') ? T.okLegacy : T.ok)", "this.props.purpose === 'send' || this.props.purpose === 'convert' || this.props.purpose === 'bio') ? T.okLegacy : T.ok)", 'PinEnter: PIN confirmed, purpose convert')
    return t


# ---- Home and Profile: the Convert tab opens the board --------------------------------------------------------------------------------------
def home(t, rep):
    """Home's script: the Convert tab (prop convert). Its markup is the tab bar of postkyc.py. Outside El Salvador the tab bar takes no taps, as before."""
    t = rep(t, "      openProfile: function () { if (typeof self.props.profile === 'function') self.props.profile(); },\n",
            "      openProfile: function () { if (typeof self.props.profile === 'function') self.props.profile(); },\n"
            "      // Post-KYC build 28: the Convert tab opens Convert (prop convert; the board Convert).\n"
            "      openConvert: function () { if (typeof self.props.convert === 'function') self.props.convert(); },\n", 'Home: the Convert tab')
    t = rep(t, '"receive":{"editor":null},', '"receive":{"editor":null},"convert":{"editor":null},', 'Home: convert prop')
    return t


def profile(t, rep):
    """Profile's script: the Convert tab (prop convert)."""
    t = rep(t, "      back: function () { if (typeof self.props.back === 'function') self.props.back(); }\n",
            "      back: function () { if (typeof self.props.back === 'function') self.props.back(); },\n"
            "      // Post-KYC build 28: the Convert tab opens Convert (prop convert; the board Convert).\n"
            "      openConvert: function () { if (typeof self.props.convert === 'function') self.props.convert(); }\n", 'Profile: the Convert tab')
    t = rep(t, '"send":{"editor":null},', '"send":{"editor":null},"convert":{"editor":null},', 'Profile: convert prop')
    t = rep(t, "{ k: L('Back', 'Atrás'), v: L('Home tab → Home · Home.dc.html', 'Pestaña Inicio → Inicio · Home.dc.html') },",
            "{ k: L('Back', 'Atrás'), v: L('Home tab → Home · Home.dc.html\\nConvert tab → Convert · Convert.dc.html (a first draft)', 'Pestaña Inicio → Inicio · Home.dc.html\\nPestaña Convertir → Convertir · Convert.dc.html (un primer borrador)') },", 'Profile: DEV, the Convert tab')
    return t


# ---- The flow player ------------------------------------------------------------------------------------------------------------------
# JUMP rows, in the section M · MONEY: key, state, English label and row, Spanish label and row.
JROWS = [('convert', "convertPage: ''", 'Convert (first draft)', 'Convert', 'Convertir (primer borrador)', 'Convertir'),
         ('convertConfirm', "convertPage: 'confirm'", 'Convert: Confirm Conversion (first draft)', 'Convert: confirm', 'Convertir: Confirmar conversión (primer borrador)', 'Convertir: confirmar'),
         ('convertPin', "convertPage: 'pin'", 'Convert: Enter Your PIN (first draft)', 'Convert: PIN', 'Convertir: Ingresa tu PIN (primer borrador)', 'Convertir: PIN'),
         ('convertDone', "convertPage: 'done'", 'Convert: Request Received (first draft)', 'Convert: done', 'Convertir: Solicitud recibida (primer borrador)', 'Convertir: listo')]
NOTICE_SAMPLE = 'k6'   # the sample conversion that the notice is about when Request Received was opened by JUMP and View History is tapped


def main(t, rep, build, jumps):
    """The flow player: the screen 'convert', which holds the page of the board; the Convert tab of Home and of Profile; the JUMP rows. It runs after the pass of Send
    (pk/send_board.py: main), whose list of what the session made (pkSent) and whose handler for a new transaction (sendDone) a conversion uses too."""
    anchor = '<!-- Profile: the email on the account (edit, resend, status) and Log out. Opened from the Profile tab on Home and from Change email on the nudge. -->\n'
    t = rep(t, anchor,
            '<!-- Post-KYC build 28: Convert, the tab, from the amount to Request Received (the board Convert; pk/convert_board.py). Its PIN step is the board PinEnter, inside it. -->\n'
            '<sc-if value="{{screenConvert}}" hint-placeholder-val="{{ false }}">\n'
            '<div style="position: absolute; left: 0; top: 0; width: var(--fw, 390px); height: var(--fh, 844px)">\n'
            '<dc-import name="Convert" lang="{{lang}}" langPill="{{noLangPill}}" navy="{{navy}}" page="{{convertPage}}" usd="{{homeUsd}}" btc="{{homeBtc}}" sent="{{pkSent}}" '
            'onPage="{{convertSetPage}}" onDone="{{sendDone}}" history="{{convertHistory}}" home="{{convertHome}}" profile="{{convertProfile}}" changePin="{{profileChangePin}}" report="{{devReport}}" hint-size="390px,844px"></dc-import>\n'
            '</div>\n</sc-if>\n' + anchor, 'Main: the screen Convert')
    t = rep(t, 'receive="{{homeReceive}}"', 'receive="{{homeReceive}}" convert="{{homeConvert}}"', 'Main: Home convert prop')
    t = rep(t, 'send="{{profileSend}}"', 'send="{{profileSend}}" convert="{{homeConvert}}"', 'Main: Profile convert prop')
    t = rep(t, "      screenProfile: scr === 'profile',\n",
            "      screenProfile: scr === 'profile',\n"
            "      // Post-KYC build 28: Convert. The flow player holds the page of the board ('' the amount, confirm, pin, done), so that JUMP, SCREEN NAME and the back arrow agree.\n"
            "      // The board holds the conversion itself, and hands the transaction it makes to sendDone, as Send does: Home and History list it, and History shows the notice for it.\n"
            "      screenConvert: scr === 'convert', convertPage: s.convertPage || '',\n"
            "      homeConvert: function () { self.setState({ screen: 'convert', convertPage: '', profileEdit: false, profilePage: '', childRows: null }); },\n"
            "      convertSetPage: function (p) { self.setState({ convertPage: p || '', childRows: null }); },\n"
            "      // View History on Request Received. Opened by JUMP that screen made no conversion, so History shows the notice for the sample one.\n"
            "      convertHistory: function () { self.setState({ screen: 'history', historyPage: '', historyTx: null, historyFrom: 'home', historyEmpty: false, convertPage: '', pkNoticeDemo: s.pkNotice ? false : '%s', childRows: null }); },\n"
            "      convertHome: function () { self.setState({ screen: 'home', convertPage: '', childRows: null }); },\n"
            "      convertProfile: function () { self.setState({ screen: 'profile', profileEdit: false, profilePage: '', convertPage: '', childRows: null }); },\n" % NOTICE_SAMPLE, 'Main: Convert handlers')
    t = jumps.add(t, rep, [(k, "screen: 'convert', kyc: 'post', " + st, en, enr, es, esr) for k, st, en, enr, es, esr in JROWS], build, 'Convert')
    t = rep(t, "  if (s.screen === 'profile') { for (var pk in JUMPS)",
            "  if (s.screen === 'convert') { var cp = s.convertPage || ''; return cp === 'confirm' ? 'convertConfirm' : (cp === 'pin' ? 'convertPin' : (cp === 'done' ? 'convertDone' : 'convert')); }\n"
            "  if (s.screen === 'profile') { for (var pk in JUMPS)", 'Main: where, Convert')
    return t
