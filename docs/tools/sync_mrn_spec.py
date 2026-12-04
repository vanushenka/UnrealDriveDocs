#!/usr/bin/env python3
"""Publish the MR Network specification as a section of the site, one page per chapter.

    python docs/tools/sync_mrn_spec.py [--plugin <plugin root>] [--check]

The plugin's specification stays the one source; the pages written here are a
generated copy. --check writes nothing and exits 1 when the copy is stale.
The plugin's folder is --plugin, or else the environment variable METAROAD_PLUGIN;
with neither the tool exits with an error.
"""
import argparse
import os
import re
import sys
from pathlib import Path

SPEC_REL = "Docs/mrn/MR-Specification.md"
OUT_REL = "source/spec/mrn"
GENERATED = ("<!-- Generated from the MetaRoad MR Network specification by "
             "docs/tools/sync_mrn_spec.py. Do not edit by hand. -->")
KNOWN_LANGS = {"json", "text", "python", "c", "cpp", "bash", "xml", "yaml", "abnf"}

CHAPTER = re.compile(r"^## (\d+|Appendix [A-Z])\.\s+(.+?)\s*$")
SUBHEAD = re.compile(r"^(#{3,6}) (\d+\.\d+)\s")
FENCE = re.compile(r"^(\s*)(`{3,})(\S*)\s*$")
CODE_SPAN = re.compile(r"(`[^`\n]*`)")
REF = re.compile(r"(?<!RFC \d{4} )\b([Ss]ections?) (\d+(?:\.\d+)*(?:(?:, | and |, and )\d+(?:\.\d+)*)*)")
NUMBER = re.compile(r"\d+(?:\.\d+)*")
APPENDIX = re.compile(r"\bAppendix ([A-Z])\b")


def slug(text):
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")


def target(number):
    return "mrn-" + number.lower().replace(".", "-").replace("appendix ", "appendix-")


def split_chapters(lines):
    """Return (preamble lines, [(key, title, body lines)])."""
    pre, chapters, cur, in_fence = [], [], None, False
    for line in lines:
        if FENCE.match(line):
            in_fence = not in_fence
        m = None if in_fence else CHAPTER.match(line)
        if m:
            cur = (m.group(1), m.group(2), [])
            chapters.append(cur)
        elif cur is None:
            pre.append(line)
        else:
            cur[2].append(line)
    return pre, chapters


def page_name(key, title):
    if key.startswith("Appendix"):
        return "appendix-%s-%s" % (key[-1].lower(), slug(title))
    return "%02d-%s" % (int(key), slug(title))


def map_fence_lang(lang, body):
    if not lang or lang in KNOWN_LANGS:
        return lang
    try:
        from pygments.lexers import get_lexer_by_name
        get_lexer_by_name(lang)
        return lang
    except Exception:
        pass
    import json
    try:
        json.loads("\n".join(body))
        return "json"
    except ValueError:
        return "text"


def link_refs(line, pages, used):
    """Turn 'section 5.2' style references into {ref} links; ambiguous ones stay text."""
    def number_link(m):
        n = m.group(0)
        if n in pages["numbers"]:
            used.add(n)
            return "{ref}`%s <%s>`" % (n, target(n))
        return n

    def sec(m):
        return m.group(1) + " " + NUMBER.sub(number_link, m.group(2))

    def app(m):
        key = "Appendix " + m.group(1)
        if key in pages["numbers"]:
            used.add(key)
            return "{ref}`%s <%s>`" % (key, target(key))
        return m.group(0)

    out = []
    for part in CODE_SPAN.split(line):
        if part.startswith("`"):
            out.append(part)
        else:
            out.append(APPENDIX.sub(app, REF.sub(sec, part)))
    return "".join(out)


def transform_body(lines, pages, used):
    out, in_fence, fence_ticks = [], False, None
    i = 0
    while i < len(lines):
        line = lines[i]
        m = FENCE.match(line)
        if m and not in_fence:
            j = i + 1
            while j < len(lines) and not re.match(r"^\s*%s\s*$" % m.group(2), lines[j]):
                j += 1
            lang = map_fence_lang(m.group(3), lines[i + 1:j])
            out.append("%s%s%s" % (m.group(1), m.group(2), lang))
            out.extend(lines[i + 1:j + 1])
            i = j + 1
            continue
        sub = SUBHEAD.match(line)
        if sub:
            number = sub.group(2)
            line = line[1:]
            if number in pages["numbers"]:
                out.append("(%s)=" % target(number))
                out.append("")
        elif line.startswith("#"):
            line = line[1:]
        out.append(link_refs(line, pages, used))
        i += 1
    while out and (not out[-1].strip() or out[-1].strip() == "---"):
        out.pop()
    return out


def build(plugin):
    spec_dir = plugin / "Docs" / "mrn"
    text = (plugin / SPEC_REL).read_bytes().decode("utf-8").replace("\r\n", "\n")
    lines = text.split("\n")
    pre, chapters = split_chapters(lines)
    numbers = {c[0] for c in chapters}
    for key, _, body in chapters:
        for line in body:
            m = SUBHEAD.match(line)
            if m:
                numbers.add(m.group(2))
    pages = {"numbers": numbers}
    names = [(c, page_name(c[0], c[1])) for c in chapters]

    files, used = {}, set()
    for (key, title, body), name in names:
        used_here = set()
        heading = "# %s. %s" % (key, title)
        content = transform_body(body, pages, used_here)
        used |= used_here
        files[name + ".md"] = [GENERATED, "", "(%s)=" % target(key), "", heading] + content
    # Keep a target only where some link points at it.
    unused = re.compile(r"^\((mrn-[a-z0-9-]+)\)=$")
    for name, lines_ in files.items():
        kept, k = [], 0
        while k < len(lines_):
            m = unused.match(lines_[k])
            if m and not any(m.group(1) == target(u) for u in used):
                k += 2
                continue
            kept.append(lines_[k])
            k += 1
        files[name] = kept

    # Index: the H1, the preamble without the contents list, the toctree, the files.
    h1 = pre[0]
    rest, skip = [], False
    for line in pre[1:]:
        if line.startswith("<!--"):
            continue
        if line.strip() == "**Contents**":
            skip = True
            continue
        if skip:
            if line.startswith(("- ", "  ")) or not line.strip():
                continue
            skip = False
        rest.append(line)
    while rest and (not rest[-1].strip() or rest[-1].strip() == "---"):
        rest.pop()
    rest = [link_refs(l, pages, set()) for l in rest]
    examples = sorted((spec_dir / "examples").glob("*.mrn"))
    index = [GENERATED, "", h1, ""] + rest + ["", "```{toctree}", ":maxdepth: 1", "", *[n for _, n in names], "```", "",
             "## Files", "", "- {download}`mr.schema.json <mr.schema.json>`: the JSON Schema"]
    index += ["- {download}`examples/%s <examples/%s>`" % (e.name, e.name) for e in examples]
    files["index.md"] = index
    out = {k: ("\n".join(v) + "\n").encode("utf-8") for k, v in files.items()}
    out["mr.schema.json"] = (spec_dir / "mr.schema.json").read_bytes()
    for e in examples:
        out["examples/" + e.name] = e.read_bytes()
    return out


def stale_files(out_dir, wanted):
    """Generated pages no longer produced, and examples no longer in the source."""
    stale = []
    for p in out_dir.rglob("*"):
        if not p.is_file():
            continue
        rel = p.relative_to(out_dir).as_posix()
        if rel in wanted:
            continue
        if p.suffix == ".md" and p.read_bytes().startswith(GENERATED.encode("utf-8")):
            stale.append(p)
        elif p.parent.name == "examples" and p.suffix == ".mrn":
            stale.append(p)
    return stale


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--plugin", default=os.environ.get("METAROAD_PLUGIN"),
                    help="the MetaRoad plugin's folder (default: environment variable METAROAD_PLUGIN)")
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()
    if not args.plugin:
        sys.exit("sync_mrn_spec.py: pass --plugin <the MetaRoad plugin's folder> or set METAROAD_PLUGIN")
    out_dir = Path(__file__).resolve().parent.parent / OUT_REL
    files = build(Path(args.plugin))
    stale = stale_files(out_dir, files) if out_dir.exists() else []
    changed = [k for k, v in files.items()
               if not (out_dir / k).is_file() or (out_dir / k).read_bytes() != v]
    if args.check:
        for k in changed:
            print("differs:", k)
        for p in stale:
            print("stale:", p.relative_to(out_dir).as_posix())
        sys.exit(1 if changed or stale else 0)
    for k in changed:
        path = out_dir / k
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(files[k])
    for p in stale:
        p.unlink()
    print("%d files written, %d removed, %d unchanged" % (len(changed), len(stale), len(files) - len(changed)))


if __name__ == "__main__":
    main()
