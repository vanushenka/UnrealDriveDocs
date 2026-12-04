"""The picture of profiles/BuildPreset.md (shot list: docs/capture/shots/profiles/BuildPreset.json).

The shipped Road Build Preset Default open in its Details window, each section of its build settings collapsed by a
click on its header, so the section headers show and Display Name and Description below them: those rows alone.

Run through capture.py (or in the editor: py "<this file>"); output: DOCS_CAPTURE_OUT, else docs/capture/out/<name>.
"""

import importlib
import os
import sys

CAPTURE_ROOT = os.environ.get("DOCS_CAPTURE_ROOT") or os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(CAPTURE_ROOT, "py"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import docs_capture.ue
import docs_capture.runner
import docs_capture.metaroad
import docs_capture.callouts
import profile_windows
for module in (docs_capture.ue, docs_capture.runner, docs_capture.metaroad, docs_capture.callouts, profile_windows):
    importlib.reload(module)   # Several boards run in one editor: each reloads the library.
import unreal
from docs_capture import callouts as co
from docs_capture import runner as r
import profile_windows as pw

NAME = "BuildPreset"
OUT_DIR = r.default_out_dir(os.path.join(CAPTURE_ROOT, "out", NAME))
ASSET = pw.PROFILES + "/BuildPresets/Default"
# The build settings' sections in the order Details lists them (Lofting only in Pro).
SECTIONS = ("Triangulation", "Drive Surface", "Overlays", "Decals", "Sidewalks", "Curbs", "Marks", "Lofting",
            "Spline Meshes", "Road Snapshot")
CLICK_FRAMES = 6
# The header below the last section (the asset's own category). The Details pane keeps each section's expansion from one
# opening to the next, so a section is clicked only while it is open: its next header stands more than a row below it.
BELOW_SECTIONS = "Road Build Preset"
ROW_PX = 27.0
OPEN_GAP_ROWS = 1.5
# The picture is the sections' rows, from the first header to Description, wide enough for the Description field.
LAST_ROW = "Description"
FRAME_SIZE = (960, 0)
TEXT_MATCHES = 8
# The frame's top edge this much lower again, so no sliver of the search bar's row is left above the first header.
TOP_CLEAR_PX = 4.0


def header_below(rn, label, y):
    """The first text `label` on screen below window row y (the window's own title bar may hold the same words)."""
    for index in range(TEXT_MATCHES):
        rect = rn.ed.find_text(label, "", index)
        if rect is None:
            return None
        if rect[1] > y:
            return rect
    return None


def collapse(index):
    def step(rn):
        this = rn.ed.find_text(SECTIONS[index], "")
        if this is None:
            return   # Lofting: listed only in Pro
        following = None
        for label in SECTIONS[index + 1:] + (BELOW_SECTIONS,):
            following = header_below(rn, label, this[1])
            if following is not None:
                break
        is_open = following is None or following[1] - this[1] > OPEN_GAP_ROWS * ROW_PX * rn.ed.dpi_scale()
        unreal.log(f"[docs_capture] section {SECTIONS[index]} at {this}, the next header at {following}: "
                   f"{'open, clicked' if is_open else 'closed'}")
        if is_open:
            yield from r.click(r.Text(SECTIONS[index]))(rn)
            for _ in range(CLICK_FRAMES):
                yield
    return step


def collapse_sections(editor):
    return [collapse(index) for index in range(len(SECTIONS))]


def rows(editor):
    return co.Around(pw.header_corner(SECTIONS[0], pw.FIRST_HEADER_INSET_PX + TOP_CLEAR_PX), r.Text(LAST_ROW))


pw.editor_board(NAME, OUT_DIR, ASSET, "img/profiles/build-preset-details.png", in_editor=collapse_sections,
                frame=rows, frame_size=FRAME_SIZE)
