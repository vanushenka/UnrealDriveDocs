"""The pictures of profiles/PolygonProfile.md (shot list: docs/capture/shots/profiles/PolygonProfile.json).

The shipped Road Polygon Profile TurnRight open in its editor; a click on the arrow's fill makes it the active shape and
fills Details: the window alone.

Not taken: the video polygon-profile-add-hole.mp4 records an asset editor's window, which a recording cannot
target yet (it records the main window or the viewport).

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
from docs_capture import runner as r
import profile_windows as pw

NAME = "PolygonProfile"
OUT_DIR = r.default_out_dir(os.path.join(CAPTURE_ROOT, "out", NAME))
ASSET = pw.PROFILES + "/Arrows/TurnRight"

OPENED_STILL = "opened"
# A point of the arrow's head, where its fill is, as a fraction of the editor's window (the canvas is framed the same
# way every time the editor opens).
FILL_AT = (0.352, 0.43)


def activate(editor):
    def fill(rn):
        x, y, w, h = editor.rect(rn, OPENED_STILL)
        return (x + w * FILL_AT[0], y + h * FILL_AT[1])
    return [*pw.editor_still(editor, OPENED_STILL), r.click(fill), r.wait(10)]


pw.editor_board(NAME, OUT_DIR, ASSET, "img/profiles/polygon-profile-editor.png", in_editor=activate)
