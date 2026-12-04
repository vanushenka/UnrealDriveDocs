"""Writes one HTML sheet of every picture of the shot lists, with its state, for a review.

    python docs/tools/make_sheet.py <out folder> [--root <repo>]

Reads docs/capture/shots/<section>/*.json and docs/capture/placeholders.json, finds the page that links each picture,
and writes <out folder>/index.html: a table of counts by kind and state, then every picture under its section and page,
marked ready, placeholder (a card of docs/tools/placeholder.py), legacy (an older version's picture carried as it is,
`legacy` in its entry) or missing (no file), with its Russian description.
The sheet links the pictures where they are, so it is opened from the same machine. Keep <out folder> outside the
repository. Problems (a shot list that does not read, a picture no page links) go to stderr.
"""
import argparse
import datetime
import hashlib
import html
import json
import pathlib
import re
import sys
import urllib.parse

# The sections in the site's order, with the titles the sheet shows; a shot folder not named here follows them,
# titled by its folder name.
SECTIONS = [("intro", "Введение"), ("start", "Быстрый старт"), ("concepts", "Основные понятия"),
            ("editor", "Редактор"), ("roads", "Дороги"), ("junctions", "Перекрёстки"),
            ("details", "Детали поверхности"), ("attributes", "Атрибуты"),
            ("profiles", "Профили и пресеты"), ("bake", "Сборка и запекание"),
            ("io", "Импорт и экспорт"), ("integrations", "Интеграции"), ("runtime", "Runtime и API")]
KINDS = {"diagram": "Схема", "model": "Рисунок модели", "screenshot": "Снимок окна или панели",
         "still": "Кадр вьюпорта", "video": "Видео"}
STATUS = {"ready": ("Готово", "готово", "ok"), "placeholder": ("Заглушка", "заглушка", "ph"),
          "legacy": ("Из версии 3", "из версии 3", "lg"), "missing": ("Нет файла", "нет файла", "no")}

CSS = """
body{background:#eceef0;font-family:'Segoe UI',system-ui,sans-serif;margin:0;padding:24px;color:#222}
h1{margin:0 0 4px}h2{margin:36px 0 8px;border-bottom:2px solid #bbb;padding-bottom:4px}
h3{margin:20px 0 8px}h3 small{font-weight:normal;color:#666;font-size:12px;margin-left:8px}
table{border-collapse:collapse;background:#fff}td,th{border:1px solid #ccc;padding:4px 12px;text-align:right}
th:first-child,td:first-child{text-align:left}
.grid{display:grid;grid-template-columns:repeat(3,420px);gap:16px}
.card{background:#fff;border-radius:6px;padding:10px;box-shadow:0 1px 3px #0003;width:400px}
.card img,.card video{width:100%;display:block;background:#f4f4f4}
.empty{border:2px solid #c33;min-height:160px;padding:8px;font-size:13px;color:#a22;box-sizing:border-box}
.name{font-family:Consolas,monospace;font-size:12px;margin-top:6px;word-break:break-all}
.chip{display:inline-block;border-radius:10px;padding:1px 9px;font-size:12px;color:#fff;margin-left:6px}
.ok{background:#2e8b3d}.ph{background:#808080}.lg{background:#b8860b}.no{background:#c33}
.ru{font-size:11px;color:#555;margin-top:4px}
"""


def url(p):
    return "file:///" + urllib.parse.quote(p.as_posix(), safe="/:")


def sha1(p):
    return hashlib.sha1(p.read_bytes()).hexdigest()


def sections(shots):
    known = [s for s, _ in SECTIONS]
    extra = sorted(d.name for d in shots.iterdir() if d.is_dir() and d.name not in known) if shots.is_dir() else []
    return SECTIONS + [(d, d) for d in extra]


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("out", type=pathlib.Path, help="the folder the sheet's index.html is written to")
    ap.add_argument("--root", type=pathlib.Path, default=pathlib.Path(__file__).resolve().parents[2])
    args = ap.parse_args()
    repo = args.root.resolve()
    src = repo / "docs/source"
    shots = repo / "docs/capture/shots"
    placeholders = repo / "docs/capture/placeholders.json"
    out = args.out.resolve() / "index.html"

    ph = json.loads(placeholders.read_text("utf-8")) if placeholders.exists() else {}
    mds = [(m, m.read_text("utf-8", "replace")) for m in src.rglob("*.md")]
    problems = []
    counts = {}
    body = []
    for sec, title in sections(shots):
        pages = {}
        for jf in sorted((shots / sec).glob("*.json")) if (shots / sec).is_dir() else []:
            try:
                entries = json.loads(jf.read_text("utf-8"))
                assert isinstance(entries, list)
            except Exception as e:
                problems.append(f"{jf.name}: {e}")
                continue
            for e in entries:
                f = e.get("file")
                if not f:
                    problems.append(f"{jf.name}: entry without file")
                    continue
                page = next((m for m, t in mds if "/" + f in t), None)
                if page is None:
                    page = next((m for m, t in mds if f in t), None)
                if page is None:
                    problems.append(f"unlinked: {f}")
                pages.setdefault(page, []).append(e)
        body.append(f"<h2>{html.escape(title)}</h2>")
        for page, es in pages.items():
            if page is None:
                head, rel = "(страница не найдена)", ""
            else:
                m = re.search(r"^#\s+(.+)$", dict(mds)[page], re.M)
                head = m.group(1).strip() if m else page.stem
                rel = page.relative_to(repo).as_posix()
            body.append(f"<h3>{html.escape(head)}<small>{html.escape(rel)}</small></h3><div class='grid'>")
            for e in es:
                f, kind = e["file"], e.get("kind", "")
                p = src / f
                if not p.is_file():
                    st = "missing"
                elif ph.get(f) == sha1(p) or ph.get("docs/source/" + f) == sha1(p):
                    st = "placeholder"
                elif e.get("legacy"):
                    st = "legacy"
                else:
                    st = "ready"
                counts[(kind, st)] = counts.get((kind, st), 0) + 1
                ru = html.escape(e.get("ru", ""))
                if st == "missing":
                    media = f"<div class='empty'>{ru}</div>"
                else:
                    u = html.escape(url(p), quote=True)
                    if p.suffix.lower() == ".mp4":
                        pp = p.with_suffix(".png")
                        poster = f" poster='{html.escape(url(pp), quote=True)}'" if pp.is_file() else ""
                        media = f"<a href='{u}' target='_blank'><video controls muted loop{poster} src='{u}'></video></a>"
                    else:
                        media = f"<a href='{u}' target='_blank'><img loading='lazy' src='{u}' alt=''></a>"
                lab = STATUS[st]
                body.append(f"<div class='card'>{media}<div class='name'>{html.escape(p.name)}"
                            f"<span class='chip {lab[2]}'>{lab[1]}</span></div>"
                            f"<div class='ru'>{html.escape(KINDS.get(kind, kind))}</div>"
                            f"<div class='ru'>{ru}</div></div>")
            body.append("</div>")
    kinds = list(KINDS) + sorted({k for k, _ in counts} - set(KINDS))
    rows = []
    for k in kinds:
        c = [counts.get((k, s), 0) for s in STATUS]
        rows.append(f"<tr><td>{html.escape(KINDS.get(k, k))}</td>" + "".join(f"<td>{x}</td>" for x in c)
                    + f"<td>{sum(c)}</td></tr>")
    tot = [sum(v for (k, s), v in counts.items() if s == st) for st in STATUS]
    rows.append("<tr><th>Всего</th>" + "".join(f"<th>{x}</th>" for x in tot) + f"<th>{sum(tot)}</th></tr>")
    head = "<tr><th>Вид</th>" + "".join(f"<th>{v[0]}</th>" for v in STATUS.values()) + "<th>Всего</th></tr>"
    now = datetime.datetime.now().strftime("%d.%m.%Y %H:%M")
    page = (f"<!doctype html><html lang='ru'><head><meta charset='utf-8'><title>Картинки документации</title>"
            f"<style>{CSS}</style></head><body><h1>Картинки документации</h1><div>Собрано: {now}</div><br>"
            f"<table>{head}{''.join(rows)}</table>{''.join(body)}</body></html>")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(page, "utf-8")
    print(f"всего {sum(tot)}: готово {tot[0]}, заглушка {tot[1]}, из версии 3 {tot[2]}, нет файла {tot[3]}"
          + (f"; проблем {len(problems)}" if problems else ""))
    for p in problems:
        print("PROBLEM", p, file=sys.stderr)


if __name__ == "__main__":
    main()
