"""JUMP rows of the standalone's own boards (post-KYC build 26): one way to add a row to the flow player, for History, Send and the boards that follow.

A row is (key, state, English label, English row, Spanish label, Spanish row); the state is written as the inside of a JavaScript object.
The rows go to the end of JUMPS and of JUMPS_ES, to the section M · MONEY of the menu, and to the list of rows that are marked new. The
order of the section, which gives the rows their numbers (M1, M2, …), is set in one place, postkyc.py (M_ORDER), by order() below: a row
keeps its number when another board adds rows later.
"""
import re

SECTION = re.compile(r"(\{ key: 'money', head: 'MONEY', headEs: 'DINERO', letter: 'M', ids: \[)([^\]]*)(\] \})")


def add(t, rep, rows, build, what):
    for k, st, en, enr, es, esr in rows:
        assert "'" not in en + enr + es + esr and re.fullmatch(r'[A-Za-z]\w*', k), k
        assert ("  %s: { label:" % k) not in t, 'the JUMP row %s exists already' % k
    # JUMPS and JUMPS_ES end with a row that has no comma; each is followed by a comment of the master's.
    t = rep(t, " } }\n};\n// Spanish for the JUMP menu", " } },\n" + ',\n'.join("  %s: { label: '%s', row: '%s', st: { %s } }" % (k, en, enr, st) for k, st, en, enr, es, esr in rows) + "\n};\n// Spanish for the JUMP menu", 'Main: JUMPS, ' + what)
    t = rep(t, "']\n};\n// Screens with no JUMP row of their own", "'],\n" + ',\n'.join("  %s: ['%s', '%s']" % (k, es, esr) for k, st, en, enr, es, esr in rows) + "\n};\n// Screens with no JUMP row of their own", 'Main: JUMPS_ES, ' + what)
    m = SECTION.search(t)
    assert m and len(SECTION.findall(t)) == 1, 'Main: JMENU, the section MONEY'
    t = t[:m.start()] + m.group(1) + m.group(2) + ''.join(",'%s'" % r[0] for r in rows) + m.group(3) + t[m.end():]
    t = rep(t, 'var CHANGED_IN = { ', 'var CHANGED_IN = { ' + ''.join('%s: %d, ' % (r[0], build) for r in rows), 'Main: CHANGED_IN, ' + what)
    return t


def order(t, ids):
    """The section M · MONEY in the order given. Every row of the section must be named, and nothing else."""
    m = SECTION.search(t)
    assert m, 'Main: JMENU, the section MONEY'
    have = re.findall(r"'(\w+)'", m.group(2))
    assert sorted(have) == sorted(ids) and len(set(ids)) == len(ids), 'the section MONEY holds %s; the order names %s' % (have, ids)
    return t[:m.start()] + m.group(1) + ','.join("'%s'" % k for k in ids) + m.group(3) + t[m.end():]
