#!/usr/bin/env python3
"""buildsync.py: how chats that build the Chivo prototype stay out of each other's way.

Chats cannot talk to each other. What they share is this repository and the live prototype. Several chats may work
at once; only the update of the live prototype is one at a time. Four rules (Jeff, Dec 27, 2026):

  1. Say that you are building: push a working branch with a notice when a build starts.
  2. Look before every full test pass, and again right before the update, not only before the update.
  3. Whoever is ready goes first. A long build never asks a short one to wait: it merges the short one.
  4. The build number is final only at release. If another build lands first, move your number up, then merge.

Commands (run from the root of the clone):

  python3 buildsync.py start <chat> <topic> "<what, which screens>"
        Makes the branch wip/<chat>-<topic> from where you are, puts a notice on it and pushes it.
        <chat> and <topic> are lower-case words with hyphens: ui, illustrations, animation / centring, verified-drawing.
        A notice informs. It reserves nothing and nobody waits for one.

  python3 buildsync.py check
        Fetches. Says whether main moved since your work began (exit code 1 if it did), which screens the
        landed builds changed, which of those you changed too, and who else has a notice up.
        Run it before every full test pass and right before the update, together with get_artifact on the
        master and the engineering copy: git cannot see the live prototype.

  python3 buildsync.py renumber [<new number>] [--dry-run]
        After main moved and BEFORE you merge it: moves your build number up to main's BUILD + 1, in the lines
        your branch added to prototype/build.py and suite/*.js and nowhere else. Only the forms a build number
        takes are touched (look_836, LOG_836_EN, ROWS_836, BUILD = 836, "b836 ·", 'Build 836: ...', the chain
        link); any other 836 on your lines is listed and left for you.
        Then: commit and `git merge origin/main`. The command prints how to settle each conflict in
        prototype/build.py; two lines there must be combined, not kept twice.

  python3 buildsync.py verify
        Checks that prototype/build.py is whole: one change log line naming every build, one CHANGED_IN chain
        naming every ROWS_ set, every numbered pass defined once, called in build order and ending in `return t`,
        BUILD equal to the newest entry, no conflict markers. Run it after every merge and before the last build. A merge settled
        the wrong way still parses and still builds; it just loses a build's entry. This catches that.
        Once main is merged in it also checks prototype/copy: every string this branch added or changed is filed under
        BUILD in log.json, and every registry_<n>.json of an earlier build is main's file.

  python3 buildsync.py done [--abandon]
        After your release is on main: removes your notice (deletes the wip branch on GitHub) and puts the clone
        back on main. --abandon removes the notice of work that will not be released.

The script changes nothing on main and never force-pushes. BUILDSYNC_REMOTE names another remote than origin (tests)."""
import datetime, difflib, glob, io, os, re, subprocess, sys

ROOT = os.path.dirname(os.path.abspath(__file__))
REMOTE = os.environ.get('BUILDSYNC_REMOTE', 'origin')
MAIN = REMOTE + '/main'
BUILD_PY = 'prototype/build.py'
QUIET_AFTER_MIN = 60          # a notice with no push for this long is called quiet; it still blocks nobody


MERGE_RECIPE = """In prototype/build.py after `git merge %(main)s`, at each conflict:
  - new pass functions, LOG_ lines, ROWS_ lines: keep both sides, the landed build's pass first.
    Two passes end with the same line, `    return t`. Git keeps it once, AFTER the conflict, so the first pass is left
    without it and hands back nothing (the build then stops with "'NoneType' object has no attribute 'count'").
    Put `    return t` back at the end of the first pass. `verify` tests for this.
  - the pass calls in main(): keep both, the landed build's call first and yours after it (passes run in build order).
  - BUILD: yours. STAMP: either; it is set again at release.
  - the line `entries = ... for en, es in [` and the CHANGED_IN chain line: ONE line each, never two. Take the landed
    side and put your link in front: `(LOG_<n>_EN, LOG_<n>_ES), ` and `<n> if k.group(1) in ROWS_<n> else `.
  - prototype/out, outeng, build.log: take either side; `python3 build.py all` writes them again.
  - prototype/copy: take the LANDED side of log.json and of every registry_<n>.json that main has
    (`git checkout %(main)s -- prototype/copy/log.json prototype/copy/registry_<n>.json`). log.json remembers the build
    each string last changed in. Your side still files your new strings under the number you gave up, and a rebuild
    does not move them: the NEW COPY tab then shows them under the build that landed. `verify` tests for this.
Then: python3 buildsync.py verify, rebuild, verify again, the whole rig, render."""


def git(*args, ok=True):
    r = subprocess.run(['git', '-C', ROOT] + list(args), capture_output=True, encoding='utf-8', errors='replace')
    if ok and r.returncode:
        sys.exit('buildsync: git %s failed:\n%s' % (' '.join(args), (r.stderr or r.stdout).strip()))
    return r.stdout.strip() if ok else r


def identity():
    """Commits are authored as Claude when the clone has no identity of its own (Jeff, Dec 26)."""
    if git('config', 'user.email', ok=False).stdout.strip():
        return []
    return ['-c', 'user.name=Claude', '-c', 'user.email=noreply@anthropic.com']


def fetch():
    # The chats' clones fetch main only (single-branch clones), so the notice branches are asked for by name.
    r = git('fetch', '--prune', REMOTE, '+refs/heads/main:refs/remotes/%s/main' % REMOTE,
            '+refs/heads/wip/*:refs/remotes/%s/wip/*' % REMOTE, ok=False)
    if r.returncode:
        sys.exit('buildsync: could not fetch from %s, so nothing here can be trusted:\n%s' % (REMOTE, r.stderr.strip()))


def build_at(ref=None):
    """BUILD in prototype/build.py at a commit, or in the working tree."""
    if ref is None:
        with io.open(os.path.join(ROOT, BUILD_PY), encoding='utf-8') as f:
            text = f.read()
    else:
        r = git('show', '%s:%s' % (ref, BUILD_PY), ok=False)
        if r.returncode:
            return None
        text = r.stdout
    m = re.search(r'^BUILD = (\d+)\s*$', text, flags=re.M)
    return int(m.group(1)) if m else None


def branch():
    return git('rev-parse', '--abbrev-ref', 'HEAD')


def is_ancestor(a, b):
    return git('merge-base', '--is-ancestor', a, b, ok=False).returncode == 0


def boards(a, b=None):
    """Boards of prototype/out that differ between two commits, or between a commit and the working tree."""
    args = ['diff', '--name-only', a] + ([b] if b else []) + ['--', 'prototype/out']
    return sorted(os.path.basename(p).replace('.dc.html', '') for p in git(*args).split('\n') if p)


def notices(mine=None):
    """Every wip branch on the remote but mine: (name, minutes since its last push, notice, boards, already on main)."""
    out = []
    rows = git('for-each-ref', '--format=%(refname:short)\t%(committerdate:unix)', 'refs/remotes/%s/wip/' % REMOTE)
    now = datetime.datetime.now(datetime.timezone.utc).timestamp()
    for row in [r for r in rows.split('\n') if r]:
        ref, when = row.split('\t')
        name = ref[len(REMOTE) + 1:]
        if name == mine:
            continue
        subjects = [s for s in git('log', '--format=%s', '%s..%s' % (MAIN, ref)).split('\n') if s]
        note = next((s for s in reversed(subjects) if s.startswith('NOTICE ')), subjects[-1] if subjects else '')
        landed = is_ancestor(ref, MAIN)
        base = git('merge-base', MAIN, ref)
        out.append((name, int((now - int(when)) / 60), note, boards(base, ref), landed))
    return out


def print_notices(mine=None):
    rows = notices(mine)
    if not rows:
        print('No other chat has a notice up.')
        return
    print('Other chats with a notice up (a notice informs; nobody waits for one):')
    for name, age, note, changed, landed in rows:
        state = 'already on main: a notice left behind, ignore it' if landed else \
                ('quiet for %d min' % age if age >= QUIET_AFTER_MIN else 'last push %d min ago' % age)
        print('  %s  (%s)' % (name, state))
        if note:
            print('      %s' % note)
        if changed and not landed:
            print('      boards pushed so far: %s' % ', '.join(changed))


def cmd_start(args):
    if len(args) < 3:
        sys.exit('usage: buildsync.py start <chat> <topic> "<what, which screens>"')
    chat, topic, what = args[0], args[1], ' '.join(args[2:]).strip()
    for word in (chat, topic):
        if not re.match(r'^[a-z0-9]+(-[a-z0-9]+)*$', word):
            sys.exit('buildsync: "%s" is not a lower-case word with hyphens (and no build number: the number is not final)' % word)
    if re.search(r'\d{3}', topic):
        sys.exit('buildsync: keep the build number out of the branch name; it is final only at release')
    fetch()
    if not is_ancestor(MAIN, 'HEAD'):
        sys.exit('buildsync: main is ahead of where you are (build %s). Start from it: git checkout main && git pull, '
                 'or git merge %s if you carry work.' % (build_at(MAIN), MAIN))
    name = 'wip/%s-%s' % (chat, topic)
    if branch() != name:
        if git('rev-parse', '--verify', '--quiet', 'refs/heads/' + name, ok=False).returncode == 0:
            git('checkout', name)
        else:
            git('checkout', '-b', name)
    has_notice = any(s.startswith('NOTICE ') for s in git('log', '--format=%s', '%s..HEAD' % MAIN).split('\n'))
    if not has_notice:
        stamp = datetime.datetime.now(datetime.timezone.utc).strftime('%b %d %H:%M UTC')
        # an empty commit made from HEAD's own tree, so that nothing staged or edited rides along
        notice = git(*identity(), 'commit-tree', git('rev-parse', 'HEAD^{tree}'), '-p', 'HEAD', '-m',
                     'NOTICE %s: %s | started %s' % (chat, what, stamp))
        git('reset', '-q', '--soft', notice)
    git('push', '-q', '-u', REMOTE, name)
    n = build_at(MAIN)
    print('Notice is up: %s' % name)
    print('main is at build %s. Work as build %s; the number is final only at release.' % (n, n + 1 if n else '?'))
    print_notices(name)
    print('Before every full test pass and right before the update: python3 buildsync.py check')


def cmd_check(args):
    fetch()
    me = branch()
    main_build, mine_build = build_at(MAIN), build_at()
    base = git('merge-base', 'HEAD', MAIN)
    moved = git('rev-parse', MAIN) != base
    if moved and git('rev-parse', 'HEAD') == base and not git('status', '--porcelain', '--untracked-files=no'):
        print('main is at build %s (%s) and this clone is behind it, with no work of its own: git merge --ff-only %s' % (main_build, git('rev-parse', '--short', MAIN), MAIN))
    elif moved:
        print('MAIN MOVED since your work began: it is at build %s now (%s).' % (main_build, git('rev-parse', '--short', MAIN)))
        for line in git('log', '--format=%h  %s', '%s..%s' % (base, MAIN)).split('\n'):
            print('  ' + line[:230])
        theirs, yours = boards(base, MAIN), boards(base)
        both = [b for b in theirs if b in yours and b != 'Main']
        print('Boards those builds changed: %s' % (', '.join(theirs) or 'none'))
        if both:
            print('You changed these too, so look at them again after the merge: %s' % ', '.join(both))
        print('Bring it in before you test:')
        if mine_build is not None and main_build is not None and mine_build <= main_build and mine_build > (build_at(base) or 0):
            print('  1. python3 buildsync.py renumber      (your build %s is taken; you become %s)' % (mine_build, main_build + 1))
            print('  2. commit, then git merge %s' % MAIN)
        else:
            print('  1. commit, then git merge %s' % MAIN)
        print(MERGE_RECIPE % {'main': MAIN})
        print('Test once, after the merge.')
    else:
        print('main has not moved: build %s (%s).' % (main_build, git('rev-parse', '--short', MAIN)))
    if me.startswith('wip/'):
        remote_ref = 'refs/remotes/%s/%s' % (REMOTE, me)
        if git('rev-parse', '--verify', '--quiet', remote_ref, ok=False).returncode:
            print('Your branch %s is not on GitHub: other chats cannot see that you are building. git push -u %s %s' % (me, REMOTE, me))
        else:
            ahead = int(git('rev-list', '--count', '%s/%s..HEAD' % (REMOTE, me)))
            if ahead:
                print('Your branch has %d commit(s) that are not pushed: git push' % ahead)
    else:
        print('You are on %s, with no notice up. If you are building: python3 buildsync.py start <chat> <topic> "<what>"' % me)
    print_notices(me)
    print('Git cannot see the live prototype: call get_artifact on the master and the engineering copy as well. '
          'If a version is not the one you saw when you started, a build is landing: fetch again in a minute.')
    print('Tests of every build: the five suites in suite/ and, since Dec 30, 2026, the fit gate: from prototype/, '
          'python3 fit_gate.py, which must end "fit gate: PASS" (README, "Other screen sizes").')
    return 1 if moved else 0


# The forms a build number takes in build.py and in the journeys. Anything else is left for the chat to judge.
def forms(n):
    n = str(n)
    return [
        (r'(?<=_)%s(?![0-9])' % n, 'name'),                                  # look_836(  LOG_836_EN  ROWS_836
        (r'(?<![\w.])BUILD = %s(?![0-9])' % n, 'BUILD'),                     # BUILD = 836
        (r'(?<=[Bb]uild )%s(?![0-9])' % n, 'words'),                         # build 836   Build 836:
        (r'(?<=[Bb]uilds )%s(?![0-9])' % n, 'words'),
        (r'(?<![\w])b%s(?![0-9\w])' % n, 'log'),                             # "b836 · ..."
        (r'''(?<=['"])%s(?= \S)''' % n, 'note'),                             # '836 what the pass did'
        (r'(?<![\w.])%s(?= if k\.group\(1\) in ROWS_)' % n, 'chain'),        # 836 if k.group(1) in ROWS_836 else ...
    ]


def renumber_text(base_text, text, old, new):
    """Returns (new text, changed lines, lines that still carry the old number). Only lines the branch added are touched."""
    a, b = base_text.split('\n'), text.split('\n')
    mine = set()
    for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if tag in ('insert', 'replace'):
            mine.update(range(j1, j2))
    changed, left = [], []
    for j in sorted(mine):
        line = b[j]
        for pat, _ in forms(old):
            line = re.sub(pat, lambda m: m.group(0).replace(str(old), str(new)), line)
        if line != b[j]:
            changed.append((j + 1, b[j], line))
            b[j] = line
        if re.search(r'(?<![0-9.])%s(?![0-9])' % old, line):
            left.append((j + 1, line))
    return '\n'.join(b), changed, left


def cmd_renumber(args):
    dry = '--dry-run' in args
    args = [a for a in args if a != '--dry-run']
    fetch()
    base = git('merge-base', 'HEAD', MAIN)
    old, main_build, base_build = build_at(), build_at(MAIN), build_at(base)
    if old is None or main_build is None:
        sys.exit('buildsync: cannot read BUILD in %s' % BUILD_PY)
    new = int(args[0]) if args else main_build + 1
    if git('rev-parse', MAIN) == base and not args:
        sys.exit('buildsync: main has not moved since your work began, or you merged it already. Renumber comes before the merge; '
                 'after it, give the number yourself: buildsync.py renumber <new number> (it still touches only lines main does not have).')
    if base_build is not None and old <= base_build and not args:
        sys.exit('buildsync: BUILD here is %s, the number your work began from. Nothing of yours carries a number yet: '
                 'merge, then take %s.' % (old, main_build + 1))
    if old == new:
        sys.exit('buildsync: you are build %s already.' % old)
    if new <= main_build:
        sys.exit('buildsync: %s is not free; main is at build %s.' % (new, main_build))
    files = [BUILD_PY] + sorted(os.path.relpath(p, ROOT) for p in glob.glob(os.path.join(ROOT, 'suite', '*.js')))
    total = 0
    for rel in files:
        path = os.path.join(ROOT, rel)
        with io.open(path, encoding='utf-8', newline='') as f:
            text = f.read()
        r = git('show', '%s:%s' % (base, rel), ok=False)
        base_text = r.stdout if r.returncode == 0 else ''
        # git show gives the file as stored; compare like with like
        with_trailing = text
        out, changed, left = renumber_text(base_text.rstrip('\n'), with_trailing.rstrip('\n'), old, new)
        if not changed and not left:
            continue
        print('%s: %d line(s) %s' % (rel, len(changed), 'would change' if dry else 'changed'))
        for no, before, after in changed:
            i = next((k for k in range(min(len(before), len(after))) if before[k] != after[k]), 0)
            print('  %5d  %s  ->  %s' % (no, before[max(0, i - 28):i + 40].strip(), after[max(0, i - 28):i + 40].strip()))
        for no, line in left:
            i = re.search(r'(?<![0-9.])%s(?![0-9])' % old, line).start()
            print('  %5d  LEFT ALONE, yours to judge:  %s' % (no, line[max(0, i - 40):i + 44].strip()))
        total += len(changed)
        if not dry and changed:
            with io.open(path, 'w', encoding='utf-8', newline='') as f:
                f.write(out + text[len(text.rstrip('\n')):])
    print('%s build %s -> %s in %d line(s) of yours. Lines that main already has were not touched.' % ('Would move' if dry else 'Moved', old, new, total))
    if not dry:
        print('Next: commit, then git merge %s.' % MAIN)
        print(MERGE_RECIPE % {'main': MAIN})


COPY_DIR = 'prototype/copy'


def copy_findings(build):
    """What a merge can leave wrong in prototype/copy without any error. None when main is not merged in yet (nothing to judge).

    log.json remembers the build each string last changed in, and the NEW COPY tab is drawn from it. After `renumber` it
    still holds the old number for this branch's own strings; a merge that keeps this branch's side keeps that number, and a
    rebuild does not move it, because the strings themselves did not change. registry_<n>.json is written once, by build n:
    a build that was first numbered n and then renumbered leaves its own file of that name behind.
    It happened on Dec 29, 2026: a build begun as 856 was released as 859 with its strings still filed under 856, until
    main's log.json was taken and the build run again."""
    import json
    merging = git('rev-parse', '-q', '--verify', 'MERGE_HEAD', ok=False)
    if not is_ancestor(MAIN, 'HEAD') and not (merging.returncode == 0 and merging.stdout.strip() == git('rev-parse', MAIN)):
        return None
    out = []
    try:
        with io.open(os.path.join(ROOT, COPY_DIR, 'log.json'), encoding='utf-8') as f:
            mine = json.load(f)
        r = git('show', '%s:%s/log.json' % (MAIN, COPY_DIR), ok=False)
        base = json.loads(r.stdout) if r.returncode == 0 else None
    except (IOError, OSError, ValueError):
        return None
    if isinstance(mine, dict) and isinstance(base, dict):
        stale = sorted((k, v.get('build')) for k, v in mine.items()
                       if isinstance(v, dict) and base.get(k) != v and v.get('build') != build)
        if stale:
            out.append('%d string(s) in %s/log.json that this branch added or changed are filed under build %s, not %d (first: %s). '
                       'The NEW COPY tab would show them under another build. Take main\'s file and build again: '
                       'git checkout %s -- %s/log.json && (cd prototype && python3 build.py all)'
                       % (len(stale), COPY_DIR, ', '.join(str(n) for n in sorted(set(n for _, n in stale), key=str)), build, stale[0][0], MAIN, COPY_DIR))
    for path in sorted(glob.glob(os.path.join(ROOT, COPY_DIR, 'registry_*.json'))):
        m = re.search(r'registry_(\d+)\.json$', path)
        if not m or int(m.group(1)) == build:
            continue
        rel = '%s/%s' % (COPY_DIR, os.path.basename(path))
        r = subprocess.run(['git', '-C', ROOT, 'show', '%s:%s' % (MAIN, rel)], capture_output=True)
        if r.returncode:
            continue
        with io.open(path, 'rb') as f:
            if f.read() != r.stdout:
                out.append('%s is not the file build %s wrote (main has another one): git checkout %s -- %s' % (rel, m.group(1), MAIN, rel))
    return out


def cmd_verify(args):
    """Is prototype/build.py whole? Catches what a merge resolved the wrong way loses without any error."""
    with io.open(os.path.join(ROOT, BUILD_PY), encoding='utf-8') as f:
        s = f.read()
    bad = []
    if re.search(r'^(<<<<<<<|>>>>>>>) |^=======$', s, flags=re.M):
        bad.append('conflict markers are still in the file')
    build = build_at()
    en = [int(n) for n in re.findall(r'^LOG_(\d+)_EN = ', s, flags=re.M)]
    es = [int(n) for n in re.findall(r'^LOG_(\d+)_ES = ', s, flags=re.M)]
    rows = [int(n) for n in re.findall(r'^ROWS_(\d+) = ', s, flags=re.M)]
    if build is None or not en or not rows:
        print('verify: cannot find BUILD, the LOG_ lines or the ROWS_ lines. The layout of build.py changed; this check cannot judge it.')
        return 2
    for what, nums in (('LOG_%d_EN', en), ('LOG_%d_ES', es), ('ROWS_%d', rows)):
        for n in sorted(set(nums)):
            if nums.count(n) > 1:
                bad.append('%s is defined %d times; the last one wins and the others are lost' % (what % n, nums.count(n)))
    if set(en) != set(es):
        bad.append('LOG_ lines without their other language: %s' % sorted(set(en) ^ set(es)))
    if max(en) != build:
        bad.append('BUILD is %d but the newest change log entry is LOG_%d' % (build, max(en)))
    gaps = [n for n in range(min(en), build + 1) if n not in en]
    if gaps:
        bad.append('no change log entry for build(s) %s' % gaps)
    lines = [l for l in s.split('\n') if 'for en, es in [' in l]
    if len(lines) != 1:
        bad.append('%d lines build the change log (`entries = ... for en, es in [`); there must be one. A merge that kept both sides leaves two, and only the second counts' % len(lines))
    else:
        pairs = [(int(a), int(b)) for a, b in re.findall(r'\(LOG_(\d+)_EN, LOG_(\d+)_ES\)', lines[0])]
        nums = [a for a, b in pairs]
        if any(a != b for a, b in pairs):
            bad.append('the change log line pairs an EN text with another build\'s ES text')
        if set(en) - set(nums):
            bad.append('the change log line leaves out build(s) %s' % sorted(set(en) - set(nums)))
        if set(nums) - set(en):
            bad.append('the change log line names build(s) with no LOG_ lines: %s' % sorted(set(nums) - set(en)))
        if nums != sorted(nums, reverse=True) or len(nums) != len(set(nums)):
            bad.append('the change log line is not newest first, each build once')
    chains = [l for l in s.split('\n') if re.search(r'\d+ if k\.group\(1\) in ROWS_\d+ else', l)]
    if len(chains) != 1:
        bad.append('%d lines hold the CHANGED_IN chain; there must be one' % len(chains))
    else:
        links = [(int(a), int(b)) for a, b in re.findall(r'(\d+) if k\.group\(1\) in ROWS_(\d+) else', chains[0])]
        nums = [a for a, b in links]
        if any(a != b for a, b in links):
            bad.append('a chain link gives one build\'s number to another build\'s rows')
        if set(rows) - set(nums):
            bad.append('the chain leaves out ROWS_ of build(s) %s' % sorted(set(rows) - set(nums)))
        if set(nums) - set(rows):
            bad.append('the chain names ROWS_ that do not exist: %s' % sorted(set(nums) - set(rows)))
        if nums != sorted(nums, reverse=True) or len(nums) != len(set(nums)):
            bad.append('the chain is not newest first, each build once')
    defs = [(m.group(1), int(m.group(2))) for m in re.finditer(r'^def (\w+?)_(\d{3})\(t, b\):', s, flags=re.M)]
    calls = [(m.group(1), int(m.group(2))) for m in re.finditer(r'^[ \t]+t = (\w+?)_(\d{3})\(t, b\)[ \t]*$', s, flags=re.M)]
    for d in sorted(set(defs), key=lambda d: d[1]):
        if defs.count(d) > 1:
            bad.append('the pass %s_%d is defined %d times' % (d[0], d[1], defs.count(d)))
        if d not in calls:
            bad.append('the pass %s_%d is defined but main() does not call it' % d)
    for c in calls:
        if c not in defs:
            bad.append('main() calls %s_%d, which is not defined' % c)
    if [n for _, n in calls] != sorted(n for _, n in calls):
        bad.append('the pass calls in main() are not in build order: %s' % ', '.join('%s_%d' % c for c in calls[-5:]))
    # A pass takes (t, b) and must hand the board back. When two builds each add a pass at the same place, git folds their
    # closing `return t` lines into one line after the conflict; keeping both sides then leaves the first pass without it.
    # It happened twice on Dec 27, 2026 (builds 838/839 and 839/840).
    try:
        import ast
        for fn in ast.parse(s).body:
            if isinstance(fn, ast.FunctionDef) and [a.arg for a in fn.args.args][:2] == ['t', 'b'] and not isinstance(fn.body[-1], ast.Return):
                bad.append('the pass %s (line %d) does not end with `return t`: it hands back nothing and the build stops in the next pass' % (fn.name, fn.lineno))
    except SyntaxError as e:
        bad.append('build.py does not parse: %s (line %s)' % (e.msg, e.lineno))
    copy = copy_findings(build)
    bad.extend(copy or [])
    if bad:
        print('prototype/build.py is NOT whole (%d finding(s)):' % len(bad))
        for b in bad:
            print('  - ' + b)
        return 1
    print('prototype/build.py is whole: build %d, %d change log entries (%d to %d) on one line, %d row sets in one chain, %d numbered passes all called in order and all returning the board.%s'
          % (build, len(en), min(en), max(en), len(rows), len(defs),
             '' if copy is None else ' The copy log files this branch\'s strings under build %d and the earlier registry files are main\'s.' % build))
    return 0


def cmd_done(args):
    abandon = '--abandon' in args
    fetch()
    me = branch()
    if not me.startswith('wip/'):
        sys.exit('buildsync: you are on %s, not on a wip branch; there is no notice of yours to remove from here.' % me)
    if git('status', '--porcelain', '--untracked-files=no'):
        sys.exit('buildsync: tracked files have changes that are not committed. Commit or drop them first.')
    released = is_ancestor('HEAD', MAIN)
    if not released and not abandon:
        sys.exit('buildsync: %s is not on main yet. Release first (git push %s HEAD:main after the update), '
                 'or use --abandon if this work will not be released.' % (me, REMOTE))
    if git('rev-parse', '--verify', '--quiet', 'refs/remotes/%s/%s' % (REMOTE, me), ok=False).returncode == 0:
        r = git('push', '-q', REMOTE, '--delete', me, ok=False)
        print('Notice removed: %s' % me if r.returncode == 0 else
              'Could not delete %s on GitHub (%s). It does no harm: check calls a branch that is on main a notice left behind.'
              % (me, (r.stderr or '').strip().split('\n')[-1][:120]))
    else:
        print('No notice of yours was on GitHub.')
    if released:
        git('checkout', '-q', 'main')
        r = git('merge', '-q', '--ff-only', MAIN, ok=False)
        git('branch', '-q', '-d', me, ok=False)      # it is on main; the local copy is not needed
        print('The clone is on main at build %s.' % build_at() if r.returncode == 0 else
              'The clone is on main, but main here could not be fast-forwarded: git status')
    print_notices()


def main():
    cmds = {'start': cmd_start, 'check': cmd_check, 'renumber': cmd_renumber, 'verify': cmd_verify, 'done': cmd_done}
    if len(sys.argv) < 2 or sys.argv[1] not in cmds:
        print(__doc__)
        sys.exit(0 if len(sys.argv) < 2 or sys.argv[1] in ('-h', '--help', 'help') else 2)
    sys.exit(cmds[sys.argv[1]](sys.argv[2:]) or 0)


if __name__ == '__main__':
    main()
