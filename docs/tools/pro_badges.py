"""Replace the old Pro / Experimental text markers in docs/source/**/*.md with the MyST substitutions
{{pro}} and {{experimental}} (defined in docs/source/conf.py as sphinx-design badges).

    python docs/tools/pro_badges.py          # rewrite in place
    python docs/tools/pro_badges.py --check  # list what would change, write nothing

Bytes in, bytes out: each file keeps its own line endings. Skipped: the Fab store page (not part of the site)
and, in the release notes, everything above the v4.0.0 heading (history).
"""
import re
import sys
from pathlib import Path

SOURCE = Path(__file__).resolve().parent.parent / 'source'
SKIP = {'FAB_STORE_PAGE.md'}
HISTORY_END = {'reference/ReleaseNotes.md': b'\n## v4.0.0'}

# Order matters: the longest marker first.
RULES = [
    (re.compile(rb'\*\(Pro, Experimental\)\*'), b'{{pro}} {{experimental}}'),
    (re.compile(rb'\*\(Pro(?: feature\.)?\)\*'), b'{{pro}}'),
    # a plain "(Pro)" after a word, a closing bracket or a bold run: a title or running-text marker
    (re.compile(rb'(?<=[^\s(]) \(Pro\)'), b' {{pro}}'),
]


def convert(data: bytes) -> bytes:
    for pattern, repl in RULES:
        data = pattern.sub(repl, data)
    return data


def main() -> int:
    check = '--check' in sys.argv[1:]
    changed = 0
    for path in sorted(SOURCE.rglob('*.md')):
        rel = path.relative_to(SOURCE).as_posix()
        if rel in SKIP:
            continue
        data = path.read_bytes()
        marker = HISTORY_END.get(rel)
        if marker:
            cut = data.find(marker)
            if cut < 0:
                raise SystemExit(f'{rel}: heading {marker!r} not found')
            head, tail = data[:cut], data[cut:]
        else:
            head, tail = b'', data
        new = head + convert(tail)
        if new != data:
            changed += 1
            print(rel)
            if not check:
                path.write_bytes(new)
    print(f'{changed} file(s) {"would change" if check else "changed"}')
    return 0


if __name__ == '__main__':
    sys.exit(main())
