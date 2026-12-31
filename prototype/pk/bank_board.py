"""Bank Withdrawal: the board Bank.dc.html of the post-KYC standalone (post-KYC build 29, Dec 31, 2026).

The fifth and last batch from the second Miro board ("SCREENSHOTS - POST KYC - IN APP FLOWS", Ben's map of the recordings of Dec 30), after History
(pk/history_board.py), Send (pk/send_board.py) and Convert (pk/convert_board.py). Jeff, Dec 31, 2026, 10:45 AM ET, in the UI chat: "We now have
many more screen shots for the post KYC flows. Can you please carefully analyze them and then begins to add them into our post KYC prorotype?"

  page ''         Bank Withdrawal: Add Account, My Bank Accounts, Start Bank Withdrawal; Recent Withdrawals. After a withdrawal the notice
                  Review Previous Operation stands on top of it
  page 'account'  Choose Your Account: the saved bank accounts
  page 'amount'   the balance that can be withdrawn, the account, the amount, which is typed; Review Withdrawal
  page 'review'   where the money goes and how much; Continue
  page 'pin'      the master's PIN screen, with one more purpose (PinEnter, purpose withdraw)
  page 'done'     Request Received, with the app's sentences about what a delay can mean

Opened from Profile, More Information, the row Bank Withdrawal (the Profile section is pk/profile_pages.py; the row gets its handler here, in profile()).

From the board's row "Start bank withdrawal", 13 captures and two more of the first board, all opened: Profile, More information, Bank withdrawal
(with recent withdrawals and with none), Choose your account, Bank withdrawal (the amount empty and typed), the review, the PIN, Request received,
Review previous operation, Bank withdrawal afterwards, Home, and the opened Withdrawal (drawn since build 25, pk/history_board.py).

Rules of the reskin (claude/chivo-postkyc-plan.md): the capture is the functional spec and nothing that was not captured is invented; where
the app and a 4.0 decision differ the 4.0 decision wins and the case goes to Jeff. Every call of Claude's is named in the DEV rows.

Drawn as the app has it today, and Ben's finding 26, for Jeff to decide: View History on Request Received opens Bank Withdrawal, with the
notice on top, and not History.

Not captured, so they do nothing: Add Account, My Bank Accounts, View All; every error.

Nothing of the captures is repeated: they hold a tester's name, the names of real banks, account numbers, balances and amounts. The two banks
here do not exist, the account numbers are made up, and the first account is the one of the sample's pending withdrawal (pk/history_board.py: k5).
"""
import json, re
from send_board import GOLD, WHITE, LINK, PILL, GREY, BACK, PANEL, SELECT, SELECT_CHEV
import history_board as HB
import profile_pages as PP

BOARD = 'Bank'
PAGES = ['', 'account', 'amount', 'review', 'pin', 'done']

# ---- The sample: made up. ---------------------------------------------------------------------------------------------------------------
# Two saved bank accounts, at two banks that do not exist. The first is the bank and the account of the sample's pending withdrawal (HB.TXS, k5).
# The only kind of account in the captures is savings.
ACCOUNTS = [dict(id='a1', code='BancoEjemplo', name='Banco Ejemplo, S.A.', account='00000012345', kind='savings'),
            dict(id='a2', code='BancoMuestra', name='Banco Muestra, S.A.', account='00000067890', kind='savings')]
# Recent Withdrawals lists the bank withdrawals of the sample transactions (one, k5, Pending) and, after it, these three: older than the sample's
# history, so History does not list them. They are here so that each status the app's list shows can be seen.
OLDER = [dict(amt='25.00', st='approved'), dict(amt='10.00', st='approved'), dict(amt='5.00', st='cancelled')]
NOTICE_SAMPLE = 'k5'   # the sample withdrawal that the notice is about when none was made in the session (JUMP M23, and View History on a Request Received that JUMP opened)


def _check():
    banks = [x for x in HB.TXS if x.get('bank')]
    assert [x['id'] for x in banks] == [NOTICE_SAMPLE] and banks[0]['kind'] == 'withdrawal' and banks[0]['cur'] == 'usd' and banks[0]['st'] == 'pending', 'the sample has one bank withdrawal, k5, Pending'
    a = ACCOUNTS[0]
    assert banks[0]['bank'] == dict(code=a['code'], name=a['name'], account=a['account']), 'the first account is the one of the sample withdrawal'
    assert len({x['id'] for x in ACCOUNTS}) == len(ACCOUNTS) and len({x['account'][-4:] for x in ACCOUNTS}) == len(ACCOUNTS) and all(re.fullmatch(r'\d{11}', x['account']) for x in ACCOUNTS)
    assert all(x['st'] in ('pending', 'approved', 'cancelled') and re.fullmatch(r'\d+\.\d\d', x['amt']) for x in OLDER) and {x['st'] for x in OLDER} == {'approved', 'cancelled'}


_check()

# The chevron of a menu row, as the Profile section draws it (the build checks that it still does).
CHEV = ('<svg aria-hidden="true" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="{{navy}}" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" style="flex: none"><path d="M9 6l6 6-6 6"></path></svg>')
# The amount: the master's field (Document number, the phone number), holding the dollar sign beside what is typed, as on Convert.
AMTBOX = ('flex: none; margin-top: 8px; height: 56px; box-sizing: border-box; display: flex; align-items: center; gap: 2px; padding: 0 24px; border-radius: 999px; border: 1px solid rgba(18,26,58,0.12); background: #EDEEF4; '
          'box-shadow: inset 0 1px 1px rgba(16,40,95,0.22), 0 1px 1px #FFFFFF; cursor: text')
LABEL = 'flex: none; margin-top: 20px; font-size: 16px; line-height: 24px; font-weight: 600; letter-spacing: 0.02em'
# The light box of things that are not tappable (pk/profile_pages.py: BOX).
BOX = 'border-radius: 12px; background: #EAECF5; padding: 14px 16px'
VIEWALL = ('flex: none; height: 44px; padding: 0; border: 0; background: transparent; color: {{navy}}; font-family: inherit; font-size: 16px; line-height: 22px; font-weight: 600; text-decoration: underline; '
           'text-underline-offset: 3px; white-space: nowrap; cursor: pointer')
CSS = ('/* Bank Withdrawal (post-KYC build 29). The list and the amount field show the gold ring of a field that is in use; the amount field shows it around its whole pill.\n'
       '   The first screen scrolls when the notice stands on top of it: a scrolling panel keeps its children at their height, and has the thin scrollbar of Home\'s list. */\n'
       'select:focus{outline:2px solid #F9AE00;outline-offset:1px}\n'
       '[data-pk-amtbox]:focus-within{outline:2px solid #F9AE00;outline-offset:1px}\n'
       '[data-pk-amtbox] input:focus{outline:none}\n'
       '[data-pk-panel]>*{flex-shrink:0}\n'
       '@supports not selector(::-webkit-scrollbar){[data-pk-panel]{scrollbar-width:thin;scrollbar-color:#D3D6E3 transparent}}\n'
       '[data-pk-panel]::-webkit-scrollbar{width:4px}[data-pk-panel]::-webkit-scrollbar-button{display:none}[data-pk-panel]::-webkit-scrollbar-track{background:transparent}'
       '[data-pk-panel]::-webkit-scrollbar-thumb{background:#D3D6E3;border-radius:2px}\n')

# ---- Copy -------------------------------------------------------------------------------------------------------------------------------
# Titles and buttons in title case in English, sentence case in Spanish; the wording is the app's unless a copy rule of the master asks
# otherwise (the changes are listed in the record). The Spanish is a draft: the app's own Spanish was not captured.
# The notice's words are History's, word for word (the build checks it); nBank is what the operation is called in it.
STR_EN = ("back: 'Back', bar: 'Bank Withdrawal', addAccount: 'Add Account', myAccounts: 'My Bank Accounts', start: 'Start Bank Withdrawal',\n"
          "    recent: 'Recent Withdrawals', viewAll: 'View All', noRecent: 'No recent withdrawals.', pending: 'Pending', approved: 'Approved', cancelled: 'Cancelled',\n"
          "    chooseTitle: 'Choose Your Account', savings: 'Savings', avail: 'Available:', withdrawTo: 'Withdraw to', amount: 'Withdrawal amount',\n"
          "    infoTitle: 'Information', info: 'To withdraw Bitcoin, convert it to dollars first.', review: 'Review Withdrawal', cont: 'Continue',\n"
          "    pinIntro: 'Enter your PIN to withdraw {a} to {b}.',\n"
          "    doneTitle: 'Request Received', doneBody: 'Chivo received the withdrawal request. This does not confirm credit to your bank. Check your history for its status.',\n"
          "    importantTitle: 'Important Information', important1: 'If the money has not reached your bank account within 24 hours, this may be due to an incorrect account number or rejection by the receiving bank.',\n"
          "    important2: 'If the receiving bank rejects the withdrawal, Chivo will return the funds to your wallet within 36 hours after identifying the rejection.',\n"
          "    viewHistory: 'View History', backHome: 'Back to Home',\n"
          "    nTitle: 'Review Previous Operation', nBank: 'Bank withdrawal', nBody: 'The service received the request. Check your history for its final status.', nCheck: 'I checked history or contacted support.', nDismiss: 'Dismiss This Notice', nFoot: 'Dismissing this notice does not confirm or cancel the operation.'")
STR_ES = ("back: 'Atrás', bar: 'Retiro bancario', addAccount: 'Agregar cuenta', myAccounts: 'Mis cuentas bancarias', start: 'Iniciar retiro bancario',\n"
          "    recent: 'Retiros recientes', viewAll: 'Ver todos', noRecent: 'No hay retiros recientes.', pending: 'Pendiente', approved: 'Aprobada', cancelled: 'Cancelada',\n"
          "    chooseTitle: 'Elige tu cuenta', savings: 'Ahorros', avail: 'Disponible:', withdrawTo: 'Retirar a', amount: 'Monto del retiro',\n"
          "    infoTitle: 'Información', info: 'Para retirar Bitcoin, primero conviértelo a dólares.', review: 'Revisar retiro', cont: 'Continuar',\n"
          "    pinIntro: 'Ingresa tu PIN para retirar {a} a {b}.',\n"
          "    doneTitle: 'Solicitud recibida', doneBody: 'Chivo recibió la solicitud de retiro. Esto no confirma el abono en tu banco. Revisa tu historial para ver su estado.',\n"
          "    importantTitle: 'Información importante', important1: 'Si el dinero no ha llegado a tu cuenta bancaria en 24 horas, puede deberse a un número de cuenta incorrecto o a un rechazo del banco receptor.',\n"
          "    important2: 'Si el banco receptor rechaza el retiro, Chivo devolverá los fondos a tu billetera dentro de las 36 horas siguientes a la identificación del rechazo.',\n"
          "    viewHistory: 'Ver historial', backHome: 'Volver a Inicio',\n"
          "    nTitle: 'Revisa la operación anterior', nBank: 'Retiro bancario', nBody: 'El servicio recibió la solicitud. Revisa tu historial para ver su estado final.', nCheck: 'Revisé el historial o contacté a soporte.', nDismiss: 'Descartar este aviso', nFoot: 'Descartar este aviso no confirma ni cancela la operación.'")
# What History's copy table gains: the name of a bank withdrawal in the notice.
HISTORY_STR_EN = "nBank: 'Bank withdrawal', "
HISTORY_STR_ES = "nBank: 'Retiro bancario', "


def _panel(flag, page, body, more='', attrs=''):
    return ('<sc-if value="{{%s}}" hint-placeholder-val="{{ %s }}">\n<div data-pk-page="%s"%s style="%s%s">\n%s\n</div>\n</sc-if>'
            % (flag, 'true' if page == 'start' else 'false', page, attrs, PANEL, more, body))


def template(success):
    """The board's markup. success: the master's check mark (PIN reset done)."""
    L = []
    L.append('<!-- POST-KYC DRAFT (post-KYC build 29, Dec 31, 2026): Bank Withdrawal, from the row of More Information to Request Received. Drawn in the 4.0 patterns from the app\'s captures\n'
             '     of Dec 30 (Miro board "SCREENSHOTS - POST KYC - IN APP FLOWS", section TAB 3 PROFILE, Start bank withdrawal). First drafts: Jeff has not reviewed them. Built by pk/bank_board.py.\n'
             '     The page pin is the master\'s PIN screen (PinEnter, purpose withdraw). The banks, the account numbers and the amounts are made up. -->')
    L.append('<div data-lang="{{lang}}" style="width: var(--fw, 390px); height: var(--fh, 844px); position: relative; overflow: hidden; font-family: \'Articulat CF\', system-ui, sans-serif; background: #EAECF5; color: {{navy}}">')
    L.append('')
    L.append('<!-- The bar: the name of the flow, on every page (the app names one page "Choose your account" in its bar; here that is the page\'s heading). Request Received has no way back,\n'
             '     so no arrow. Not drawn under the PIN screen, which has its own bar. -->')
    L.append('<sc-if value="{{hasBar}}" hint-placeholder-val="{{ true }}">')
    L.append('<div style="position: absolute; top: 0; left: 0; right: 0; height: 125px; background: {{navy}}">')
    L.append('<div style="position: relative; display: flex; align-items: center; gap: 12px; padding: 51px 20px 0">')
    L.append('<sc-if value="{{hasBack}}" hint-placeholder-val="{{ true }}">')
    L.append('<button type="button" aria-label="{{t.back}}" onClick="{{goBack}}" style="width: 45px; height: 45px; flex: none; border-radius: 12px; border: 0; background: rgba(255,255,255,0.12); box-shadow: 0 1px 1px rgba(27,39,87,0.25); display: flex; align-items: center; justify-content: center; cursor: pointer; padding: 0">' + BACK + '</button>')
    L.append('</sc-if>')
    L.append('<h1 style="flex: 1; margin: 0; padding-right: {{titlePad}}; text-align: center; color: #FFFFFF; font-size: 20px; line-height: 44px; font-weight: 400; letter-spacing: 0.01em; white-space: nowrap">{{t.bar}}</h1>')
    L.append('</div>\n</div>')
    L.append('</sc-if>')
    L.append('')
    # ---- page '': Bank Withdrawal
    L.append('<!-- ===== Bank Withdrawal: three rows of a menu, as More Information has them, and Recent Withdrawals under them. The panel scrolls when the notice stands on top. ===== -->')
    L.append(_panel('pgStart', 'start', '\n'.join([
        '<!-- The notice of the app after a bank withdrawal: Review Previous Operation, as on History (pk/history_board.py), in the light box of things that are not tappable; the box and the\n'
        '     button are the master\'s. It stands on top until it is dismissed, and it can only be dismissed once the box is ticked. View History, a button in the app, is a link here: the\n'
        '     notice\'s button is Dismiss This Notice. -->',
        '<sc-if value="{{noticeOn}}" hint-placeholder-val="{{ false }}">',
        '<section aria-labelledby="pkBankNoticeTitle" data-pk-notice="1" style="flex: none; margin-bottom: 20px; border-radius: 12px; background: #EAECF5; padding: 16px; display: flex; flex-direction: column">',
        '<h2 id="pkBankNoticeTitle" style="margin: 0; font-size: 16px; line-height: 20px; font-weight: 600">{{t.nTitle}}</h2>',
        '<p style="margin: 6px 0 0; font-size: 14px; line-height: 18px"><span data-pk-notice-what="1" style="display: block; font-weight: 600">{{noticeWhat}}</span><span style="display: block">{{noticeWhen}}</span></p>',
        '<p style="margin: 8px 0 0; font-size: 14px; line-height: 18px; color: ' + GREY + '">{{t.nBody}}</p>',
        '<button type="button" onClick="{{nHistory}}" data-pk-notice-history="1" style="%s">{{t.viewHistory}}</button>' % LINK.replace('align-self: center; height: 44px; margin: 8px 0 -8px; padding: 0 14px;', 'align-self: flex-start; height: 44px; margin: 0; padding: 0;'),
        '<label for="pkBankNoticeCheck" style="display: flex; align-items: center; gap: 12px; min-height: 44px; cursor: pointer"><input id="pkBankNoticeCheck" type="checkbox" checked="{{nChecked}}" onChange="{{nCheck}}" data-pk-notice-check="1" style="flex: none; margin: 0">'
        '<span style="font-size: 15px; line-height: 20px">{{t.nCheck}}</span></label>',
        '<button type="button" disabled="{{nOff}}" onClick="{{nDismiss}}" data-pk-notice-dismiss="1" style="%s; margin-top: 10px; border-color: {{nEdge}}; color: {{nInk}}; cursor: {{nCursor}}">{{t.nDismiss}}</button>' % WHITE,
        '<p style="margin: 8px 0 0; font-size: 13px; line-height: 16px; color: ' + GREY + '">{{t.nFoot}}</p>',
        '</section>',
        '</sc-if>',
        '<!-- The three rows, in the app\'s order. Add Account and My Bank Accounts were not captured, so they do nothing here. -->',
        PP.lrows([('plus', 'addAccount'), ('bank', 'myAccounts'), ('up', 'start', 'startTap')], CHEV, close=True),
        '<!-- Recent Withdrawals: the heading with View All beside it, as Transactions has it on Home. What View All opens was not captured, so it does nothing here. -->',
        '<div style="flex: none; margin-top: 28px; min-height: 44px; display: flex; align-items: center; gap: 12px">',
        '<h2 style="flex: 1; min-width: 0; margin: 0; font-size: 24px; line-height: 28px; font-weight: 600">{{t.recent}}</h2>',
        '<button type="button" data-pk-viewall="1" style="%s">{{t.viewAll}}</button>' % VIEWALL,
        '</div>',
        '<!-- A withdrawal: the amount and the status. Not tappable (what a tap opens was not captured), so the rows stand in the light box. The status carries its dot: an empty ring\n'
        '     for Pending and a green dot for Approved, as an opened transaction has them, and a grey dot for Cancelled. -->',
        '<sc-if value="{{hasRecent}}" hint-placeholder-val="{{ true }}">',
        '<ul data-pk-recent="1" style="flex: none; margin: 6px 0 0; padding: 2px 16px; list-style: none; border-radius: 12px; background: #EAECF5">',
        '<sc-for list="{{recent}}" as="r" hint-placeholder-count="4">',
        '<li style="display: flex; align-items: center; justify-content: space-between; gap: 16px; padding: 14px 0; border-top: {{r.line}}"><span style="font-size: 16px; line-height: 20px; font-weight: 600">{{r.amount}}</span>'
        '<span data-pk-status="{{r.st}}" style="display: flex; align-items: center; gap: 6px; font-size: 14px; line-height: 18px"><span aria-hidden="true" style="flex: none; width: 8px; height: 8px; box-sizing: border-box; border-radius: 999px; background: {{r.dotFill}}; border: {{r.dotLine}}"></span>{{r.status}}</span></li>',
        '</sc-for>',
        '</ul>',
        '</sc-if>',
        '<sc-if value="{{noRecent}}" hint-placeholder-val="{{ false }}">',
        '<p data-pk-none="1" style="flex: none; margin: 6px 0 0; font-size: 14px; line-height: 18px">{{t.noRecent}}</p>',
        '</sc-if>',
    ]), '; overflow-y: auto', ' data-pk-panel="1"'))
    L.append('')
    # ---- page 'account'
    L.append('<!-- ===== Choose Your Account: the saved bank accounts. An account is the grey row with an icon in a circle, the master\'s row for a choice between a few things; a tap goes on\n'
             '     to the amount. Add Account was not captured, so it does nothing; a second way on a screen whose rows are the way forward, so a link. ===== -->')
    L.append(_panel('pgAccount', 'account', '\n'.join([
        '<h2 id="pkAcctTitle" style="flex: none; margin: 0 0 20px; font-size: 24px; line-height: 28px; font-weight: 600">{{t.chooseTitle}}</h2>',
        '<div role="group" aria-labelledby="pkAcctTitle" style="flex: none; display: flex; flex-direction: column; gap: 16px">',
        '<sc-for list="{{accounts}}" as="a" hint-placeholder-count="2">',
        '<button type="button" onClick="{{a.pick}}" data-pk-acct="{{a.id}}" style="%s">%s' % (PP.ROW, PP.CIRCLE % PP.ico(PP.ICONS['bank']))
        + '<span style="flex: 1; min-width: 0; display: flex; flex-direction: column; gap: 2px; position: relative; top: 1px"><span style="font-size: 16px; line-height: 20px; font-weight: 600">{{a.name}}</span>'
          '<span style="font-size: 14px; line-height: 18px; color: %s">{{a.sub}}</span></span>%s</button>' % (GREY, CHEV),
        '</sc-for>',
        '</div>',
        '<button type="button" data-pk-add-account="1" style="%s">{{t.addAccount}}</button>' % LINK.replace('margin: 8px 0 -8px', 'margin: 12px 0 0'),
    ])))
    L.append('')
    # ---- page 'amount'
    L.append('<!-- ===== The amount: the balance that can be withdrawn; the account, in the master\'s list with a label (the app\'s card carries a small arrow that opens a list); the amount, which\n'
             '     is typed, in the master\'s field with the dollar sign inside; the note about Bitcoin, in the light box. Review Withdrawal is the main button. ===== -->')
    L.append(_panel('pgAmount', 'amount', '\n'.join([
        '<p data-pk-avail="1" style="flex: none; margin: 0; text-align: center; font-size: 14px; line-height: 18px">{{t.avail}}<span style="margin-left: 5px; font-weight: 600">{{availText}}</span></p>',
        '<label for="pkBankAcct" style="%s">{{t.withdrawTo}}</label>' % LABEL,
        '<!-- The saved accounts. The options are written out: a list tag takes nothing but options. -->',
        '<div style="position: relative; flex: none; margin-top: 8px">\n<select id="pkBankAcct" value="{{acctId}}" onChange="{{onAcct}}" data-pk-acct-list="1" style="%s">\n%s\n</select>\n%s\n</div>'
        % (SELECT, '\n'.join('<option value="%s">{{acctOpt%d}}</option>' % (a['id'], i) for i, a in enumerate(ACCOUNTS)), SELECT_CHEV),
        '<label for="pkBankAmt" style="%s">{{t.amount}}</label>' % LABEL,
        '<label for="pkBankAmt" data-pk-amtbox="1" style="%s">' % AMTBOX,
        '<span aria-hidden="true" style="flex: none; font-size: 18px; color: {{amtInk}}">$</span>',
        '<input id="pkBankAmt" type="text" inputMode="decimal" autoComplete="off" aria-label="{{t.amount}}" placeholder="0.00" value="{{amt}}" onChange="{{onAmt}}" data-pk-field="amount" '
        'style="flex: 1; min-width: 0; width: 100%; height: 24px; box-sizing: border-box; border: 0; padding: 0; margin: 0; background: transparent; font-family: inherit; font-size: 18px; color: {{navy}}">',
        '</label>',
        '<div data-pk-info="1" style="flex: none; margin-top: 20px; %s">' % BOX,
        '<h3 style="margin: 0; font-size: 14px; line-height: 18px; font-weight: 600">{{t.infoTitle}}</h3>',
        '<p style="margin: 4px 0 0; font-size: 14px; line-height: 18px; letter-spacing: 0.02em">{{t.info}}</p>',
        '</div>',
        '<div style="flex: 1; min-height: 20px"></div>',
        '<!-- Review Withdrawal is off while the amount is zero. Not captured: an amount above the balance; here it stays off for it. -->',
        '<button type="button" disabled="{{reviewOff}}" onClick="{{reviewNext}}" data-btn="primary" style="%s">{{t.review}}</button>' % GOLD,
    ])))
    L.append('')
    # ---- page 'review'
    L.append('<!-- ===== The review: where the money goes and how much, set as Confirm Send is (pk/send_board.py): the words, the bank, the hidden account number, the amount. Continue goes on to\n'
             '     the PIN: nothing is withdrawn before it. ===== -->')
    L.append(_panel('pgReview', 'review', '\n'.join([
        '<p style="flex: none; margin: 0; text-align: center; font-size: 14px; line-height: 18px">{{t.withdrawTo}}</p>',
        '<p data-pk-bank="1" style="flex: none; margin: 6px 0 0; text-align: center; font-size: 22px; line-height: 28px; font-weight: 600; overflow-wrap: anywhere">{{bankName}}</p>',
        '<p data-pk-masked="1" style="flex: none; margin: 2px 0 0; text-align: center; font-size: 16px; line-height: 20px; font-weight: 500">{{bankMasked}}</p>',
        '<p data-pk-sum="1" style="flex: none; margin: 10px 0 0; text-align: center; font-size: 48px; line-height: 58px; font-weight: 400; letter-spacing: -0.01em; white-space: nowrap">{{sumText}}</p>',
        '<div style="flex: 1; min-height: 20px"></div>',
        '<button type="button" onClick="{{reviewCont}}" data-btn="primary" style="%s">{{t.cont}}</button>' % GOLD,
    ])))
    L.append('')
    # ---- page 'pin'
    L.append('<!-- ===== The PIN: the master\'s PIN screen with one more purpose (PinEnter, purpose withdraw; pk/bank_board.py: pinenter). The withdrawal goes out at the sixth digit, as on every\n'
             '     PIN screen of 4.0; in the app the PIN is on the review screen, with a Withdraw button under the keypad. ===== -->')
    L.append('<sc-if value="{{pgPin}}" hint-placeholder-val="{{ false }}">\n<div data-pk-page="pin" style="position: absolute; left: 0; top: 0; width: var(--fw, 390px); height: var(--fh, 844px); z-index: 6">\n'
             '<dc-import name="PinEnter" lang="{{lang}}" langPill="{{noPill}}" navy="{{navy}}" purpose="withdraw" bar="{{t.bar}}" summary="{{pinSummary}}" next="{{pinNext}}" back="{{pinBack}}" forgot="{{pinForgot}}" hint-size="390px,844px">\n</dc-import>\n</div>\n</sc-if>')
    L.append('')
    # ---- page 'done'
    L.append('<!-- ===== Request Received: as after a send (pk/send_board.py): the master\'s check mark, the heading and the sentences. The app shows no amount and no account here, so none is\n'
             '     drawn. Important Information, the app\'s two paragraphs, stands in the light box of things that are not tappable, set from the left so that it reads easily. ===== -->')
    L.append(_panel('pgDone', 'done', '\n'.join([
        '<div aria-hidden="true" style="width: 84px; height: 84px; flex: none">' + success + '</div>',
        '<h2 style="flex: none; margin: 24px 0 0; font-size: 24px; line-height: 28px; font-weight: 600">{{t.doneTitle}}</h2>',
        '<p style="flex: none; margin: 14px 0 0; font-size: 14px; line-height: 18px; letter-spacing: 0.02em">{{t.doneBody}}</p>',
        '<div data-pk-important="1" style="flex: none; align-self: stretch; margin-top: 20px; text-align: left; %s">' % BOX,
        '<h3 style="margin: 0; font-size: 14px; line-height: 18px; font-weight: 600">{{t.importantTitle}}</h3>',
        '<p style="margin: 6px 0 0; font-size: 14px; line-height: 18px; letter-spacing: 0.02em">{{t.important1}}</p>',
        '<p style="margin: 10px 0 0; font-size: 14px; line-height: 18px; letter-spacing: 0.02em">{{t.important2}}</p>',
        '</div>',
        '<div style="flex: 1; min-height: 20px"></div>',
        '<!-- View History opens Bank Withdrawal again, with the notice on top, as the app does today (finding 26 of the board). -->',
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
         '"page":{"editor":"enum","options":["","account","amount","review","pin","done"],"default":"","section":"Flow"},"notice":{"editor":"enum","options":["","k5"],"default":"","section":"Flow"},'
         '"empty":{"editor":"boolean","default":false,"section":"Flow"},"usd":{"editor":"text","default":"$10.35","section":"Sample data"},'
         '"sent":{"editor":null},"onPage":{"editor":null},"onDone":{"editor":null},"onNotice":{"editor":null},"list":{"editor":null},"history":{"editor":null},"home":{"editor":null},"back":{"editor":null},"changePin":{"editor":null},"report":{"editor":null},'
         '"$preview":{"width":390,"height":844}}')

SCRIPT = r'''// Copy, both languages (the Spanish is a draft: the app's own Spanish was not captured).
var STR = {
  en: { %(str_en)s },
  es: { %(str_es)s }
};
var PAGES = %(pages)s;
// The sample, made up: two saved bank accounts at two banks that do not exist, and three withdrawals older than the sample's history (one of them Cancelled).
var ACCOUNTS = %(accounts)s;
var OLDER = %(older)s;
function pkNum(v) { return parseFloat(String(v == null ? '' : v).replace(/[^0-9.]/g, '')) || 0; }
function usdText(cents) { var p = (cents / 100).toFixed(2).split('.'); return '$' + p[0].replace(/\B(?=(\d{3})+(?!\d))/g, ',') + '.' + p[1]; }
// The amount as typed: digits and one decimal point, two decimals at most, six digits before the point. Typing and pasting both go through this.
function amtClean(v, dec) { v = String(v == null ? '' : v).replace(/[^0-9.]/g, ''); var i = v.indexOf('.'); if (i >= 0) v = v.slice(0, i + 1) + v.slice(i + 1).replace(/\./g, '').slice(0, dec); var p = v.split('.'); p[0] = p[0].replace(/^0+(?=\d)/, '').slice(0, 6); if (p.length > 1 && p[0] === '') p[0] = '0'; return p.length > 1 ? p[0] + '.' + p[1] : p[0]; }
// An account number where it is shown: hidden but for its last four digits, which a no-break space keeps on the line of the dots. The opened withdrawal shows it whole, as the app does.
function pkMask(n) { n = String(n || ''); return '••••\u00A0' + n.slice(-4); }
%(shared)sclass Component extends DCLogic {
  // Bank Withdrawal (post-KYC build %(build)d). In the flow the flow player holds the page (props page, onPage), so that JUMP, SCREEN NAME and the back arrow agree, and it holds what the
  // session made (prop sent) and the notice (props notice, onNotice); opened on its own, the board holds them (pg, mine, mineNotice). What belongs to one withdrawal is the board's own:
  // acct, the bank account that was chosen; amt, the amount as typed. ticked: the box of the notice.
  constructor(props) { super(props); this.state = { acct: ACCOUNTS[0].id, amt: '', ticked: false, mine: [] }; this.lastReport = ''; }
  held() { return typeof this.props.onPage === 'function'; }
  pg() { var s = this.state || {}; var p = this.held() ? (this.props.page || '') : (s.pg != null ? s.pg : (this.props.page || '')); return PAGES.indexOf(p) >= 0 ? p : ''; }
  go(p) { if (this.held()) this.props.onPage(p); else this.setState({ pg: p }); }
  // What was made in this session, newest first: the flow player's list or, on its own, the board's.
  sent() { return this.held() ? (this.props.sent || []) : ((this.state && this.state.mine) || []); }
  acct() { var s = this.state || {}; for (var i = 0; i < ACCOUNTS.length; i++) if (ACCOUNTS[i].id === s.acct) return ACCOUNTS[i]; return ACCOUNTS[0]; }
  // The amount in cents, with the dollar balance. A page after the amount that is opened without one (JUMP) shows $2.00.
  sums() {
    var s = this.state || {}, p = this.pg(), mine = this.sent(), raw = s.amt || ((p === '' || p === 'account' || p === 'amount') ? '' : '2'), cents = Math.round((parseFloat(raw) || 0) * 100);
    var availC = Math.round(pkNum((!this.held() && mine.length) ? mine[0].after : (this.props.usd || '$10.35')) * 100);
    return { cents: cents, availC: availC, ok: cents > 0 && cents <= availC };
  }
  // The transaction this withdrawal makes, in the shape of the sample transactions (pk/history_board.py), as the app lists a bank withdrawal: a Withdrawal in dollars that is Pending,
  // with the bank and the account. after: the dollar balance afterwards, lower at once, as the capture's Balance afterwards has it. Dated the sample's day, a minute after the one before.
  make() {
    var m = this.sums(), a = this.acct(), n = this.sent().length + 1, min = 4 + n;
    return { id: 's' + n, day: [2026, 10, 26], t: [16 + Math.floor(min / 60), min %% 60], kind: 'withdrawal', cur: 'usd', amt: (m.cents / 100).toFixed(2), st: 'pending', after: (Math.max(0, m.availC - m.cents) / 100).toFixed(2),
      txid: String(700000110 + n), ref: String(20000110 + n), bank: { code: a.code, name: a.name, account: a.account } };
  }
  withdrawNow() {
    var tx = this.make();
    if (this.held()) { if (typeof this.props.onDone === 'function') this.props.onDone(tx); }
    else this.setState({ mine: [tx].concat((this.state && this.state.mine) || []), mineNotice: tx.id, noticeGone: '' });
    this.go('done');
  }
  // Recent Withdrawals: the bank withdrawals of this session and of the sample, newest first, then the three older ones. With prop empty, an account that has made none, only this session's.
  recent() {
    var sent = this.sent(), all = this.props.empty ? sent : pkAll(sent);
    return all.filter(function (x) { return x.kind === 'withdrawal' && x.bank; }).map(function (x) { return { amt: x.amt, st: x.st }; }).concat(this.props.empty ? [] : OLDER);
  }
  // The notice: the bank withdrawal it is about, of this session or of the sample. On its own the board keeps the notice and its dismissal itself.
  noticeId() { var s = this.state || {}; return this.held() ? (this.props.notice || '') : (s.mineNotice || this.props.notice || ''); }
  noticeTx() { var s = this.state || {}, id = this.noticeId(); if (!id || s.noticeGone === id) return null; var x = pkFind(pkAll(this.sent()), id); return (x && x.kind === 'withdrawal' && x.bank) ? x : null; }
  back() {
    var p = this.pg();
    if (p === 'account') return this.go(''); if (p === 'amount') return this.go('account'); if (p === 'review') return this.go('amount'); if (p === 'pin') return this.go('review');
    if (p === '' && typeof this.props.back === 'function') this.props.back();
  }
  componentDidMount() { this.report(); }
  componentDidUpdate() { this.report(); }
  report() {
    if (typeof this.props.report !== 'function') return;
    var es = ((this.state && this.state.langOverride) || this.props.lang || 'en') === 'es';
    var L = function (a, b) { return es ? b : a; };
    var p = this.pg(), rows;
    var draft = L('POST-KYC DRAFT (post-KYC build %(build)d): a first draft that Jeff has not reviewed. Drawn in the 4.0 patterns from the app’s captures of Dec 30 (the Miro board “SCREENSHOTS - POST KYC - IN APP FLOWS”, section TAB 3 PROFILE, Start bank withdrawal)', 'BORRADOR POST-KYC (compilación post-KYC %(build)d): un primer borrador que Jeff no ha revisado. Dibujado en los patrones 4.0 a partir de las capturas de la app del 30 de diciembre (el tablero de Miro “SCREENSHOTS - POST KYC - IN APP FLOWS”, sección TAB 3 PROFILE, Start bank withdrawal)');
    if (p === '') rows = [
      { k: L('Screen', 'Pantalla'), v: L('Bank Withdrawal', 'Retiro bancario') + ' · Bank.dc.html' + (this.props.empty ? L(' (no recent withdrawals)', ' (sin retiros recientes)') : '') + (this.noticeTx() ? L(' (with the notice Review Previous Operation)', ' (con el aviso Revisa la operación anterior)') : '') },
      { k: L('Draft', 'Borrador'), v: draft + L(': Bank withdrawal, with recent withdrawals and with none, and Review previous operation\nClaude’s calls, not decided: the three rows are the rows of a menu, as on More Information: a line icon, the label, a chevron (the app: three centred lines, no icons)\nA recent withdrawal reads “$5.00” (the app: “5.00 USD”) and stands in the light box of things that are not tappable, with its status at the right: an empty ring for Pending and a green dot for Approved, as an opened transaction has them, and a grey dot for Cancelled (the app: one white card for each, the status in small grey letters after the amount)\nRecent Withdrawals is set as Transactions is on Home, the heading with the underlined link View All beside it\nThe notice is the one of History: the light box, the master’s check box and white button. Its operation reads “Bank withdrawal · $2.00”, with the date as the details write it (the app: “Bank withdrawal · 2.00 USD”, and the date in figures with the time to the second). View History is a link in it, because Dismiss This Notice is its button (the app: two buttons)',
        ': Bank withdrawal, con retiros recientes y sin ellos, y Review previous operation\nDecisiones de Claude, sin decidir: las tres filas son las filas de un menú, como en Más información: un ícono de línea, la etiqueta, una flecha (la app: tres líneas centradas, sin íconos)\nUn retiro reciente dice “$5.00” (la app: “5.00 USD”) y va en el recuadro claro de las cosas que no se tocan, con su estado a la derecha: un anillo vacío para Pendiente y un punto verde para Aprobada, como los tiene una transacción abierta, y un punto gris para Cancelada (la app: una tarjeta blanca para cada uno, el estado en letras grises pequeñas después del monto)\nRetiros recientes se dibuja como Transacciones en Inicio, el encabezado con el enlace subrayado Ver todos al lado\nEl aviso es el de Historial: el recuadro claro, la casilla y el botón blanco del maestro. Su operación dice “Retiro bancario · $2.00”, con la fecha como la escriben los detalles (la app: “Bank withdrawal · 2.00 USD”, y la fecha en cifras con la hora al segundo). Ver historial es un enlace en él, porque Descartar este aviso es su botón (la app: dos botones)') },
      { k: L('Rule', 'Regla'), v: L('More Information → Bank Withdrawal opens this screen\nStart Bank Withdrawal opens Choose Your Account\nRecent Withdrawals lists the bank withdrawals of the account, newest first: the amount and the status, Pending, Approved or Cancelled. With none it reads “No recent withdrawals.”\nAfter a bank withdrawal the notice Review Previous Operation stands on top of this screen: what the operation was, when, and that History has its final status. It stays, on every visit, until it is dismissed, and it can be dismissed only once the box “I checked history or contacted support.” is ticked. Dismissing it does not confirm or cancel the operation',
        'Más información → Retiro bancario abre esta pantalla\nIniciar retiro bancario abre Elige tu cuenta\nRetiros recientes lista los retiros bancarios de la cuenta, del más reciente al más antiguo: el monto y el estado, Pendiente, Aprobada o Cancelada. Sin ninguno dice “No hay retiros recientes.”\nDespués de un retiro bancario el aviso Revisa la operación anterior queda arriba de esta pantalla: qué fue la operación, cuándo, y que Historial tiene su estado final. Se queda, en cada visita, hasta que se descarta, y solo se puede descartar una vez marcada la casilla “Revisé el historial o contacté a soporte.”. Descartarlo no confirma ni cancela la operación') },
      { k: L('Opens from', 'Se abre desde'), v: L('Profile → More Information → Bank Withdrawal · Profile.dc.html (page more)\nRequest Received, at the end of a bank withdrawal → View History (page done)', 'Perfil → Más información → Retiro bancario · Profile.dc.html (página more)\nSolicitud recibida, al final de un retiro bancario → Ver historial (página done)') },
      { k: L('Not captured', 'Sin capturas'), v: L('Add Account, My Bank Accounts and View All, so they do nothing here\nWhat a tap on a recent withdrawal opens: here a row is not tappable\nHow many withdrawals the list holds before View All: here all of them\nWhere the notice’s View History leads: here History, by its name\nWhether History also carries this notice after a bank withdrawal: here it does, as after a send. Whether this screen carries the notice of a send or of a conversion: here it does not',
        'Agregar cuenta, Mis cuentas bancarias y Ver todos, así que aquí no hacen nada\nQué abre un toque en un retiro reciente: aquí una fila no se toca\nCuántos retiros tiene la lista antes de Ver todos: aquí todos\nAdónde lleva Ver historial en el aviso: aquí a Historial, por su nombre\nSi Historial también lleva este aviso después de un retiro bancario: aquí sí, como después de un envío. Si esta pantalla lleva el aviso de un envío o de una conversión: aquí no') },
      { k: 'Demo', v: L('Recent Withdrawals: the pending withdrawal of the sample’s History ($5.00, October 24) and three older ones from before that history begins, one of them Cancelled; the amounts are made up. A withdrawal made in this session stands on top, Pending\nJUMP M23 shows the screen with the notice for the sample withdrawal, and JUMP M24 the screen of an account with no withdrawals', 'Retiros recientes: el retiro pendiente del Historial de la muestra ($5.00, 24 de octubre) y tres anteriores, de antes de que empiece ese historial, uno de ellos Cancelada; los montos son inventados. Un retiro hecho en esta sesión queda arriba, Pendiente\nIR A M23 muestra la pantalla con el aviso para el retiro de ejemplo, e IR A M24 la pantalla de una cuenta sin retiros') },
      { k: L('Back', 'Atrás'), v: L('Back → More Information · Profile.dc.html (page more)', 'Atrás → Más información · Profile.dc.html (página more)') },
      { k: L('Next', 'Siguiente'), v: L('Start Bank Withdrawal → Choose Your Account (page account)\nThe notice’s View History → History · History.dc.html\nAdd Account, My Bank Accounts, View All → nothing happens (row Not captured)', 'Iniciar retiro bancario → Elige tu cuenta (página account)\nVer historial en el aviso → Historial · History.dc.html\nAgregar cuenta, Mis cuentas bancarias, Ver todos → no pasa nada (fila Sin capturas)') }
    ];
    else if (p === 'account') rows = [
      { k: L('Screen', 'Pantalla'), v: L('Bank Withdrawal: Choose Your Account', 'Retiro bancario: Elige tu cuenta') + ' · Bank.dc.html (' + L('page account', 'página account') + ')' },
      { k: L('Draft', 'Borrador'), v: draft + L(': Choose your account\nClaude’s calls, not decided: the bar keeps the name of the flow and the heading names the step, as on the master’s screens (the app: “Choose your account” in the bar)\nA bank account is the grey row with an icon in a circle, the master’s row for a choice between a few things, with a chevron because a tap goes on (the app: a white card)\nThe account number is hidden but for its last four digits and reads “•••• 2345” on every screen (the app: small dots here and large dots on the next screens, with no space), and the kind of account reads Savings (the English app writes it in Spanish, “Ahorros”)\nAdd Account is a link: a second way, on a screen whose rows are the way forward (the app: the dark main button)',
        ': Choose your account\nDecisiones de Claude, sin decidir: la barra conserva el nombre del flujo y el encabezado nombra el paso, como en las pantallas del maestro (la app: “Choose your account” en la barra)\nUna cuenta bancaria es la fila gris con un ícono en un círculo, la fila del maestro para elegir entre pocas cosas, con una flecha porque un toque sigue adelante (la app: una tarjeta blanca)\nEl número de cuenta se oculta salvo sus últimos cuatro dígitos y dice “•••• 2345” en todas las pantallas (la app: puntos pequeños aquí y puntos grandes en las pantallas siguientes, sin espacio), y el tipo de cuenta dice Ahorros (la app en inglés también lo escribe en español, “Ahorros”)\nAgregar cuenta es un enlace: un segundo camino, en una pantalla cuyas filas son el camino principal (la app: el botón principal oscuro)') },
      { k: L('Rule', 'Regla'), v: L('The saved bank accounts, each with the bank’s name, the last four digits of the account number and the kind of account\nA tap on an account chooses it and opens the amount', 'Las cuentas bancarias guardadas, cada una con el nombre del banco, los últimos cuatro dígitos del número de cuenta y el tipo de cuenta\nUn toque en una cuenta la elige y abre el monto') },
      { k: L('Not captured', 'Sin capturas'), v: L('Add Account, so it does nothing here\nThe screen with no saved account\nA kind of account other than savings', 'Agregar cuenta, así que aquí no hace nada\nLa pantalla sin ninguna cuenta guardada\nUn tipo de cuenta distinto de ahorros') },
      { k: 'Demo', v: L('Two sample accounts at two banks that do not exist; the account numbers are made up. The first is the account of the sample’s pending withdrawal', 'Dos cuentas de ejemplo en dos bancos que no existen; los números de cuenta son inventados. La primera es la cuenta del retiro pendiente de la muestra') },
      { k: L('Back', 'Atrás'), v: L('Back → Bank Withdrawal, the first screen', 'Atrás → Retiro bancario, la primera pantalla') },
      { k: L('Next', 'Siguiente'), v: L('An account → the amount (page amount)\nAdd Account → nothing happens (row Not captured)', 'Una cuenta → el monto (página amount)\nAgregar cuenta → no pasa nada (fila Sin capturas)') }
    ];
    else if (p === 'amount') rows = [
      { k: L('Screen', 'Pantalla'), v: L('Bank Withdrawal: the amount', 'Retiro bancario: el monto') + ' · Bank.dc.html (' + L('page amount', 'página amount') + ')' },
      { k: L('Draft', 'Borrador'), v: draft + L(': Bank withdrawal, the amount empty and typed\nClaude’s calls, not decided: the account is the master’s list with a label, Withdraw to, because the app’s card carries a small arrow, the sign of a list (the app: a white card with the bank, the hidden number and the arrow)\nThe amount is the master’s field with the dollar sign inside and its name above it (the app: a white field whose placeholder is “Withdrawal amount”)\nThe balance reads “Available: $10.35”, as on Send and on Convert (the app: “Available” over the amount with “USD” after it)\nInformation is the light box of things that are not tappable, with its heading, set from the left as the form is (the app: a white box with a dark outline, centred)',
        ': Bank withdrawal, el monto vacío y escrito\nDecisiones de Claude, sin decidir: la cuenta es la lista del maestro con una etiqueta, Retirar a, porque la tarjeta de la app lleva una flecha pequeña, la señal de una lista (la app: una tarjeta blanca con el banco, el número oculto y la flecha)\nEl monto es el campo del maestro con el signo de dólar dentro y su nombre arriba (la app: un campo blanco cuyo texto de ejemplo es “Withdrawal amount”)\nEl saldo dice “Disponible: $10.35”, como en Enviar y en Convertir (la app: “Available” sobre el monto con “USD” después)\nInformación es el recuadro claro de las cosas que no se tocan, con su encabezado, alineado a la izquierda como el formulario (la app: un recuadro blanco con borde oscuro, centrado)') },
      { k: L('Rule', 'Regla'), v: L('What can be withdrawn is the dollar balance. Bitcoin is converted to dollars first, on the Convert tab: the box says so\nWithdraw to is the account that was chosen; the list changes it\nThe amount is typed, in dollars: digits and one decimal point, two decimals at most\nReview Withdrawal is off while the amount is zero', 'Lo que se puede retirar es el saldo en dólares. El Bitcoin se convierte primero a dólares, en la pestaña Convertir: el recuadro lo dice\nRetirar a es la cuenta que se eligió; la lista la cambia\nEl monto se escribe, en dólares: dígitos y un punto decimal, dos decimales como máximo\nRevisar retiro está apagado mientras el monto es cero') },
      { k: L('Not captured', 'Sin capturas'), v: L('What the small arrow on the app’s account card opens: here the list of the saved accounts\nAn amount above the balance, a smallest or a largest amount, a fee, and every error. Here Review Withdrawal stays off above the balance, so the sample balance cannot fall below zero\nWhether a tap on the amount opens the phone’s keyboard or a keypad of the app: it is drawn as a field, so the phone’s number keyboard opens\nThe app shows no fee and no arrival time before the withdrawal is confirmed. That is finding 24 of the board (Med), and Jeff’s to decide: nothing is added here',
        'Qué abre la flecha pequeña de la tarjeta de cuenta de la app: aquí la lista de las cuentas guardadas\nUn monto mayor que el saldo, un monto mínimo o máximo, una comisión, y todo error. Aquí Revisar retiro sigue apagado por encima del saldo, así que el saldo de ejemplo no puede bajar de cero\nSi un toque en el monto abre el teclado del teléfono o un teclado de la app: se dibuja como un campo, así que se abre el teclado numérico del teléfono\nLa app no muestra comisión ni tiempo de llegada antes de confirmar el retiro. Es el hallazgo 24 del tablero (medio), y le toca decidir a Jeff: aquí no se agrega nada') },
      { k: 'Demo', v: L('The balance is Home’s, after whatever was sent, converted or withdrawn since the prototype was loaded', 'El saldo es el de Inicio, después de lo que se haya enviado, convertido o retirado desde que se cargó el prototipo') },
      { k: L('Back', 'Atrás'), v: L('Back → Choose Your Account (page account)', 'Atrás → Elige tu cuenta (página account)') },
      { k: L('Next', 'Siguiente'), v: L('Review Withdrawal → the review (page review)', 'Revisar retiro → la revisión (página review)') }
    ];
    else if (p === 'review') rows = [
      { k: L('Screen', 'Pantalla'), v: L('Bank Withdrawal: the review', 'Retiro bancario: la revisión') + ' · Bank.dc.html (' + L('page review', 'página review') + ')' },
      { k: L('Draft', 'Borrador'), v: draft + L(': Bank withdrawal, the review\nClaude’s calls, not decided: the screen is set as Confirm Send is: the words, the bank, the hidden account number, then the amount, which reads “$2.00” (the app: the same order, and “$2.00 USD”)',
        ': Bank withdrawal, la revisión\nDecisiones de Claude, sin decidir: la pantalla se dibuja como Confirmar envío: las palabras, el banco, el número de cuenta oculto, luego el monto, que dice “$2.00” (la app: el mismo orden, y “$2.00 USD”)') },
      { k: L('Rule', 'Regla'), v: L('Where the money goes and how much, before the PIN\nContinue goes on to the PIN. Nothing is withdrawn before the PIN', 'Adónde va el dinero y cuánto, antes del PIN\nContinuar sigue al PIN. Nada se retira antes del PIN') },
      { k: L('Not captured', 'Sin capturas'), v: L('A fee and an arrival time: the app shows neither here (finding 24 of the board)', 'Una comisión y un tiempo de llegada: la app no muestra ninguno aquí (hallazgo 24 del tablero)') },
      { k: 'Demo', v: L('Opened by JUMP, the screen shows $2.00 withdrawn to the first sample account', 'Abierta con IR A, la pantalla muestra $2.00 retirados a la primera cuenta de ejemplo') },
      { k: L('Back', 'Atrás'), v: L('Back → the amount, as it was (page amount)', 'Atrás → el monto, como estaba (página amount)') },
      { k: L('Next', 'Siguiente'), v: L('Continue → Enter Your PIN · PinEnter.dc.html (purpose withdraw)', 'Continuar → Ingresa tu PIN · PinEnter.dc.html (propósito withdraw)') }
    ];
    else if (p === 'pin') rows = [
      { k: L('Screen', 'Pantalla'), v: L('Bank Withdrawal: Enter Your PIN', 'Retiro bancario: Ingresa tu PIN') + ' · PinEnter.dc.html (' + L('purpose withdraw', 'propósito withdraw') + '), ' + L('over', 'sobre') + ' Bank.dc.html (' + L('page pin', 'página pin') + ')' },
      { k: L('Draft', 'Borrador'), v: draft + L(': Enter your PIN\nThe master’s PIN screen, with one more purpose\nClaude’s calls, not decided: the withdrawal goes out when the sixth digit is entered, as on every PIN screen of 4.0 and as a send does. In the app the PIN is on the review screen, under the bank and the amount, with a Withdraw button under the keypad, and the withdrawal goes out when that button is tapped (finding 26 of the board)\nUnder the heading the screen says what the PIN is for, in a sentence, “Enter your PIN to withdraw $2.00 to Banco Ejemplo, S.A. •••• 2345.” (the app: the bank, the hidden number and the amount, then “Enter your PIN to authorise this withdrawal”)\nForgot Your PIN? is on the screen, as on every PIN screen of 4.0, and opens the PIN reset at its identity check (the app’s screen has no such link)',
        ': Enter your PIN\nLa pantalla del PIN del maestro, con un propósito más\nDecisiones de Claude, sin decidir: el retiro sale al ingresar el sexto dígito, como en toda pantalla de PIN de 4.0 y como sale un envío. En la app el PIN está en la pantalla de revisión, bajo el banco y el monto, con un botón Withdraw bajo el teclado, y el retiro sale cuando se toca ese botón (hallazgo 26 del tablero)\nBajo el encabezado la pantalla dice para qué es el PIN, en una oración, “Ingresa tu PIN para retirar $2.00 a Banco Ejemplo, S.A. •••• 2345.” (la app: el banco, el número oculto y el monto, luego “Enter your PIN to authorise this withdrawal”)\n¿Olvidaste tu PIN? está en la pantalla, como en toda pantalla de PIN de 4.0, y abre el restablecimiento de PIN en su verificación de identidad (la pantalla de la app no tiene ese enlace)') },
      { k: L('Rule', 'Regla'), v: L('The PIN is asked for every bank withdrawal\nThe withdrawal goes out when the sixth digit is entered: there is no button\nA wrong PIN, the count of wrong PINs and the lock are the PIN screen’s own: 5 wrong PINs lock the PIN, and the reset is then the only way on', 'El PIN se pide en cada retiro bancario\nEl retiro sale al ingresar el sexto dígito: no hay botón\nUn PIN incorrecto, el conteo de PIN incorrectos y el bloqueo son los de la pantalla del PIN: 5 PIN incorrectos bloquean el PIN, y el restablecimiento es entonces el único camino') },
      { k: L('Not captured', 'Sin capturas'), v: L('A wrong PIN on this screen, and what the app shows while the withdrawal is on its way', 'Un PIN incorrecto en esta pantalla, y qué muestra la app mientras el retiro está en camino') },
      { k: 'Demo', v: L('000000 is the wrong PIN; any other 6 digits pass', '000000 es el PIN incorrecto; cualquier otro de 6 dígitos pasa') },
      { k: L('Back', 'Atrás'), v: L('Back → the review (page review)', 'Atrás → la revisión (página review)') },
      { k: L('Next', 'Siguiente'), v: L('The sixth digit → Request Received (page done)\nForgot Your PIN? → the PIN reset, at its identity check · PhoneChange.dc.html', 'El sexto dígito → Solicitud recibida (página done)\n¿Olvidaste tu PIN? → el restablecimiento de PIN, en su verificación de identidad · PhoneChange.dc.html') }
    ];
    else rows = [
      { k: L('Screen', 'Pantalla'), v: L('Bank Withdrawal: Request Received', 'Retiro bancario: Solicitud recibida') + ' · Bank.dc.html (' + L('page done', 'página done') + ')' },
      { k: L('Draft', 'Borrador'), v: draft + L(': Request received\nClaude’s calls, not decided: the screen is the Request Received of a send: the master’s check mark, the heading, the sentences (the app: the check mark in the header and no heading)\nImportant Information is the light box of things that are not tappable, with its heading and its two paragraphs, set from the left so that they read easily (the app: centred text under a bold heading)\nView History is the gold button and Back to Home the link (the app: two buttons)',
        ': Request received\nDecisiones de Claude, sin decidir: la pantalla es la Solicitud recibida de un envío: la marca de verificación del maestro, el encabezado, las oraciones (la app: la marca de verificación en el encabezado y ningún título)\nInformación importante es el recuadro claro de las cosas que no se tocan, con su encabezado y sus dos párrafos, alineados a la izquierda para que se lean con facilidad (la app: texto centrado bajo un encabezado en negrita)\nVer historial es el botón dorado y Volver a Inicio el enlace (la app: dos botones)') },
      { k: L('Rule', 'Regla'), v: L('The request was handed over. The screen does not say that the money reached the bank: the sentences send the person to History for the status\nImportant Information says what a delay can mean, and that a withdrawal the bank rejects is returned to the wallet\nView History opens Bank Withdrawal, with the notice Review Previous Operation on top, and not History. That is the app today, and it is finding 26 of the board: Jeff’s to decide\nBack to Home returns to Home',
        'La solicitud se entregó. La pantalla no dice que el dinero llegó al banco: las oraciones envían a la persona a Historial para ver el estado\nInformación importante dice qué puede significar una demora, y que un retiro que el banco rechaza se devuelve a la billetera\nVer historial abre Retiro bancario, con el aviso Revisa la operación anterior arriba, y no Historial. Así es la app hoy, y es el hallazgo 26 del tablero: le toca decidir a Jeff\nVolver a Inicio vuelve a Inicio') },
      { k: L('Not captured', 'Sin capturas'), v: L('A withdrawal that fails at once\nThe amount and the account on this screen: the app shows neither, so neither is drawn', 'Un retiro que falla de inmediato\nEl monto y la cuenta en esta pantalla: la app no muestra ninguno, así que no se dibuja ninguno') },
      { k: 'Demo', v: L('The withdrawal is added to the sample: the dollar balance on Home is lower by the amount at once, Home and History list it as a Withdrawal that is Pending, and Recent Withdrawals lists it first. It lasts until the prototype is loaded again\nIt stays Pending here, as in the captures (finding 11 of the board); opened, it shows the whole account number, as the app does (finding 25)\nOpened by JUMP, the screen adds nothing',
        'El retiro se agrega a la muestra: el saldo en dólares de Inicio baja de inmediato en el monto, Inicio e Historial lo listan como un Retiro Pendiente, y Retiros recientes lo lista primero. Dura hasta que el prototipo se carga de nuevo\nAquí queda Pendiente, como en las capturas (hallazgo 11 del tablero); abierto, muestra el número de cuenta completo, como la app (hallazgo 25)\nAbierta con IR A, la pantalla no agrega nada') },
      { k: L('Next', 'Siguiente'), v: L('View History → Bank Withdrawal, the first screen, with the notice on top\nBack to Home → Home · Home.dc.html', 'Ver historial → Retiro bancario, la primera pantalla, con el aviso arriba\nVolver a Inicio → Inicio · Home.dc.html') }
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
    var pg = this.pg(), m = this.sums(), a = this.acct(), amt = s.amt || '', masked = pkMask(a.account);
    // Recent Withdrawals: the amount, and the status with its dot.
    var list = this.recent().map(function (x, i) { return { amount: '$' + x.amt, st: x.st, status: T[x.st], dotFill: x.st === 'approved' ? '#11BB6F' : (x.st === 'cancelled' ? '#5C6279' : 'transparent'), dotLine: x.st === 'pending' ? '1.5px solid #5C6279' : '0', line: i ? '1px solid rgba(18,26,58,0.1)' : '0' }; });
    // The notice after a bank withdrawal, on the first screen.
    var nx = pg === '' ? this.noticeTx() : null, ticked = !!s.ticked;
    var vals = {
      navy: navy, t: T, lang: lang,
      langPill: this.props.langPill !== false, langLabel: (es ? 'IDIOMA: ' : 'LANG: ') + lang.toUpperCase(), noPill: false,
      toggleLang: function () { self.setState({ langOverride: lang === 'en' ? 'es' : 'en' }); },
      pgStart: pg === '', pgAccount: pg === 'account', pgAmount: pg === 'amount', pgReview: pg === 'review', pgPin: pg === 'pin', pgDone: pg === 'done',
      hasBar: pg !== 'pin', hasBack: pg !== 'done', titlePad: pg !== 'done' ? '57px' : '0', goBack: function () { self.back(); },
      // Bank Withdrawal: Start Bank Withdrawal begins a new one, with no amount.
      startTap: function () { self.setState({ amt: '' }); self.go('account'); },
      recent: list, hasRecent: list.length > 0, noRecent: list.length === 0,
      // The notice: what the operation was and when; the box; Dismiss, which is off until the box is ticked; View History.
      noticeOn: !!nx, noticeWhat: nx ? T.nBank + ' · $' + nx.amt : '', noticeWhen: nx ? pkDate(nx.day, es) + (es ? ', ' : ' at ') + pkTime(nx.t, es) : '',
      nChecked: ticked, nCheck: function (e) { self.setState({ ticked: !!(e && e.target && e.target.checked) }); },
      nOff: !ticked, nEdge: ticked ? 'rgba(18,26,58,0.5)' : 'rgba(18,26,58,0.2)', nInk: ticked ? '#121A3A' : '#A3A4BD', nCursor: ticked ? 'pointer' : 'default',
      nDismiss: function () { if (!ticked) return; self.setState({ ticked: false, noticeGone: self.noticeId(), mineNotice: '' }); if (typeof self.props.onNotice === 'function') self.props.onNotice(); },
      nHistory: function () { if (typeof self.props.history === 'function') self.props.history(); },
      // Choose Your Account: a tap chooses the account and goes on.
      accounts: ACCOUNTS.map(function (x) { return { id: x.id, name: x.name, sub: pkMask(x.account) + ' · ' + T[x.kind], pick: function () { self.setState({ acct: x.id }); self.go('amount'); } }; }),
      // The amount
      availText: usdText(m.availC), acctId: a.id, onAcct: function (e) { self.setState({ acct: e.target.value }); },
      amt: amt, amtInk: amt ? navy : '#5C6279', onAmt: function (e) { self.setState({ amt: amtClean(e.target.value, 2) }); },
      reviewOff: !m.ok, reviewNext: function () { if (m.ok) self.go('review'); },
      // The review
      bankName: a.name, bankMasked: masked, sumText: usdText(m.cents), reviewCont: function () { self.go('pin'); },
      // The PIN: what it is for, in a sentence; a correct PIN withdraws.
      pinSummary: T.pinIntro.replace('{a}', usdText(m.cents)).replace('{b}', a.name + ' ' + masked),
      pinNext: function () { self.withdrawNow(); }, pinBack: function () { self.go('review'); },
      pinForgot: function () { if (typeof self.props.changePin === 'function') self.props.changePin(); },
      // Request Received: View History opens the first screen again, with the notice on top, as the app does today.
      viewHistory: function () { self.setState({ amt: '' }); if (typeof self.props.list === 'function') self.props.list(); else self.go(''); },
      backHome: function () { self.setState({ amt: '' }); if (typeof self.props.home === 'function') self.props.home(); else self.go(''); }
    };
    // The list of the amount page: one option for each saved account.
    ACCOUNTS.forEach(function (x, i) { vals['acctOpt' + i] = x.name + ' ' + pkMask(x.account); });
    return vals;
  }
}
'''


def board(base, profile, build):
    """The whole file. base: the built PinDone board of the master, whose head, base styles and check mark this board takes; profile: the built Profile board of the
    standalone, whose menu rows this board's three rows are, and whose row Bank Withdrawal gives the bar its name."""
    a, b = base.index('<helmet>'), base.index('</helmet>')
    helmet = base[a:b]
    assert helmet.count('</style>') == 1 and base.count('<helmet>') == 1
    assert "input[type=checkbox]:not([style*='3B6CF6'])" in helmet and '[data-btn="primary"]:disabled' in helmet, 'the base styles no longer hold the check box and the main button that is off'
    helmet = helmet.replace('</style>', CSS + '</style>')
    m = re.findall(r'<svg width="84" height="84" viewBox="0 0 100 100" fill="none" aria-hidden="true" data-icon="success".*?</svg>', base, re.S)
    assert len(m) == 1, 'the check mark of PIN reset done'
    # The rows of a menu are the Profile section's, and the bar is named as its row is.
    i = profile.index('data-pk-row="moreBank"')
    assert profile[i:i + 1400].count(CHEV) == 1 and PP.LROW in profile[i - 200:i + 600], 'the menu row of the Profile section changed'
    assert "moreBank: 'Bank Withdrawal'" in profile and "moreBank: 'Retiro bancario'" in profile and "bar: 'Bank Withdrawal'" in STR_EN and "bar: 'Retiro bancario'" in STR_ES, 'the bar is named as the row of More Information is'
    # The notice's words are History's.
    for k in ('nTitle', 'nBody', 'nCheck', 'nDismiss', 'nFoot'):
        for mine, theirs in ((STR_EN, HB.STR_EN), (STR_ES, HB.STR_ES)):
            w = re.search(r"\b%s: '[^']*'" % k, mine).group(0)
            assert w in theirs, 'the notice: %s differs from History' % k
    head = ('<!doctype html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n<title>Chivo – Bank Withdrawal (post-KYC draft)</title>\n<script src="./support.js"></script>\n</head>\n<body>\n<x-dc>\n')
    assert base.startswith('<!doctype html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n<title>') and '<script src="./support.js"></script>\n</head>\n<body>\n<x-dc>\n<helmet>' in base, 'the head of a board changed'
    script = SCRIPT % {'str_en': STR_EN, 'str_es': STR_ES, 'pages': json.dumps(PAGES), 'accounts': json.dumps(ACCOUNTS, ensure_ascii=False), 'older': json.dumps(OLDER),
                       'shared': HB.shared_js(), 'build': build}
    t = (head + helmet + '</helmet>\n' + template(m[0]) + '\n</x-dc>\n'
         + "<script type=\"text/x-dc\" data-dc-script data-props='" + PROPS + "'>\n" + script + '</script>\n</body>\n</html>\n')
    json.loads(PROPS)
    assert "'" not in PROPS
    return t


# ---- The master's PIN screen: one more purpose ------------------------------------------------------------------------------------------
def pinenter(t, rep):
    """PinEnter, purpose withdraw: as the purposes send and convert (pk/send_board.py and pk/convert_board.py: pinenter, which run before this): the bar names the flow
    (prop bar), the line under the heading says what the PIN is for (prop summary), and a correct PIN reads "PIN confirmed." for the moment it shows."""
    t = rep(t, '"options":["login","rekyc","add","bio","send","convert"]', '"options":["login","rekyc","add","bio","send","convert","withdraw"]', 'PinEnter: purpose withdraw')
    t = rep(t, "      barTitle: (this.props.purpose === 'send' || this.props.purpose === 'convert') ? (this.props.bar || T.barSend) : ",
            "      barTitle: (this.props.purpose === 'send' || this.props.purpose === 'convert' || this.props.purpose === 'withdraw') ? (this.props.bar || T.barSend) : ", 'PinEnter: bar, purpose withdraw')
    t = rep(t, "      intro: (this.props.purpose === 'send' || this.props.purpose === 'convert') ? (this.props.summary || '') : ",
            "      intro: (this.props.purpose === 'send' || this.props.purpose === 'convert' || this.props.purpose === 'withdraw') ? (this.props.summary || '') : ", 'PinEnter: intro, purpose withdraw')
    t = rep(t, "this.props.purpose === 'send' || this.props.purpose === 'convert' || this.props.purpose === 'bio') ? T.okLegacy : T.ok)",
            "this.props.purpose === 'send' || this.props.purpose === 'convert' || this.props.purpose === 'withdraw' || this.props.purpose === 'bio') ? T.okLegacy : T.ok)", 'PinEnter: PIN confirmed, purpose withdraw')
    return t


# ---- Profile: the row Bank Withdrawal of More Information opens the board ---------------------------------------------------------------------
def profile(t, rep):
    """Profile's board, after the Profile section's pass (pk/profile_pages.py: apply) and Convert's (pk/convert_board.py: profile): the row Bank Withdrawal of More
    Information gets a handler (prop bank), and the two DEV rows that said the row does nothing say where it leads. Since post-KYC build 30 the
    other two rows of More Information that did nothing open the website (pk/profile_pages.py), so no row of that page is left without an action."""
    t = rep(t, '<button type="button" data-pk-row="moreBank"', '<button type="button" onClick="{{openBank}}" data-pk-row="moreBank"', 'Profile: the row Bank Withdrawal')
    t = rep(t, "      openConvert: function () { if (typeof self.props.convert === 'function') self.props.convert(); }\n",
            "      openConvert: function () { if (typeof self.props.convert === 'function') self.props.convert(); },\n"
            "      // Post-KYC build 29: the row Bank Withdrawal of More Information opens Bank Withdrawal (prop bank; the board Bank).\n"
            "      openBank: function () { if (typeof self.props.bank === 'function') self.props.bank(); }\n", 'Profile: openBank')
    t = rep(t, '"send":{"editor":null},"convert":{"editor":null},', '"send":{"editor":null},"convert":{"editor":null},"bank":{"editor":null},', 'Profile: bank prop')
    t = rep(t, "the pages the registration’s privacy notice links to; its other row, Bank Withdrawal, was not captured",
            "the pages the registration’s privacy notice links to; Bank Withdrawal opens the board of that name · Bank.dc.html (a first draft)", 'Profile: DEV section en, Bank Withdrawal')
    t = rep(t, "las páginas a las que enlaza el aviso de privacidad del registro; su otra fila, Retiro bancario, no tiene capturas",
            "las páginas a las que enlaza el aviso de privacidad del registro; Retiro bancario abre el tablero de ese nombre · Bank.dc.html (un primer borrador)", 'Profile: DEV section es, Bank Withdrawal')
    t = rep(t, "so these do nothing here: one row of More Information (Bank Withdrawal); Add a Contact;", "so these do nothing here: Add a Contact;", 'Profile: DEV not captured en, Bank Withdrawal')
    t = rep(t, "así que aquí no hacen nada: una fila de Más información (Retiro bancario); Agregar un contacto;", "así que aquí no hacen nada: Agregar un contacto;", 'Profile: DEV not captured es, Bank Withdrawal')
    return t


# ---- The flow player ------------------------------------------------------------------------------------------------------------------
# JUMP rows, in the section M · MONEY: key, state, English label and row, Spanish label and row. Every row sets all three things the screen depends on.
_ST = "bankPage: '%s', bankEmpty: %s, pkNoticeDemo: %s"
JROWS = [('bank', _ST % ('', 'false', 'false'), 'Bank Withdrawal (first draft)', 'Bank Withdrawal', 'Retiro bancario (primer borrador)', 'Retiro bancario'),
         ('bankAccount', _ST % ('account', 'false', 'false'), 'Bank Withdrawal: Choose Your Account (first draft)', 'Bank: account', 'Retiro bancario: Elige tu cuenta (primer borrador)', 'Retiro: cuenta'),
         ('bankAmount', _ST % ('amount', 'false', 'false'), 'Bank Withdrawal: the amount (first draft)', 'Bank: amount', 'Retiro bancario: el monto (primer borrador)', 'Retiro: monto'),
         ('bankReview', _ST % ('review', 'false', 'false'), 'Bank Withdrawal: the review (first draft)', 'Bank: review', 'Retiro bancario: la revisión (primer borrador)', 'Retiro: revisión'),
         ('bankPin', _ST % ('pin', 'false', 'false'), 'Bank Withdrawal: Enter Your PIN (first draft)', 'Bank: PIN', 'Retiro bancario: Ingresa tu PIN (primer borrador)', 'Retiro: PIN'),
         ('bankDone', _ST % ('done', 'false', 'false'), 'Bank Withdrawal: Request Received (first draft)', 'Bank: done', 'Retiro bancario: Solicitud recibida (primer borrador)', 'Retiro: listo'),
         ('bankNotice', _ST % ('', 'false', "'%s'" % NOTICE_SAMPLE), 'Bank Withdrawal: the notice after a withdrawal (first draft)', 'Bank: notice', 'Retiro bancario: el aviso después de un retiro (primer borrador)', 'Retiro: aviso'),
         ('bankEmpty', _ST % ('', 'true', 'false'), 'Bank Withdrawal: no recent withdrawals (first draft)', 'Bank: none yet', 'Retiro bancario: sin retiros recientes (primer borrador)', 'Retiro: ninguno')]
HELPERS = ("// ---- Post-KYC build 29: the notice Review Previous Operation on the screen Bank Withdrawal. It is the notice of a bank withdrawal: of the one the session made last, while that\n"
           "// notice stands (pkNotice), or else of the sample one, when a JUMP row or View History on a Request Received that JUMP opened asked for it (pkNoticeDemo names it).\n"
           "function pkBankNotice(s) { var sent = s.pkSent || PK_NO_SENT; for (var i = 0; i < sent.length; i++) if (s.pkNotice && sent[i].id === s.pkNotice && sent[i].kind === 'withdrawal' && sent[i].bank) return sent[i].id; return s.pkNoticeDemo === '%s' ? '%s' : ''; }\n"
           % (NOTICE_SAMPLE, NOTICE_SAMPLE))


def main(t, rep, build, jumps):
    """The flow player: the screen 'bank', which holds the page of the board; the row of More Information on Profile; the notice; the JUMP rows. It runs after the pass of Send
    (pk/send_board.py: main), whose list of what the session made (pkSent) and whose handler for a new transaction (sendDone) a withdrawal uses too."""
    anchor = '<!-- Profile: the email on the account (edit, resend, status) and Log out. Opened from the Profile tab on Home and from Change email on the nudge. -->\n'
    t = rep(t, anchor,
            '<!-- Post-KYC build 29: Bank Withdrawal, from the row of More Information to Request Received (the board Bank; pk/bank_board.py). Its PIN step is the board PinEnter, inside it. -->\n'
            '<sc-if value="{{screenBank}}" hint-placeholder-val="{{ false }}">\n'
            '<div style="position: absolute; left: 0; top: 0; width: var(--fw, 390px); height: var(--fh, 844px)">\n'
            '<dc-import name="Bank" lang="{{lang}}" langPill="{{noLangPill}}" navy="{{navy}}" page="{{bankPage}}" usd="{{homeUsd}}" sent="{{pkSent}}" notice="{{bankNotice}}" empty="{{bankEmpty}}" '
            'onPage="{{bankSetPage}}" onDone="{{sendDone}}" onNotice="{{bankDismiss}}" list="{{bankList}}" history="{{bankHistory}}" home="{{bankHome}}" back="{{bankBack}}" changePin="{{profileChangePin}}" report="{{devReport}}" hint-size="390px,844px"></dc-import>\n'
            '</div>\n</sc-if>\n' + anchor, 'Main: the screen Bank')
    t = rep(t, 'send="{{profileSend}}" convert="{{homeConvert}}"', 'send="{{profileSend}}" convert="{{homeConvert}}" bank="{{profileBank}}"', 'Main: Profile bank prop')
    t = rep(t, 'var JUMPS = {\n', HELPERS + 'var JUMPS = {\n', 'Main: the notice of a bank withdrawal')
    t = rep(t, "      screenProfile: scr === 'profile',\n",
            "      screenProfile: scr === 'profile',\n"
            "      // Post-KYC build 29: Bank Withdrawal. The flow player holds the page of the board ('' the first screen, account, amount, review, pin, done), so that JUMP, SCREEN NAME and the\n"
            "      // back arrow agree. The board holds the withdrawal itself, and hands the transaction it makes to sendDone, as Send does: Home and History list it, and the notice stands for it.\n"
            "      // bankEmpty: the screen of an account that has made no withdrawal (JUMP).\n"
            "      screenBank: scr === 'bank', bankPage: s.bankPage || '', bankEmpty: !!s.bankEmpty, bankNotice: pkBankNotice(s),\n"
            "      profileBank: function () { self.setState({ screen: 'bank', bankPage: '', bankEmpty: false, profileEdit: false, childRows: null }); },\n"
            "      bankSetPage: function (p) { self.setState({ bankPage: p || '', childRows: null }); },\n"
            "      bankBack: function () { self.setState({ screen: 'profile', profileEdit: false, profilePage: 'more', bankPage: '', childRows: null }); },\n"
            "      // View History on Request Received opens the first screen again, with the notice on top, as the app does today. Opened by JUMP that screen made no withdrawal, so the\n"
            "      // notice then stands for the sample one.\n"
            "      bankList: function () { self.setState({ bankPage: '', pkNoticeDemo: pkBankNotice(s) ? (s.pkNoticeDemo || false) : '%s', childRows: null }); },\n"
            "      // Dismissed here, the notice is gone on History too: the session's own notice, or the sample one.\n"
            "      bankDismiss: function () { self.setState({ pkNotice: (s.pkNotice && pkBankNotice(s) === s.pkNotice) ? null : (s.pkNotice || null), pkNoticeDemo: false, childRows: null }); },\n"
            "      // View History in the notice opens History, where the same notice stands until it is dismissed.\n"
            "      bankHistory: function () { self.setState({ screen: 'history', historyPage: '', historyTx: null, historyFrom: 'home', historyEmpty: false, bankPage: '', childRows: null }); },\n"
            "      bankHome: function () { self.setState({ screen: 'home', bankPage: '', childRows: null }); },\n" % NOTICE_SAMPLE, 'Main: Bank handlers')
    t = jumps.add(t, rep, [(k, "screen: 'bank', kyc: 'post', " + st, en, enr, es, esr) for k, st, en, enr, es, esr in JROWS], build, 'Bank Withdrawal')
    t = rep(t, "  if (s.screen === 'profile') { for (var pk in JUMPS)",
            "  if (s.screen === 'bank') { var bp = s.bankPage || ''; if (bp === '') return s.bankEmpty ? 'bankEmpty' : (pkBankNotice(s) ? 'bankNotice' : 'bank'); return bp === 'account' ? 'bankAccount' : (bp === 'amount' ? 'bankAmount' : (bp === 'review' ? 'bankReview' : (bp === 'pin' ? 'bankPin' : 'bankDone'))); }\n"
            "  if (s.screen === 'profile') { for (var pk in JUMPS)", 'Main: where, Bank')
    return t
