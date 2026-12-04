"""The pictures of junctions/JunctionMode.md (shot list: docs/capture/shots/junctions/JunctionMode.json).

junction-mode-card: a crossing of four two-way roads with sidewalks, built by MetaRoad (scenes.crossing); its actor
selected, Edit > Junction, the crossing clicked, Shape Options expanded. Top camera on the junction, schematic view,
the mode panel and the viewport.
junction-mode-lane-arrow: then the lane arrow of the west arm's entering lane clicked, Left unticked in its Traffic
Direction menu, the menu closed.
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
from docs_capture import cameras, scenes
from docs_capture import callouts as co
from docs_capture import metaroad as mr
from docs_capture import runner as r

NAME = "JunctionMode"
OUT_DIR = r.default_out_dir(os.path.join(CAPTURE_ROOT, "out", NAME))
SHAPE_OPTIONS = "Shape Options"
# The crossing's centre (its four arms end at the origin) and the width framed round it (cm): the outline,
# the seams and the lane arrows with the first metres of every arm.
CENTRE = (0.0, 0.0, 0.0)
FRAME_CM = 3900.0
REST = r.ViewportFrac(0.98, 0.97)
# A group of the card opens by the arrow left of its title: this many window pixels left of the title's text.
EXPANDER_LEFT_PX = 12.0
SHAPE_OPTIONS_FIRST_ROW = "Straight Roads"
P = mr.PANEL_TAB
# The callouts in the viewport (world cm): the north-west diagonal of the selected junction's outline, the seam where
# the east arm meets the junction (at its south sidewalk, clear of the lane arrow), a lane arrow on the west arm's
# entering lane before it.
OUTLINE_AT = (-920.0, -920.0, 0.0)
SEAM_AT = (1300.0, 450.0, 0.0)
LANE_ARROW_AT = (-1510.0, 175.0, 0.0)
# Where the arrow is clicked (world cm): on its picture, a little behind its tip.
LANE_ARROW_CLICK_AT = (-1560.0, 175.0, 0.0)
LEFT = "Left"
GLIDE_FRAMES = 10
MENU_FRAMES = 20
S = {"scene": None}


def build():
    scenes.new_stage()
    S["scene"] = scenes.crossing()


def expander_of(title):
    def at(rn):
        x, y, w, h = rn.ed.find_text(title, P, 0)
        return (x - EXPANDER_LEFT_PX, y + h / 2.0)
    return at


def shape_options_shut():
    return not r.text_visible(SHAPE_OPTIONS_FIRST_ROW, P)()


def log_shape_options():
    unreal.log(f"[docs_capture] Shape Options open: {not shape_options_shut()}")


def world(location):
    return r.World(unreal.Vector(*location))


def log_selection():
    unreal.log(f"[docs_capture] selection {mr.selection()}")


card = [
    r.call(build),
    *mr.enter(),
    r.camera(*cameras.top(CENTRE, FRAME_CM), settle=10),
    *mr.view(mr.VIEW_SCHEMATIC),
    *mr.select_actors(S),
    *mr.open_tile(mr.EDIT_PALETTE, mr.JUNCTION_TILE),
    r.click(r.World(unreal.Vector(*CENTRE))),
    r.wait(10),
    r.call(log_selection),
    r.check(r.text_visible(SHAPE_OPTIONS, mr.PANEL_TAB), "the junction's card shows no Shape Options"),
    r.describe(expander_of(SHAPE_OPTIONS)),
    r.click(expander_of(SHAPE_OPTIONS)),
    r.wait(10),
    # Where the arrow's click leaves the group shut, its row is selected and opened by the Right key, as a keyboard does.
    r.when(shape_options_shut, r.click(r.Text(SHAPE_OPTIONS, tab=P))),
    r.when(shape_options_shut, r.tap("Right")),
    r.wait(10),
    r.call(log_shape_options),
    r.jump(REST),
    r.wait(6),
    r.still("card"),
    co.mark("card",
            co.Callout(co.Around(r.Text("Select", tab=P), r.Text("Find Junctions", tab=P)), box=True, side="above"),
            co.Callout(r.Text("Built", tab=P), side="below"),
            co.Callout(co.Around(r.Text("Traffic Control", tab=P), r.Text("Dissolve", tab=P),
                                 r.Text("Technical Details", tab=P)), box=True, side="right"),
            co.Callout(world(OUTLINE_AT), side="left"),
            co.Callout(world(SEAM_AT), side="right"),
            co.Callout(world(LANE_ARROW_AT), side="below")),
]


# The lane arrow of the west arm's entering lane (its only one), clicked as the crossing stays selected: its Traffic
# Direction menu, Left unticked, the menu closed.
lane_arrow = [
    r.gizmo(False),
    r.record("lane-arrow", "window"),
    r.click(world(LANE_ARROW_CLICK_AT), frames=GLIDE_FRAMES),
    r.wait(MENU_FRAMES),
    r.click(r.Text(LEFT), frames=GLIDE_FRAMES),
    r.wait(MENU_FRAMES),
    r.tap("Escape"),
    r.jump(REST),
    r.wait(MENU_FRAMES),
    r.stop(),
]


r.run([r.window()] + card + lane_arrow, out_dir=OUT_DIR, name=NAME, deliver=[
    r.picture("card", "img/junctions/junction-mode-card.png", crop="panel+viewport"),
    r.video("lane-arrow", "img/junctions/junction-mode-lane-arrow.mp4", crop="panel+viewport"),
])
