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
# The picture is the sections' rows, from the first header to Description, wide enough for the Description field.
LAST_ROW = "Description"
FRAME_SIZE = (960, 0)


def collapse_sections(editor):
    steps = []
    for section in SECTIONS:
        steps += [r.when(r.text_visible(section), r.click(r.Text(section))), r.wait(CLICK_FRAMES)]
    return steps


pw.editor_board(NAME, OUT_DIR, ASSET, "img/profiles/build-preset-details.png", in_editor=collapse_sections,
                frame=co.Around(r.Text(SECTIONS[0]), r.Text(LAST_ROW)), frame_size=FRAME_SIZE)
