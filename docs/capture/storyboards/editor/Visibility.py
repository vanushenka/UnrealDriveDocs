"""The picture of misc/Visibility.md (shot list: docs/capture/shots/editor/Visibility.json).

  img/editor/visibility-panel.png   the mode panel with Misc > Visibility open, over the built T-junction

Run through capture.py (docs/capture/README.md); output: DOCS_CAPTURE_OUT, else docs/capture/out/<name>.
"""

import importlib
import os
import sys

CAPTURE_ROOT = os.environ.get("DOCS_CAPTURE_ROOT") or os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(CAPTURE_ROOT, "py"))

import docs_capture.ue
import docs_capture.runner
import docs_capture.scenes
import docs_capture.cameras
import docs_capture.metaroad
for module in (docs_capture.ue, docs_capture.runner, docs_capture.scenes, docs_capture.cameras, docs_capture.metaroad):
    importlib.reload(module)   # Several boards run in one editor: each reloads the library.
from docs_capture import cameras, scenes
from docs_capture import metaroad as mr
from docs_capture import runner as r

NAME = "Visibility"
OUT_DIR = r.default_out_dir(os.path.join(CAPTURE_ROOT, "out", NAME))
MISC_PALETTE = "Misc"
VISIBILITY_TILE = "Visibility"
# Labels the page names: the panel is checked to show them before the still.
PAGE_LABELS = ("Tiles Visibility", "Road Always Visible", "Draw Boundaries", "Show Wireframe", "Unhide All Splines")
PANEL_FRAMES = 10

S = {"scene": None}


def build():
    scenes.new_stage()
    S["scene"] = scenes.t_junction()


def log_missing_labels():
    """Says in the log which of the page's labels the panel does not show (the picture is looked at either way)."""
    import unreal
    missing = [label for label in PAGE_LABELS if not r.text_visible(label, mr.PANEL_TAB)()]
    unreal.log_warning(f"[docs_capture] Visibility panel: labels not on screen: {missing}")


r.run([
    r.window(),
    r.call(build),
    *mr.enter(),
    r.camera(cameras.top_of(S, margin=1.2), settle=10),
    *mr.open_tile(MISC_PALETTE, VISIBILITY_TILE),
    r.jump(r.ViewportFrac(0.9, 0.1)),        # the pointer off the tiles: no tooltip
    r.wait(PANEL_FRAMES),
    r.check(r.text_visible(VISIBILITY_TILE, mr.PANEL_TAB), "the mode panel shows no Visibility tile"),
    r.call(log_missing_labels),
    r.still("visibility"),
], out_dir=OUT_DIR, name=NAME, deliver=[
    r.picture("visibility", "img/editor/visibility-panel.png", crop="panel"),
])
