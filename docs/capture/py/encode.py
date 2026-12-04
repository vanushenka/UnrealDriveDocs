"""Turns a recording of docs_capture into a looping video, a gif or finished frames.

Runs outside the editor with ordinary Python, Pillow and imageio-ffmpeg (docs/capture/requirements.txt). It draws the pointer and a click ripple
into every frame from the recording's frames.json, crops and scales, and encodes with ffmpeg.

    python encode.py <recording folder> --out drag.mp4
    python encode.py <recording folder> --out drag.gif --gif --crop 100,80,800,450 --width 640 --ffmpeg C:/tools/ffmpeg.exe
    python encode.py <recording folder> --frames-out finished/       (PNG frames only, no ffmpeg)
    python encode.py --still shot.png --out shot_pointer.png          (a still and its sidecar JSON)
"""

import argparse
import json
import os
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


NAMED_CROPS = ("panel+viewport", "viewport", "panel", "window")
# The mode panel of the docs' captures: the docked tab whose content a "panel" crop takes.
DEFAULT_PANEL_TAB = "Meta Road"


def parse_crop(text):
    """x,y,width,height in the recording's pixels, or a crop of IMAGES.md by name."""
    if text in NAMED_CROPS:
        return text
    values = [int(v) for v in text.split(",")]
    if len(values) != 4:
        raise argparse.ArgumentTypeError(f"expected x,y,width,height or one of {', '.join(NAMED_CROPS)}")
    return values


def crop_box(crop, meta, panel_tab):
    """The crop as a box in the capture's pixels: a named crop from the rectangles the capture recorded."""
    if crop is None or not isinstance(crop, str):
        return crop
    ox, oy = meta.get("origin_in_window", (0, 0))
    if crop == "window":
        if meta.get("target") != "window":
            sys.exit(f"crop 'window' needs a window capture, this one is a {meta.get('target')} capture")
        return None
    rects = []
    if crop in ("viewport", "panel+viewport"):
        rects.append(meta["viewport_rect"])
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


def load_font(size):
    for name in ("segoeui.ttf", "arial.ttf", "DejaVuSans.ttf"):
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            continue
    return ImageFont.load_default()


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


def finish_frame(path, state, ripples, args, font):
    image = Image.open(path).convert("RGBA")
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
    args.crop = crop_box(args.crop, document, args.panel_tab)
    states = list(frame_states(document, args.hold_end, args.hold_start))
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
        run_ffmpeg(args, os.path.join(scratch, "%05d.png"), fps, os.path.abspath(args.out))
        if args.poster:
            # The poster is the last finished frame, saved as an optimised PNG.
            Image.open(os.path.join(scratch, f"{len(states) - 1:05d}.png")).save(args.poster, optimize=True)
            print(f"poster -> {args.poster}")
    print(f"{len(states)} frames at {fps} fps -> {args.out}")


def encode_still(args):
    sidecar = os.path.splitext(args.still)[0] + ".json"
    state = {}
    if os.path.exists(sidecar):
        with open(sidecar, encoding="utf-8") as handle:
            state = json.load(handle)
    if args.no_pointer:
        state["pointer"] = None
    args.crop = crop_box(args.crop, state, args.panel_tab)
    image = finish_frame(args.still, state, [], args, load_font(BADGE_FONT_SIZE))
    image.save(args.out, optimize=True)
    print(f"{args.still} -> {args.out}")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("recording", nargs="?", help="a recording folder (holds frames.json)")
    parser.add_argument("--still", help="a still PNG instead of a recording; its JSON sidecar gives the pointer")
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
    args = parser.parse_args()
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
