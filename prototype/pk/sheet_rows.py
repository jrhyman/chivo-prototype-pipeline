# The rows of the tab "Post-KYC (new)" on the copy review sheet
# (Sheets artifact 49cf6097-57a1-4435-bcd8-d6ea9bb4c269, "Chivo 4.0 onboarding: English and Spanish copy review").
#
# Jeff, Dec 30, 2026, of the standalone's Spanish: "add all new spanish to the review sheet".
# The tab "New since sign-off" is the master's and is made by prototype/copy/sheet_tab.py from the master's copy list. This
# script lists what the post-KYC standalone adds to the master or words differently: every English/Spanish pair that the
# standalone's boards hold and the master's do not. It is a tab of its own, because the standalone is not the master yet
# and its JUMP rows (A2 to A10) are not in the master.
#
# Inputs:
#   the standalone's copy   cd suite && CHIVO_SRC=../prototype/outpk_rig node copy_registry.js > <registry.json>
#   the master's copy       prototype/copy/registry_<master build>.json, the build the standalone stands on
#   the sheet's export      an .xlsx of the review sheet (Claude Docs read of the Sheet with payload {"export":{"format":"xlsx"}}).
#                           Other people write in that sheet: keep the file in a folder of its own and run this with -I.
#   the opening texts       cd suite && CHIVO_SRC=../prototype/outpk_rig node opening_texts.js > <opening.json>
#
# Usage:  python3 -I sheet_rows.py <registry.json> <master build> <export.xlsx> <opening.json> <post-KYC build> <out.json> [<the rows of the last build .json>]
#   With the rows of the last build (prototype/pk/sheet/postkyc_<n>.json, the rows that are on the sheet), every row keeps the number it has on
#   the sheet, whatever changed on its screen: the reviewers may have noted a number. A row that is new takes the next number after the last one
#   ever used, and a text that left the standalone is listed under "retired" with its number, which is never given to another row. Use it
#   from post-KYC build 21 on (that build reworded rows in the middle of the tab and took one text off a screen).
#   A retired row stays on the sheet until Jeff says to delete it. Once it is deleted there, write the day into its entry under "retired" in
#   the rows file, by hand, as "deleted": the entry is carried into every later rows file, and the report says from then on that the row is gone.
# Output: out.json = {"build", "master", "header", "rows", "keys", "left_out", "report"} and the rows as <out>.csv beside it, which is
#   the file the Sheet imports as a new tab. The columns are those of "New since sign-off", so the two tabs are reviewed the same way.
#
# What is left out, and printed: the phone's own dialogs (Apple's and Google's wording, as the sheet's Read me says); a pair
# whose English and Spanish are the same text; a pair that the Review list or "New since sign-off" shows exactly as it is.
# A pair that one of those tabs shows with other capitals or punctuation is listed as such, with the reviewed wording in Before.
# The Spanish of these screens was written from the app's English screens (build 112 of the app); the app's own Spanish was
# not captured. The sheet's Read me says so.
import sys, os, re, json, csv, collections

HERE = os.path.dirname(os.path.abspath(__file__))
norm = lambda s: re.sub(r'\s+', ' ', str(s)).strip() if s is not None else ''
bare = lambda s: re.sub(r'[\W_]+', '', norm(s)).lower()
HEADER = ['#', 'Screens', 'What changed', 'English', 'Spanish', 'OK?', 'Suggested Spanish', 'Suggested English', 'Comment', 'Before', 'State', 'Build']
ORDER = ['New text', 'English and Spanish reworded', 'Spanish reworded', 'English reworded',
         'Capitals or punctuation only: English and Spanish', 'Capitals or punctuation only: Spanish', 'Capitals or punctuation only: English']

# The phone's own dialogs, drawn on Profile after the PIN that turns biometrics on (lifted from the biometric offer, L5).
PHONE = re.compile(r'^Profile\.(and[A-Z]\w*|ios[A-Z]\w*|text:Chivo|text:Face ID)$')
# The standalone's JUMP rows, and the rows of a text that is not in view as its row opens: where it shows, and when, in plain words
# (the reviewers cannot open the standalone, so the internal name of a string would tell them nothing). A third value places the
# row among the texts of its screen; without one it follows them, in the order of this table.
# M1 and M2 (Receive Bitcoin and Send Dollars, first drafts since post-KYC build 17) stand last, so that the rows already on the sheet keep their numbers.
PK_ROWS = ['L7', 'L8', 'A1', 'A2', 'A3', 'A4', 'A5', 'A6', 'A7', 'A8', 'A9', 'A10', 'M1', 'M2']
TRAY_NOTE = 'the second paragraph of the tray Turn On Notifications, which the first tap on Receive or Send opens. It replaces “When your phone asks, tap Allow.” (tab New since sign-off) wherever that tray shows: here and, before log in, on the ID check and on the application under review'
ELSEWHERE = {
    'Home.openProfile': ('L7, L8', 'the name of the profile circle for a screen reader'),
    'Home.viewAll': ('L7', None),
    'Home.abroadBody2': ('L8', None),
    'PinEnter.barBio': ('A2', 'the PIN step after the Face ID / fingerprint switch is turned on'),
    'PinEnter.introBio': ('A2', 'the PIN step after the Face ID / fingerprint switch is turned on'),
    'Profile.rowPhoto': ('A1', 'the name of the photo button for a screen reader'),
    'Profile.photoTitle': ('A1', 'the tray that a tap on the photo opens'),
    'Profile.photoTake': ('A1', 'the tray that a tap on the photo opens'),
    'Profile.photoChoose': ('A1', 'the tray that a tap on the photo opens'),
    'Profile.photoUse': ('A1', 'the photo tray, second step'),
    'Profile.photoOther': ('A1', 'the photo tray, second step'),
    'Profile.photoSaved': ('A1', 'after Use This Photo'),
    'Profile.back': ('A2 to A10, M1, M2', 'the name of the back arrow for a screen reader'),
    'Profile.close': ('A1, A5', 'the name of a close button for a screen reader'),
    'Profile.emailPh': ('A10', 'the example in the empty email field'),
    'Profile.done': ('A3, A5', None),
    # Until post-KYC build 20 autoInfoUsd and autoInfoBtc stood here ('after choosing Convert to ...'): the one sentence of the box under the choices.
    # Since build 21 each choice of Automatic Conversion carries its own line, in view as the row opens, so they need no entry.
    # Since post-KYC build 30 Done returns to Profile and the line shows there, under the row Automatic Conversion (Jeff, Dec 31).
    'Profile.autoSaved': ('A3', 'after Done, on Profile'),
    'Profile.atmTrayTitle': ('A5', 'the tray that Top Up at an ATM opens'),
    'Profile.tu1': ('A5', 'the tray that Top Up at an ATM opens'),
    'Profile.tu2': ('A5', 'the tray that Top Up at an ATM opens'),
    'Profile.tu3': ('A5', 'the tray that Top Up at an ATM opens'),
    'Profile.noContacts': ('A8', 'when the search finds no contact'),
    'Profile.searchContacts': ('A8', None, 2.5),      # the hint in the search field, in view as the row opens, under Add a Contact
    'Profile.recvQr': ('M1', 'the name of the QR code for a screen reader'),
    'Profile.recvCopied': ('M1', 'for three seconds after Copy, in its place'),
    'Profile.recvCur': ('M1', 'the name of the choice Dollars or Bitcoin for a screen reader'),
    'Profile.sendAmount': ('M2', 'the name of the amount for a screen reader'),
    'Profile.keyPoint': ('M2', 'the name of the decimal point key for a screen reader'),
    'Profile.keyDel': ('M2', 'the name of the backspace key for a screen reader'),
    # Post-KYC build 18: the second sentence of the tray Turn On Notifications, the same pair in the tray's three boards, so one row. Two of the three
    # are screens before log in (R14, R15, R20 of the onboarding prototype); the row is listed under L7, where the standalone's own screens show it.
    'Home.notifNext': ('L7', TRAY_NOTE),
    'Verifying.notifNext': ('L7', TRAY_NOTE),
    'Outcome.notifNext': ('L7', TRAY_NOTE),
}
# Rows that joined the tab after it went onto the sheet stand last, in the order of the builds that added them, whatever screen they are on,
# so that the rows already there keep their numbers (the reviewers may have noted a number). Key -> the post-KYC build that added it.
ADDED = {'Home.notifNext': 18, 'Verifying.notifNext': 18, 'Outcome.notifNext': 18}


def kind(en, es, en0, es0):
    e = 'same' if norm(en) == norm(en0) else ('minor' if bare(en) == bare(en0) else 'reworded')
    s = 'same' if norm(es) == norm(es0) else ('minor' if bare(es) == bare(es0) else 'reworded')
    if e == 'same' and s == 'same': return None
    if e == 'reworded' and s == 'reworded': return 'English and Spanish reworded'
    if s == 'reworded': return 'Spanish reworded'
    if e == 'reworded': return 'English reworded'
    if e == 'minor' and s == 'minor': return 'Capitals or punctuation only: English and Spanish'
    return 'Capitals or punctuation only: ' + ('Spanish' if s == 'minor' else 'English')


def main():
    regp, master, xlsx, openp, pkbuild, outp = sys.argv[1:7]
    prevp = sys.argv[7] if len(sys.argv) > 7 else None
    pk = json.load(open(regp, encoding='utf-8'))
    ms = json.load(open(HERE + '/../copy/registry_%d.json' % int(master), encoding='utf-8'))
    opening = json.load(open(openp, encoding='utf-8'))
    import openpyxl
    wb = openpyxl.load_workbook(xlsx, read_only=True, data_only=True)
    seen = {}                                # pair -> where the reviewers have it
    by_bare = collections.defaultdict(list)  # bare English -> rows of the two tabs
    for tab, ce, cs in (('Review list', 2, 3), ('New since sign-off', 3, 4)):
        for r in wb[tab].iter_rows(min_row=2, values_only=True):
            if r is None or len(r) <= cs or r[ce] is None: continue
            seen.setdefault((norm(r[ce]), norm(r[cs])), tab)
            by_bare[bare(r[ce])].append((norm(r[ce]), norm(r[cs]), tab, r[0]))
    report, left_out = [], []
    val = lambda v, l: v.get(l, v.get('xx'))

    ent = []
    for k, v in pk.items():
        if k in ms and ms[k] == v: continue
        en, es = val(v, 'en'), val(v, 'es')
        if en is None or es is None: raise SystemExit('a text in one language only: ' + k)
        e = {'k': k, 'en': en, 'es': es}
        if PHONE.match(k): left_out.append(dict(e, why='the phone’s own dialog')); continue
        if norm(en) == norm(es): left_out.append(dict(e, why='the same text in both languages')); continue
        if (norm(en), norm(es)) in seen: left_out.append(dict(e, why='on the tab %s as it is' % seen[(norm(en), norm(es))])); continue
        if k in ms:                          # the master has this text in other words
            e['en0'], e['es0'] = val(ms[k], 'en'), val(ms[k], 'es')
            e['what'] = kind(en, es, e['en0'], e['es0'])
        else:
            twins = [t for t in by_bare.get(bare(en), []) if bare(t[1]) == bare(es)]
            if twins:                        # reviewed words, other capitals or punctuation
                e['en0'], e['es0'] = twins[0][0], twins[0][1]; e['what'] = kind(en, es, e['en0'], e['es0'])
                report.append('reviewed with other capitals or punctuation (%s #%s): %s' % (twins[0][2], twins[0][3], norm(en)[:60]))
            else:
                e['what'] = 'New text'
                other = sorted({t[1] for t in by_bare.get(bare(en), [])})
                if other: report.append('same English, other Spanish on the sheet: %s | here: %s | there: %s' % (norm(en)[:50], norm(es)[:50], ' / '.join(other)[:90]))
        ent.append(e)

    # where each text is: in view as a row of the standalone opens, or only after something happens there
    otext = {c: {l: [norm(t).replace('\u200b', '') for t in opening['rows'][c][l]] for l in ('en', 'es')} for c in PK_ROWS}
    def first_at(code, e):
        for l in ('en', 'es'):
            t = norm(e[l])
            if t in otext[code][l]: return otext[code][l].index(t)
        return None
    for e in ent:
        hits = [(c, first_at(c, e)) for c in PK_ROWS]
        hits = [(c, i) for c, i in hits if i is not None]
        note = ELSEWHERE.get(e['k'])
        if hits and not (note and note[1]):
            codes = [c for c, _ in hits] + [c for c in (re.split(r',\s*', note[0]) if note else []) if c not in [h for h, _ in hits]]
            e['screens'] = ', '.join(codes); e['state'] = 'Opening state'
            e['pos'] = (PK_ROWS.index(hits[0][0]), hits[0][1])
        elif note:
            e['screens'] = note[0]; e['state'] = ('Other state · ' + note[1]) if note[1] else 'Opening state'
            first = re.match(r'[A-Z]\d+', note[0]).group(0)
            e['pos'] = (PK_ROWS.index(first), note[2] if len(note) > 2 else 900 + list(ELSEWHERE).index(e['k']))
        else:
            raise SystemExit('no screen for %s: add it to ELSEWHERE' % e['k'])
        if e['k'] in ADDED: e['pos'] = (len(PK_ROWS) + ADDED[e['k']], list(ADDED).index(e['k']))

    groups = collections.OrderedDict()
    for e in ent: groups.setdefault((norm(e['en']), norm(e['es'])), []).append(e)
    rows = []
    for (en, es), g in groups.items():
        whats = [x['what'] for x in g]
        changed = [w for w in ORDER[1:] if w in whats]
        what = changed[0] if changed else 'New text'
        codes = []
        for x in g:
            for c in re.split(r',\s*', x['screens']):
                if c not in codes: codes.append(c)
        codes.sort(key=lambda c: PK_ROWS.index(re.match(r'[A-Z]\d+', c).group(0)))
        states = list(dict.fromkeys(x['state'] for x in g))
        state = 'Opening state' if 'Opening state' in states else states[0]
        before = []
        for x in g:
            if x['what'] == 'New text': continue
            if norm(x['en0']) != en and ('EN', norm(x['en0'])) not in before: before.append(('EN', norm(x['en0'])))
            if norm(x['es0']) != es and ('ES', norm(x['es0'])) not in before: before.append(('ES', norm(x['es0'])))
        rows.append({'screens': ', '.join(codes), 'what': what, 'en': en, 'es': es, 'before': '\n'.join('%s: %s' % b for b in before),
                     'state': state, 'keys': [x['k'] for x in g], 'pos': min(x['pos'] for x in g)})
    rows.sort(key=lambda r: r['pos'])
    # The number of a row. Without the rows of the last build: its place in the order above. With them: the number it has on the sheet.
    retired = []
    if prevp:
        prev = json.load(open(prevp, encoding='utf-8'))
        num_of = {k: row[0] for row, keys in zip(prev['rows'], prev['keys']) for k in keys}
        used, fresh = set(), []
        for r in rows:
            n = min([num_of[k] for k in r['keys'] if k in num_of] or [0])
            if n and n not in used: r['num'] = n; used.add(n)
            else: fresh.append(r)
        top = max([row[0] for row in prev['rows']] + [x['num'] for x in prev.get('retired', [])] + [0])
        for i, r in enumerate(fresh): r['num'] = top + 1 + i
        retired = prev.get('retired', []) + [{'num': row[0], 'screens': row[1], 'en': row[3], 'es': row[4], 'keys': keys, 'left_at': int(pkbuild)}
                                             for row, keys in zip(prev['rows'], prev['keys']) if row[0] not in used]
        rows.sort(key=lambda r: r['num'])
        was = {row[0]: row for row in prev['rows']}
        for r in rows:
            o = was.get(r['num'])
            if o is None: report.append('new row #%d: %s | %s' % (r['num'], r['screens'], r['en'][:70]))
            elif (o[1], o[3], o[4], o[9] or '', o[10]) != (r['screens'], r['en'], r['es'], r['before'], r['state']):
                report.append('row #%d changed: %s' % (r['num'], '; '.join('%s: %s -> %s' % (h, str(a)[:60], str(b)[:60]) for h, a, b in (('Screens', o[1], r['screens']), ('English', o[3], r['en']), ('Spanish', o[4], r['es']), ('Before', o[9] or '', r['before']), ('State', o[10], r['state'])) if a != b)))
        for x in retired: report.append('retired #%d (no longer in the standalone since post-KYC %d; %s): %s | %s' % (x['num'], x['left_at'],
            'its row was deleted from the sheet, ' + x['deleted'] if x.get('deleted') else 'its row is still on the sheet, until Jeff says to delete it', x['screens'], x['en'][:70]))
    else:
        for i, r in enumerate(rows): r['num'] = i + 1
    typed = re.compile(r"^(?:[=+\-@'].*|[$€]?\d[\d.,:/ ]*%?|\d{1,4}[-/]\d{1,2}(?:[-/]\d{1,4})?|true|false|(?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]* \d{1,4}(?:, \d{4})?)$", re.I)
    build = 'post-KYC %d' % int(pkbuild)
    for r in rows:
        for f in ('screens', 'what', 'en', 'es', 'before', 'state'):
            if r[f] and typed.match(r[f]): raise SystemExit('this cell would not stay text in the sheet: %r' % r[f])
    table = [[r['num'], r['screens'], r['what'], r['en'], r['es'], None, None, None, None, r['before'] or None, r['state'], build] for r in rows]
    json.dump({'build': int(pkbuild), 'master': int(master), 'header': HEADER, 'rows': table, 'keys': [r['keys'] for r in rows], 'left_out': left_out, 'retired': retired, 'report': report},
              open(outp, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    with open(os.path.splitext(outp)[0] + '.csv', 'w', encoding='utf-8', newline='') as f:
        w = csv.writer(f); w.writerow(HEADER); w.writerows([['' if c is None else c for c in r] for r in table])
    print('post-KYC build %d on master %d: %d texts differ from the master, %d rows; left out: %d' % (int(pkbuild), int(master), len(ent) + len(left_out), len(table), len(left_out)))
    print('what changed:', dict(collections.Counter(r[2] for r in table)))
    print('state:', dict(collections.Counter(('Opening state' if r[10] == 'Opening state' else 'Other state') for r in table)))
    print('left out:', dict(collections.Counter(x['why'] for x in left_out)))
    for x in left_out: print('  left out (%s): %s | %s | %s' % (x['why'], x['k'], norm(x['en'])[:50], norm(x['es'])[:50]))
    for l in report: print('  note:', l)


main()
