"""The pictures of create-tools/SidewalkSplineTool.md (shot list: docs/capture/shots/details/SidewalkSplineTool.json).

A T with sidewalks, its side road clicked (its actor selected). The video: Create > Sidewalk, four clicks round an island in the side road's
mouth, Accept (top camera, Schematic, the mode panel and the viewport). The still: a crossing dragged from the side
road's west kerb to the island, Curb Cut set on the island's point the crossing meets, its built meshes from three-quarter.
A point's Curb Cut has no script setter: the level goes through an MR Network document (details_scenes.write_level).

Run through capture.py (or in the editor: py "<this file>"); output: DOCS_CAPTURE_OUT, else docs/capture/out/<name>.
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
import details_scenes
for module in (docs_capture.ue, docs_capture.runner, docs_capture.scenes, docs_capture.cameras, docs_capture.metaroad,
               details_scenes):
    importlib.reload(module)   # Several boards run in one editor: each reloads the library.
from docs_capture import cameras, scenes
from docs_capture import metaroad as mr
from docs_capture import runner as r
import details_scenes as ds

NAME = "SidewalkSplineTool"
OUT_DIR = r.default_out_dir(os.path.join(CAPTURE_ROOT, "out", NAME))
S = {"scene": None}

CREATE_PALETTE = "Create"
SIDEWALK_TILE = "Sidewalk"
CROSSWALK_TILE = "Crosswalk"
SIDEWALK_TYPE = "SidewalkSplineComponent"

# The island: a diamond on the side road's centre line, 9 m long and 2.4 m wide, 11.5 m south of the main road's line.
ISLAND = [(0.0, -11.5), (1.2, -16.0), (0.0, -20.5), (-1.2, -16.0)]
# The crossing: over the side road's west lane, from its kerb to the island's west corner, the point it meets.
CURB_CUT_POINT = 3
ISLAND_ROAD = "side"     # the road clicked before the tool: the island goes on its actor
CROSS_Y_M = ISLAND[CURB_CUT_POINT][1]
CROSS_FROM_X_M = -ds.LANE_M
CROSS_TO_X_M = ISLAND[CURB_CUT_POINT][0]
# The views: the side road's mouth from above, the main road's near half and centre line in the frame's top; the
# crossing's end at the island close from three-quarter.
TOP_CENTRE = (0.0, -9.0)
TOP_WIDTH_M = 24.0
# The near view stands low on the curb cut itself, as a person looks at it from the crossing: the island's corner and
# its kerb dropping into the ramp on both sides of it.
CUT_VIEW_BACK_M = 0.0      # the view's centre this far from the island's corner, back along the crossing
NEAR_CENTRE = (CROSS_TO_X_M - CUT_VIEW_BACK_M, CROSS_Y_M)
NEAR_WIDTH_M = 3.6
NEAR_PITCH = -38.0     # below the horizon: Game View draws nothing past the ground
NEAR_YAW = -20.0           # Unreal's yaw (its y runs south): looking along the crossing, a little north of east
CUT_SETTLE_FRAMES = 30
HELPERS_HIDDEN_MIN = 2     # the island and the crossing


def cut_camera():
    """cameras.three_quarter's framing, lower and nearly along the crossing."""
    rotation = unreal.Rotator(roll=0.0, pitch=NEAR_PITCH, yaw=NEAR_YAW)
    forward = rotation.get_forward_vector()
    distance = cameras._distance(NEAR_WIDTH_M * ds.CM)
    centre = ds.at(*NEAR_CENTRE)
    return (unreal.Vector(centre.x - forward.x * distance, centre.y - forward.y * distance,
                          centre.z - forward.z * distance), rotation)


def hide_helpers_in_game():
    """The island's and the crossing's editor drawings (outline, zone fill, the curb cut's outline, the crossing's centre
    line) hidden in Game View, as a game leaves them out: the components draw them in game unless told not to, while
    their built meshes are the road actor's own."""
    hidden = 0
    for actor in ds.LEVEL_ROADS["scene"].actors:
        for cls in (unreal.SidewalkSplineComponent, unreal.CrosswalkComponent):
            for component in actor.get_components_by_class(cls):
                component.set_hidden_in_game(True)
                hidden += 1
    unreal.log(f"[docs_capture] editor drawings hidden in game: {hidden}")
    if hidden < HELPERS_HIDDEN_MIN:
        raise ds.CaptureError(f"{hidden} sidewalk and crosswalk components to hide, not {HELPERS_HIDDEN_MIN}")


def cut_result():
    """The built result with nothing drawn over it: every road actor built and selected (the Preview builds their
    meshes), the Preview, Game View (mr.result_view), and the island's and the crossing's own drawings hidden in it.
    Leaving the Meta Road mode is no way: outside it nothing of the roads is drawn."""
    return [
        ds.rebuild_scene(ds.LEVEL_ROADS),
        r.camera(cut_camera, settle=10),
        *mr.result_view(ds.LEVEL_ROADS),
        r.call(hide_helpers_in_game),
        r.move(r.ViewportFrac(0.5, 0.97), frames=4),
        r.wait(CUT_SETTLE_FRAMES),
        r.still("curb_cut"),
        r.selection_outline(True),
    ]


def build():
    scenes.new_stage()
    S["scene"] = scenes.t_junction()


def islands():
    return len(ds.home(S, ISLAND_ROAD).get_components_by_class(unreal.SidewalkSplineComponent))


def curb_cuts():
    """The level through a document: Curb Cut on the island's point the crossing meets."""
    document = ds.write_level(OUT_DIR, "curb-cut")
    found = ds.components_of(document, SIDEWALK_TYPE)
    if len(found) != 1:
        raise ds.CaptureError(f"the document holds {len(found)} sidewalk splines, not one")
    members = ds.point_members(found[0])
    members[CURB_CUT_POINT]["bCurbCut"] = True
    ds.read_back(S, document, OUT_DIR, "curb-cut")


r.run([
    r.window(),
    r.call(build),
    *mr.enter(),
    r.gizmo(False),
    ds.log_homes(S),
    *mr.view(mr.VIEW_SCHEMATIC),
    r.camera(cameras.top_of(S), settle=10),           # the whole side road, its middle where the click selects it
    *ds.select_road(S, ISLAND_ROAD),
    r.camera(lambda: cameras.top(ds.at(*TOP_CENTRE), TOP_WIDTH_M * ds.CM), settle=10),
    r.click(r.Text(CREATE_PALETTE, tab=mr.PANEL_TAB)),
    r.wait(mr.SELECT_FRAMES),
    r.move(r.ViewportFrac(0.5, 0.9), frames=4),
    # The video: the tool, four clicks, Accept.
    r.record("sidewalk-spline-draw", "window"),
    r.click(r.Text(SIDEWALK_TILE, tab=mr.PANEL_TAB)),
    r.wait(12),
    *ds.clicks(ISLAND, wait=6),
    r.wait(12),
    *ds.accept(),
    r.wait(20),
    r.stop(),
    r.check(lambda: islands() == 1, "Accept left no sidewalk spline"),
    # The still: a crossing through the island, Curb Cut where it meets the island.
    *ds.select_actor(S),
    *mr.open_tile(CREATE_PALETTE, CROSSWALK_TILE),
    r.wait(6),
    r.drag(ds.world(CROSS_FROM_X_M, CROSS_Y_M), ds.world(CROSS_TO_X_M, CROSS_Y_M), frames=30),
    r.wait(10),
    *ds.select_none(),
    r.call(curb_cuts),
    *mr.enter(),
    *cut_result(),
], out_dir=OUT_DIR, name=NAME, deliver=[
    r.video("sidewalk-spline-draw", "img/details/sidewalk-spline-draw.mp4", crop="panel+viewport"),
    r.picture("curb_cut", "img/details/sidewalk-spline-curb-cut.png", crop="viewport"),
])
