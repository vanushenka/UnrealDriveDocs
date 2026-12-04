"""The picture of misc/Visibility.md (shot list: docs/capture/shots/editor/Visibility.json).

  img/editor/visibility-panel.png   the mode panel with Misc > Visibility open, cut below its last option
  img/editor/visibility-road-always-visible.png
                                    the same T-junction with the mode off and nothing selected, side by side: Road
                                    Always Visible off (no road drawn), then on (every road drawn)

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
import docs_capture.callouts
for module in (docs_capture.ue, docs_capture.runner, docs_capture.scenes, docs_capture.cameras, docs_capture.metaroad,
               docs_capture.callouts):
    importlib.reload(module)   # Several boards run in one editor: each reloads the library.
from docs_capture import callouts as co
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
# The picture ends below the panel's last option: the panel from its palette row down to Show Wireframe, kept inside the
# panel by this inset (window pixels), with the same margin round it.
LAST_OPTION = "Show Wireframe"
PANEL_INSET_PX = 8
# The pair's camera over the roads, set again once the viewport took the panel's width: the roads' lines, which the top
# camera centres, leave the main street's north sidewalk at the top edge in a tighter view.
ALWAYS_VISIBLE_MARGIN = 1.0

S = {"scene": None}


def build():
    scenes.new_stage()
    S["scene"] = scenes.t_junction()


def log_missing_labels():
    """Says in the log which of the page's labels the panel does not show (the picture is looked at either way)."""
    import unreal
    missing = [label for label in PAGE_LABELS if not r.text_visible(label, mr.PANEL_TAB)()]
    unreal.log_warning(f"[docs_capture] Visibility panel: labels not on screen: {missing}")


def panel_top_left(rn):
    x, y, width, height = rn.ed.tab_rect(mr.PANEL_TAB)
    return (x + PANEL_INSET_PX, y + PANEL_INSET_PX)


def panel_right_below_last_option(rn):
    x, y, width, height = rn.ed.tab_rect(mr.PANEL_TAB)
    ox, oy, ow, oh = rn.ed.find_text(LAST_OPTION, mr.PANEL_TAB)
    return (x + width - PANEL_INSET_PX, oy + oh)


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
    co.frame("visibility", co.Around(panel_top_left, panel_right_below_last_option), pad=PANEL_INSET_PX),
    # Outside the mode, nothing selected: the roads drawn only with Road Always Visible on.
    r.leave_mode(mr.MODE_ID, settle=20),
    r.camera(cameras.top_of(S, margin=ALWAYS_VISIBLE_MARGIN), settle=10),   # the viewport took the panel's width
    r.check(lambda: not mr.selection(), "a road is selected"),
    mr.road_always_visible(False),
    r.wait(PANEL_FRAMES),
    r.still("always_off"),
    mr.road_always_visible(True),
    r.wait(PANEL_FRAMES),
    r.still("always_on"),
], out_dir=OUT_DIR, name=NAME, deliver=[
    r.picture("visibility", "img/editor/visibility-panel.png", crop="frame"),
    r.side_by_side(["always_off", "always_on"], "img/editor/visibility-road-always-visible.png", crop="viewport"),
])
