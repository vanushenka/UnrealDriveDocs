"""Turns a recording of docs_capture into a looping video, a gif or finished frames.

Runs outside the editor with ordinary Python, Pillow and imageio-ffmpeg (docs/capture/requirements.txt). It draws the pointer and a click ripple
into every frame from the recording's frames.json, crops and scales, and encodes with ffmpeg.

    python encode.py <recording folder> --out drag.mp4
    python encode.py <recording folder> --out drag.gif --gif --crop 100,80,800,450 --width 640 --ffmpeg C:/tools/ffmpeg.exe
    python encode.py <recording folder> --frames-out finished/       (PNG frames only, no ffmpeg)
    python encode.py --still shot.png --out shot_pointer.png          (a still and its sidecar JSON)

A still marked by docs_capture.callouts.mark has a shot.callouts.json beside it: its numbered discs and boxes are drawn
into every picture made from it (--no-callouts leaves them out).
"""

import argparse
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile

from PIL import Image, ImageDraw, ImageFont

# The pointer sprite: a classic arrow, tip at (0, 0), in sprite units (one unit = one pixel at scale 1).
ARROW_OUTLINE = [(0, 0), (0, 17), (4, 13), (7, 20), (10, 19), (7, 12), (12, 12)]
ARROW_FILL = (255, 255, 255, 255)
ARROW_EDGE = (0, 0, 0, 255)
ARROW_EDGE_WIDTH = 1.4
# A held button: a soft disc under the tip.
HELD_COLOR = (255, 196, 0, 110)
HELD_RADIUS = 9
# A click ripple: a ring that grows and fades over RIPPLE_FRAMES frames from the frame its button went down.
RIPPLE_COLOR = (255, 196, 0)
RIPPLE_FRAMES = 12
RIPPLE_START_RADIUS = 6
RIPPLE_END_RADIUS = 28
RIPPLE_WIDTH = 3
RIPPLE_START_ALPHA = 230
# A badge naming the keys held (Space, Shift...) in the lower-left corner.
BADGE_MARGIN = 14
BADGE_PADDING = (10, 6)
BADGE_FILL = (20, 20, 20, 200)
BADGE_TEXT = (255, 255, 255, 255)
BADGE_RADIUS = 6
BADGE_FONT_SIZE = 18
KEY_LABELS = {"SpaceBar": "Space", "LeftShift": "Shift", "RightShift": "Shift", "LeftControl": "Ctrl",
              "RightControl": "Ctrl", "LeftAlt": "Alt", "RightAlt": "Alt"}
# Callouts (a still's <name>.callouts.json, written by docs_capture.callouts.mark): numbered discs and boxes round
# controls in the site's accent colour (the docs theme's brand colour), as IMAGES.md sets them.
CALLOUTS_SUFFIX = ".callouts.json"
ACCENT = (0x1B, 0x6C, 0xA8, 255)
CALLOUT_WHITE = (255, 255, 255, 255)
# Sizes in window pixels, scaled with the picture: a disc 27.5 px across is 22 px in a 1280 px picture of the 1600 px
# window; a panel crop keeps its pixels and so the disc keeps its size against the panel's text.
DISC_DIAMETER = 27.5
DISC_RING = 2.0           # The white ring round the disc, so it reads on dark and light UI.
DISC_GAP = 4.0            # Between a disc and its control (or the control's box).
POINT_CLEARANCE = 6.0     # A point control is kept clear by this much on every side, so the disc never covers it.
# The digit's em size as a share of the disc's diameter (two digits are set smaller).
DIGIT_EM = {1: 0.66, 2: 0.54}
# The box's line, in the picture's pixels, drawn inside the box's outer edge.
BOX_LINE = 2
# Supersampling of the drawn overlay, for smooth edges.
OVERLAY_SUPERSAMPLE = 4
# H.264 quality: lower is better; 18 is visually lossless for UI.
X264_CRF = 18
GIF_MAX_COLORS = 256


# "frame" is the box docs_capture.callouts.frame recorded in the still's sidecar, in the still's pixels.
NAMED_CROPS = ("panel+viewport", "viewport", "panel", "window", "frame")
# The mode panel of the docs' captures: the docked tab whose content a "panel" crop takes.
DEFAULT_PANEL_TAB = "Meta Road"
# The level viewport draws the active viewport's highlight, a 1 px line, along the top edge of the rectangle it reports
# (the other edges have none). A viewport crop is cut below it; where a crop's top is the panel's, above the viewport,
# the line is overwritten by the row under it so the panel keeps its margin and the callouts beside its first row.
VIEWPORT_BORDER_TOP = 1
# The largest file of a picture (IMAGES.md, "Files"). A PNG that shows the viewport keeps the lit scene's gradients and
# the textured surfaces in true colour; a PNG of a panel, a dialog or a tab is flat UI. A gif has no limit.
MAX_PNG_BYTES = 400_000
MAX_VIEWPORT_PNG_BYTES = 1_600_000
MAX_VIDEO_BYTES = 1_500_000
# Picture pixels between stills set side by side.
SIDE_BY_SIDE_GAP = 8
VIEWPORT_CROPS = ("viewport", "panel+viewport", "window")
# The exit code of a picture over its limit: none of its files was written.
OVERSIZE_EXIT = 3


def parse_crop(text):
    """x,y,width,height in the recording's pixels, or a crop of IMAGES.md by name."""
    if text in NAMED_CROPS:
        return text
    values = [int(v) for v in text.split(",")]
    if len(values) != 4:
        raise argparse.ArgumentTypeError(f"expected x,y,width,height or one of {', '.join(NAMED_CROPS)}")
    return values


def png_limit(shot_crop):
    """The PNG limit of a picture by the crop its shot list names (a dialog is cut as a window, but holds no viewport;
    a crop by pixels takes the smaller limit)."""
    return MAX_VIEWPORT_PNG_BYTES if shot_crop in VIEWPORT_CROPS else MAX_PNG_BYTES


def png_bytes(image):
    """The image as a true-colour PNG, as small as Pillow's lossless settings make it."""
    buffer = io.BytesIO()
    image.save(buffer, "PNG", optimize=True)
    return buffer.getvalue()


def refuse_oversize(outputs):
    """Fails with OVERSIZE_EXIT, before anything is written, when a file of [(path, size, limit)] is over its limit."""
    over = [f"{path} is {size // 1000} KB, over {limit // 1000} KB" for path, size, limit in outputs
            if limit is not None and size > limit]
    if over:
        print("OVERSIZE, not written: " + "; ".join(over), file=sys.stderr)
        sys.exit(OVERSIZE_EXIT)


def border_rows(crop, meta):
    """[(x, y, width, height)] in the capture's pixels of the viewport's highlight line that a crop holds but does not
    cut away: a "panel+viewport" crop takes its top from the panel, above the viewport's."""
    if crop != "panel+viewport":
        return []
    ox, oy = meta.get("origin_in_window", (0, 0))
    x, y, w, _ = meta["viewport_rect"]
    return [(int(x - ox), int(y - oy), int(w), VIEWPORT_BORDER_TOP)]


def mend_border(image, rows):
    """Overwrites each highlight line with the pixels right under it."""
    for x, y, w, h in rows:
        image.paste(image.crop((x, y + h, x + w, y + 2 * h)), (x, y))


def crop_box(crop, meta, panel_tab):
    """The crop as a box in the capture's pixels: a named crop from the rectangles the capture recorded."""
    if crop is None or not isinstance(crop, str):
        return crop
    if crop == "frame":
        if "frame" not in meta:
            sys.exit("crop 'frame' needs co.frame(still, place) right after the still")
        return meta["frame"]["box"]
    ox, oy = meta.get("origin_in_window", (0, 0))
    if crop == "window":
        if meta.get("target") != "window":
            sys.exit(f"crop 'window' needs a window capture, this one is a {meta.get('target')} capture")
        if "window_rect" in meta:
            # A window of its own: its rectangle in the capture (all of a still of it; a part of a recording's frames,
            # which are the main window's).
            x, y, w, h = meta["window_rect"]
            return [int(x - ox), int(y - oy), int(w), int(h)]
        return None
    rects = []
    if crop in ("viewport", "panel+viewport"):
        x, y, w, h = meta["viewport_rect"]
        rects.append([x, y + VIEWPORT_BORDER_TOP, w, h - VIEWPORT_BORDER_TOP])
    if crop in ("panel", "panel+viewport"):
        tabs = meta.get("tab_rects", {})
        if panel_tab not in tabs:
            sys.exit(f"crop {crop!r}: tab {panel_tab!r} was not visible; visible tabs: {sorted(tabs)}")
        rects.append(tabs[panel_tab])
    left = min(r[0] for r in rects) - ox
    top = min(r[1] for r in rects) - oy
    right = max(r[0] + r[2] for r in rects) - ox
    bottom = max(r[1] + r[3] for r in rects) - oy
    return [int(left), int(top), int(right - left), int(bottom - top)]


def load_font(size, names=("segoeui.ttf", "arial.ttf", "DejaVuSans.ttf")):
    for name in names:
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            continue
    return ImageFont.load_default()


BOLD_FONTS = ("segoeuib.ttf", "arialbd.ttf", "DejaVuSans-Bold.ttf")


def load_callouts(still_path, origin):
    """The still's callouts with their geometry moved from window pixels into the still's pixels, or [] when the
    still has none; fails when the still was taken again after it was marked (its callouts may point anywhere)."""
    path = os.path.splitext(still_path)[0] + CALLOUTS_SUFFIX
    if not os.path.exists(path):
        return []
    with open(path, encoding="utf-8") as handle:
        document = json.load(handle)
    if os.stat(still_path).st_mtime_ns != document["still_mtime_ns"]:
        sys.exit(f"{still_path}: the still was written again after its callouts were marked; mark the still you deliver")
    ox, oy = origin
    callouts = []
    for record in document["callouts"]:
        record = dict(record)
        if "rect" in record:
            x, y, w, h = record["rect"]
            record["rect"] = [x - ox, y - oy, w, h]
        else:
            x, y = record["point"]
            record["point"] = [x - ox, y - oy]
        callouts.append(record)
    return callouts


def callout_geometry(record):
    """(disc centre or None, box (left, top, right, bottom) or None) of one callout, in the still's pixels."""
    if "rect" in record:
        x, y, w, h = record["rect"]
        outline = [x, y, x + w, y + h]
    else:
        x, y = record["point"]
        outline = [x - POINT_CLEARANCE, y - POINT_CLEARANCE, x + POINT_CLEARANCE, y + POINT_CLEARANCE]
    box = None
    if record.get("box"):
        pad = record.get("pad", 0.0)
        box = outline = [outline[0] - pad, outline[1] - pad, outline[2] + pad, outline[3] + pad]
    centre = None
    if record.get("number") is not None:
        mid_x, mid_y = (outline[0] + outline[2]) / 2.0, (outline[1] + outline[3]) / 2.0
        reach = DISC_GAP + DISC_DIAMETER / 2.0
        if record.get("offset") is not None:
            centre = (mid_x + record["offset"][0], mid_y + record["offset"][1])
        else:
            centre = {"left": (outline[0] - reach, mid_y), "right": (outline[2] + reach, mid_y),
                      "above": (mid_x, outline[1] - reach), "below": (mid_x, outline[3] + reach)}[record["side"]]
    return centre, box


def place_callouts(callouts, place, factor, size, label):
    """Each callout's disc (centre, radius) and box in the picture's pixels; fails the picture when one leaves it."""
    width, height = size
    placed = []
    for record in callouts:
        centre, box = callout_geometry(record)
        disc = None
        if centre is not None:
            cx, cy = place(centre)
            radius = DISC_DIAMETER / 2.0 * factor
            disc = (cx, cy, radius)
            if cx - radius < 0 or cy - radius < 0 or cx + radius > width or cy + radius > height:
                sys.exit(f"{label}: callout {record['number']} ({record['what']}) falls outside the picture: its disc "
                         f"at ({cx:.0f}, {cy:.0f}) in a {width} x {height} picture; give it another side= or an "
                         f"offset=, or deliver a wider crop")
        if box is not None:
            left, top = place(box[:2])
            right, bottom = place(box[2:])
            box = (left, top, right, bottom)
            if left < 0 or top < 0 or right > width or bottom > height:
                sys.exit(f"{label}: the box round {record['what']} falls outside the picture: ({left:.0f}, {top:.0f}) - "
                         f"({right:.0f}, {bottom:.0f}) in a {width} x {height} picture; deliver a wider crop or a "
                         f"smaller pad=")
        placed.append((record.get("number"), disc, box))
    return placed


def draw_callouts(image, placed):
    """Draws the boxes, then the discs over them, onto an RGBA image."""
    ss = OVERLAY_SUPERSAMPLE
    layer = Image.new("RGBA", (image.width * ss, image.height * ss), (0, 0, 0, 0))
    draw = ImageDraw.Draw(layer)
    for _, _, box in placed:
        if box is not None:
            draw.rectangle([round(v * ss) for v in box], outline=ACCENT, width=BOX_LINE * ss)
    for number, disc, _ in placed:
        if disc is None:
            continue
        cx, cy, radius = (v * ss for v in disc)
        draw.ellipse([cx - radius, cy - radius, cx + radius, cy + radius], fill=CALLOUT_WHITE)
        inner = radius * (1.0 - DISC_RING / (DISC_DIAMETER / 2.0))
        draw.ellipse([cx - inner, cy - inner, cx + inner, cy + inner], fill=ACCENT)
        text = str(number)
        font = load_font(max(1, round(2.0 * radius * DIGIT_EM[min(len(text), 2)])), BOLD_FONTS)
        left, top, right, bottom = draw.textbbox((0, 0), text, font=font)
        # The digit's ink, not its line box, is centred in the disc.
        draw.text((cx - (left + right) / 2.0, cy - (top + bottom) / 2.0), text, font=font, fill=CALLOUT_WHITE)
    image.alpha_composite(layer.resize(image.size, Image.LANCZOS))


def arrow_polygon(tip, scale):
    return [(tip[0] + x * scale, tip[1] + y * scale) for x, y in ARROW_OUTLINE]


def draw_overlay(image, state, ripples, scale, font, key_badges):
    """Draws the held disc, the ripples, the pointer and the key badge onto an RGBA image."""
    ss = OVERLAY_SUPERSAMPLE
    layer = Image.new("RGBA", (image.width * ss, image.height * ss), (0, 0, 0, 0))
    draw = ImageDraw.Draw(layer)
    pointer = state.get("pointer")
    if pointer is not None:
        px, py = pointer[0] * ss, pointer[1] * ss
        if state.get("buttons"):
            r = HELD_RADIUS * scale * ss
            draw.ellipse([px - r, py - r, px + r, py + r], fill=HELD_COLOR)
        for age, (rx, ry) in ripples:
            t = age / RIPPLE_FRAMES
            radius = (RIPPLE_START_RADIUS + (RIPPLE_END_RADIUS - RIPPLE_START_RADIUS) * t) * scale * ss
            alpha = int(RIPPLE_START_ALPHA * (1.0 - t))
            cx, cy = rx * ss, ry * ss
            draw.ellipse([cx - radius, cy - radius, cx + radius, cy + radius],
                         outline=RIPPLE_COLOR + (alpha,), width=max(1, int(RIPPLE_WIDTH * scale * ss)))
        polygon = arrow_polygon((px, py), scale * ss)
        draw.polygon(polygon, fill=ARROW_FILL)
        draw.line(polygon + [polygon[0]], fill=ARROW_EDGE, width=max(1, int(ARROW_EDGE_WIDTH * scale * ss)),
                  joint="curve")
    overlay = layer.resize(image.size, Image.LANCZOS)
    image.alpha_composite(overlay)
    keys = [KEY_LABELS.get(k, k) for k in state.get("keys", [])]
    if key_badges and keys:
        text = " + ".join(dict.fromkeys(keys))
        badge = ImageDraw.Draw(image)
        left, top, right, bottom = badge.textbbox((0, 0), text, font=font)
        w, h = right - left + 2 * BADGE_PADDING[0], bottom - top + 2 * BADGE_PADDING[1]
        x0, y1 = BADGE_MARGIN, image.height - BADGE_MARGIN
        badge.rounded_rectangle([x0, y1 - h, x0 + w, y1], radius=BADGE_RADIUS, fill=BADGE_FILL)
        badge.text((x0 + BADGE_PADDING[0] - left, y1 - h + BADGE_PADDING[1] - top), text, font=font, fill=BADGE_TEXT)


def finish_frame(path, state, ripples, args, font, callouts=()):
    """Crops and scales one capture and draws its callouts, then the pointer over them."""
    image = Image.open(path).convert("RGBA")
    mend_border(image, args.border_rows)
    shifted = dict(state)
    offset = (0, 0)
    if args.crop:
        x, y, w, h = args.crop
        image = image.crop((x, y, x + w, y + h))
        offset = (x, y)
    factor = 1.0
    if args.width and image.width > args.width:  # A narrower crop (a panel) keeps its pixels: never scaled up.
        factor = args.width / image.width
        image = image.resize((args.width, max(1, round(image.height * factor))), Image.LANCZOS)

    def place(point):
        return ((point[0] - offset[0]) * factor, (point[1] - offset[1]) * factor)

    if callouts:
        draw_callouts(image, place_callouts(callouts, place, factor, image.size, path))
    if state.get("pointer") is not None:
        shifted["pointer"] = place(state["pointer"])
    placed_ripples = [(age, place(at)) for age, at in ripples]
    draw_overlay(image, shifted, placed_ripples, args.pointer_scale, font, not args.no_key_badges)
    return image.convert("RGB")


def frame_states(document, hold_end, hold_start=0):
    """Yields (file, state, ripples) per output frame; a ripple starts where a button went down."""
    active = []  # [age, (x, y)]
    frames = document["frames"]
    if frames:
        first = frames[0]
        for _ in range(hold_start):
            yield first["file"], {**first, "pressed": [], "released": []}, []
    for index, frame in enumerate(frames):
        if frame.get("pressed") and frame.get("pointer") is not None:
            active.append([0, tuple(frame["pointer"])])
        yield frame["file"], frame, [(age, at) for age, at in active]
        active = [[age + 1, at] for age, at in active if age + 1 < RIPPLE_FRAMES]
    if frames:
        last = frames[-1]
        for _ in range(hold_end):
            yield last["file"], {**last, "pressed": []}, []


def bundled_ffmpeg():
    """The ffmpeg that imageio-ffmpeg ships (docs/capture/requirements.txt), when --ffmpeg is not given."""
    try:
        import imageio_ffmpeg
    except ImportError:
        sys.exit("no --ffmpeg given and imageio-ffmpeg is not installed (pip install -r docs/capture/requirements.txt)")
    return imageio_ffmpeg.get_ffmpeg_exe()


def run_ffmpeg(args, pattern, fps, out):
    even = "scale=trunc(iw/2)*2:trunc(ih/2)*2"
    if args.gif:
        graph = (f"fps={fps},split[a][b];[a]palettegen=max_colors={GIF_MAX_COLORS}:stats_mode=diff[p];"
                 f"[b][p]paletteuse=dither=none")
        command = [args.ffmpeg, "-y", "-framerate", str(fps), "-i", pattern, "-filter_complex", graph,
                   "-loop", "0", out]
    else:
        command = [args.ffmpeg, "-y", "-framerate", str(fps), "-i", pattern, "-vf", even, "-c:v", "libx264",
                   "-pix_fmt", "yuv420p", "-crf", str(X264_CRF), "-movflags", "+faststart", out]
    print(" ".join(command))
    subprocess.run(command, check=True)


def encode_recording(args):
    folder = os.path.abspath(args.recording)
    with open(os.path.join(folder, "frames.json"), encoding="utf-8") as handle:
        document = json.load(handle)
    fps = args.fps or document["fps"]
    font = load_font(BADGE_FONT_SIZE)
    args.border_rows = border_rows(args.crop, document)
    args.crop = crop_box(args.crop, document, args.panel_tab)
    states =list(frame_states(document, args.hold_end, args.hold_start))
    if not states:
        sys.exit(f"{folder}: the recording has no frames")
    seconds = len(states) / fps
    if args.max_seconds and seconds > args.max_seconds:
        sys.exit(f"{folder}: {len(states)} frames at {fps} fps are {seconds:.1f} s, more than {args.max_seconds} s")

    def write_all(target_folder):
        for index, (file_name, state, ripples) in enumerate(states):
            image = finish_frame(os.path.join(folder, file_name), state, ripples, args, font)
            image.save(os.path.join(target_folder, f"{index:05d}.png"))

    if args.frames_out:
        os.makedirs(args.frames_out, exist_ok=True)
        write_all(args.frames_out)
        print(f"{len(states)} frames -> {args.frames_out}")
        return
    if not args.out:
        sys.exit("--out is needed to encode (or --frames-out for frames only)")
    args.ffmpeg = args.ffmpeg or bundled_ffmpeg()
    with tempfile.TemporaryDirectory(dir=folder, prefix="_encode_") as scratch:
        write_all(scratch)
        # The video and its poster are made in the scratch folder and written only when both are within their limits.
        video = os.path.join(scratch, "video" + os.path.splitext(args.out)[1])
        run_ffmpeg(args, os.path.join(scratch, "%05d.png"), fps, video)
        outputs = [(args.out, os.path.getsize(video), None if args.gif else MAX_VIDEO_BYTES)]
        poster = None
        if args.poster:
            # The poster is the last finished frame.
            poster = png_bytes(Image.open(os.path.join(scratch, f"{len(states) - 1:05d}.png")))
            outputs.append((args.poster, len(poster), png_limit(args.limit_crop)))
        refuse_oversize(outputs)
        shutil.copyfile(video, args.out)
        if poster is not None:
            with open(args.poster, "wb") as handle:
                handle.write(poster)
            print(f"poster -> {args.poster}")
    print(f"{len(states)} frames at {fps} fps -> {args.out}")


def finish_still(path, args, width):
    """One still cropped, scaled to at most `width` and drawn on (callouts, the pointer when asked)."""
    sidecar = os.path.splitext(path)[0] + ".json"
    state = {}
    if os.path.exists(sidecar):
        with open(sidecar, encoding="utf-8") as handle:
            state = json.load(handle)
    if args.no_pointer:
        state["pointer"] = None
    still_args = argparse.Namespace(**{**vars(args), "crop": crop_box(args.crop, state, args.panel_tab),
                                       "border_rows": border_rows(args.crop, state), "width": width})
    callouts = [] if args.no_callouts else load_callouts(path, state.get("origin_in_window", (0, 0)))
    return finish_frame(path, state, [], still_args, load_font(BADGE_FONT_SIZE), callouts)


def side_by_side(images):
    """Joins pictures of one size left to right with a transparent gap, so the page's background parts them."""
    sizes = {image.size for image in images}
    if len(sizes) != 1:
        sys.exit(f"side by side: the stills' crops differ in size ({sorted(sizes)}); take them with the same layout")
    width, height = images[0].size
    joined = Image.new("RGBA", (len(images) * width + (len(images) - 1) * SIDE_BY_SIDE_GAP, height), (0, 0, 0, 0))
    for index, image in enumerate(images):
        joined.paste(image, (index * (width + SIDE_BY_SIDE_GAP), 0))
    return joined


def encode_still(args):
    """One still, or several cut by the same crop and set side by side at the same total width."""
    count = len(args.still)
    width = args.width and (args.width - (count - 1) * SIDE_BY_SIDE_GAP) // count
    images = [finish_still(path, args, width) for path in args.still]
    image = images[0] if count == 1 else side_by_side(images)
    data = png_bytes(image)
    refuse_oversize([(args.out, len(data), png_limit(args.limit_crop))])
    with open(args.out, "wb") as handle:
        handle.write(data)
    print(f"{' + '.join(args.still)} -> {args.out}")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("recording", nargs="?", help="a recording folder (holds frames.json)")
    parser.add_argument("--still", nargs="+",
                        help="a still PNG instead of a recording (its JSON sidecar gives the pointer); several are cut "
                             "by the same crop and set side by side within --width")
    parser.add_argument("--out", help="output video, gif or (for --still) PNG")
    parser.add_argument("--ffmpeg", help="path to ffmpeg (default: the one imageio-ffmpeg ships)")
    parser.add_argument("--gif", action="store_true", help="encode a looping gif instead of an mp4")
    parser.add_argument("--frames-out", help="write the finished PNG frames here and skip ffmpeg")
    parser.add_argument("--crop", type=parse_crop,
                        help="x,y,width,height in the recording's pixels, or " + ", ".join(NAMED_CROPS))
    parser.add_argument("--panel-tab", default=DEFAULT_PANEL_TAB, help="the docked tab a 'panel' crop takes")
    parser.add_argument("--width", type=int, help="scale a wider output down to this width")
    parser.add_argument("--fps", type=int, help="frame rate (default: the recording's)")
    parser.add_argument("--hold-start", type=int, default=0, help="repeat the first frame this many times")
    parser.add_argument("--hold-end", type=int, default=0, help="repeat the last frame this many times")
    parser.add_argument("--max-seconds", type=float, help="refuse a video longer than this")
    parser.add_argument("--poster", help="also write the last finished frame to this PNG")
    parser.add_argument("--pointer-scale", type=float, default=1.0, help="size of the drawn pointer")
    parser.add_argument("--no-key-badges", action="store_true", help="do not show held keys")
    parser.add_argument("--no-pointer", action="store_true", help="(--still) draw no pointer")
    parser.add_argument("--no-callouts", action="store_true",
                        help="(--still) draw none of the callouts marked beside the still (<still>.callouts.json)")
    parser.add_argument("--limit-for",
                        help="the crop the shot list names, for the PNG size limit (default: --crop): a dialog is "
                             "cut as a window but keeps the panel's limit")
    args = parser.parse_args()
    # The crop's name, before crop_box turns it into a box.
    args.limit_crop = args.limit_for or (args.crop if isinstance(args.crop, str) else None)
    if args.still:
        if not args.out:
            sys.exit("--still needs --out")
        encode_still(args)
    elif args.recording:
        encode_recording(args)
    else:
        parser.error("give a recording folder or --still")


if __name__ == "__main__":
    main()
