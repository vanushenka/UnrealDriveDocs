"""The pictures of create-tools/DrawSplineTool.md (shot list: docs/capture/shots/roads/DrawSplineTool.json).

draw-spline-four-clicks: flat ground and no road; Create > Spline, four points clicked (the third pressed and dragged,
so the road curves), Create New Actor. Top camera, schematic view, the mode panel and the viewport.
draw-spline-from-lane: the straight road selected in Edit > Spline; Space held, the white arrow of its first right lane
at its far end clicked, Space let go, the disc of the lane beside it clicked, two points, Create New Actor.
draw-spline-inside-junction: the crossing, its south road selected in Edit > Spline; Space held, the south arm's
entering arrow at the junction clicked, Space let go, a point inside the junction, the arm's leaving arrow, Add to
Selected Actor: a U-turn inside the junction.
"""

import importlib
import os
import sys

import unreal

CAPTURE_ROOT = os.environ.get("DOCS_CAPTURE_ROOT") or os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(CAPTURE_ROOT, "py"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import docs_capture.ue
import docs_capture.runner
import docs_capture.scenes
import docs_capture.cameras
import docs_capture.metaroad
import roads_scenes
for module in (docs_capture.ue, docs_capture.runner, docs_capture.scenes, docs_capture.cameras, docs_capture.metaroad,
               roads_scenes):
    importlib.reload(module)   # Several boards run in one editor: each reloads the library.
from docs_capture import cameras
from docs_capture import metaroad as mr
from docs_capture import runner as r

NAME = "DrawSplineTool"
OUT_DIR = r.default_out_dir(os.path.join(CAPTURE_ROOT, "out", NAME))
CREATE_PALETTE = "Create"
SPLINE_TILE = "Spline"
CREATE_NEW_ACTOR = "Create New Actor"
# The ground the road is drawn on, framed this wide (cm) round the origin.
DRAW_FRAME_CM = 5000.0
# The four points of the drawn road (world cm); the third is pressed at THIRD and dragged to THIRD_DRAG.
FIRST = (-2000.0, 600.0, 0.0)
SECOND = (-900.0, -200.0, 0.0)
THIRD = (300.0, -400.0, 0.0)
THIRD_DRAG = (900.0, -400.0, 0.0)
FOURTH = (2000.0, 300.0, 0.0)
# A video holds at most about 180 frames of steps (8 s at 30 fps, the first and the last second held still).
CLICK_GLIDE_FRAMES = 9
DRAG_FRAMES = 16
SETTLE_FRAMES = 3
BUILT_FRAMES = 18
REST = r.ViewportFrac(0.98, 0.97)
S = {"scene": None}


def build():
    docs_capture.scenes.new_stage()


def at(location):
    return r.World(unreal.Vector(*location))


def roads_in_level():
    return sum(len(actor.get_components_by_class(unreal.RoadSplineComponent)) for actor in roads_scenes.ed._metaroads())


four_clicks = [
    r.call(build),
    *mr.enter(),
    r.camera(*cameras.top((0.0, 0.0, 0.0), DRAW_FRAME_CM), settle=10),
    *mr.view(mr.VIEW_SCHEMATIC),
    r.jump(REST),
    r.gizmo(False),
    r.record("four-clicks", "window"),
    *mr.open_tile(CREATE_PALETTE, SPLINE_TILE),
    r.click(at(FIRST), frames=CLICK_GLIDE_FRAMES),
    r.wait(SETTLE_FRAMES),
    r.click(at(SECOND), frames=CLICK_GLIDE_FRAMES),
    r.wait(SETTLE_FRAMES),
    r.drag(at(THIRD), at(THIRD_DRAG), frames=DRAG_FRAMES, approach_frames=CLICK_GLIDE_FRAMES),
    r.wait(SETTLE_FRAMES),
    r.click(at(FOURTH), frames=CLICK_GLIDE_FRAMES),
    r.wait(SETTLE_FRAMES),
    r.click(r.Text(CREATE_NEW_ACTOR), frames=CLICK_GLIDE_FRAMES),
    r.wait(BUILT_FRAMES),
    r.stop(),
    r.check(lambda: roads_in_level() == 1, "Create New Actor made no road"),
]


# -- from a lane: Space held in Spline mode shows the start arrows at the road's ends ----------------------------------

DRAW_KEY = "SpaceBar"
ADD_TO_ACTOR = "Add to Selected Actor"
LANE_CM = roads_scenes.LANE_WIDTH_CM
# The straight road runs from x = -2000 to 2000 cm; at its high end the white arrow of its first right lane (its centre
# 175 cm right of the line; the level's +y is south), the disc of the lane beside it, then two points away.
ROAD_END_X_CM = roads_scenes.ROAD_LENGTH_M * roads_scenes.CM / 2.0
START_ARROW = (ROAD_END_X_CM, LANE_CM / 2.0, 0.0)
BESIDE_DISC = (ROAD_END_X_CM, LANE_CM * 1.5, 0.0)
FROM_LANE_POINTS = [(3000.0, 600.0, 0.0), (3900.0, 1200.0, 0.0)]
FROM_LANE_CENTRE = (2500.0, 300.0, 0.0)
FROM_LANE_FRAME_CM = 3600.0
# The crossing's south arm (the level's +y): its entering lane east of the line, its leaving lane west. The arrows stand
# at the junction's mouth, the entering one clicked on its tip; a point inside the junction; the leaving arrow.
ENTERING_ARROW = (LANE_CM / 2.0, 700.0, 0.0)
INSIDE_POINT = (0.0, 250.0, 0.0)
LEAVING_ARROW = (-LANE_CM / 2.0, 900.0, 0.0)
INSIDE_CENTRE = (0.0, 200.0, 0.0)
INSIDE_FRAME_CM = 3600.0
GLIDE_FRAMES = 12
SHOWN_FRAMES = 10
# A still frame of empty ground, clicked to select nothing once the road is made, and where the pointer rests.
EMPTY_GROUND = r.ViewportFrac(0.9, 0.12)
F = {"scene": None}


def build_straight():
    docs_capture.scenes.new_stage()
    F["scene"] = roads_scenes.finish(roads_scenes.straight_road())


def build_crossing():
    docs_capture.scenes.new_stage()
    F["scene"] = docs_capture.scenes.crossing()


def calm_end():
    """Nothing selected, the keyboard's focus off the viewport (its focus frame would stand round the result)."""
    return [
        r.click(EMPTY_GROUND, frames=GLIDE_FRAMES),
        r.wait(SHOWN_FRAMES),
        *mr.view(mr.VIEW_SCHEMATIC),
        r.jump(REST),
    ]


def draw_from_arrow(arrow, then):
    """Space held, the arrow clicked, Space let go; then the clicks `then` (World positions)."""
    return [
        r.focus_viewport(),
        r.key_down(DRAW_KEY),
        r.wait(SHOWN_FRAMES),
        r.click(at(arrow), frames=GLIDE_FRAMES),
        r.wait(4),
        r.key_up(DRAW_KEY),
        r.wait(SETTLE_FRAMES),
        *[step for place in then for step in (r.click(at(place), frames=GLIDE_FRAMES), r.wait(SETTLE_FRAMES))],
    ]


from_lane = [
    r.call(build_straight),
    r.camera(*cameras.top(FROM_LANE_CENTRE, FROM_LANE_FRAME_CM), settle=10),
    *mr.select_road(F, "road"),
    *mr.open_spline_mode(),
    r.jump(REST),
    r.record("from-lane", "window"),
    r.wait(6),
    *draw_from_arrow(START_ARROW, [BESIDE_DISC] + FROM_LANE_POINTS),
    r.click(r.Text(CREATE_NEW_ACTOR), frames=GLIDE_FRAMES),
    r.wait(BUILT_FRAMES),
    *calm_end(),
    r.stop(),
    r.check(lambda: roads_in_level() == 2, "Create New Actor made no road from the lane"),
]

inside_junction = [
    r.call(build_crossing),
    r.camera(*cameras.top(INSIDE_CENTRE, INSIDE_FRAME_CM), settle=10),
    *mr.select_actors(F),
    *mr.select_road(F, "south"),
    *mr.open_spline_mode(),
    r.jump(REST),
    r.record("inside-junction", "window"),
    r.wait(6),
    *draw_from_arrow(ENTERING_ARROW, [INSIDE_POINT, LEAVING_ARROW]),
    r.click(r.Text(ADD_TO_ACTOR), frames=GLIDE_FRAMES),
    r.wait(BUILT_FRAMES),
    *calm_end(),
    r.stop(),
]


r.run([r.window()] + four_clicks + from_lane + inside_junction, out_dir=OUT_DIR, name=NAME, deliver=[
    r.video("four-clicks", "img/roads/draw-spline-four-clicks.mp4", crop="panel+viewport"),
    r.video("from-lane", "img/roads/draw-spline-from-lane.mp4", crop="panel+viewport"),
    r.video("inside-junction", "img/roads/draw-spline-inside-junction.mp4", crop="panel+viewport"),
])
