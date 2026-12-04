"""The picture of profiles/CurbProfile.md (shot list: docs/capture/shots/profiles/CurbProfile.json).

The shipped Curb Profile DefaultCurb open in its Details window, taken as it opens: its rows alone.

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

NAME = "CurbProfile"
OUT_DIR = r.default_out_dir(os.path.join(CAPTURE_ROOT, "out", NAME))
ASSET = pw.PROFILES + "/Curbs/DefaultCurb"
# The picture is the profile's rows: from the category's header to Default Material, the whole width of the window so
# the curve's step keeps its length (the header reads as the category's name does in the product).
FIRST_ROW = "Curbl Profile"
LAST_ROW = "Default Material"
FRAME_SIZE = (1660, 0)

def rows(editor):
    return co.Around(pw.header_corner(FIRST_ROW, pw.FIRST_HEADER_INSET_PX), r.Text(LAST_ROW))


pw.editor_board(NAME, OUT_DIR, ASSET, "img/profiles/curb-profile-details.png",
                frame=rows, frame_size=FRAME_SIZE)
