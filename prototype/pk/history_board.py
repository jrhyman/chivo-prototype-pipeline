"""History and the opened transaction: the board History.dc.html of the post-KYC standalone (post-KYC build 25, Dec 31, 2026).

Jeff, Dec 31, 2026, 10:45 AM ET, in the UI chat, of the second Miro board ("SCREENSHOTS - POST KYC - IN APP FLOWS", Ben's map of the
recordings of Dec 30): "We now have many more screen shots for the post KYC flows. Can you please carefully analyze them and then begins
to add them into our post KYC prorotype?" This is the first batch: the two things Home could not do, View All and a tap on a row.

  page ''    History: the list behind View All on Home (the filter, the refresh on opening, the days, Load More)
  page 'tx'  one transaction, opened from a row of Home or of History

It is a board of its own, the first one the standalone adds to the master's 31 (README: "When Send, Receive and Convert are captured
whole and drawn, they move to a board of their own"). Send, Convert and Bank Withdrawal each get theirs as they are drawn.

Rules of the reskin (claude/chivo-postkyc-plan.md): the capture is the functional spec and nothing that was not captured is invented;
where the app and a 4.0 decision differ the 4.0 decision wins and the case goes to Jeff. So the row is Home's row (his Figma frame and
his decisions of Dec 30), the amounts follow Home's rule, and the screens are drawn in the master's patterns. Every call of Claude's is
named in the DEV rows of the two pages.

Nothing of the captures is repeated: they hold testers' names, document numbers and account numbers. The transactions here are made
up (TXS), the people are the sample contacts of Chivo Contacts, the bank is not a real one.

The sample transactions and the row of a list are written into two boards, Home and History, from this one file (shared_js, row).

Post-KYC build 26 (Send, pk/send_board.py): what was sent in the session stands in front of the sample (prop extra, on Home and here), and
after a send the list carries the app's notice, Review Previous Operation, on top until it is dismissed (props notice, onNotice).

Post-KYC build 27 (Bitcoin sent by Lightning, pk/send_board.py): the app lists a Lightning payment as a Withdrawal, Pending, whose details
carry the invoice as To and as Destination address and the app's own name of the route as Bank / provider (captures "History" and
"Withdrawal detail Pending" of the Lightning row). A transaction with dest is that kind; the sample has one (k11).

Post-KYC build 29 (Bank Withdrawal, pk/bank_board.py): a bank withdrawal made in the session is a transaction with bank, as the sample's k5 is,
and the notice names it "Bank withdrawal" (nBank). The sample transactions and the dates are written into that board too (shared_js).
"""
import json, random

BOARD = 'History'
PAGES = ['', 'tx']


def made_up(prefix, n, seed):
    """A made-up string in the alphabet of a Bitcoin address and of a Lightning invoice. Three of its letters are b, i and o, which that alphabet
    never uses, so no wallet accepts it (the rule of the sample address of Receive Bitcoin, pk/money_pages.py: address)."""
    rnd = random.Random(seed)
    s = [rnd.choice('qpzry9x8gf2tvdw0s3jn54khce6mua7l') for _ in range(n)]
    s[n // 8], s[n // 2], s[n - n // 6] = 'o', 'i', 'b'
    return prefix + ''.join(s)


# A Lightning invoice says its own amount, after "lnbc": 20u is 20 millionths of a Bitcoin, 0.00002000 BTC. The app's captured invoice is about this long.
SAMPLE_INVOICE = made_up('lnbc20u1p', 270, 2701)
PROVIDER_OUT = 'ToExternalRiverAddress'   # Bank / provider of a Bitcoin payment that leaves Chivo, as the app writes it today (its own internal name)

# ---- The sample transactions: made up. Newest first. Home shows the first four, as it has since post-KYC build 1. ----------------------------
# day [y, m, d]; t [h, min]; kind sent | received | withdrawal | conversion; cur usd | btc; amt in its currency; usd: the dollar value of a
# Bitcoin amount; st approved | pending; who: the other Chivo user; after: the balance of that currency afterwards (the chain adds up to
# Home's balances, $10.35 and 0.00032170 BTC); more: shows after Load More. A withdrawal has bank (a bank withdrawal) or dest and provider (Bitcoin that
# left Chivo by Lightning: the invoice, and the app's name of the route).
TXS = [
    dict(id='k1', day=[2026, 10, 26], t=[15, 42], kind='sent', cur='usd', amt='1.00', st='approved', who='Ana Sofía Rivas', after='10.35', note=['Coffee', 'Café'], txid='700000110', ref='9000110'),
    dict(id='k2', day=[2026, 10, 26], t=[13, 15], kind='sent', cur='usd', amt='5.00', st='approved', who='Carlos Menjívar', after='11.35', note=['Lunch', 'Almuerzo'], txid='700000109', ref='9000109'),
    dict(id='k3', day=[2026, 10, 26], t=[11, 8], kind='received', cur='btc', amt='0.00006260', usd='5.00', st='approved', who='Elena Portillo', after='0.00032170', note=['Thank you', 'Gracias'], txid='700000108', ref='9000108'),
    dict(id='k4', day=[2026, 10, 26], t=[9, 30], kind='sent', cur='btc', amt='0.00006263', usd='5.00', st='approved', who='Jorge Alvarenga', after='0.00025910', note=['Bus tickets', 'Pasajes de bus'], txid='700000107', ref='9000107'),
    dict(id='k5', day=[2026, 10, 24], t=[16, 20], kind='withdrawal', cur='usd', amt='5.00', st='pending', after='16.35', txid='700000106', ref='20000106',
         bank=dict(code='BancoEjemplo', name='Banco Ejemplo, S.A.', account='00000012345')),
    dict(id='k6', day=[2026, 10, 24], t=[10, 2], kind='conversion', cur='usd', amt='2.00', st='approved', after='21.35', txid='700000105'),
    dict(id='k7', day=[2026, 10, 24], t=[8, 47], kind='received', cur='usd', amt='10.00', st='approved', who='Rosa Campos', after='19.35', note=['For the gift', 'Para el regalo'], txid='700000104', ref='9000104'),
    dict(id='k8', day=[2026, 10, 19], t=[18, 5], kind='received', cur='btc', amt='0.00002101', usd='1.00', st='approved', who='Carlos Menjívar', after='0.00032173', note=['Pupusas', 'Pupusas'], txid='700000103', ref='9000103', more=True),
    dict(id='k9', day=[2026, 10, 19], t=[12, 31], kind='sent', cur='usd', amt='3.50', st='approved', who='Ana Sofía Rivas', after='9.35', note=['Taxi', 'Taxi'], txid='700000102', ref='9000102', more=True),
    dict(id='k10', day=[2026, 10, 19], t=[7, 58], kind='received', cur='usd', amt='2.85', st='approved', who='Elena Portillo', after='12.85', note=['Change', 'Vuelto'], txid='700000101', ref='9000101', more=True),
    # Post-KYC build 27: Bitcoin paid by Lightning, the oldest of the sample. The app lists it as a Withdrawal and it stays Pending.
    dict(id='k11', day=[2026, 10, 19], t=[7, 12], kind='withdrawal', cur='btc', amt='0.00002000', usd='2.00', st='pending', after='0.00030072', note=['Dinner', 'Cena'], txid='700000100', ref='20000100',
         dest=SAMPLE_INVOICE, provider=PROVIDER_OUT, more=True),
]
HOME_ROWS = 4          # Home shows the newest four
FIRST_PAGE = sum(1 for x in TXS if not x.get('more'))


def _check():
    """The sample adds up: each currency's balances form one chain that ends at Home's balances; ids are unique; days run newest first."""
    assert len({x['id'] for x in TXS}) == len(TXS)
    assert [x['day'] + x['t'] for x in TXS] == sorted([x['day'] + x['t'] for x in TXS], reverse=True), 'TXS: newest first'
    for cur, now, unit in (('usd', '10.35', 100), ('btc', '0.00032170', 10 ** 8)):
        bal = round(float(now) * unit)
        for x in TXS:
            if x['cur'] != cur: continue
            assert round(float(x['after']) * unit) == bal, 'TXS: balance after %s' % x['id']
            out = x['kind'] in ('sent', 'withdrawal')
            bal += round(float(x['amt']) * unit) * (1 if out else -1)
    assert [x['id'] for x in TXS[:HOME_ROWS]] == ['k1', 'k2', 'k3', 'k4'] and not any(x.get('more') for x in TXS[:HOME_ROWS])
    for x in TXS:
        assert (x['kind'] in ('sent', 'received')) == ('who' in x and 'note' in x and 'ref' in x), x['id']
        assert (x['cur'] == 'btc') == ('usd' in x), x['id']
        if x['kind'] == 'withdrawal': assert ('bank' in x) != ('dest' in x) and ('dest' in x) == ('provider' in x and 'note' in x), x['id']
        else: assert 'bank' not in x and 'dest' not in x, x['id']
    assert sum(1 for x in TXS if 'dest' in x) == 1 and TXS[-1]['id'] == 'k11'
    # The sample invoice: the amount in front, no second "1" (the separator is the last one), and the three letters no wallet takes.
    assert SAMPLE_INVOICE[:8] == 'lnbc20u1' and '1' not in SAMPLE_INVOICE[8:] and all(c in SAMPLE_INVOICE[9:] for c in 'bio') and len(SAMPLE_INVOICE) == 279


_check()


def shared_js():
    """The sample transactions and the row of a list of transactions, as script text. Written into Home and into History, before the class."""
    return ('// ---- Post-KYC build 25: the sample transactions and the row of a list of transactions. The same text is written into Home, into History and into Bank\n'
            '// (pk/history_board.py; Bank since post-KYC build 29, pk/bank_board.py). All of it is made up: the people are the sample contacts of Chivo Contacts, the bank is not a real one.\n'
            'var PK_TXS = ' + json.dumps(TXS, ensure_ascii=False) + ';\n'
            '// Since post-KYC build 26: what Send made in this session (the flow player\'s list, newest first; prop extra) stands in front of the sample.\n'
            'function pkAll(extra) { return extra && extra.length ? extra.concat(PK_TXS) : PK_TXS; }\n'
            'function pkFind(all, id) { for (var i = 0; i < all.length; i++) if (all[i].id === id) return all[i]; return null; }\n'
            + r'''var PK_MONTHS = { en: ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'], es: ['enero', 'febrero', 'marzo', 'abril', 'mayo', 'junio', 'julio', 'agosto', 'septiembre', 'octubre', 'noviembre', 'diciembre'] };
// A day as Home writes it: "October 26, 2026" / "26 de octubre de 2026". A time: "3:42 PM" / "3:42 p. m.", held together by no-break spaces.
function pkDate(d, es) { return es ? d[2] + ' de ' + PK_MONTHS.es[d[1] - 1] + ' de ' + d[0] : PK_MONTHS.en[d[1] - 1] + ' ' + d[2] + ', ' + d[0]; }
function pkTime(t, es) { var pm = t[0] >= 12, h = t[0] % 12 || 12, m = (t[1] < 10 ? '0' : '') + t[1]; return h + ':' + m + (es ? (pm ? '\u00A0p.\u00A0m.' : '\u00A0a.\u00A0m.') : (pm ? '\u00A0PM' : '\u00A0AM')); }
// One row: the kind, the currency and the amount with its sign. Money that leaves (You sent, Withdrawal) has the arrow up and right and a minus; money that
// arrives has the arrow turned round and a plus; a conversion has the two arrows of the Convert tab. A Bitcoin amount leads and carries its dollar value
// under it; no figure carries a USD tag (Home's rule; Jeff, Dec 30). The status shows only while it is not final. T is the board's copy table.
// Since post-KYC build 28, out: a conversion that the app lists with a minus, Bitcoin converted to dollars (pk/convert_board.py). Dollars converted to Bitcoin
// are listed with a plus, as the app lists them and as the sample conversion has it.
function pkTxRow(x, T, open) {
  var out = x.kind === 'sent' || x.kind === 'withdrawal' || x.out === true, btc = x.cur === 'btc';
  return { id: x.id, kind: T[x.kind], asset: btc ? T.bitcoin : T.dollars, amount: (out ? '-' : '+') + (btc ? x.amt + ' BTC' : '$' + x.amt), sub: btc ? '$' + x.usd : '',
    isArrow: x.kind !== 'conversion', isConv: x.kind === 'conversion', rot: out ? '0deg' : '180deg', pending: x.st === 'pending', status: T.pending, open: open };
}
''')


# ---- The row of a list of transactions: Home's row since post-KYC build 1, now a button, with the two additions History needs. ----------------
CIRCLE = ('flex: none; width: 40px; height: 40px; border-radius: 100px; background: linear-gradient(178.74deg, rgb(242,243,247) 1.19%, rgb(211,214,227) 239.82%); '
          'box-shadow: 0 1px 0.5px rgba(16,39,95,0.25); display: flex; align-items: center; justify-content: center')
RING = '<span aria-hidden="true" style="flex: none; width: 8px; height: 8px; box-sizing: border-box; border-radius: 999px; border: 1.5px solid #5C6279"></span>'


def conv_icon(px=21):
    """The two arrows of the Convert tab (pk/icons/tab_convert.svg), in navy, for a conversion."""
    return ('<svg aria-hidden="true" width="%d" height="%s" viewBox="0 0 23 24" fill="none" style="display: block; flex: none">'
            '<path d="M2.875 6.72917H20.125M15.3333 11.5208L20.125 6.72917L15.3333 1.9375M20.125 17.2708H2.875M7.66667 22.0625L2.875 17.2708L7.66667 12.4792" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" stroke="#121A3A"></path></svg>'
            % (px, ('%.1f' % (px * 24 / 23.0)).rstrip('0').rstrip('.')))


def row(icon_tx):
    """One transaction, as a list item that is one button: 60px with its hairline, as Home has had it. icon_tx is Home's arrow as inline markup."""
    return ('<li style="display: flex; border-bottom: 1px solid #EAECF5">'
            '<button type="button" onClick="{{x.open}}" data-pk-tx="{{x.id}}" style="display: flex; align-items: center; width: 100%; min-height: 59px; box-sizing: border-box; padding: 10px 0 9px; border: 0; background: transparent; '
            'text-align: left; color: {{navy}}; font-family: inherit; letter-spacing: inherit; cursor: pointer">\n'
            '<span aria-hidden="true" style="' + CIRCLE + '"><sc-if value="{{x.isArrow}}" hint-placeholder-val="{{ true }}"><span style="display: block; width: 21px; height: 21px; transform: rotate({{x.rot}})">' + icon_tx + '</span></sc-if>'
            '<sc-if value="{{x.isConv}}" hint-placeholder-val="{{ false }}">' + conv_icon(19) + '</sc-if></span>\n'
            '<span style="flex: 1; min-width: 0; padding-left: 12px; display: flex; flex-direction: column; gap: 1px"><span style="font-size: 14px; line-height: 16px; font-weight: 500">{{x.kind}}</span><span style="font-size: 16px; line-height: 19px; font-weight: 700">{{x.asset}}</span>'
            '<sc-if value="{{x.pending}}" hint-placeholder-val="{{ false }}"><span data-pk-status="pending" style="margin-top: 2px; display: flex; align-items: center; gap: 6px; font-size: 13px; line-height: 16px; font-weight: 500; color: #5C6279">' + RING + '{{x.status}}</span></sc-if></span>\n'
            '<span style="flex: none; display: flex; flex-direction: column; align-items: flex-end"><span style="font-size: 17px; line-height: 20px; font-weight: 700">{{x.amount}}</span><span style="font-size: 13px; line-height: 16px; font-weight: 500">{{x.sub}}</span></span>\n'
            '</button></li>')


# ---- Copy -------------------------------------------------------------------------------------------------------------------------------
# Titles and buttons in title case in English, sentence case in Spanish; labels as the app writes them. The Spanish is a draft: the app's own
# Spanish was not captured.
STR_EN = ("back: 'Back', bar: 'History', filter: 'Show', fAll: 'All', dollars: 'Dollars', bitcoin: 'Bitcoin', refreshing: 'Refreshing history…', none: 'No transactions.', loadMore: 'Load More',\n"
          "    sent: 'You sent', received: 'You received', withdrawal: 'Withdrawal', conversion: 'Conversion', pending: 'Pending', approved: 'Approved',\n"
          "    tSent: 'Transfer Sent', tReceived: 'Transfer Received', tConversion: 'Conversion', tWithdrawal: 'Withdrawal',\n"
          "    fromUser: 'From Chivo user', toUser: 'To Chivo user', fromUsd: 'From your dollar account', toUsd: 'To your dollar account', fromBtc: 'From your Bitcoin account', toBtc: 'To your Bitcoin account', from: 'From', to: 'To',\n"
          "    details: 'Details', dDate: 'Date and time', dId: 'Transaction ID', dStatus: 'Status', dFee: 'Fee', dType: 'Transaction type', dBalance: 'Balance afterwards', dFrom: 'From', dTo: 'To', dNote: 'Note', dRef: 'Reference',\n"
          "    dProvider: 'Bank / provider', dBank: 'Destination bank', dAccount: 'Destination account', dDest: 'Destination address', tyTransfer: 'Transfer', tyTrade: 'Trade', tyOther: 'Other', refreshWd: 'Refresh Withdrawal Details',\n"
          "    nTitle: 'Review Previous Operation', nPayment: 'Payment', nBank: 'Bank withdrawal', nBody: 'The service received the request. Check your history for its final status.', nCheck: 'I checked history or contacted support.', nDismiss: 'Dismiss This Notice', nFoot: 'Dismissing this notice does not confirm or cancel the operation.'")
STR_ES = ("back: 'Atrás', bar: 'Historial', filter: 'Mostrar', fAll: 'Todas', dollars: 'Dólares', bitcoin: 'Bitcoin', refreshing: 'Actualizando historial…', none: 'Sin transacciones.', loadMore: 'Cargar más',\n"
          "    sent: 'Enviaste', received: 'Recibiste', withdrawal: 'Retiro', conversion: 'Conversión', pending: 'Pendiente', approved: 'Aprobada',\n"
          "    tSent: 'Transferencia enviada', tReceived: 'Transferencia recibida', tConversion: 'Conversión', tWithdrawal: 'Retiro',\n"
          "    fromUser: 'De usuario Chivo', toUser: 'Para usuario Chivo', fromUsd: 'De tu cuenta en dólares', toUsd: 'A tu cuenta en dólares', fromBtc: 'De tu cuenta en Bitcoin', toBtc: 'A tu cuenta en Bitcoin', from: 'De', to: 'Para',\n"
          "    details: 'Detalles', dDate: 'Fecha y hora', dId: 'ID de transacción', dStatus: 'Estado', dFee: 'Comisión', dType: 'Tipo de transacción', dBalance: 'Saldo posterior', dFrom: 'De', dTo: 'Para', dNote: 'Nota', dRef: 'Referencia',\n"
          "    dProvider: 'Banco / proveedor', dBank: 'Banco de destino', dAccount: 'Cuenta de destino', dDest: 'Dirección de destino', tyTransfer: 'Transferencia', tyTrade: 'Intercambio', tyOther: 'Otro', refreshWd: 'Actualizar detalles del retiro',\n"
          "    nTitle: 'Revisa la operación anterior', nPayment: 'Pago', nBank: 'Retiro bancario', nBody: 'El servicio recibió la solicitud. Revisa tu historial para ver su estado final.', nCheck: 'Revisé el historial o contacté a soporte.', nDismiss: 'Descartar este aviso', nFoot: 'Descartar este aviso no confirma ni cancela la operación.'")
# What Home's copy table gains: the two kinds and the status its row may now show.
HOME_STR_EN = "withdrawal: 'Withdrawal', conversion: 'Conversion', pending: 'Pending', "
HOME_STR_ES = "withdrawal: 'Retiro', conversion: 'Conversión', pending: 'Pendiente', "

WHITE = ('flex: none; height: 60px; box-sizing: border-box; border-radius: 12px; border: 1.5px solid rgba(18,26,58,0.5); background: #FFFFFF; color: #121A3A; font-family: inherit; font-size: 18px; '
         'font-weight: 600; letter-spacing: 0.01em; cursor: pointer; box-shadow: 0 1px 1px rgba(0,0,0,0.16)')
PILL = ('z-index: 30; height: 28px; padding: 0 10px; border-radius: 999px; border: 1px solid #F9AE00; background: rgba(8, 6, 40, 0.9); color: #F9AE00; '
        'font-size: 10px; font-weight: 600; letter-spacing: 0.08em; cursor: pointer')
GREY = '#5C6279'      # the master's second text colour
BACK = ('<svg aria-hidden="true" width="27" height="27" viewBox="0 0 27 27" fill="none" stroke="#FFFFFF" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"><path d="M16.3125 7.3125L10.125 13.5L16.3125 19.6875"></path></svg>')
HIDDEN = 'position: absolute; width: 1px; height: 1px; margin: -1px; padding: 0; border: 0; overflow: hidden; clip: rect(0 0 0 0); white-space: nowrap'
CSS = ('/* History (post-KYC build 25). The list and the opened transaction scroll under the bar; the thin scrollbar of Home\'s list. A scrolling panel keeps its children at their height. */\n'
       '[data-pk-panel]>*{flex-shrink:0}\n'
       '@supports not selector(::-webkit-scrollbar){[data-pk-scroll],[data-pk-panel]{scrollbar-width:thin;scrollbar-color:#D3D6E3 transparent}}\n'
       '[data-pk-scroll]::-webkit-scrollbar,[data-pk-panel]::-webkit-scrollbar{width:4px}[data-pk-scroll]::-webkit-scrollbar-button,[data-pk-panel]::-webkit-scrollbar-button{display:none}'
       '[data-pk-scroll]::-webkit-scrollbar-track,[data-pk-panel]::-webkit-scrollbar-track{background:transparent}[data-pk-scroll]::-webkit-scrollbar-thumb,[data-pk-panel]::-webkit-scrollbar-thumb{background:#D3D6E3;border-radius:2px}\n'
       '@keyframes chivoSpin{to{transform:rotate(360deg)}}\n')


def _party(p, coin_usd, coin_btc, icon_out):
    """Who or which account the money left (p = 'from') or reached (p = 'to'): a 44px mark, a grey label, the name or the amount.
    icon_out: Home's arrow, for money that left Chivo (a Lightning invoice): no person and no account of one's own."""
    mark = ('<span aria-hidden="true" style="flex: none; width: 44px; display: flex; align-items: center; justify-content: center">'
            '<sc-if value="{{%(p)s.isUser}}" hint-placeholder-val="{{ false }}"><span style="width: 44px; height: 44px; border-radius: 999px; background: #EAECF5; display: flex; align-items: center; justify-content: center; font-size: 15px; font-weight: 600; letter-spacing: 0.02em">{{%(p)s.initials}}</span></sc-if>'
            '<sc-if value="{{%(p)s.isUsd}}" hint-placeholder-val="{{ true }}">' + coin_usd + '</sc-if>'
            '<sc-if value="{{%(p)s.isBtc}}" hint-placeholder-val="{{ false }}">' + coin_btc + '</sc-if>'
            '<sc-if value="{{%(p)s.isChivo}}" hint-placeholder-val="{{ false }}"><span style="width: 44px; height: 44px; border-radius: 999px; background: #EAECF5; display: flex; align-items: center; justify-content: center">' + conv_icon(21) + '</span></sc-if>'
            '<sc-if value="{{%(p)s.isOut}}" hint-placeholder-val="{{ false }}"><span style="width: 44px; height: 44px; border-radius: 999px; background: #EAECF5; display: flex; align-items: center; justify-content: center"><span style="display: block; width: 21px; height: 21px">' + icon_out + '</span></span></sc-if>'
            '</span>')
    text = ('<span style="flex: 1; min-width: 0; display: flex; flex-direction: column; gap: 2px"><span style="font-size: 13px; line-height: 16px; color: ' + GREY + '">{{%(p)s.label}}</span>'
            '<span data-pk-party="%(p)s" style="font-size: 18px; line-height: 22px; font-weight: 600; overflow-wrap: anywhere">{{%(p)s.main}}</span>'
            '<sc-if value="{{%(p)s.hasSub}}" hint-placeholder-val="{{ false }}"><span style="font-size: 13px; line-height: 16px; color: ' + GREY + '">{{%(p)s.sub}}</span></sc-if></span>')
    return ('<div style="display: flex; align-items: center; gap: 14px; min-height: 46px">' + mark + text + '</div>').replace('%(p)s', p)


def template(icon_tx, icon_refresh, coins):
    """The board's markup, from the frame to the language pill. coins: (from dollars, from Bitcoin, to dollars, to Bitcoin) as inline markup, 44px wide."""
    spin = icon_refresh.replace('width="24" height="24"', 'width="16" height="16"')
    assert spin != icon_refresh
    L = []
    L.append('<!-- POST-KYC DRAFT (post-KYC build 25, Dec 31, 2026): History, the list behind View All on Home, and one opened transaction (page tx). Drawn in the 4.0 patterns from the app\'s\n'
             '     captures of Dec 30 (Miro board "SCREENSHOTS - POST KYC - IN APP FLOWS", section TAB 1 HOME, and the last screens of the Send, Convert and Bank withdrawal rows). First drafts: Jeff has not\n'
             '     reviewed them. Built by pk/history_board.py; the transactions are made up. -->')
    L.append('<div data-lang="{{lang}}" style="width: var(--fw, 390px); height: var(--fh, 844px); position: relative; overflow: hidden; font-family: \'Articulat CF\', system-ui, sans-serif; background: #EAECF5; color: {{navy}}">')
    L.append('')
    L.append('<!-- The bar: the back arrow and the title of the page that shows. -->')
    L.append('<div style="position: absolute; top: 0; left: 0; right: 0; height: 125px; background: {{navy}}">')
    L.append('<div style="position: relative; display: flex; align-items: center; gap: 12px; padding: 51px 20px 0">')
    L.append('<button type="button" aria-label="{{t.back}}" onClick="{{goBack}}" style="width: 45px; height: 45px; flex: none; border-radius: 12px; border: 0; background: rgba(255,255,255,0.12); box-shadow: 0 1px 1px rgba(27,39,87,0.25); display: flex; align-items: center; justify-content: center; cursor: pointer; padding: 0">' + BACK + '</button>')
    L.append('<h1 style="flex: 1; margin: 0; padding-right: 57px; text-align: center; color: #FFFFFF; font-size: 20px; line-height: 44px; font-weight: 400; letter-spacing: 0.01em; white-space: nowrap">{{barTitle}}</h1>')
    L.append('</div>\n</div>')
    L.append('')
    # ---- page '': History
    L.append('<!-- ===== History: the filter, then the days, newest first. ===== -->')
    L.append('<sc-if value="{{pgList}}" hint-placeholder-val="{{ true }}">')
    L.append('<div data-pk-page="history" style="position: absolute; top: 144px; left: 0; right: 0; bottom: 0; background: #FFFFFF; border-radius: 30px 30px 0 0; box-sizing: border-box; padding: 35px 20px 0; display: flex; flex-direction: column">')
    L.append('<!-- The notice of the app after a send (post-KYC build 26): Review Previous Operation. It stands on top of the list, above the filter, until it is dismissed, and it can only be\n'
             '     dismissed once the box is ticked. In the light box of things that are not tappable; the box and the button are the master\'s. The app\'s notice also has a button, View history: on\n'
             '     this screen it has nowhere to lead, so it is not drawn here. -->')
    L.append('<sc-if value="{{noticeOn}}" hint-placeholder-val="{{ false }}">')
    L.append('<section aria-labelledby="pkNoticeTitle" data-pk-notice="1" style="flex: none; margin-bottom: 20px; border-radius: 12px; background: #EAECF5; padding: 16px; display: flex; flex-direction: column">')
    L.append('<h2 id="pkNoticeTitle" style="margin: 0; font-size: 16px; line-height: 20px; font-weight: 600">{{t.nTitle}}</h2>')
    L.append('<p style="margin: 6px 0 0; font-size: 14px; line-height: 18px"><span data-pk-notice-what="1" style="display: block; font-weight: 600">{{noticeWhat}}</span><span style="display: block">{{noticeWhen}}</span></p>')
    L.append('<p style="margin: 8px 0 0; font-size: 14px; line-height: 18px; color: ' + GREY + '">{{t.nBody}}</p>')
    L.append('<label for="pkNoticeCheck" style="margin-top: 10px; display: flex; align-items: center; gap: 12px; min-height: 44px; cursor: pointer"><input id="pkNoticeCheck" type="checkbox" checked="{{nChecked}}" onChange="{{nCheck}}" data-pk-notice-check="1" style="flex: none; margin: 0">'
             '<span style="font-size: 15px; line-height: 20px">{{t.nCheck}}</span></label>')
    L.append('<button type="button" disabled="{{nOff}}" onClick="{{nDismiss}}" data-pk-notice-dismiss="1" style="%s; margin-top: 10px; border-color: {{nEdge}}; color: {{nInk}}; cursor: {{nCursor}}">{{t.nDismiss}}</button>' % WHITE)
    L.append('<p style="margin: 8px 0 0; font-size: 13px; line-height: 16px; color: ' + GREY + '">{{t.nFoot}}</p>')
    L.append('</section>')
    L.append('</sc-if>')
    L.append('<!-- The filter: All, Dollars or Bitcoin; one is always chosen. The switch of Receive Bitcoin and of the language, with a third part: the chosen part is #243374 with white letters,\n'
             '     the chosen state on a white screen. In the app: three pills, All, USD and BTC. It stays in place while the list scrolls. -->')
    L.append('<div role="group" aria-label="{{t.filter}}" style="flex: none; display: flex; gap: 2px; padding: 3px; border-radius: 12px; background: #EAECF5; box-shadow: inset 0 1px 1px rgba(16,40,95,0.18)">')
    L.append('<sc-for list="{{filters}}" as="f" hint-placeholder-count="3">')
    L.append('<button type="button" aria-pressed="{{f.on}}" onClick="{{f.pick}}" data-pk-filter="{{f.key}}" style="flex: 1; min-width: 0; height: 44px; padding: 0; border: 0; border-radius: 9px; background: {{f.bg}}; color: {{f.ink}}; font-family: inherit; font-size: 15px; font-weight: 600; letter-spacing: 0.01em; cursor: pointer">{{f.label}}</button>')
    L.append('</sc-for>')
    L.append('</div>')
    L.append('<div style="position: relative; flex: 1; min-height: 0; margin-top: 20px; display: flex; flex-direction: column">')
    L.append('<!-- On opening the app refreshes the list ("Refreshing history…", a card that pushes the list down and then goes). Here it is one line with Home\'s loader, at the right of the first\n'
             '     day\'s line, so nothing on the screen moves; the list on hand stays in view. The hidden line says it to a screen reader. -->')
    L.append('<sc-if value="{{refreshing}}" hint-placeholder-val="{{ false }}">')
    L.append('<p aria-hidden="true" data-pk-refreshing="1" style="position: absolute; right: 0; top: 0; z-index: 1; margin: 0; height: 18px; padding-left: 12px; background: #FFFFFF; display: flex; align-items: center; gap: 6px; font-size: 13px; line-height: 18px; color: ' + GREY + '; white-space: nowrap">'
             '<span data-pk-spin="1" style="display: block; flex: none; width: 16px; height: 16px; animation: chivoSpin 1s linear infinite">' + spin + '</span>{{t.refreshing}}</p>')
    L.append('</sc-if>')
    L.append('<span role="status" aria-live="polite" style="%s">{{refreshSaid}}</span>' % HIDDEN)
    L.append('<!-- The list scrolls here; its scrollbar stands in the margin, so a row is as wide as the filter. -->')
    L.append('<div data-pk-scroll="1" aria-busy="{{refreshing}}" style="flex: 1; min-height: 0; margin-right: -16px; padding-right: 12px; overflow-y: auto; scrollbar-gutter: stable">')
    L.append('<sc-for list="{{groups}}" as="g" hint-placeholder-count="2">')
    L.append('<section aria-label="{{g.date}}" data-pk-day="1" style="margin-top: {{g.top}}">')
    L.append('<!-- A day: its date and the 2px rule, as on Home. -->')
    L.append('<h2 style="margin: 0; font-size: 14px; line-height: 18px; font-weight: 400">{{g.date}}</h2>')
    L.append('<div aria-hidden="true" style="margin-top: 14px; height: 2px; background: #EAECF5"></div>')
    L.append('<ul style="margin: 0; padding: 0; list-style: none">')
    L.append('<sc-for list="{{g.rows}}" as="x" hint-placeholder-count="3">')
    L.append(row(icon_tx))
    L.append('</sc-for>')
    L.append('</ul>')
    L.append('</section>')
    L.append('</sc-for>')
    L.append('<!-- No rows: an account with no transactions yet (ROWS: 0 on Home). Home\'s own line. -->')
    L.append('<sc-if value="{{noRows}}" hint-placeholder-val="{{ false }}">')
    L.append('<p style="margin: 0; font-size: 14px; line-height: 18px">{{t.none}}</p>')
    L.append('</sc-if>')
    L.append('<!-- Load More: the next older transactions. A second path forward, so the white button with the outline; not drawn once nothing is left. -->')
    L.append('<sc-if value="{{canLoad}}" hint-placeholder-val="{{ true }}">')
    L.append('<button type="button" onClick="{{loadMore}}" data-pk-more="1" style="%s; display: block; width: 100%%; margin-top: 24px">{{t.loadMore}}</button>' % WHITE)
    L.append('</sc-if>')
    L.append('<div aria-hidden="true" style="height: 36px"></div>')
    L.append('</div>')
    L.append('<!-- The list fades out at the bottom edge, as Home\'s list does, which says that it goes on. -->')
    L.append('<div aria-hidden="true" style="position: absolute; left: 0; right: 0; bottom: 0; height: 32px; background: linear-gradient(to bottom, rgba(255,255,255,0), #FFFFFF); pointer-events: none"></div>')
    L.append('</div>')
    L.append('</div>')
    L.append('</sc-if>')
    L.append('')
    # ---- page 'tx': one transaction
    L.append('<!-- ===== One transaction: who or which account the money left, an arrow, who or which account it reached; then the details, in the app\'s order. ===== -->')
    L.append('<sc-if value="{{pgTx}}" hint-placeholder-val="{{ false }}">')
    L.append('<!-- The master\'s long page: the content scrolls (scroll timeline --body) and a button, where the page has one, stays in a bar at the bottom whose top edge shows while there is more to scroll. -->')
    L.append('<div data-pk-page="tx" style="position: absolute; top: 144px; left: 0; right: 0; bottom: 0; background: #FFFFFF; border-radius: 30px 30px 0 0; display: flex; flex-direction: column; timeline-scope: --body">')
    L.append('<div data-pk-panel="1" style="flex: 1; min-height: 0; overflow-y: auto; scroll-timeline-name: --body; scroll-timeline-axis: block; box-sizing: border-box; padding: 35px 20px {{txPad}}; display: flex; flex-direction: column">')
    L.append('<div data-pk-parties="1" style="display: flex; flex-direction: column">')
    L.append(_party('from', coins[0], coins[1], icon_tx))
    L.append('<svg aria-hidden="true" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="{{navy}}" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" style="display: block; margin: 8px 0 8px 12px"><path d="M6 9l6 6 6-6"></path></svg>')
    L.append(_party('to', coins[2], coins[3], icon_tx))
    L.append('</div>')
    L.append('<h2 style="margin: 24px 0 10px; font-size: 14px; line-height: 18px; font-weight: 600">{{t.details}}</h2>')
    L.append('<!-- The details: label and value, in the light box of things that are not tappable. A long value breaks onto more lines; the status carries its dot. -->')
    L.append('<dl data-pk-details="1" style="margin: 0; border-radius: 12px; background: #EAECF5; padding: 2px 16px">')
    L.append('<sc-for list="{{rows}}" as="r" hint-placeholder-count="8">')
    L.append('<div style="display: flex; gap: 16px; padding: 12px 0; border-top: {{r.line}}"><dt style="flex: none; max-width: 46%; font-size: 14px; line-height: 18px; font-weight: 600">{{r.k}}</dt>'
             '<dd style="flex: 1; min-width: 0; margin: 0; text-align: right; font-size: 14px; line-height: 18px; overflow-wrap: anywhere">'
             '<sc-if value="{{r.dot}}" hint-placeholder-val="{{ false }}"><span aria-hidden="true" style="display: inline-block; width: 8px; height: 8px; margin-right: 6px; box-sizing: border-box; border-radius: 999px; background: {{r.dotFill}}; border: {{r.dotLine}}"></span></sc-if>{{r.v}}</dd></div>')
    L.append('</sc-for>')
    L.append('</dl>')
    L.append('</div>')
    L.append('<!-- A withdrawal, to a bank or by Lightning, has one button, Refresh Withdrawal Details (in the app it stands at the end of the page). By the master\'s rule for a page that is longer than the phone it stays in the bar\n'
             '     at the bottom, and the details pass under it. What a tap shows was not captured, so it does nothing here. Not the screen\'s main action, so the white button with the outline. -->')
    L.append('<sc-if value="{{isWithdrawal}}" hint-placeholder-val="{{ false }}">')
    L.append('<div data-pk-bar="1" style="position: relative; flex: none; padding: 12px 20px 20px; display: flex; flex-direction: column">')
    L.append('<div aria-hidden="true" data-bar-edge style="position: absolute; left: 0; right: 0; top: -20px; height: 20px; box-sizing: content-box; pointer-events: none; opacity: 0; animation: chivoEdge linear both; animation-timeline: --body; animation-range: calc(100% - 32px) calc(100% - 8px); '
             'background: linear-gradient(180deg, rgba(18,26,58,0) 0%, rgba(18,26,58,0.035) 45%, rgba(18,26,58,0.11) 100%); border-bottom: 1px solid rgba(18,26,58,0.13)"></div>')
    L.append('<button type="button" data-pk-refresh-wd="1" style="%s">{{t.refreshWd}}</button>' % WHITE)
    L.append('</div>')
    L.append('</sc-if>')
    L.append('</div>')
    L.append('<!-- Prototype only: SAMPLE steps through the sample transactions, so every kind can be seen without going back to the list. -->')
    L.append('<button type="button" onClick="{{nextSample}}" aria-label="Prototype only: show the next sample transaction" data-tip="Steps through the eleven sample transactions: sent and received, dollars and Bitcoin, a conversion, a bank withdrawal and a Lightning payment that are pending." '
             'data-tip-es="Recorre las once transacciones de ejemplo: enviadas y recibidas, dólares y Bitcoin, una conversión, un retiro bancario y un pago por Lightning pendientes." style="position: absolute; right: 12px; top: 97px; ' + PILL + '">{{sampleLabel}}</button>')
    L.append('</sc-if>')
    L.append('')
    L.append('<!-- Prototype only: language pill for a board opened on its own; hidden in the flow. -->')
    L.append('<sc-if value="{{langPill}}" hint-placeholder-val="{{ false }}">')
    L.append('<button type="button" onClick="{{toggleLang}}" aria-label="Prototype only: switch language" data-tip="Switches this screen between English and Spanish." data-tip-es="Cambia esta pantalla entre inglés y español." data-tip-at="above left" '
             'style="position: absolute; left: 12px; bottom: 12px; z-index: 30; height: 28px; padding: 0 10px; border-radius: 999px; border: 1px solid #F9AE00; background: rgba(8, 6, 40, 0.9); color: #F9AE00; font-size: 10px; font-weight: 600; letter-spacing: 0.08em; cursor: pointer">{{langLabel}}</button>')
    L.append('</sc-if>')
    L.append('</div>')
    return '\n'.join(L)


PROPS = ('{"lang":{"editor":"enum","options":["en","es"],"default":"en","section":"Language"},"langPill":{"editor":null},"navy":{"editor":"color","options":["#121A3A","#101A3C"],"default":"#121A3A","section":"Theme"},'
         '"page":{"editor":"enum","options":["","tx"],"default":"","section":"Flow"},"tx":{"editor":"enum","options":[%s],"default":"k1","section":"Flow"},'
         '"from":{"editor":"enum","options":["home","list"],"default":"list","section":"Flow"},"empty":{"editor":"boolean","default":false,"section":"Flow"},"notice":{"editor":"enum","options":["","k1"],"default":"","section":"Flow"},'
         '"account":{"editor":null},"displayName":{"editor":null},"extra":{"editor":null},"onNotice":{"editor":null},"onPage":{"editor":null},"onOpen":{"editor":null},"onTx":{"editor":null},"back":{"editor":null},"report":{"editor":null},"$preview":{"width":390,"height":844}}'
         % ','.join('"%s"' % x['id'] for x in TXS))

SCRIPT = r'''// Copy, both languages (the Spanish is a draft: the app's own Spanish was not captured).
var STR = {
  en: { %(str_en)s },
  es: { %(str_es)s }
};
function initials(name) { return (name || '').trim().split(/\s+/).slice(0, 2).map(function (w) { return w.charAt(0).toUpperCase(); }).join(''); }
// A Lightning invoice or a Bitcoin address where it is only named, not read: its first ten and its last six characters. The details show it whole.
function pkShort(v) { v = String(v || ''); return v.length > 24 ? v.slice(0, 10) + '…' + v.slice(-6) : v; }
%(shared)sclass Component extends DCLogic {
  // History (post-KYC build %(build)d): the list behind View All on Home (page ''), and one opened transaction (page 'tx'). In the flow the flow player holds the page, the
  // transaction and the way in (props page, tx, from; onPage, onOpen, onTx), so that JUMP, SCREEN NAME and the back arrow agree; opened on its own, the board holds them.
  // filter: all | usd | btc. loaded: Load More was tapped. refreshing: the list is being refreshed, which the app does when the screen opens.
  // Since post-KYC build 26: prop extra, what Send made in this session, newest first, in front of the sample; prop notice, the transaction the notice Review Previous Operation
  // is about ('' for none), and onNotice, which dismisses it; ticked: the box of the notice.
  // Since post-KYC build 27: a withdrawal with dest is Bitcoin that left Chivo by Lightning (dest: the invoice; provider: the app's name of the route).
  constructor(props) { super(props); this.state = { filter: 'all', loaded: false, refreshing: false, ticked: false }; this.lastReport = ''; }
  all() { return pkAll(this.props.extra); }
  // The transaction the notice is about. On its own the board keeps the dismissal itself.
  noticeTx() { var s = this.state || {}; if (s.noticeGone === this.props.notice) return null; return this.props.notice ? pkFind(this.all(), this.props.notice) : null; }
  held() { return typeof this.props.onPage === 'function'; }
  pg() { var s = this.state || {}; return this.held() ? (this.props.page || '') : (s.pg != null ? s.pg : (this.props.page || '')); }
  txId() { var s = this.state || {}; var id = this.held() ? this.props.tx : (s.tx || this.props.tx), all = this.all(); return pkFind(all, id) ? id : all[0].id; }
  // The way in: 'home' (a row of Home: the back arrow returns to Home) or 'list' (a row of History: it returns to History).
  via() { var s = this.state || {}; return this.held() ? (this.props.from || 'home') : (s.via || this.props.from || 'list'); }
  open(id) { if (typeof this.props.onOpen === 'function') this.props.onOpen(id); else this.setState({ pg: 'tx', tx: id, via: 'list' }); }
  show(id) { if (typeof this.props.onTx === 'function') this.props.onTx(id); else this.setState({ tx: id }); }
  back() {
    if (this.pg() === 'tx' && this.via() === 'list') { if (this.held()) this.props.onPage(''); else this.setState({ pg: '' }); return; }
    if (typeof this.props.back === 'function') this.props.back(); else if (this.pg() === 'tx') this.setState({ pg: '' });
  }
  // The refresh on opening. Nothing reloads here, so it ends after 1.6 s, as Home's Refresh does.
  refresh() { var self = this; if (this.refreshTimer) clearTimeout(this.refreshTimer); this.setState({ refreshing: true }); this.refreshTimer = setTimeout(function () { self.refreshTimer = null; self.setState({ refreshing: false }); }, 1600); }
  componentDidMount() { if (this.pg() === '') this.refresh(); this.report(); }
  componentDidUpdate() { this.report(); }
  componentWillUnmount() { if (this.refreshTimer) { clearTimeout(this.refreshTimer); this.refreshTimer = null; } }
  title(x, T) { return x.kind === 'sent' ? T.tSent : (x.kind === 'received' ? T.tReceived : (x.kind === 'conversion' ? T.tConversion : T.tWithdrawal)); }
  report() {
    if (typeof this.props.report !== 'function') return;
    var es = ((this.state && this.state.langOverride) || this.props.lang || 'en') === 'es';
    var L = function (a, b) { return es ? b : a; };
    var T = STR[es ? 'es' : 'en'], rows;
    if (this.pg() === 'tx') {
      var x = pkFind(this.all(), this.txId()), home = this.via() === 'home';
      rows = [
        { k: L('Screen', 'Pantalla'), v: L('Transaction: ', 'Transacción: ') + this.title(x, T) + ' · History.dc.html (' + L('page tx, sample ', 'página tx, muestra ') + x.id + ')' },
        { k: L('Draft', 'Borrador'), v: L('POST-KYC DRAFT (post-KYC build %(build)d): a first draft that Jeff has not reviewed. Drawn in the 4.0 patterns from the app’s captures of Dec 30: Transfer received (Bitcoin and dollars), Transfer sent, Conversion, Withdrawal and, since build 27, Withdrawal detail Pending of a Lightning payment\nClaude’s calls, not decided: the bar titles in title case, Transfer Received and Transfer Sent (the app also titles one kind “Transfer”); a Bitcoin amount leads with its dollar value under it and no figure carries “USD”, by Home’s rule (the app: “$1.00 USD” over the Bitcoin amount); the fee reads $0.00 (the app: $0); a Chivo user is the initials in a circle, as in Chivo Contacts (the app: one grey figure for everyone); the names as the sample has them (the app: in capitals, as on the ID); at the top of a Lightning payment the invoice is named by its first ten and last six characters, and the details show it whole, twice, as the app does',
          'BORRADOR POST-KYC (compilación post-KYC %(build)d): un primer borrador que Jeff no ha revisado. Dibujado en los patrones 4.0 a partir de las capturas de la app del 30 de diciembre: Transfer received (Bitcoin y dólares), Transfer sent, Conversion, Withdrawal y, desde la compilación 27, Withdrawal detail Pending de un pago por Lightning\nDecisiones de Claude, sin decidir: los títulos de la barra, Transferencia recibida y Transferencia enviada (la app también titula un tipo “Transfer”); una cantidad de Bitcoin va primero con su valor en dólares debajo y ninguna cifra lleva “USD”, por la regla de Inicio (la app: “$1.00 USD” sobre la cantidad de Bitcoin); la comisión dice $0.00 (la app: $0); un usuario Chivo son las iniciales en un círculo, como en Contactos Chivo (la app: una figura gris para todos); los nombres como los tiene la muestra (la app: en mayúsculas, como en el documento); arriba de un pago por Lightning la factura se nombra por sus primeros diez y últimos seis caracteres, y los detalles la muestran entera, dos veces, como la app') },
        { k: L('Rule', 'Regla'), v: L('Top: who or which account the money left, an arrow, who or which account it reached. An account shows its coin and the amount; a Chivo user shows the name\nDetails, in the app’s order: Date and time, Transaction ID, Status, Fee, Transaction type, Balance afterwards, From, To, Note, Reference\nA conversion has no Fee, Note or Reference in its capture. A bank withdrawal has no Fee and no Note, and adds Bank / provider, Destination bank and Destination account before Reference\nBitcoin paid by Lightning is a Withdrawal too, and it stays Pending: To is the invoice, then Note, Bank / provider and Destination address, which is the invoice once more, before Reference\nStatus: a green dot for Approved, an empty ring for Pending\nA withdrawal ends with the button Refresh Withdrawal Details\nThe values are the app’s, as it writes them today: Transaction type reads Transfer, Trade or Other, and Bank / provider is the app’s own name for the bank or, for Lightning, for the route (“ToExternalRiverAddress”), written as one word',
          'Arriba: quién o qué cuenta entregó el dinero, una flecha, quién o qué cuenta lo recibió. Una cuenta muestra su moneda y el monto; un usuario Chivo muestra el nombre\nDetalles, en el orden de la app: Fecha y hora, ID de transacción, Estado, Comisión, Tipo de transacción, Saldo posterior, De, Para, Nota, Referencia\nUna conversión no tiene Comisión, Nota ni Referencia en su captura. Un retiro bancario no tiene Comisión ni Nota, y agrega Banco / proveedor, Banco de destino y Cuenta de destino antes de Referencia\nBitcoin pagado por Lightning también es un Retiro, y queda Pendiente: Para es la factura, luego Nota, Banco / proveedor y Dirección de destino, que es la factura otra vez, antes de Referencia\nEstado: un punto verde para Aprobada, un anillo vacío para Pendiente\nUn retiro termina con el botón Actualizar detalles del retiro\nLos valores son los de la app, como los escribe hoy: Tipo de transacción dice Transferencia, Intercambio u Otro, y Banco / proveedor es el nombre propio de la app para el banco o, para Lightning, para la ruta (“ToExternalRiverAddress”), escrito como una sola palabra') },
        { k: L('Opens from', 'Se abre desde'), v: L('Home → a row of Transactions; the back arrow returns to Home\nHistory → a row; the back arrow returns to History\nA send, a conversion or a bank withdrawal made in this session (Send, JUMP M2; Convert, JUMP M13; Bank Withdrawal, JUMP M17) is a row like the others, on top', 'Inicio → una fila de Transacciones; la flecha de regreso vuelve a Inicio\nHistorial → una fila; la flecha de regreso vuelve a Historial\nUn envío, una conversión o un retiro bancario hechos en esta sesión (Enviar, IR A M2; Convertir, IR A M13; Retiro bancario, IR A M17) son filas como las demás, arriba') },
        { k: L('Not captured', 'Sin capturas'), v: L('What a tap on Refresh Withdrawal Details shows, so it does nothing here\nThe top of a withdrawal’s screen: the capture is scrolled past it. It is drawn as a transfer has it, From your dollar account\nA conversion below the row To: the capture ends there\nAn opened conversion of Bitcoin to dollars: only dollars converted to Bitcoin were captured opened, as a trade from Chivo to the dollar account. The other way is drawn as its mirror, from the Bitcoin account to Chivo\nWhat Balance afterwards means for a conversion: in the capture it matches no balance on the screens. Here it is the balance, after the conversion, of the currency that the row names\nA transfer with no note: here the row Note is left out; a transaction that failed or was cancelled\nA Lightning payment above the row Transaction type, and the top of its screen: the capture starts there. Both are drawn as the bank withdrawal has them, so with no Fee\nBitcoin sent to an address outside Chivo: the one address that was captured belonged to a Chivo user, and the app listed that send as a transfer to that user, Approved (Send, page who)\nWhether a Lightning payment ever leaves Pending',
          'Qué muestra un toque en Actualizar detalles del retiro, así que aquí no hace nada\nLa parte superior de la pantalla de un retiro: la captura está desplazada más abajo. Se dibuja como la tiene una transferencia, De tu cuenta en dólares\nUna conversión bajo la fila Para: la captura termina ahí\nUna conversión de Bitcoin a dólares abierta: solo se capturó abierta la de dólares a Bitcoin, como un intercambio de Chivo a la cuenta en dólares. La otra se dibuja como su espejo, de la cuenta en Bitcoin a Chivo\nQué significa Saldo posterior en una conversión: en la captura no coincide con ningún saldo de las pantallas. Aquí es el saldo, después de la conversión, de la moneda que nombra la fila\nUna transferencia sin nota: aquí la fila Nota se omite; una transacción fallida o cancelada\nUn pago por Lightning sobre la fila Tipo de transacción, y la parte superior de su pantalla: la captura empieza ahí. Los dos se dibujan como los tiene el retiro bancario, así que sin Comisión\nBitcoin enviado a una dirección fuera de Chivo: la única dirección capturada era de un usuario Chivo, y la app listó ese envío como una transferencia a ese usuario, Aprobada (Enviar, página who)\nSi un pago por Lightning deja alguna vez de estar Pendiente') },
        { k: 'Demo', v: L('The SAMPLE pill steps through the eleven sample transactions, and through what was sent or converted in this session before them. The names, amounts, numbers, the bank, its account number and the Lightning invoice are made up; the invoice holds three letters that no invoice can hold, so no wallet takes it', 'La píldora MUESTRA recorre las once transacciones de ejemplo, y antes de ellas lo que se envió o se convirtió en esta sesión. Los nombres, montos, números, el banco, su número de cuenta y la factura Lightning son inventados; la factura tiene tres letras que ninguna factura puede tener, así que ninguna billetera la acepta') },
        { k: L('Back', 'Atrás'), v: home ? L('Back → Home · Home.dc.html (opened from a row of Home)', 'Atrás → Inicio · Home.dc.html (abierta desde una fila de Inicio)') : L('Back → History · History.dc.html (opened from a row of History)', 'Atrás → Historial · History.dc.html (abierta desde una fila de Historial)') }
      ];
    } else {
      rows = [
        { k: L('Screen', 'Pantalla'), v: L('History', 'Historial') + ' · History.dc.html' + (this.props.empty ? L(' (no transactions)', ' (sin transacciones)') : '') + (this.noticeTx() ? L(' (with the notice Review Previous Operation)', ' (con el aviso Revisa la operación anterior)') : '') },
        { k: L('Draft', 'Borrador'), v: L('POST-KYC DRAFT (post-KYC build %(build)d): a first draft that Jeff has not reviewed. Drawn in the 4.0 patterns from the app’s captures of Dec 30 (the Miro board “SCREENSHOTS - POST KYC - IN APP FLOWS”, section TAB 1 HOME: History refreshing, All, Load more, the USD filter, the BTC filter)\nFrom Home, as Jeff decided there: the row (the arrow in a circle, “You sent” and “You received”, a Bitcoin amount first with its dollar value under it, no “USD”), the date with the rule under it, and the list that fades out at the bottom\nDecided by Jeff on Dec 31 (“Approved.”): the filter reads All, Dollars, Bitcoin (the app: All, USD, BTC)\nClaude’s calls, not decided: the filter is the switch of Receive Bitcoin with a third part (the app: three pills); a row shows its status only while it is not final, where the app writes Approved on every row; “Refreshing history…” is one line with the turning icon at the right of the first date, so nothing moves (the app: a card that pushes the list down and then goes); the filter stays in place while the list scrolls (in the app the whole screen scrolls); a conversion carries the two arrows of the Convert tab\nThe notice (post-KYC build 26, from the captures Review previous operation): the light box of things that are not tappable, with the master’s check box and white button; the operation reads “Payment · $1.00”, after a conversion “Conversion · $2.00” and after a bank withdrawal “Bank withdrawal · $2.00”, with its date written as the details write it (the app: “Payment · 1.00 USD”, “Conversion · 2.00 USD”, “Bank withdrawal · 2.00 USD”, and the date in figures with the time to the second); its sentence is the one of Request Received, word for word (the app’s two differ by one word); the app’s button View history is not drawn in it here, because on this screen it has nowhere to lead; on Bank Withdrawal the notice has it, as a link that opens this screen',
          'BORRADOR POST-KYC (compilación post-KYC %(build)d): un primer borrador que Jeff no ha revisado. Dibujado en los patrones 4.0 a partir de las capturas de la app del 30 de diciembre (el tablero de Miro “SCREENSHOTS - POST KYC - IN APP FLOWS”, sección TAB 1 HOME: History refreshing, All, Load more, el filtro USD, el filtro BTC)\nDe Inicio, como Jeff lo decidió ahí: la fila (la flecha en un círculo, “Enviaste” y “Recibiste”, una cantidad de Bitcoin primero con su valor en dólares debajo, sin “USD”), la fecha con la línea debajo, y la lista que se desvanece al final\nDecidido por Jeff el 31 de diciembre (“Approved.”): el filtro dice Todas, Dólares, Bitcoin (la app: All, USD, BTC)\nDecisiones de Claude, sin decidir: el filtro es el interruptor de Recibir Bitcoin con una tercera parte (la app: tres píldoras); una fila muestra su estado solo mientras no es final, donde la app escribe Approved en cada fila; “Actualizando historial…” es una línea con el ícono que gira a la derecha de la primera fecha, así que nada se mueve (la app: una tarjeta que empuja la lista hacia abajo y luego se va); el filtro se queda en su lugar mientras la lista se desplaza (en la app se desplaza toda la pantalla); una conversión lleva las dos flechas de la pestaña Convertir\nEl aviso (compilación post-KYC 26, de las capturas Review previous operation): el recuadro claro de lo que no se toca, con la casilla y el botón blanco del maestro; la operación dice “Pago · $1.00”, después de una conversión “Conversión · $2.00” y después de un retiro bancario “Retiro bancario · $2.00”, con su fecha escrita como la escriben los detalles (la app: “Payment · 1.00 USD”, “Conversion · 2.00 USD”, “Bank withdrawal · 2.00 USD”, y la fecha en cifras con la hora al segundo); su oración es la de Solicitud recibida, palabra por palabra (las dos de la app difieren en una palabra); el botón View history de la app no se dibuja aquí en el aviso, porque en esta pantalla no tiene adónde llevar; en Retiro bancario el aviso lo tiene, como un enlace que abre esta pantalla') },
        { k: L('Rule', 'Regla'), v: L('The transactions of the account, newest first, under the date of their day\nWhen the screen opens the list is refreshed: “Refreshing history…” shows with the turning icon until the answer arrives, and the list on hand stays on screen meanwhile\nFilter: All, Dollars or Bitcoin. One is always chosen, All when the screen opens\nLoad More, at the end of the list, loads the next older transactions. It is not drawn once none are left\nA row opens its transaction\nA row says what happened (You sent, You received, Withdrawal, Conversion), in which currency, and the amount with its sign. A Withdrawal is money that left Chivo: dollars to a bank account, or Bitcoin by Lightning. A Bitcoin amount leads and carries its dollar value under it. A status shows only while it is Pending\nA conversion is one row, named by the currency that was given, as the app lists it today: dollars converted to Bitcoin read Conversion, Dollars, with a plus, although the dollars left; Bitcoin converted to dollars reads Conversion, Bitcoin, with a minus. That is finding 1 of the board (High), and Jeff’s to decide\nAfter a send, a conversion or a bank withdrawal the notice Review Previous Operation stands on top of the list, above the filter: what the operation was, when, and that History has its final status. It stays, on every visit, until it is dismissed, and it can be dismissed only once the box “I checked history or contacted support.” is ticked. Dismissing it does not confirm or cancel the operation',
          'Las transacciones de la cuenta, de la más reciente a la más antigua, bajo la fecha de su día\nAl abrirse la pantalla la lista se actualiza: “Actualizando historial…” se muestra con el ícono que gira hasta que llega la respuesta, y la lista que ya se tiene sigue en pantalla mientras tanto\nFiltro: Todas, Dólares o Bitcoin. Siempre hay uno elegido, Todas al abrirse la pantalla\nCargar más, al final de la lista, carga las transacciones anteriores. No se dibuja cuando ya no quedan\nUna fila abre su transacción\nUna fila dice qué pasó (Enviaste, Recibiste, Retiro, Conversión), en qué moneda, y el monto con su signo. Un Retiro es dinero que salió de Chivo: dólares a una cuenta bancaria, o Bitcoin por Lightning. Una cantidad de Bitcoin va primero y lleva su valor en dólares debajo. Un estado se muestra solo mientras es Pendiente\nUna conversión es una fila, nombrada por la moneda que se entregó, como la app la lista hoy: los dólares convertidos a Bitcoin dicen Conversión, Dólares, con un signo más, aunque los dólares salieron; el Bitcoin convertido a dólares dice Conversión, Bitcoin, con un signo menos. Es el hallazgo 1 del tablero (alto), y le toca decidir a Jeff\nDespués de un envío, de una conversión o de un retiro bancario el aviso Revisa la operación anterior queda arriba de la lista, sobre el filtro: qué fue la operación, cuándo, y que Historial tiene su estado final. Se queda, en cada visita, hasta que se descarta, y solo se puede descartar una vez marcada la casilla “Revisé el historial o contacté a soporte.”. Descartarlo no confirma ni cancela la operación') },
        { k: L('Opens from', 'Se abre desde'), v: L('Home → View All\nRequest Received, at the end of Send → View History · Send.dc.html (page done)\nRequest Received, at the end of Convert → View History · Convert.dc.html (page done)\nThe notice on Bank Withdrawal → View History · Bank.dc.html', 'Inicio → Ver todas\nSolicitud recibida, al final de Enviar → Ver historial · Send.dc.html (página done)\nSolicitud recibida, al final de Convertir → Ver historial · Convert.dc.html (página done)\nEl aviso en Retiro bancario → Ver historial · Bank.dc.html') },
        { k: L('Not captured', 'Sin capturas'), v: L('What the list says when a filter leaves no rows, and when the refresh fails\nWhether Load More shows a loader, and how many rows it loads\nWhether the list is refreshed again when a transaction is closed\nThe notice: what its button View history does, whether it also shows after a send that failed, and whether it stands here after a bank withdrawal, as it is drawn (in the captures it stands on Bank Withdrawal)\nNot drawn: the orange line “Automatic conversion” under a conversion. In the captures the app shows it under every conversion, also under the ones made by hand on the Convert tab',
          'Qué dice la lista cuando un filtro no deja filas, y cuando la actualización falla\nSi Cargar más muestra un indicador de carga, y cuántas filas carga\nSi la lista se actualiza de nuevo al cerrar una transacción\nEl aviso: qué hace su botón View history, si también aparece después de un envío que falló, y si queda aquí después de un retiro bancario, como se dibuja (en las capturas queda en Retiro bancario)\nSin dibujar: la línea naranja “Automatic conversion” bajo una conversión. En las capturas la app la muestra bajo toda conversión, también bajo las hechas a mano en la pestaña Convertir') },
        { k: 'Demo', v: L('Eleven sample transactions on three days; the names, amounts and numbers are made up. Seven show first; Load More adds four and then goes. The refresh takes 1.6 s and loads nothing. With ROWS: 0 on Home the list is empty\nA send made in this session (Send, JUMP M2) is a row on top, dated the sample’s day, and brings the notice. Bitcoin sent by Lightning is a Withdrawal that is Pending; every other send is a transfer. A conversion made in this session (Convert, JUMP M13) is a row on top too, and brings the notice. A bank withdrawal made in this session (Bank Withdrawal, JUMP M17) is a Withdrawal that is Pending, on top, and brings the notice too. JUMP M10 shows the notice for a sample send', 'Once transacciones de ejemplo en tres días; los nombres, montos y números son inventados. Primero se muestran siete; Cargar más agrega cuatro y luego desaparece. La actualización dura 1.6 s y no carga nada. Con FILAS: 0 en Inicio la lista está vacía\nUn envío hecho en esta sesión (Enviar, IR A M2) es una fila arriba, con la fecha del día de la muestra, y trae el aviso. Bitcoin enviado por Lightning es un Retiro Pendiente; todo otro envío es una transferencia. Una conversión hecha en esta sesión (Convertir, IR A M13) también es una fila arriba, y trae el aviso. Un retiro bancario hecho en esta sesión (Retiro bancario, IR A M17) es un Retiro Pendiente, arriba, y también trae el aviso. IR A M10 muestra el aviso para un envío de ejemplo') },
        { k: L('Back', 'Atrás'), v: L('Back → Home · Home.dc.html', 'Atrás → Inicio · Home.dc.html') }
      ];
    }
    var key = JSON.stringify(rows);
    if (key === this.lastReport) return;
    this.lastReport = key;
    this.props.report(rows);
  }
  renderVals() {
    var self = this, s = this.state || {};
    var lang = s.langOverride || this.props.lang || 'en', es = lang === 'es'; var T = STR[lang];
    var navy = this.props.navy ?? '#121A3A';
    var pg = this.pg();
    // ---- History: the rows that the filter leaves, under the date of their day.
    var filter = s.filter || 'all', loaded = !!s.loaded, empty = !!this.props.empty;
    var all = this.all();
    var shown = empty ? [] : all.filter(function (x) { return (loaded || !x.more) && (filter === 'all' || x.cur === filter); });
    var groups = [], last = null;
    shown.forEach(function (x) { var d = pkDate(x.day, es); if (!last || last.date !== d) { last = { date: d, rows: [], top: groups.length ? '26px' : '0' }; groups.push(last); } last.rows.push(pkTxRow(x, T, function () { self.open(x.id); })); });
    var seg = function (key, label) { var on = filter === key; return { key: key, label: label, on: on ? 'true' : 'false', bg: on ? '#243374' : 'transparent', ink: on ? '#FFFFFF' : '#121A3A', pick: function () { self.setState({ filter: key }); } }; };
    // ---- One transaction.
    var x = pkFind(all, this.txId()), btc = x.cur === 'btc', me = this.props.displayName || 'María Hernández';
    var none = { isUser: false, isUsd: false, isBtc: false, isChivo: false, isOut: false, initials: '', sub: '', hasSub: false };
    // An account of one's own: its coin and the amount. A Bitcoin amount leads and carries its dollar value under it (Home's rule).
    var acct = function (dir) { return Object.assign({}, none, { isUsd: !btc, isBtc: btc, label: T[dir + (btc ? 'Btc' : 'Usd')], main: btc ? x.amt + ' BTC' : '$' + x.amt, sub: btc ? '$' + x.usd : '', hasSub: btc }); };
    var person = function (label, name) { return Object.assign({}, none, { isUser: true, initials: initials(name), label: label, main: name }); };
    var from, to;
    if (x.kind === 'sent') { from = acct('from'); to = person(T.toUser, x.who); }
    else if (x.kind === 'received') { from = person(T.fromUser, x.who); to = acct('to'); }
    // A conversion, as the app records it: dollars converted to Bitcoin are a trade from Chivo to one's dollar account (the capture). Bitcoin converted to dollars
    // (out; since post-KYC build 28) was not captured opened: it is drawn as the mirror, from one's Bitcoin account to Chivo.
    else if (x.kind === 'conversion' && x.out) { from = acct('from'); to = Object.assign({}, none, { isChivo: true, label: T.to, main: 'Chivo' }); }
    else if (x.kind === 'conversion') { from = Object.assign({}, none, { isChivo: true, label: T.from, main: 'Chivo' }); to = acct('to'); }
    else if (x.dest) { from = acct('from'); to = Object.assign({}, none, { isOut: true, label: T.to, main: pkShort(x.dest) }); }   // Bitcoin that left Chivo: the invoice, named by its two ends
    else { from = acct('from'); to = person(T.to, me); }
    var row = function (k, v, dot) { return { k: k, v: v, dot: !!dot, dotFill: dot === 'full' ? '#11BB6F' : 'transparent', dotLine: dot === 'ring' ? '1.5px solid #5C6279' : '0' }; };
    var transfer = x.kind === 'sent' || x.kind === 'received';
    var rows = [row(T.dDate, pkDate(x.day, es) + (es ? ', ' : ' at ') + pkTime(x.t, es)), row(T.dId, x.txid), x.st === 'pending' ? row(T.dStatus, T.pending, 'ring') : row(T.dStatus, T.approved, 'full')];
    if (transfer) rows.push(row(T.dFee, '$0.00'));
    rows.push(row(T.dType, transfer ? T.tyTransfer : (x.kind === 'conversion' ? T.tyTrade : T.tyOther)), row(T.dBalance, btc ? x.after + ' BTC' : '$' + x.after));
    rows.push(row(T.dFrom, x.kind === 'received' ? x.who : ((x.kind === 'conversion' && !x.out) ? 'Chivo' : me)), row(T.dTo, x.kind === 'sent' ? x.who : (x.dest || ((x.kind === 'conversion' && x.out) ? 'Chivo' : me))));
    if ((transfer || x.dest) && x.note[es ? 1 : 0]) rows.push(row(T.dNote, x.note[es ? 1 : 0]));   // a send with no note has no such row here; the app's own case was not captured
    if (x.bank) rows.push(row(T.dProvider, x.bank.code), row(T.dBank, x.bank.name), row(T.dAccount, x.bank.account));
    // Bitcoin that left Chivo by Lightning: the app's name of the route, then the invoice once more, whole, as Destination address.
    if (x.dest) rows.push(row(T.dProvider, x.provider), row(T.dDest, x.dest));
    if (x.ref) rows.push(row(T.dRef, x.ref));
    rows.forEach(function (r, i) { r.line = i ? '1px solid rgba(18,26,58,0.1)' : '0'; });
    var at = all.indexOf(x);
    // ---- The notice after a send.
    var nx = pg === 'tx' ? null : this.noticeTx(), ticked = !!s.ticked;
    return {
      navy: navy, t: T, lang: lang,
      langPill: this.props.langPill !== false, langLabel: (es ? 'IDIOMA: ' : 'LANG: ') + lang.toUpperCase(),
      toggleLang: function () { self.setState({ langOverride: lang === 'en' ? 'es' : 'en' }); },
      pgList: pg !== 'tx', pgTx: pg === 'tx', barTitle: pg === 'tx' ? this.title(x, T) : T.bar,
      goBack: function () { self.back(); },
      // History
      filters: [seg('all', T.fAll), seg('usd', T.dollars), seg('btc', T.bitcoin)],
      groups: groups, noRows: shown.length === 0, canLoad: !empty && !loaded,
      loadMore: function () { self.setState({ loaded: true }); },
      refreshing: !!s.refreshing, refreshSaid: s.refreshing ? T.refreshing : '',
      // One transaction
      from: from, to: to, rows: rows, isWithdrawal: x.kind === 'withdrawal', txPad: x.kind === 'withdrawal' ? '12px' : '20px',
      sampleLabel: (es ? 'MUESTRA: ' : 'SAMPLE: ') + (at + 1) + '/' + all.length,
      nextSample: function () { self.show(all[(at + 1) %% all.length].id); },
      // The notice: what the operation was and when; the box; Dismiss, which is off until the box is ticked.
      noticeOn: !!nx, noticeWhat: nx ? (nx.bank ? T.nBank : (nx.kind === 'conversion' ? T.tConversion : T.nPayment)) + ' · ' + (nx.cur === 'btc' ? nx.amt + ' BTC' : '$' + nx.amt) : '', noticeWhen: nx ? pkDate(nx.day, es) + (es ? ', ' : ' at ') + pkTime(nx.t, es) : '',
      nChecked: ticked, nCheck: function (e) { self.setState({ ticked: !!(e && e.target && e.target.checked) }); },
      nOff: !ticked, nEdge: ticked ? 'rgba(18,26,58,0.5)' : 'rgba(18,26,58,0.2)', nInk: ticked ? '#121A3A' : '#A3A4BD', nCursor: ticked ? 'pointer' : 'default',
      nDismiss: function () { if (!ticked) return; self.setState({ ticked: false, noticeGone: self.props.notice }); if (typeof self.props.onNotice === 'function') self.props.onNotice(); }
    };
  }
}
'''


def board(base, icon_tx, icon_refresh, coins, build):
    """The whole file. base: a built board of the master whose head and base styles this board takes (PinDone: the plain set)."""
    a, b = base.index('<helmet>'), base.index('</helmet>')
    helmet = base[a:b]
    assert helmet.count('</style>') == 1 and base.count('<helmet>') == 1
    edge = '' if '@keyframes chivoEdge' in helmet else '@keyframes chivoEdge{0%{opacity:1}100%{opacity:0}}\n'   # the master's, of its boards with a button bar
    helmet = helmet.replace('</style>', CSS + edge + '</style>')
    head = ('<!doctype html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n<title>Chivo – History and a transaction (post-KYC draft)</title>\n<script src="./support.js"></script>\n</head>\n<body>\n<x-dc>\n')
    assert base.startswith('<!doctype html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n<title>') and '<script src="./support.js"></script>\n</head>\n<body>\n<x-dc>\n<helmet>' in base, 'the head of a board changed'
    script = SCRIPT % {'str_en': STR_EN, 'str_es': STR_ES, 'shared': shared_js(), 'build': build}
    t = (head + helmet + '</helmet>\n' + template(icon_tx, icon_refresh, coins) + '\n</x-dc>\n'
         + "<script type=\"text/x-dc\" data-dc-script data-props='" + PROPS + "'>\n" + script + '</script>\n</body>\n</html>\n')
    json.loads(PROPS)
    assert "'" not in PROPS
    return t


# ---- Home: View All opens History, and a row opens its transaction ---------------------------------------------------------------------
def home(t, rep):
    """Home's script: the shared sample and row, the two handlers, the copy the row may now need. The markup is pk/home_body.html."""
    t = rep(t, 'class Component extends DCLogic {\n', shared_js() + 'class Component extends DCLogic {\n', 'Home: the sample transactions and the row, shared with History')
    t = rep(t, "      txs: [['sent', 'dollars', '-$1.00 USD', ''], ['sent', 'dollars', '-$5.00 USD', ''], ['received', 'bitcoin', '+0.00006260 BTC', '+$5.00 USD'], ['sent', 'bitcoin', '-0.00006263 BTC', '-$5.00 USD']].map(function (r) { return { kind: T[r[0]], asset: T[r[1]], amount: r[2], sub: r[3], rot: r[0] === 'sent' ? '0deg' : '180deg', ink: self.props.navy ?? '#121A3A' }; }),\n",
            "      // Post-KYC build 25: the newest %d of the transactions, the same ones History lists (since build 26: what was sent in this session, prop extra, then the sample);\n"
            "      // a row opens its transaction and View All opens History (the flow player's handlers).\n"
            "      txs: pkAll(self.props.extra).slice(0, %d).map(function (x) { return pkTxRow(x, T, function () { self.pkOpenTx(x.id); }); }),\n"
            "      viewAll: function () { if (typeof self.props.history === 'function') self.props.history(pkNoTx); },\n" % (HOME_ROWS, HOME_ROWS), 'Home: sample rows, View All')
    t = rep(t, '  componentDidMount() { this.report(); }\n',
            '  // Post-KYC build 25: a row opens its transaction (prop openTx; the board History).\n'
            '  pkOpenTx(id) { if (typeof this.props.openTx === \'function\') this.props.openTx(id); }\n'
            '  componentDidMount() { this.report(); }\n', 'Home: a row opens its transaction')
    t = rep(t, '"receive":{"editor":null},', '"receive":{"editor":null},"history":{"editor":null},"openTx":{"editor":null},"extra":{"editor":null},', 'Home: history, openTx and extra props')
    t = rep(t, "sent: 'You sent', received: 'You received', ", "sent: 'You sent', received: 'You received', " + HOME_STR_EN, 'Home: STR en, the kinds and the status of a row')
    t = rep(t, "sent: 'Enviaste', received: 'Recibiste', ", "sent: 'Enviaste', received: 'Recibiste', " + HOME_STR_ES, 'Home: STR es, the kinds and the status of a row')
    return t


# ---- The flow player ------------------------------------------------------------------------------------------------------------------
# JUMP rows, in the section M · MONEY: key, state, English label and row, Spanish label and row. The notice came with post-KYC build 26.
JROWS = [('history', "historyPage: '', historyTx: null, historyFrom: 'home', historyEmpty: false, pkNoticeDemo: false", 'History (first draft)', 'History', 'Historial (primer borrador)', 'Historial'),
         ('historyTx', "historyPage: 'tx', historyTx: 'k1', historyFrom: 'list', historyEmpty: false, pkNoticeDemo: false", 'Transaction (first draft)', 'Transaction', 'Transacción (primer borrador)', 'Transacción'),
         ('historyNotice', "historyPage: '', historyTx: null, historyFrom: 'home', historyEmpty: false, pkNoticeDemo: true", 'History: the notice after a send (first draft)', 'History: notice', 'Historial: el aviso después de un envío (primer borrador)', 'Historial: aviso')]
NOTICE_SAMPLE = 'k1'   # the sample send that the notice is about when no send was made in the session (JUMP M10)


def main(t, rep, build, jumps):
    """The flow player: the screen 'history', which holds the page, the transaction and the way in; Home's two handlers; the notice; the JUMP rows.
    It runs after the pass of Send (pk/send_board.py: main), which adds pkSent, the list of what was sent in the session."""
    assert TXS[0]['id'] == NOTICE_SAMPLE and TXS[0]['kind'] == 'sent'
    anchor = '<!-- Profile: the email on the account (edit, resend, status) and Log out. Opened from the Profile tab on Home and from Change email on the nudge. -->\n'
    t = rep(t, anchor,
            '<!-- Post-KYC build 25: History, the list behind View All on Home, and an opened transaction (the board History; pk/history_board.py). Since build 26: what was sent in the session (extra) and the notice after a send. -->\n'
            '<sc-if value="{{screenHistory}}" hint-placeholder-val="{{ false }}">\n'
            '<div style="position: absolute; left: 0; top: 0; width: var(--fw, 390px); height: var(--fh, 844px)">\n'
            '<dc-import name="History" lang="{{lang}}" langPill="{{noLangPill}}" navy="{{navy}}" account="{{homeAccount}}" displayName="{{homeName}}" page="{{historyPage}}" tx="{{historyTx}}" from="{{historyFrom}}" empty="{{historyEmpty}}" '
            'extra="{{pkSent}}" notice="{{historyNotice}}" onNotice="{{historyDismiss}}" onPage="{{historySetPage}}" onOpen="{{historyOpen}}" onTx="{{historyShow}}" back="{{historyBack}}" report="{{devReport}}" hint-size="390px,844px"></dc-import>\n'
            '</div>\n</sc-if>\n' + anchor, 'Main: the screen History')
    t = rep(t, 'receive="{{homeReceive}}"', 'receive="{{homeReceive}}" history="{{homeHistory}}" openTx="{{homeOpenTx}}" extra="{{pkSent}}"', 'Main: Home history, openTx and extra props')
    t = rep(t, "      screenProfile: scr === 'profile',\n",
            "      screenProfile: scr === 'profile',\n"
            "      // Post-KYC build 25: History and an opened transaction. The flow player holds the page ('' the list, 'tx' one transaction), the transaction and the way in\n"
            "      // ('home': a row of Home, so the back arrow returns to Home; 'list': a row of History), so that JUMP, SCREEN NAME and the back arrow agree.\n"
            "      screenHistory: scr === 'history',\n"
            "      historyPage: s.historyPage || '', historyTx: s.historyTx || 'k1', historyFrom: s.historyFrom || 'home', historyEmpty: !!s.historyEmpty,\n"
            "      // Post-KYC build 26: the notice Review Previous Operation. pkNotice: the send it is about (set when a send goes out, cleared when the notice is dismissed);\n"
            "      // pkNoticeDemo: no send was made and the notice shows for a sample one (JUMP M10, and View History on a Request Received that JUMP opened).\n"
            "      // Since post-KYC build 28 it can name the sample: the sample conversion, after View History on the Request Received of Convert.\n"
            "      historyNotice: s.pkNotice || (typeof s.pkNoticeDemo === 'string' ? s.pkNoticeDemo : (s.pkNoticeDemo ? '%s' : '')),\n"
            "      historyDismiss: function () { self.setState({ pkNotice: null, pkNoticeDemo: false, childRows: null }); },\n"
            "      homeHistory: function (empty) { self.setState({ screen: 'history', historyPage: '', historyTx: null, historyFrom: 'home', historyEmpty: !!empty, childRows: null }); },\n"
            "      homeOpenTx: function (id) { self.setState({ screen: 'history', historyPage: 'tx', historyTx: id, historyFrom: 'home', historyEmpty: false, childRows: null }); },\n"
            "      historySetPage: function (p) { self.setState({ historyPage: p || '', childRows: null }); },\n"
            "      historyOpen: function (id) { self.setState({ historyPage: 'tx', historyTx: id, historyFrom: 'list', childRows: null }); },\n"
            "      historyShow: function (id) { self.setState({ historyTx: id, childRows: null }); },\n"
            "      historyBack: function () { self.setState({ screen: 'home', historyPage: '', historyTx: null, childRows: null }); },\n" % NOTICE_SAMPLE, 'Main: History handlers')
    t = jumps.add(t, rep, [(k, "screen: 'history', kyc: 'post', " + st, en, enr, es, esr) for k, st, en, enr, es, esr in JROWS], build, 'History')
    t = rep(t, "  if (s.screen === 'profile') { for (var pk in JUMPS)",
            "  if (s.screen === 'history') return s.historyPage === 'tx' ? 'historyTx' : ((s.pkNotice || s.pkNoticeDemo) ? 'historyNotice' : 'history');\n  if (s.screen === 'profile') { for (var pk in JUMPS)", 'Main: where, History')
    return t
