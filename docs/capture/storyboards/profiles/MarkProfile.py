"""The picture of profiles/MarkProfile.md (shot list: docs/capture/shots/profiles/MarkProfile.json).

The shipped broken Mark Profile broked_150_3000_4500 (a 15 cm line, 3 m dashes, 4.5 m gaps) open in its editor,
Lane Mark Profiles expanded in Details by its arrow (Width, Long, Gap ...): the window alone.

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

NAME = "MarkProfile"
OUT_DIR = r.default_out_dir(os.path.join(CAPTURE_ROOT, "out", NAME))
ASSET = pw.PROFILES + "/Marks/broked_150_3000_4500"

ROW = "Lane Mark Profiles"
MEMBER = "Long"                 # a member of the row, on screen while it is open
ARROW_LEFT_OF_LABEL_PX = 10     # the row's expansion arrow stands just left of its label


def expand(editor):
    def arrow(rn):
        x, y, w, h = rn.ed.find_text(ROW)
        return (x - ARROW_LEFT_OF_LABEL_PX, y + h / 2.0)
    # The Details pane keeps a row's expansion from one opening to the next: the arrow is clicked only while the row
    # is closed (its member Long not on screen).
    is_open = r.text_visible(MEMBER)
    return [r.check(r.text_visible(ROW), f"no {ROW} row"), r.when(lambda: not is_open(), r.click(arrow)), r.wait(10),
            r.check(is_open, f"the {ROW} row did not open")]


pw.editor_board(NAME, OUT_DIR, ASSET, "img/profiles/mark-profile-editor.png", in_editor=expand)
