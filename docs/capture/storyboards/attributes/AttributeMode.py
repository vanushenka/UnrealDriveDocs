"""The pictures of editing/AttributeMode.md (shot list: docs/capture/shots/attributes/AttributeMode.json).

The panel screenshot: a straight two-lane road whose right outer lane carries Speed keys at 0 m and 20 m; in Attribute
mode, Speed clicked in the tree and the key at 20 m selected, so the tree, the pin, the key, its overlay and the
Selection panel all show. Top camera, Schematic, the mode panel and the viewport, five numbered callouts.

The video (Speed pinned, a key added by right-click, dragged along the lane) waits for right-click menus.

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
import docs_capture.scenes
import docs_capture.cameras
import docs_capture.metaroad
import docs_capture.callouts
for module in (docs_capture.ue, docs_capture.runner, docs_capture.scenes, docs_capture.cameras, docs_capture.metaroad,
               docs_capture.callouts):
    importlib.reload(module)   # Several boards run in one editor: each reloads the library.
import attribute_scenes
importlib.reload(attribute_scenes)
from docs_capture import callouts as co
from docs_capture import metaroad as mr
from docs_capture import runner as r

NAME = "AttributeMode"
OUT_DIR = r.default_out_dir(os.path.join(CAPTURE_ROOT, "out", NAME))
S = {"scene": None}

P = mr.PANEL_TAB
CM = 100.0
KEY_AT_CM = 2000.0
# The right outer lane's middle: one lane and a half right of the reference line.
KEY_RIGHT_CM = 1.5 * attribute_scenes.LANE_WIDTH_M * CM
# The pin column's middle stands this far (window pixels) in from the mode panel's left edge.
PIN_COLUMN_PX = 17.0
# The road a little larger than in the Speed page's picture: room for the callouts, and less of the gridded ground.
TOP_MARGIN = 0.7
# The tree's search box stands this far (window pixels) above the middle of the column header.
SEARCH_ABOVE_HEADER_PX = 30.0


def selected_key(rn):
    import unreal
    spline = S["scene"].road("road")
    space = unreal.SplineCoordinateSpace.WORLD
    at = spline.get_location_at_distance_along_spline(KEY_AT_CM, space)
    right = spline.get_right_vector_at_distance_along_spline(KEY_AT_CM, space)
    return r.World(at + right * KEY_RIGHT_CM)


def pin_column_x(rn):
    return rn.ed.tab_rect(P)[0] + PIN_COLUMN_PX


def speed_pin(rn):
    return (pin_column_x(rn), r.Text(attribute_scenes.SPEED, tab=P).resolve(rn)[1])


def tree_top_left(rn):
    """The search box's top left: the tree's box takes in the search box and the pin column."""
    return (pin_column_x(rn) - PIN_COLUMN_PX / 2.0, r.Text("Type", tab=P).resolve(rn)[1] - SEARCH_ABOVE_HEADER_PX)


r.run([
    r.window(),
    *attribute_scenes.selected_speed_key(S, OUT_DIR, "panel", margin=TOP_MARGIN),
    co.mark("panel",
            co.Callout(co.Around(tree_top_left, r.Text("Type", tab=P), r.Text("Cross Section", tab=P), r.Text("Sample", tab=P)),
                       box=True, side="right"),
            co.Callout(speed_pin, side="below"),
            co.Callout(selected_key, side="above"),
            co.Callout(r.Text("Speed Key"), side="left"),
            co.Callout(co.Around(r.Text("SOffset", tab=P), r.Text("Max Speed", tab=P)), box=True, side="right")),
], out_dir=OUT_DIR, name=NAME, deliver=[
    r.picture("panel", "img/attributes/attribute-mode-panel.png", crop="panel+viewport"),
])
