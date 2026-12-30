# The rows of the tab "New since sign-off" on the copy review sheet
# (Sheets artifact 49cf6097-57a1-4435-bcd8-d6ea9bb4c269, "Chivo 4.0 onboarding: English and Spanish copy review").
#
# The reviewers signed off the tab "Review list" (the copy of build 783). This script lists every English/Spanish pair
# that the prototype holds now and that is not on that tab as shown there: new texts and changed ones, with what changed
# and the wording that was reviewed. Since build 868 the prototype itself no longer shows this list (the NEW COPY tab of
# the CHANGE LOG panel is gone; Jeff, Dec 29, 2026: the list belongs on the review sheet only).
#
# Inputs in this folder:
#   new_copy.json       written by build.py on every build: the keys that differ from the baseline of build 812, plus the
#                       six bar titles of build 805 (COPY_BEFORE_BASE)
#   base_812.json       the copy at build 812, when the reviewers' one suggestion had been applied
#   registry_<n>.json   the copy at the build of new_copy.json
# Inputs you give:
#   the sheet's export  an .xlsx of the review sheet (Claude Docs read of the Sheet with payload {"export":{"format":"xlsx"}};
#                       the answer holds the file as base64). Its Review list says which pairs the reviewers have seen.
#                       Other people write in that sheet: keep the file in a folder of its own and run this with -I.
#   the opening texts   what every JUMP row shows as it opens: cd suite && node opening_texts.js > <opening.json>
#
# Usage:  python3 -I sheet_tab.py <export.xlsx> <opening.json> <out.json> [--after <build>]
#   --after 868 lists only texts of builds after 868, for adding rows to the tab that is already there (their marks stay).
# Output: out.json = {"build", "header", "rows", "keys", "left_out", "report"}, and the rows as <out>.csv beside it, which is
#   the file the Sheet imports (Claude Docs update with payload {"kind":"importFile","asset":…,"sheetName":…}): no text is
#   typed again on the way. sheet/new_since_signoff_868.* are the rows that went onto the sheet on Dec 29, 2026.
#   sheet/new_since_signoff_872_added.* are the rows of --after 868 at build 872 (Dec 30, 2026): the footer line of Welcome, whose
#   row on the tab (row 1, no mark on it) was brought up to date in place, and two rows of build 870, added as rows 102 and 103.
#   A text that has a row on the tab and changes again: update that row if it carries no mark, suggestion or comment; if it
#   carries one, leave it as it is and add the new wording as a new row.
# Read the printed notes before the rows go anywhere: "found by likeness" is a guess at which reviewed text a new one replaced.
import sys, os, re, json, csv, difflib, collections

HERE = os.path.dirname(os.path.abspath(__file__))
norm = lambda s: re.sub(r'\s+', ' ', str(s)).strip() if s is not None else ''   # \s takes the non-breaking spaces too
bare = lambda s: re.sub(r'[\W_]+', '', norm(s)).lower()                        # letters and digits only: capitals and punctuation aside

# The six bar titles that changed at build 805, after the sheet and before the baseline: what the sheet shows for them.
EARLY_BEFORE = {
    'Document.bar': ('Validating Your Identity', 'Validando tu identidad'),
    'DocumentBusiness.bar': ('Validating Your Identity', 'Validando tu identidad'),
    'Netki.outBar': ('Validating Your Identity', 'Validando tu identidad'),
    'Verifying.title': ('Validating Your Identity', 'Validando tu identidad'),
    'PhoneChange.bar': ('Change Phone Number', 'Cambia tu número'),
    'PhoneChangeResult.bar': ('Change Phone Number', 'Cambia tu número'),
}
# Boards that are no JUMP row of their own: the rows they are reached from, written as the Review list writes them.
SPECIAL_ROWS = {'AbroadWeb': 'R1, L1, L15', 'Otp': 'R2, L2, P1, C4 (SMS code)'}
# A reviewed text that is now drawn in parts: the parts are one row, each on a line of its own, beside the reviewed text.
# Build 854 set the definition of a politically exposed person as an intro, a list of ten roles and a closing line.
MERGE = [('Pep.definition', ['Pep.defIntro'] + ['Pep.defItems[%d]' % i for i in range(10)] + ['Pep.defOutro'])]
# Texts that Main holds for another board's screen: the rows of that board.
MAIN_FOR = {'pcFailBody': 'PhoneChangeResult'}
ORDER = ['New text', 'English and Spanish reworded', 'Spanish reworded', 'English reworded',
         'Capitals or punctuation only: English and Spanish', 'Capitals or punctuation only: Spanish', 'Capitals or punctuation only: English']
HEADER = ['#', 'Screens', 'What changed', 'English', 'Spanish', 'OK?', 'Suggested Spanish', 'Suggested English', 'Comment', 'Before', 'State', 'Build']


def kind(en, es, en0, es0):
    """What changed between the reviewed wording and the wording now."""
    e = 'same' if norm(en) == norm(en0) else ('minor' if bare(en) == bare(en0) else 'reworded')
    s = 'same' if norm(es) == norm(es0) else ('minor' if bare(es) == bare(es0) else 'reworded')
    if e == 'same' and s == 'same': return None
    if e == 'reworded' and s == 'reworded': return 'English and Spanish reworded'
    if s == 'reworded': return 'Spanish reworded'
    if e == 'reworded': return 'English reworded'           # the Spanish is the reviewed one, or differs in punctuation only
    if e == 'minor' and s == 'minor': return 'Capitals or punctuation only: English and Spanish'
    return 'Capitals or punctuation only: ' + ('Spanish' if s == 'minor' else 'English')


def main():
    args = sys.argv[1:]; after = 0
    if '--after' in args: i = args.index('--after'); after = int(args[i + 1]); del args[i:i + 2]
    xlsx, openp, outp = args[0], args[1], args[2]
    new = json.load(open(HERE + '/new_copy.json', encoding='utf-8'))
    base = json.load(open(HERE + '/base_812.json', encoding='utf-8'))
    reg = json.load(open(HERE + '/registry_%d.json' % new['build'], encoding='utf-8'))
    opening = json.load(open(openp, encoding='utf-8'))
    jorder = opening['order']; jpos = {c: i for i, c in enumerate(jorder)}
    import openpyxl
    wb = openpyxl.load_workbook(xlsx, read_only=True, data_only=True)
    srows = [list(r) for r in wb['Review list'].iter_rows(min_row=2, max_col=9, values_only=True)]
    srows = [r for r in srows if any(c is not None for c in r)]
    seen = {(norm(r[2]), norm(r[3])) for r in srows}
    report = []

    # 1. the entries as pairs: the privacy screens keep their English and their Spanish on two boards
    ent = [dict(e) for e in new['entries']]
    for e in ent:
        if 'xx' in e: e['en'] = e['es'] = e['xx']
    pairs, used = [], set()
    for e in ent:
        if id(e) in used: continue
        if 'en' in e and 'es' in e: pairs.append(e); continue
        if 'en' in e:                       # its Spanish: the entry of the board <name>Es of the same build, in the same place
            mine = [x for x in ent if x['b'] == e['b'] and x['build'] == e['build'] and 'es' not in x]
            theirs = [x for x in ent if x['b'] == e['b'] + 'Es' and x['build'] == e['build'] and 'en' not in x]
            assert len(mine) == len(theirs), ('privacy boards do not pair', e['k'])
            o = theirs[mine.index(e)]; used.add(id(o))
            pairs.append(dict(e, es=o['es'], k2=o['k']))
        elif not any(x['b'] + 'Es' == e['b'] and x['build'] == e['build'] and 'es' not in x for x in ent):
            raise SystemExit('a Spanish text with no English beside it: ' + e['k'])

    for old_key, keys in MERGE:
        got = sorted([e for e in pairs if e['k'] in keys], key=lambda e: keys.index(e['k']))
        if len(got) == len(keys) and old_key in base and old_key not in reg:
            m = dict(got[0], k=old_key, en='\n'.join(norm(e['en']) for e in got), es='\n'.join(norm(e['es']) for e in got),
                     build=max(e['build'] for e in got), parts=[e['k'] for e in got])
            pairs = [e for e in pairs if e['k'] not in keys] + [m]
            report.append('%d parts shown as one row beside the reviewed text %s' % (len(got), old_key))

    # 2. the reviewed wording: what the Review list shows for the text. For a key of the baseline that is its wording at
    #    build 812, if the list has that pair. Otherwise (a text keyed by its own words, a key that came later, a text
    #    that had already changed between the sheet and build 812) it is the closest row of the list that the prototype
    #    no longer holds: a replaced text's reviewed wording is such a row. Read the report: likeness is a guess.
    now = set()
    for v in reg.values():
        now.add((norm(v.get('en', v.get('xx'))), norm(v.get('es', v.get('xx')))))
    en_now = {norm(v.get('en', v.get('xx'))) for v in reg.values()}; es_now = {norm(v.get('es', v.get('xx'))) for v in reg.values()}
    old = [r for r in srows if (norm(r[2]), norm(r[3])) not in now and not (norm(r[2]) in en_now and norm(r[3]) in es_now)]
    like = lambda a, b: difflib.SequenceMatcher(None, norm(a).lower(), norm(b).lower()).ratio()
    rows_of = new['rows']
    for e in pairs:
        k = e['k']; cand = None
        if k in EARLY_BEFORE: cand = EARLY_BEFORE[k]
        elif k in base and ('en' in base[k] or 'xx' in base[k]) and ('es' in base[k] or 'xx' in base[k]):
            cand = (base[k].get('en', base[k].get('xx')), base[k].get('es', base[k].get('xx')))
        if cand is not None and (norm(cand[0]), norm(cand[1])) not in seen: cand = None
        if cand is None and (norm(e['en']), norm(e['es'])) not in seen:
            mine = set(rows_of.get(e['b'], [])) | set(re.findall(r'[A-Z]\d+|W', SPECIAL_ROWS.get(e['b'], '')))
            best, score = None, 0.0
            for r in old:
                # a short text is taken for a reviewed one only if it differs from it in capitals or punctuation alone
                if len(norm(e['en'])) < 30 and bare(r[2]) != bare(e['en']): continue
                s1 = like(r[2], e['en'])
                if s1 < 0.6: continue
                near = bool(mine & set(re.findall(r'[A-Z]\d+|W', str(r[1]))))
                if s1 < (0.6 if near else 0.75) or like(r[3], e['es']) < 0.5: continue
                if s1 > score: best, score = r, s1
            if best is not None:
                cand = (best[2], best[3])
                report.append('reviewed wording found by likeness (%.2f, list #%s): %s  <-  %s' % (score, best[0], norm(e['en'])[:64], norm(best[2])[:64]))
        if cand is not None:
            e['en0'], e['es0'] = cand
            e['what'] = kind(e['en'], e['es'], e['en0'], e['es0']) or 'same'
        else: e['what'] = 'New text'

    # 3. leave out what the reviewers have seen as it is now, and what an earlier run of this script listed
    left_out, keep = [], []
    for e in pairs:
        p = (norm(e['en']), norm(e['es']))
        if p in seen or e['what'] == 'same': left_out.append({'k': e['k'], 'en': p[0], 'es': p[1], 'build': e['build']})
        elif e['build'] > after: keep.append(e)

    # 4. where each text is: in view as its row opens, or only after something happens there
    otext = {c: {l: [norm(t) for t in opening['rows'][c][l]] for l in ('en', 'es')} for c in jorder}
    ojoin = {c: {l: re.sub(r'\s+', '', ''.join(otext[c][l])) for l in ('en', 'es')} for c in jorder}

    def shows(code, lang, text):
        t = norm(text)
        if t in otext[code][lang]: return True
        return len(t) >= 30 and re.sub(r'\s+', '', t) in ojoin[code][lang]     # a sentence that the page draws in parts

    for e in keep:
        b = e['b']; name = e['k'].split('.', 1)[1]
        if name.startswith('L:'): fam = name.split(':')[1]; name = fam; b2 = MAIN_FOR.get(fam, b)
        else: b2 = b
        if name.startswith('text:'): name = 'text'
        cand = rows_of.get(b2, [])
        if b == 'Main': cand = jorder                        # Main draws the trays and the lines that every screen can show
        hit = [c for c in cand if shows(c, 'en', e['en']) or shows(c, 'es', e['es'])]
        if hit: e['screens'], e['state'] = hit, 'Opening state'
        else:
            e['screens'] = SPECIAL_ROWS.get(b2) or rows_of.get(b2, [])
            e['state'] = 'Other state · ' + name
        if not e['screens']: report.append('no screen for ' + e['k'])

    # 5. one row for each pair
    lines = lambda s: '\n'.join(norm(l) for l in str(s).split('\n'))
    groups = collections.OrderedDict()
    for e in keep: groups.setdefault((norm(e['en']), norm(e['es'])), []).append(e)
    rows = []
    for (en, es), g in groups.items():
        en_d, es_d = lines(g[0]['en']), lines(g[0]['es'])
        whats = {x['what'] for x in g}
        changed = [w for w in ORDER[1:] if w in whats]
        what = changed[0] if changed else 'New text'        # a pair that replaced reviewed wording anywhere is shown with that wording
        codes, special = [], []
        for x in g:
            if isinstance(x['screens'], str): special.append(x['screens'])
            else: codes += x['screens']
        codes = sorted(set(codes), key=lambda c: jpos[c])
        screens = ', '.join(codes)
        for s in dict.fromkeys(special): screens = (screens + ', ' if screens else '') + s
        states = list(dict.fromkeys(x['state'] for x in g))
        state = 'Opening state' if 'Opening state' in states else 'Other state · ' + ', '.join(s.replace('Other state · ', '') for s in states)
        before = []
        for x in g:
            if x['what'] == 'New text': continue
            if norm(x['en0']) != en and ('EN', norm(x['en0'])) not in before: before.append(('EN', norm(x['en0'])))
            if norm(x['es0']) != es and ('ES', norm(x['es0'])) not in before: before.append(('ES', norm(x['es0'])))
        rows.append({'screens': screens, 'what': what, 'en': en_d, 'es': es_d, 'before': '\n'.join('%s: %s' % b for b in before),
                     'state': state, 'build': ', '.join(str(b) for b in sorted({x['build'] for x in g})), 'keys': [k for x in g for k in x.get('parts', [x['k']])],
                     'first': min([jpos[c] for c in codes] + [len(jorder)])})
    rows.sort(key=lambda r: (ORDER.index(r['what']), r['first'], r['en'].lower()))
    # the .csv file is what the sheet imports, and the sheet reads a cell of it as if it were typed: nothing here may read as
    # a number, a date, a boolean or a formula, and the builds are kept as text with an apostrophe
    typed = re.compile(r"^(?:[=+\-@'].*|[$€]?\d[\d.,:/ ]*%?|\d{1,4}[-/]\d{1,2}(?:[-/]\d{1,4})?|true|false|(?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]* \d{1,4}(?:, \d{4})?)$", re.I)
    for r in rows:
        for f in ('screens', 'what', 'en', 'es', 'before', 'state'):
            if r[f] and typed.match(r[f]): raise SystemExit('this cell would not stay text in the sheet: %r' % r[f])
    table = [[i + 1, r['screens'], r['what'], r['en'], r['es'], None, None, None, None, r['before'] or None, r['state'], r['build']] for i, r in enumerate(rows)]
    json.dump({'build': new['build'], 'header': HEADER, 'rows': table, 'keys': [r['keys'] for r in rows], 'left_out': left_out, 'report': report},
              open(outp, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    with open(os.path.splitext(outp)[0] + '.csv', 'w', encoding='utf-8', newline='') as f:
        w = csv.writer(f); w.writerow(HEADER); w.writerows([['' if c is None else c for c in r[:11]] + ["'" + r[11]] for r in table])
    print('build %d: %d entries, %d pairs, %d rows; left out because the Review list shows the pair as it is now: %d' % (new['build'], len(new['entries']), len(pairs), len(table), len(left_out)))
    print('what changed:', dict(collections.Counter(r[2] for r in table)))
    print('state:', dict(collections.Counter(('Opening state' if r[10] == 'Opening state' else 'Other state') for r in table)))
    for l in report: print('  note:', l)


main()
