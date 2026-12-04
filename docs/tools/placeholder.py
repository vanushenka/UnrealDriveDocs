"""Makes placeholder cards for the pictures no script has taken yet, and writes docs/IMAGES-TODO.md.

    python docs/tools/placeholder.py [--root <repo>] [--check]

Reads docs/capture/shots/**/*.json (the shot lists, see docs/IMAGES.md), makes a card at the final path of every
picture that is not there, keeps docs/capture/placeholders.json (path -> sha1 of the card as written) so a card is
told from a real picture, and rewrites docs/IMAGES-TODO.md (with a second table of the entries marked `legacy`:
pictures of an older version carried as they are). `--check` writes nothing and lists the pictures that
pages link but no list names, and the listed pictures that are missing.
"""
import argparse
import hashlib
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

KINDS = ("diagram", "model", "screenshot", "still", "video")
REQUIRED = ("file", "kind", "shows", "ru")
CROP_SIZE = {"panel+viewport": (1280, 720), "viewport": (1280, 720), "panel": (440, 720),
             "window": (1600, 900), "dialog": (900, 600)}
FIGURE_SIZE = (980, 520)
BG, BORDER, INK, SECOND = "#eef0f3", "#9aa3ad", "#1f2733", "#5b6470"
FONTS = {"regular": "segoeui.ttf", "bold": "segoeuib.ttf", "mono": "consola.ttf"}
FONT_DIR = Path("C:/Windows/Fonts")


def load_font(name, size):
    path = FONT_DIR / FONTS[name]
    try:
        return ImageFont.truetype(str(path), size)
    except OSError:
        return ImageFont.load_default(size)


def read_lists(shots):
    """Returns ([(list path, index, entry)], error count)."""
    entries, errors = [], 0
    for path in sorted(shots.rglob("*.json")):
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError) as exc:
            print(f"ERROR {path}: {exc}")
            errors += 1
            continue
        if not isinstance(data, list):
            print(f"ERROR {path}: the list must be a JSON array")
            errors += 1
            continue
        for i, entry in enumerate(data):
            problem = None
            if not isinstance(entry, dict):
                problem = "entry is not an object"
            else:
                missing = [k for k in REQUIRED if not isinstance(entry.get(k), str) or not entry[k]]
                if missing:
                    problem = "missing " + ", ".join(missing)
                elif entry["kind"] not in KINDS:
                    problem = f"unknown kind {entry['kind']!r}"
            if problem:
                print(f"ERROR {path} [{i}]: {problem}")
                errors += 1
            else:
                entries.append((path, i, entry))
    return entries, errors


def card_size(entry):
    if entry["kind"] in ("diagram", "model"):
        return FIGURE_SIZE
    return CROP_SIZE.get(entry.get("crop"), (1280, 720))


def wrap(text, font, width):
    lines, line = [], ""
    for word in text.split():
        trial = f"{line} {word}".strip()
        if line and font.getlength(trial) > width:
            lines.append(line)
            line = word
        else:
            line = trial
    return lines + [line] if line else lines


def layout(entry, w, h):
    """Draw operations of a card: ('text', x, y, text, font name, size, colour), ('pill', x, y, w, h)."""
    ops = []
    pad = 40
    pill = f"{entry['kind'].upper()}  PLACEHOLDER"
    pf = load_font("bold", 14)
    pw = int(pf.getlength(pill)) + 24
    ops.append(("pill", pad, pad, pw, 28))
    ops.append(("text", pad + 12, pad + 5, pill, "bold", 14, "#ffffff"))
    ops.append(("text", pad, pad + 40, entry["file"], "mono", 14, SECOND))
    size = 16 if (w, h) == CROP_SIZE["panel"] else 22
    font = load_font("regular", size)
    lead = int(size * 1.4)
    body = [(t, INK) for t in wrap(entry["ru"], font, w - 2 * pad - 20)]
    steps = entry.get("steps") or []
    if steps:
        body.append(("", SECOND))
        for n, step in enumerate(steps, 1):
            for j, t in enumerate(wrap(f"{n}. {step}", font, w - 2 * pad - 20)):
                body.append((("    " if j else "") + t, SECOND))
    top = pad + 80
    y = max(top, (h + top - len(body) * lead) // 2 - 20)
    for t, colour in body:
        ops.append(("text", pad + 10, y, t, "regular", size, colour))
        y += lead
    if y > h - pad:
        print(f"WARNING {entry['file']}: the text does not fit the card")
    return ops


def render_png(entry):
    w, h = card_size(entry)
    img = Image.new("RGB", (w, h), BG)
    d = ImageDraw.Draw(img)
    x0, y0, x1, y1 = 12, 12, w - 13, h - 13
    for x in range(x0, x1, 16):  # a 2 px dashed border
        d.line([(x, y0), (min(x + 8, x1), y0)], BORDER, 2)
        d.line([(x, y1), (min(x + 8, x1), y1)], BORDER, 2)
    for y in range(y0, y1, 16):
        d.line([(x0, y), (x0, min(y + 8, y1))], BORDER, 2)
        d.line([(x1, y), (x1, min(y + 8, y1))], BORDER, 2)
    for op in layout(entry, w, h):
        if op[0] == "pill":
            d.rounded_rectangle([op[1], op[2], op[1] + op[3], op[2] + op[4]], 14, fill=SECOND)
        else:
            d.text((op[1], op[2]), op[3], font=load_font(op[4], op[5]), fill=op[6])
    out = io.BytesIO()
    img.save(out, "PNG", optimize=True)
    return out.getvalue()


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def render_svg(entry):
    w, h = card_size(entry)
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">',
             f'<rect width="{w}" height="{h}" fill="{BG}"/>',
             f'<rect x="12" y="12" width="{w - 24}" height="{h - 24}" fill="none" stroke="{BORDER}" '
             f'stroke-width="2" stroke-dasharray="8 8"/>']
    for op in layout(entry, w, h):
        if op[0] == "pill":
            parts.append(f'<rect x="{op[1]}" y="{op[2]}" width="{op[3]}" height="{op[4]}" rx="14" fill="{SECOND}"/>')
        else:
            family = "Consolas, monospace" if op[4] == "mono" else "Segoe UI, system-ui, sans-serif"
            weight = ' font-weight="600"' if op[4] == "bold" else ""
            text = esc(op[3]).replace("    ", "&#160;&#160;&#160;&#160;")
            parts.append(f'<text x="{op[1]}" y="{op[2] + op[5]}" font-family="{family}" font-size="{op[5]}"'
                         f'{weight} fill="{op[6]}">{text}</text>')
    parts.append("</svg>\n")
    return "\n".join(parts).encode("utf-8")


def find_ffmpeg():
    if os.environ.get("FFMPEG"):
        return os.environ["FFMPEG"]
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except Exception:
        return shutil.which("ffmpeg")


def make_video(ffmpeg, poster_bytes, target):
    with tempfile.TemporaryDirectory() as tmp:
        src = Path(tmp) / "poster.png"
        src.write_bytes(poster_bytes)
        cmd = [ffmpeg, "-y", "-loglevel", "error", "-loop", "1", "-framerate", "30", "-i", str(src), "-t", "2",
               "-c:v", "libx264", "-pix_fmt", "yuv420p", "-an", "-movflags", "+faststart", str(target)]
        return subprocess.run(cmd).returncode == 0


def sha1(path):
    return hashlib.sha1(path.read_bytes()).hexdigest()


def make_cards(entries, source, manifest):
    """Makes the missing cards; returns the error count."""
    errors, ffmpeg = 0, None
    for _, _, e in entries:
        target = source / e["file"]
        ext = target.suffix.lower()
        key = e["file"]
        if e["kind"] == "video":
            poster = target.with_suffix(".png")
            pkey = str(Path(key).with_suffix(".png")).replace("\\", "/")
            data = render_png(e)
            if target.exists():
                if manifest.get(key) != sha1(target):
                    manifest.pop(key, None)
                    manifest.pop(pkey, None)
                    continue
                if poster.exists() and poster.read_bytes() == data:
                    continue
            ffmpeg = ffmpeg or find_ffmpeg()
            if not ffmpeg:
                print(f"ERROR {key}: no ffmpeg (set FFMPEG, install imageio-ffmpeg, or put ffmpeg on PATH); skipped")
                errors += 1
                continue
            target.parent.mkdir(parents=True, exist_ok=True)
            if not make_video(ffmpeg, data, target):
                print(f"ERROR {key}: ffmpeg failed")
                errors += 1
                continue
            poster.write_bytes(data)
            manifest[key], manifest[pkey] = sha1(target), sha1(poster)
            print(f"card {key}")
            continue
        if ext not in (".png", ".svg"):
            print(f"ERROR {key}: a {e['kind']} card must be .png or .svg")
            errors += 1
            continue
        data = render_svg(e) if ext == ".svg" else render_png(e)
        if target.exists():
            if manifest.get(key) != sha1(target):
                manifest.pop(key, None)
                continue
            if target.read_bytes() == data:
                continue
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)
        manifest[key] = hashlib.sha1(data).hexdigest()
        print(f"card {key}")
    return errors


def howto(e):
    parts = [f"{label}: {e[k]}" for k, label in (("scene", "сцена"), ("camera", "камера"), ("view", "вид"),
                                                 ("crop", "кадр")) if e.get(k)]
    text = "; ".join(parts)
    if e.get("callouts"):
        text += ". Выноски: " + ", ".join(f"{n}) {c}" for n, c in enumerate(e["callouts"], 1))
    if e.get("steps"):
        text += ". Шаги: " + " ".join(f"{n}) {s}." for n, s in enumerate(e["steps"], 1)).replace("..", ".")
    return text


def cell(s):
    return s.replace("|", "\\|").replace("\n", " ")


def write_todo(entries, source, manifest, todo_path):
    pending = [(p, e) for p, _, e in entries
               if not (source / e["file"]).exists() or e["file"] in manifest]
    pages = {}
    for p, e in pending:
        pages.setdefault(p, []).append(e)
    lines = [f"Картинок, которые ещё надо снять: {len(pending)} из {len(entries)}.", ""]
    for p, es in sorted(pages.items(), key=lambda kv: str(kv[0])):
        found = sorted(source.rglob(p.stem + ".md"))
        page = found[0].relative_to(source).as_posix() if found else p.stem + ".md"
        lines += [f"## {page}", "", "| Файл | Вид | Что в кадре | Как снять |", "|---|---|---|---|"]
        lines += [f"| `{e['file']}` | {e['kind']} | {cell(e['ru'])} | {cell(howto(e))} |" for e in es]
        lines.append("")
    legacy = [(p, e) for p, _, e in entries if isinstance(e.get("legacy"), str) and e["legacy"]]
    if legacy:
        lines += ["## Картинки из версии 3, перенесённые как есть", "",
                  f"Долг: {len(legacy)}. Каждая остаётся здесь, пока её не переснимут (поле `legacy` в списке кадров).", "",
                  "| Файл | Страница | Что переделать |", "|---|---|---|"]
        for p, e in sorted(legacy, key=lambda pe: pe[1]["file"]):
            found = sorted(source.rglob(p.stem + ".md"))
            page = found[0].relative_to(source).as_posix() if found else p.stem + ".md"
            lines.append(f"| `{e['file']}` | {page} | {cell(e['legacy'])} |")
        lines.append("")
    todo_path.write_bytes("\n".join(lines).encode("utf-8"))


IMG_PATTERNS = (re.compile(r"!\[[^\]]*\]\(\s*<?([^)\s>]+)"),
                re.compile(r"^\s*(?:`{3,}|:{3,})\{(?:figure|image|video)\}\s+(\S+)", re.M))


def check(entries, source):
    listed = {e["file"] for _, _, e in entries}
    bad = 0
    for e_file in sorted(listed):
        if not (source / e_file).exists():
            print(f"missing: {e_file}")
            bad += 1
    for page in sorted(source.rglob("*.md")):
        text = page.read_text(encoding="utf-8")
        for pattern in IMG_PATTERNS:
            for ref in pattern.findall(text):
                ref = ref.split("#")[0].split("?")[0]
                base = source if ref.startswith("/") else page.parent
                rel = Path(os.path.normpath(base / ref.lstrip("/"))).relative_to(source).as_posix() \
                    if (base / ref.lstrip("/")).resolve().is_relative_to(source.resolve()) else ref
                if re.match(r"img/[^/]+/", rel) and rel not in listed:
                    print(f"in no shot list: {rel}  ({page.relative_to(source).as_posix()})")
                    bad += 1
    return bad


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[2])
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()
    docs = args.root / "docs"
    source, shots = docs / "source", docs / "capture" / "shots"
    entries, errors = read_lists(shots)
    if args.check:
        sys.exit(1 if errors or check(entries, source) else 0)
    manifest_path = docs / "capture" / "placeholders.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8")) if manifest_path.exists() else {}
    errors += make_cards(entries, source, manifest)
    manifest_path.write_bytes((json.dumps(manifest, indent=1, sort_keys=True) + "\n").encode("utf-8"))
    write_todo(entries, source, manifest, docs / "IMAGES-TODO.md")
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()
