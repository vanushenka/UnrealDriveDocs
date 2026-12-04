"""The picture of concepts/Attributes.md (shot list: docs/capture/shots/concepts/Attributes.json).

The scene is the demo T-junction (scenes.t_junction): the panel crop shows none of it. The main street is selected by a
click on its east arm, Edit > Attribute opened and its right driving lane clicked, as a person does it.

  img/concepts/attributes-tree.png   the mode panel: the Attribute sub-panel's searchable tree, four callouts (the
                                     search field, the pin, Attribute and Type columns)

Run through capture.py (docs/capture/README.md); output: DOCS_CAPTURE_OUT, else docs/capture/out/<name>.
"""

import importlib
import os
import sys

import unreal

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

NAME = "Attributes"
OUT_DIR = r.default_out_dir(os.path.join(CAPTURE_ROOT, "out", NAME))
CM = 100.0
ATTRIBUTE_TILE = "Attribute"
# On the main street's east arm, 20 m from the junction: its reference line (a click there selects the road) and the
# middle of its right driving lane (right of a road running east is south, +y in the level).
ROAD_AT = unreal.Vector(20.0 * CM, 0.0, 0.0)
RIGHT_LANE_AT = unreal.Vector(20.0 * CM, 1.75 * CM, 0.0)
PANEL_FRAMES = 10
P = mr.PANEL_TAB
# The tree's column headers; "Attribute" is also the tile's label, which comes first.
TYPE_HEADER = "Type"
ATTRIBUTE_HEADER = "Attribute"
ATTRIBUTE_HEADER_INDEX = 1
# Where the tree's search field and pin column stand from the Attribute header's left end (window pixels at scale 1):
# the field one row above the headers, the pin one icon left of the header.
SEARCH_FIELD_FROM_HEADER = (280, -27)
PIN_FROM_HEADER = (-17, 0)
# The Attribute header's disc just right of its word (the header's text block spans the whole column, so a disc on its
# right would stand at the Type column).
ATTRIBUTE_DISC_FROM_HEADER = (80, 0)
# The pin's disc one row below the pin, on the tree's empty left margin.
PIN_DISC_OFFSET = (0, 24)

S = {"scene": None}


def build():
    scenes.new_stage()
    S["scene"] = scenes.t_junction()


def one_road_selected():
    addresses = mr.selection()
    if len(addresses) != 1 or "/P#" in addresses[0]:
        unreal.log_warning(f"[docs_capture] selection is {addresses}")
        return False
    return True


def from_attribute_header(dx, dy):
    def at(rn):
        x, y, width, height = rn.ed.find_text(ATTRIBUTE_HEADER, P, ATTRIBUTE_HEADER_INDEX)
        return (x + dx, y + height / 2.0 + dy)
    return at


def log_selection():
    unreal.log(f"[docs_capture] Attributes: selection after the lane click: {mr.selection()}")


r.run([
    r.window(),
    r.call(build),
    *mr.enter(),
    *mr.view(mr.VIEW_SCHEMATIC),
    r.camera(cameras.top_of(S, margin=1.2), settle=10),
    r.click(r.World(ROAD_AT)),
    r.wait(mr.SELECT_FRAMES),
    r.check(one_road_selected, "the click did not select the main street alone"),
    *mr.open_tile(mr.EDIT_PALETTE, ATTRIBUTE_TILE),
    r.click(r.World(RIGHT_LANE_AT)),
    r.wait(PANEL_FRAMES),
    r.call(log_selection),
    r.jump(r.ViewportFrac(0.9, 0.1)),
    r.wait(PANEL_FRAMES),
    r.still("attributes"),
    co.mark("attributes",
            co.Callout(from_attribute_header(*SEARCH_FIELD_FROM_HEADER), offset=(0, 0)),
            co.Callout(from_attribute_header(*PIN_FROM_HEADER), offset=PIN_DISC_OFFSET),
            co.Callout(from_attribute_header(*ATTRIBUTE_DISC_FROM_HEADER), offset=(0, 0)),
            co.Callout(r.Text(TYPE_HEADER, tab=P), side="left")),
], out_dir=OUT_DIR, name=NAME, deliver=[
    r.picture("attributes", "img/concepts/attributes-tree.png", crop="panel"),
])
