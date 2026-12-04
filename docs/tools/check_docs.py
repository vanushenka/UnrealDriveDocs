#!/usr/bin/env python3
"""Docs check: the agents' docs hold together -- every pointer resolves, every rule's glob matches a file, every doc is on
the map, the package names no internal doc, retired folders stay gone, and every rule keeps its budget.

A template: a project copies it into its own repository (the docs gate lives with the code the docs describe) and adapts
the block at the top, which holds every project-specific choice.

The current docs, which it reads, are CURRENT (by default AGENTS.md, CLAUDE.md, `.claude/`, and under `Docs/` the map and
the folders of what is true now), less the working material WORKING names. KEEP_THEIR_WORDS (by default the history, the
plans and the decisions) keep the words they were written in: `--report` lists their dead pointers without failing.

  (a) a pointer resolves: a path under one of DOC_ROOTS (`Docs/...`, `.claude/...`; either slash; a glob matches a file),
      a relative markdown link, and a bare `Name.md` that no word character, `-`, `.` or slash precedes -- the last by
      name against the repository's files, or EXTERNAL. A path after a slash is this repository's only when the folder
      before it is the repository's own (`<repo>/Docs/...`). The map's moved-paths table (between MOVED_BEGIN and
      MOVED_END) is exempt.
  (b) every glob of a rule's `paths:` (the rules of RULES_DIR) matches a file.
  (c) every doc under ON_THE_MAP is named by the map (MAP) or by the README of a folder above it; a README by its
      folder's name.
  (d) the package (shipped_files) names no internal doc: a path under DOC_ROOTS that it does not ship (PRODUCT is
      exempt), a `.claude/...` path, or the bare name of CLAUDE.md, AGENTS.md or a doc under DOC_ROOTS it does not ship.
  (e) no RETIRED folder exists: its files moved, and the map's moved-paths table says where.
  (f) a rule keeps its budget: at most RULE_BUDGET bytes (LF line ends), and no step label (STEP), date or commit hash
      outside code spans -- a rule loads with every file it matches; the detail lives in a doc, the history in git.

Usage (from anywhere inside the repository):  python -I -X utf8 <its path>/check_docs.py [--report]
Output: nothing and exit 0 when clean; one `file:line: problem` line per fault and exit 1 otherwise; exit 2 when git
fails. Reads tracked and untracked (not ignored) files, so a new file counts before it is staged.

Adopting it: copy it into the repository, adapt the block at the top, run it once with `--report` as a baseline, fix or
allow-list (EXTERNAL, PRODUCT, WORKING) what it finds, and add it to the gate.
"""
import os
import posixpath
import re
import subprocess
import sys
from urllib.parse import unquote

# ---- ADAPT TO THE PROJECT ----
# Every project-specific choice of the check is here; the code below reads these names when main() runs.
# Paths are relative to the repository's top, with '/'; a folder prefix ends in '/'.

# This repository: the published site is `docs/source/` (Sphinx checks its own links when it builds); the writers' and
# agents' docs are AGENTS.md, CLAUDE.md, `docs/*.md` and `docs/capture/README.md`; AGENTS.md is their map.

# The top folders whose paths the docs cite as pointers; (a) checks every `docs/...` path. Not `.claude`: the site
# names a user's own `.claude/...` files (the AI agents page), which (d) would take for this repository's.
DOC_ROOTS = ('docs',)
# The docs that say what is true now; (a) reads them.
CURRENT = ('AGENTS.md', 'CLAUDE.md', '.claude/', 'docs/')
# The docs that keep the words they were written in; only --report lists their dead pointers.
KEEP_THEIR_WORDS = ()
# A regex of working-material folders every check skips (None: none): the site's pages, and the capture tooling's
# shot lists, storyboards, models and code (its manual, docs/capture/README.md, is checked).
WORKING = r'^docs/(?:source/|capture/(?!README\.md$))'
# (c): every doc under these folders is named by the map or by the README of a folder above it.
ON_THE_MAP = ('docs/',)
# Doc folders that are product data and ship on purpose, exempt from (d), e.g. ('Docs/schema/',).
PRODUCT = ()
# (e): folders that must not come back after their files moved, e.g. ('Docs/Dev',); () turns (e) off.
RETIRED = ()
# The map of the docs: (c) and the moved-paths table.
MAP = 'AGENTS.md'
# The markers around the map's moved-paths table (old path -> new path), which (a) leaves alone.
MOVED_BEGIN, MOVED_END = '<!-- moved:begin -->', '<!-- moved:end -->'
# Bare doc names the docs cite that live outside the repository: {'Name.md': 'where it is'}; a stale entry fails.
EXTERNAL = {}
# The rules (b) and (f) check: markdown whose `paths:` frontmatter names the files it loads with. This repository has
# no path-scoped rules; the core, AGENTS.md, loads with every session, so (f) holds it instead (a path prefix that
# matches only that file): its budget, and no dates or commit hashes.
RULES_DIR = 'AGENTS.md'
# (f): the bytes (LF) the core may hold -- about 150 lines.
RULE_BUDGET = 12288
# (f): the project's step-label regex (None: off), e.g. r'\b(?:[A-Z]{1,3}\d{1,3}[a-z]?)\b' with NOT_A_STEP = {'MD5'}.
STEP = None
# Words STEP matches that are not step labels.
NOT_A_STEP = set()
# (f): a date -- ISO YYYY-MM-DD, dd.mm and dd.mm.yyyy (a version such as 1.12.05 is not one).
DATE = (r'(?<!\d)\d{4}-(?:0[1-9]|1[0-2])-(?:0[1-9]|[12]\d|3[01])(?!\d)'
        r'|(?<![\d.])(?:0[1-9]|[12]\d|3[01])\.(?:0[1-9]|1[0-2])(?:\.\d{4})?(?!\d|\.\d)')
# (f): a commit hash -- 8 to 12 lowercase hex digits.
HASH = r'\b[0-9a-f]{8,12}\b'
# The extensions of the shipped files (d) reads as text.
TEXT = ('.md', '.txt', '.json', '.ini', '.cfg', '.toml', '.yaml', '.yml', '.py', '.ps1', '.sh', '.bat', '.cmd', '.h',
        '.hpp', '.inl', '.c', '.cc', '.cpp', '.cs', '.js', '.ts', '.html', '.uplugin')


def shipped_files(root):
    """(d): the repository paths the package ships; an empty set turns (d) off. Two ways, for example:

    a list of globs --
        globs = ('Source/**', 'Config/*.ini', 'README.md')
        return {p for p in git(root, 'ls-files', '-z').split('\0') if p and any(glob_regex(g).match(p) for g in globs)}

    or the list a test of the package already keeps (one Unreal plugin imports its package-shape test, so the gate and
    the test never disagree on what ships; add `import importlib.util`) --
        spec = importlib.util.spec_from_file_location('package_shape', os.path.join(root, 'Tests/test_package_shape.py'))
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return set(module.package(root))
    """
    # The site: its readers have none of the writers' docs. The MR Network specification is left out: it is a generated
    # copy (docs/tools/sync_mrn_spec.py), whose every page names its generator in a comment the site does not show.
    return {p for p in git(root, 'ls-files', '-z').split('\0')
            if p.startswith('docs/source/') and not p.startswith('docs/source/spec/mrn/')}

# ---- END OF THE BLOCK TO ADAPT ----


LINK = re.compile(r'\]\(([^)\s]+)')
CODE_SPAN = re.compile(r'`[^`\n]*`')
CODE_IN_PROSE = re.compile(r'`(?:[^`\n]|\n(?![ \t]*\n))*`')  # a code span may wrap within its paragraph
NAME = re.compile(r'(?<![A-Za-z0-9_.\-/\\])([A-Za-z0-9_][A-Za-z0-9_.\-]*\.md)(?![A-Za-z0-9_])')


def doc_path_regex():
    """A path under one of DOC_ROOTS: either slash, globs allowed, not inside a longer word."""
    roots = '|'.join(re.escape(r) for r in DOC_ROOTS)
    return re.compile(r'(?<![A-Za-z0-9_.\-~])((?:%s)(?:[/\\][A-Za-z0-9_.\-*?{},]+)+[/\\]?)' % roots)


def moved_regex():
    return re.compile(re.escape(MOVED_BEGIN) + r'.*?' + re.escape(MOVED_END), re.S)


def git(root, *args):
    return subprocess.run(['git', '-C', root] + list(args), check=True, capture_output=True,
                          encoding='utf-8').stdout


def glob_regex(glob, flags=0):
    """A glob as a regex of a whole '/'-path: `**` any depth including none, `*` within one segment, `?`, `{a,b}`."""
    out, i = '', 0
    while i < len(glob):
        if glob.startswith('**/', i):
            out, i = out + '(?:[^/]+/)*', i + 3
        elif glob.startswith('**', i):
            out, i = out + '.*', i + 2
        elif glob[i] == '*':
            out, i = out + '[^/]*', i + 1
        elif glob[i] == '?':
            out, i = out + '[^/]', i + 1
        elif glob[i] == '{' and '}' in glob[i:]:
            j = glob.index('}', i)
            out, i = out + '(?:%s)' % '|'.join(re.escape(p) for p in glob[i + 1:j].split(',')), j + 1
        else:
            out, i = out + re.escape(glob[i]), i + 1
    return re.compile(out + r'/?\Z', flags)


class Tree:
    def __init__(self, root):
        self.root = root
        self.name = posixpath.basename(root.replace('\\', '/').rstrip('/'))  # the repository's own folder
        # -z: a path is never quoted, whatever its characters and core.quotepath.
        listed = git(root, 'ls-files', '-z', '--cached', '--others', '--exclude-standard').split('\0')
        self.files = {p for p in listed if p and os.path.isfile(os.path.join(root, p))}
        self.dirs = set()
        for p in self.files:
            d = posixpath.dirname(p)
            while d and d not in self.dirs:
                self.dirs.add(d)
                d = posixpath.dirname(d)
        self.names = {}
        for p in self.files:
            self.names.setdefault(posixpath.basename(p), []).append(p)

    def exists(self, path):
        path = path.rstrip('/')
        if any(c in path for c in '*?{'):
            rx = glob_regex(path)
            return any(rx.match(p) for p in self.files) or any(rx.match(d) for d in self.dirs)
        return path in self.files or path in self.dirs

    def text(self, rel):
        with open(os.path.join(self.root, rel), 'rb') as f:
            raw = f.read()
        if b'\0' in raw[:8192]:
            return None
        return raw.decode('utf-8', errors='replace')


def under(rel, prefixes):
    return any(rel == p or rel.startswith(p) for p in prefixes)


def working(rel):
    return WORKING is not None and re.match(WORKING, rel) is not None


def clean_path(raw):
    p = raw.replace('\\', '/')
    while p and p[-1] in '.,;:':
        p = p[:-1]
    if '{' in p and '}' not in p:
        p = p[:p.index('{')]
    return p


def repo_path(tree, text, start):
    """A DOC_ROOTS path at text[start:] is this repository's: at a word's start, or right after the repository's own
    folder name (`<repo>/Docs/...`, in any case); after another folder it is another repository's path."""
    if start and text[start - 1] in '/\\':
        before = text[:start - 1]
        k = len(before) - len(tree.name)
        return (k >= 0 and before[k:].lower() == tree.name.lower()
                and (k == 0 or not (before[k - 1].isalnum() or before[k - 1] in '_.-')))
    return True


def lines_of(text):
    """[(line number, line)], the map's moved-paths table blanked."""
    text = moved_regex().sub(lambda m: '\n' * m.group(0).count('\n'), text)
    return list(enumerate(text.split('\n'), 1))


def pointers(tree, rel, text):
    """[(line, kind, pointer)] of one doc. A markdown link is looked for outside code (`[](const F& A)` is a lambda)."""
    path_rx = doc_path_regex()
    out = []
    fenced = False
    for n, line in lines_of(text):
        if line.lstrip().startswith('```'):
            fenced = not fenced
        for m in path_rx.finditer(line):
            if repo_path(tree, line, m.start(1)):
                out.append((n, 'path', clean_path(m.group(1))))
        if rel.endswith('.md') and not fenced:
            for m in LINK.finditer(CODE_SPAN.sub(lambda s: ' ' * len(s.group(0)), line)):
                out.append((n, 'link', m.group(1)))
        for m in NAME.finditer(line):
            out.append((n, 'name', m.group(1)))
    return out


def dead(tree, rel, kind, pointer):
    """Why a pointer resolves to nothing, or None."""
    if kind == 'path':
        if not tree.exists(pointer):
            return 'no such path: %s' % pointer
    elif kind == 'link':
        target = pointer
        if re.match(r'^[A-Za-z][A-Za-z0-9+.\-]*:', target) or target.startswith(('#', '/', '<')):
            return None
        target = unquote(target.split('#', 1)[0])
        if not target:
            return None
        resolved = posixpath.normpath(posixpath.join(posixpath.dirname(rel), target))
        if not tree.exists(resolved):
            return 'dead link: %s' % pointer
    elif kind == 'name':
        if pointer not in tree.names and pointer not in EXTERNAL:
            return 'no such document: %s' % pointer
    return None


def current_docs(tree):
    return sorted(p for p in tree.files if p.endswith('.md') and under(p, CURRENT) and not working(p))


def check_pointers(tree, faults):
    cited = set()
    for rel in current_docs(tree):
        text = tree.text(rel)
        if text is None:
            continue
        for n, kind, pointer in pointers(tree, rel, text):
            if kind == 'name' and pointer in EXTERNAL:
                cited.add(pointer)
            why = dead(tree, rel, kind, pointer)
            if why:
                faults.append('%s:%d: %s' % (rel, n, why))
    for name in sorted(EXTERNAL):
        if name in tree.names:
            faults.append('%s: EXTERNAL names %s, which the repository holds: %s' % (
                script_path(tree), name, ', '.join(sorted(tree.names[name]))))
        elif name not in cited:
            faults.append('%s: EXTERNAL names %s, which no current doc cites' % (script_path(tree), name))


def script_path(tree):
    """This script's path for a fault in its own tables: from the repository's top, like every fault's, when the script
    is in the repository (where a project keeps it); whole otherwise."""
    here = os.path.abspath(__file__)
    top = os.path.normcase(os.path.abspath(tree.root)) + os.sep
    rel = here[len(top):] if os.path.normcase(here).startswith(top) else here
    return rel.replace(os.sep, '/')


def rule_globs(text):
    lines = text.split('\n')
    if not lines or lines[0].strip() != '---':
        return []
    out, inside = [], False
    for n, line in enumerate(lines[1:], 2):
        if line.strip() == '---':
            break
        if re.match(r'^paths\s*:', line):
            inside = True
            continue
        if inside:
            m = re.match(r'^\s+-\s*["\']?([^"\']+?)["\']?\s*$', line)
            if m:
                out.append((n, m.group(1)))
            elif line.strip():
                inside = False
    return out


HISTORY_KINDS = ('a step label', 'a date', 'a commit hash')


def history_matches(text):
    """(kind, match) of each step label, date and commit hash of a text's prose, the match at its place in the text: code
    spans are blanked out (a test's name may carry a label)."""
    prose = CODE_IN_PROSE.sub(lambda s: re.sub(r'[^\n]', ' ', s.group(0)), text)
    for kind, rx in zip(HISTORY_KINDS, (STEP, DATE, HASH)):
        for m in re.finditer(rx, prose) if rx else ():
            if kind != 'a step label' or m.group(0) not in NOT_A_STEP:
                yield kind, m


def history_marks(text):
    """The step labels, dates and commit hashes of a text's prose (history_matches), a list of each kind."""
    marks = {kind: [] for kind in HISTORY_KINDS}
    for kind, m in history_matches(text):
        marks[kind].append(m.group(0))
    return tuple(marks[kind] for kind in HISTORY_KINDS)


def rules(tree):
    return sorted(p for p in tree.files if p.startswith(RULES_DIR) and p.endswith('.md'))


def check_rules(tree, faults):
    for rel in rules(tree):
        text = tree.text(rel)
        for n, glob in rule_globs(text):
            rx = glob_regex(glob)
            if not any(rx.match(p) for p in tree.files):
                faults.append('%s:%d: the glob matches no file: %s' % (rel, n, glob))
        size = len(text.replace('\r\n', '\n').encode('utf-8'))
        if size > RULE_BUDGET:
            faults.append('%s: %d bytes, over the rules\' budget of %d -- keep the must / never, move the detail into a doc'
                          % (rel, size, RULE_BUDGET))
        for kind, found in zip(HISTORY_KINDS, history_marks(text)):
            if found:
                faults.append('%s: %s in a rule: %s -- the history is in git' % (rel, kind, ', '.join(sorted(set(found)))))


def check_map(tree, faults):
    texts = {}

    def names_in(rel):
        if rel not in texts:
            texts[rel] = (tree.text(rel) or '') if rel in tree.files else ''
        return texts[rel]

    top = posixpath.dirname(MAP)
    for rel in sorted(p for p in tree.files if p.endswith('.md') and under(p, ON_THE_MAP) and not working(p)):
        # A doc is named by the README of a folder above it (a module's card, an index) or by the map; a README is
        # named by its folder's name, a doc by its file name.
        folder = posixpath.dirname(rel)
        readme = posixpath.basename(rel) == 'README.md'
        base = posixpath.basename(folder) if readme else posixpath.basename(rel)
        if readme:
            folder = posixpath.dirname(folder)
        holders = []
        while folder and folder != top and (not top or folder.startswith(top + '/')):
            holders.append(folder + '/README.md')
            folder = posixpath.dirname(folder)
        holders.append(MAP)
        word = re.compile(r'(?<![A-Za-z0-9_.\-])%s(?![A-Za-z0-9_\-])' % re.escape(base))
        if not any(word.search(names_in(h)) for h in holders if h != rel):
            faults.append('%s: on no map (%s)' % (rel, ' or '.join(h for h in holders if h != rel)))


def check_package(tree, faults):
    shipped = set(shipped_files(tree.root))
    if not shipped:
        return
    shipped_names = {posixpath.basename(p) for p in shipped}
    shipped_dirs = set()
    for p in shipped:
        d = posixpath.dirname(p)
        while d and d not in shipped_dirs:
            shipped_dirs.add(d)
            d = posixpath.dirname(d)
    roots = tuple(r + '/' for r in DOC_ROOTS)
    internal = {posixpath.basename(p) for p in tree.files if p.endswith('.md') and under(p, roots)
                and not under(p, PRODUCT) and p not in shipped} | {'CLAUDE.md', 'AGENTS.md'}
    path_rx = doc_path_regex()
    for rel in sorted(shipped):
        if not rel.lower().endswith(TEXT) or not os.path.isfile(os.path.join(tree.root, rel)):
            continue
        text = tree.text(rel)
        if text is None:
            continue
        for n, line in enumerate(text.split('\n'), 1):
            for m in path_rx.finditer(line):
                if not repo_path(tree, line, m.start(1)):
                    continue
                p = clean_path(m.group(1)).rstrip('/')
                if p.split('/')[0] == '.claude':
                    faults.append('%s:%d: the package names the agents\' folder: %s' % (rel, n, p))
                elif not under(p + '/', PRODUCT) and p not in shipped and p not in shipped_dirs:
                    faults.append('%s:%d: the package names a doc it does not ship: %s' % (rel, n, p))
            for m in NAME.finditer(line):
                name = m.group(1)
                if name in internal and name not in shipped_names:
                    faults.append('%s:%d: the package names an internal doc: %s' % (rel, n, name))


def check_retired(tree, faults):
    for p in RETIRED:
        if os.path.exists(os.path.join(tree.root, p)):
            faults.append('%s: exists again -- its files moved (%s, the moved-paths table)' % (p, MAP))


def report(tree):
    print('== rules: size (LF), ~tokens, step labels / dates / hashes outside code spans; the budget is %d bytes'
          % RULE_BUDGET)
    for rel in rules(tree):
        text = tree.text(rel)
        size = len(text.replace('\r\n', '\n').encode('utf-8'))
        steps, dates, hashes = history_marks(text)
        print('%-40s %6.1f KB %6d  %4d / %3d / %3d' % (rel, size / 1024, size // 4, len(steps), len(dates), len(hashes)))
    print('== docs over 50 KB')
    roots = tuple(r + '/' for r in DOC_ROOTS)
    for rel in sorted(p for p in tree.files if p.endswith('.md') and under(p, roots)):
        size = os.path.getsize(os.path.join(tree.root, rel))
        if size > 50 * 1024:
            print('%-60s %6.1f KB' % (rel, size / 1024))
    print('== dead pointers where the words are kept (%s)' % ', '.join(p.rstrip('/').split('/')[-1] for p in KEEP_THEIR_WORDS))
    for rel in sorted(p for p in tree.files if p.endswith('.md') and under(p, KEEP_THEIR_WORDS)):
        text = tree.text(rel)
        if text is None:
            continue
        for n, kind, pointer in pointers(tree, rel, text):
            why = dead(tree, rel, kind, pointer)
            if why:
                print('%s:%d: %s' % (rel, n, why))


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    try:
        root = git(os.getcwd(), 'rev-parse', '--show-toplevel').strip()
        tree = Tree(root)
    except (OSError, subprocess.CalledProcessError) as e:
        print('git failed: %s' % e)
        return 2
    faults = []
    check_pointers(tree, faults)
    check_rules(tree, faults)
    check_map(tree, faults)
    check_package(tree, faults)
    check_retired(tree, faults)
    for f in faults:
        print(f)
    if '--report' in argv:
        report(tree)
    return 1 if faults else 0


if __name__ == '__main__':
    # A fault names paths and pointers, which may hold any character; a pipe's default code page on Windows would fail.
    sys.stdout.reconfigure(encoding='utf-8', errors='backslashreplace')
    sys.exit(main())
