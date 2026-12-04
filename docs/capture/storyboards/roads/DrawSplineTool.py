"""The pictures of create-tools/DrawSplineTool.md (shot list: docs/capture/shots/roads/DrawSplineTool.json).

draw-spline-four-clicks: flat ground and no road; Create > Spline, four points clicked (the third pressed and dragged,
so the road curves), Create New Actor. Top camera, schematic view, the mode panel and the viewport.
draw-spline-from-lane: the straight road selected in Edit > Spline; Space held, the white arrow of its first right lane
at its far end clicked, Space let go, the disc of the lane beside it clicked, two points, Create New Actor.
draw-spline-inside-junction: the crossing, its south road selected in Edit > Spline; Space held, the south arm's
entering arrow at the junction clicked, Space let go, a point inside the junction, the arm's leaving arrow, Add to
Selected Actor: a U-turn inside the junction; then Edit > Junction, where the junction's outline shows violet (Assembled).
draw-spline-end-targets: the crossing and a straight road south of its east arm, on an actor of its own; Create > Spline,
two points clicked across the straight road, the pointer moved near the east arm's free end.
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
import docs_capture.callouts
import roads_scenes
for module in (docs_capture.ue, docs_capture.runner, docs_capture.scenes, docs_capture.cameras, docs_capture.metaroad,
               docs_capture.callouts, roads_scenes):
    importlib.reload(module)   # Several boards run in one editor: each reloads the library.
from docs_capture import cameras
from docs_capture import callouts as co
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
# 175 cm right of the line; the level's +y is south), the disc of the lane beside it -- the discs stand this far past
# the road's end -- then two points away.
ROAD_END_X_CM = roads_scenes.ROAD_LENGTH_M * roads_scenes.CM / 2.0
DISCS_PAST_END_CM = 150.0
START_ARROW = (ROAD_END_X_CM, LANE_CM / 2.0, 0.0)
BESIDE_DISC = (ROAD_END_X_CM + DISCS_PAST_END_CM, LANE_CM * 1.5, 0.0)
FROM_LANE_POINTS = [(3000.0, 600.0, 0.0), (3900.0, 1200.0, 0.0)]
FROM_LANE_CENTRE = (2500.0, 300.0, 0.0)
FROM_LANE_FRAME_CM = 3600.0
# The crossing's south arm (the level's +y): its entering lane east of the line, its leaving lane west. Both arrows
# stand at the junction's mouth, 7 m south of the centre; a point inside the junction between them.
ENTERING_ARROW = (LANE_CM / 2.0, 700.0, 0.0)
INSIDE_POINT = (0.0, 250.0, 0.0)
LEAVING_ARROW = (-LANE_CM / 2.0, 700.0, 0.0)
INSIDE_CENTRE = (0.0, 200.0, 0.0)
INSIDE_FRAME_CM = 2600.0
# The video ends in Edit > Junction, the junction's actor selected (the drawn road's): the junction's outline is drawn
# there in the colour of what is inside it, violet once the U-turn has made it Assembled.
JUNCTION_TILE_GLIDE_FRAMES = 12
OUTLINE_SHOWN_FRAMES = 30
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
    *mr.enter(),
    *mr.view(mr.VIEW_SCHEMATIC),
    # The road is selected under a camera on all of it (a click on its middle), then framed at its end.
    r.camera(cameras.top_of(F), settle=10),
    *mr.select_road(F, "road"),
    r.camera(*cameras.top(FROM_LANE_CENTRE, FROM_LANE_FRAME_CM), settle=10),
    *mr.open_spline_mode(),
    r.jump(REST),
    r.record("from-lane", "window"),
    r.wait(6),
    *draw_from_arrow(START_ARROW, [BESIDE_DISC] + FROM_LANE_POINTS),
    r.click(r.Text(CREATE_NEW_ACTOR), frames=GLIDE_FRAMES),
    r.wait(BUILT_FRAMES),
    *roads_scenes.calm_end(EMPTY_GROUND),
    r.wait(SHOWN_FRAMES),
    r.stop(),
    r.check(lambda: roads_in_level() == 2, "Create New Actor made no road from the lane"),
]

inside_junction = [
    r.call(build_crossing),
    *mr.enter(),
    *mr.view(mr.VIEW_SCHEMATIC),
    r.camera(cameras.top_of(F), settle=10),
    *mr.select_actors(F),
    *mr.select_road(F, "south"),
    r.camera(*cameras.top(INSIDE_CENTRE, INSIDE_FRAME_CM), settle=10),
    *mr.open_spline_mode(),
    r.jump(REST),
    r.record("inside-junction", "window"),
    r.wait(6),
    *draw_from_arrow(ENTERING_ARROW, [INSIDE_POINT, LEAVING_ARROW]),
    r.click(r.Text(ADD_TO_ACTOR), frames=GLIDE_FRAMES),
    r.wait(BUILT_FRAMES),
    r.click(r.Text(mr.JUNCTION_TILE, tab=mr.PANEL_TAB), frames=JUNCTION_TILE_GLIDE_FRAMES),
    r.move(EMPTY_GROUND, frames=GLIDE_FRAMES),
    r.wait(OUTLINE_SHOWN_FRAMES),
    r.stop(),
]


# -- end targets: a road being drawn across a straight road, the pointer near a free road end ---------------------------

CANCEL = "Cancel"
# Scene metres (x east, y north). The crossing's east arm ends free at (40, 0); a straight road of its own runs west to
# east south of it; the drawn road's two points cross it, and the pointer rests near the east arm's free end.
STRAIGHT_POINTS_M = [(8.0, -18.0), (36.0, -18.0)]
STRAIGHT_LANES = [roads_scenes.LANE, roads_scenes.WALK]
DRAWN_POINTS_M = [(20.0, -26.0), (26.0, -9.0)]
NEAR_FREE_END_M = (41.0, -2.5)
END_TARGETS_CENTRE_M = (20.0, -12.0)
END_TARGETS_FRAME_CM = 5600.0
HOVER_FRAMES = 12
# The callouts (scene metres): the east arm's lane arrows at its free end, where the drawn road crosses the straight
# road's reference line (the cross button stands just beside it, clear of the disc), the south-east diagonal of the
# crossing's built outline.
FREE_END_ARROWS_M = (40.0, -1.75)
CROSSING_POINT_M = (22.8, -18.0)
OUTLINE_M = (9.2, -9.2)


def build_end_targets():
    docs_capture.scenes.new_stage()
    docs_capture.scenes.crossing()
    straight = roads_scenes.road(roads_scenes.ed.actor("Straight road"), STRAIGHT_POINTS_M, left=STRAIGHT_LANES,
                                 right=STRAIGHT_LANES)
    F["scene"] = roads_scenes.finish({"straight": straight})


def scene_at(point_m):
    return r.World(roads_scenes.ed.world_point(point_m))


end_targets = [
    r.call(build_end_targets),
    *mr.enter(),
    *mr.view(mr.VIEW_SCHEMATIC),
    r.camera(*cameras.top(roads_scenes.ed.world_point(END_TARGETS_CENTRE_M), END_TARGETS_FRAME_CM), settle=10),
    *mr.open_tile(CREATE_PALETTE, SPLINE_TILE),
    *[step for point in DRAWN_POINTS_M for step in (r.click(scene_at(point)), r.wait(SETTLE_FRAMES))],
    r.move(scene_at(NEAR_FREE_END_M), frames=HOVER_FRAMES),
    r.wait(HOVER_FRAMES),
    r.still("end-targets"),
    co.mark("end-targets",
            co.Callout(scene_at(FREE_END_ARROWS_M), side="right"),
            co.Callout(scene_at(CROSSING_POINT_M), side="left"),
            co.Callout(scene_at(OUTLINE_M), side="left")),
    r.click(r.Text(CANCEL)),
    r.wait(SETTLE_FRAMES),
]


r.run([r.window()] + four_clicks + from_lane + inside_junction + end_targets, out_dir=OUT_DIR, name=NAME, deliver=[
    r.video("four-clicks", "img/roads/draw-spline-four-clicks.mp4", crop="panel+viewport"),
    r.video("from-lane", "img/roads/draw-spline-from-lane.mp4", crop="panel+viewport"),
    r.video("inside-junction", "img/roads/draw-spline-inside-junction.mp4", crop="panel+viewport"),
    r.picture("end-targets", "img/roads/draw-spline-end-targets.png", crop="panel+viewport"),
])
