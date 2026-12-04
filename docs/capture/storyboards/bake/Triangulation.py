"""Triangulation (baking/Triangulation.md): Preview stills of an actor's Triangulation settings -- the three Surface
Density Modes in wireframe; Use Max Z against Use Min Z where a street crosses over another (side by side); Edge
Profile, the cut end of a street whose driving surface sinks into a gutter at both curbs; Smooth off and on (side by
side) where a climbing street crosses a level one in one actor.
Every copy is a MetaRoad actor of its own, so each takes its own settings. Then the Road Build Settings window, opened
by Build Settings Edit... in a street actor's Details, with Triangulation on top.
Run through capture.py (docs/capture/README.md); output: DOCS_CAPTURE_OUT, else docs/capture/out/<name>.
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
import bake_scenes
for module in (docs_capture.ue, docs_capture.runner, docs_capture.scenes, docs_capture.cameras, docs_capture.metaroad,
               bake_scenes):
    importlib.reload(module)   # Several boards run in one editor: each reloads the library.
import math
import unreal
from docs_capture import cameras, scenes
from docs_capture import metaroad as mr
from docs_capture import runner as r
import bake_scenes as bs

NAME = "Triangulation"
OUT_DIR = r.default_out_dir(os.path.join(CAPTURE_ROOT, "out", NAME))
S = {"scene": None}

# -- Surface Density Mode: three roads stacked north to south, None / Refined (Delaunay) / Aligned rows (S-R) ------------
# Roads of one lane each way, no sidewalk, running past both edges of the view: the triangles stay large enough to read.
DENSITY_ROAD_M = 36.0       # each road's half length: past the view's sides
DENSITY_SPACING_M = 9.0     # between the roads' reference lines (a road is 7 m wide)
DENSITY_VIEW_M = 57.0       # the view's width on the ground: the three roads fill about 70 % of its height
DENSITY_MODES = ("none", "refined", "aligned")   # Surface Density Mode, as the document words it


def density_camera():
    return cameras.top(bs.world_point((0.0, 0.0)), DENSITY_VIEW_M * bs.CM * cameras.SUBJECT_FILL)


def build_density():
    scenes.new_stage()
    copies = []
    for index, mode in enumerate(DENSITY_MODES):
        north = DENSITY_SPACING_M * (1 - index)
        copy = bs.street(f"Density {mode.title()}", (-DENSITY_ROAD_M, north), (DENSITY_ROAD_M, north), sidewalk=False)
        bs.set_build(copy, bs.TRIANGULATION, surfaceDensityMode=mode)
        copies.append(copy)
    S["scene"] = bs.realize(copies, OUT_DIR, "density")


# -- a camera at one copy: the pairs below are two stills, each of one copy, joined side by side ----------------------
# Copies of a pair stand this far apart across the three-quarter camera's view, so a still of one shows nothing of the
# other.
PAIR_SPACING_M = 150.0
PAIR_AT = (bs.beside(0, 2, PAIR_SPACING_M), bs.beside(1, 2, PAIR_SPACING_M))


def look_at(center_m, width_m, pitch, yaw):
    """A function for runner.camera(): the camera `pitch` degrees down, turned `yaw`, at the scene point `center_m`
    (east, north, up metres), far enough back that `width_m` fills cameras.SUBJECT_FILL of the view."""
    def framing():
        rotation = unreal.Rotator(roll=0.0, pitch=pitch, yaw=yaw)
        forward = rotation.get_forward_vector()
        distance = width_m * bs.CM / (cameras.SUBJECT_FILL * 2.0 * math.tan(math.radians(cameras.FOV_DEG) / 2.0))
        c = bs.world_point(center_m)
        return (unreal.Vector(c.x - forward.x * distance, c.y - forward.y * distance, c.z - forward.z * distance),
                rotation)
    return framing


def pair_stills(names, build, center_m, width_m, pitch, yaw):
    """Two Preview stills of one scene, each of the copy standing at PAIR_AT[i], the camera the same about it."""
    steps = bs.preview_still(S, names[0], build, look_at(_moved(center_m, PAIR_AT[0]), width_m, pitch, yaw))
    steps += [r.camera(look_at(_moved(center_m, PAIR_AT[1]), width_m, pitch, yaw), settle=10),
              r.wait(bs.PREVIEW_FRAMES), r.still(names[1])]
    return steps


def _moved(point, at):
    return (point[0] + at[0], point[1] + at[1]) + tuple(point[2:])


# -- Overlap Strategy: a street crossing over another 1.5 m higher, Use Max Z (left) and Use Min Z (right) ---------------
OVER_HALF_M = 20.0
OVER_HEIGHT_M = 1.5         # above Overlap Blend Height (60 cm): the two surfaces are not averaged
OVER_STRATEGIES = ("useMaxZ", "useMinZ")   # Overlap Strategy, as the document words it; left to right in the picture
OVER_VIEW_M = 24.0          # the crossing and the ramps either side of it
OVER_PITCH, OVER_YAW = -28.0, -40.0        # low, so the over / under reads, the horizon above the frame
# A third copy, Use Min Z with the Decals layer off, behind the cameras: a probe of the light patches Use Min Z shows in
# the overlap (not delivered).
PROBE_AT = (0.0, -150.0)
DECAL_SECTION = "/Script/MetaRoadMeshBuild.RoadDecalToolProperties"


def build_overlap():
    scenes.new_stage()
    copies = []
    for strategy, at in zip(OVER_STRATEGIES, PAIR_AT):
        copy = bs.lay_copy(f"Overlap {strategy}", [
            ("low", [(-OVER_HALF_M, 0.0, 0.0), (OVER_HALF_M, 0.0, 0.0)], scenes.street()),
            ("high", [(0.0, -OVER_HALF_M, OVER_HEIGHT_M), (0.0, OVER_HALF_M, OVER_HEIGHT_M)], scenes.street()),
        ], at=at)
        bs.set_build(copy, bs.TRIANGULATION, overlapStrategy=strategy)
        copies.append(copy)
    probe = bs.lay_copy("Overlap Probe", [
        ("low", [(-OVER_HALF_M, 0.0, 0.0), (OVER_HALF_M, 0.0, 0.0)], scenes.street()),
        ("high", [(0.0, -OVER_HALF_M, OVER_HEIGHT_M), (0.0, OVER_HALF_M, OVER_HEIGHT_M)], scenes.street()),
    ], at=PROBE_AT)
    bs.set_build(probe, bs.TRIANGULATION, overlapStrategy="useMinZ")
    bs.set_build(probe, DECAL_SECTION, build=False)
    copies.append(probe)
    S["scene"] = bs.realize(copies, OUT_DIR, "overlap")


# -- Edge Profile: the cut end of a raised street, its driving surface sinking into a gutter at both curbs -------------
# Edge Profile lowers everything outside the driving surface by the full depth, the sidewalks too: the street stands
# this high, so they stay above the stage's ground.
GUTTER_HEIGHT_M = 0.6
GUTTER_HALF_M = 20.0
GUTTER_DEPTH_CM = 50.0      # the Cross Section key's Depth: the Details' slider top
GUTTER_TRIANGLE_CM = 50     # Triangle Size: the gutter's 150 cm falloff gets vertices to curve through
# The camera looks along the street at its west (cut) end, low, so the end's cross section faces it.
GUTTER_FOCUS_M = (-GUTTER_HALF_M + 4.0, 0.0, GUTTER_HEIGHT_M)
GUTTER_VIEW_M = 13.0
GUTTER_PITCH, GUTTER_YAW = -15.0, 0.0
GUTTER_SIDE_YAW = 25.0      # a second still from a little to the side, to compare


def build_gutter():
    scenes.new_stage()
    copy = bs.street("Gutter", (-GUTTER_HALF_M, 0.0, GUTTER_HEIGHT_M), (GUTTER_HALF_M, 0.0, GUTTER_HEIGHT_M))
    bs.set_build(copy, bs.TRIANGULATION, surfaceDensityMode="refined", triangleSize=GUTTER_TRIANGLE_CM,
                 edgeProfile=True)
    cross_section = {"keys": [{"s": 0, "value": {"profile": {"depth": GUTTER_DEPTH_CM}}}]}
    S["scene"] = bs.realize([copy], OUT_DIR, "gutter", edit=lambda document, ids: bs.road_attribute(
        document, [ids["Gutter/road"]], "CrossSection", cross_section))


# -- Smooth: a street climbing 12 % crosses a level one, both in one actor, Smooth off (left) and on (right) ------------
# Smooth works on the vertices inside a surface of several splines of one actor: Refined density gives it vertices;
# where the two streets overlap their heights are averaged, so the surface folds along the overlap's edges.
SMOOTH_HALF_M = 18.0
SMOOTH_RISE_M = 2.0         # the climbing street's rise from its centre to each end
SMOOTH_LEVEL_M = SMOOTH_RISE_M   # the level street's height: the crossing's
SMOOTH_TRIANGLE_CM = 100
SMOOTH_VIEW_M = 26.0
SMOOTH_PITCH, SMOOTH_YAW = -30.0, -40.0


def build_smooth():
    scenes.new_stage()
    copies = []
    for smooth, at in zip((False, True), PAIR_AT):
        copy = bs.lay_copy(f"Smooth {'On' if smooth else 'Off'}", [
            ("level", [(-SMOOTH_HALF_M, 0.0, SMOOTH_LEVEL_M), (SMOOTH_HALF_M, 0.0, SMOOTH_LEVEL_M)], scenes.street()),
            ("climbing", [(0.0, -SMOOTH_HALF_M, SMOOTH_LEVEL_M - SMOOTH_RISE_M),
                          (0.0, SMOOTH_HALF_M, SMOOTH_LEVEL_M + SMOOTH_RISE_M)], scenes.street()),
        ], at=at)
        bs.set_build(copy, bs.TRIANGULATION, surfaceDensityMode="refined", triangleSize=SMOOTH_TRIANGLE_CM,
                     smooth=smooth)
        copies.append(copy)
    S["scene"] = bs.realize(copies, OUT_DIR, "smooth")


# -- the Road Build Settings window: Details > Meta Road > Build Settings Edit... on a street's actor --------------------
DETAILS_TAB_ID = "LevelEditorSelectionDetails"
DETAILS = "Details"
EDIT_BUTTON = "Edit..."
BUILD_SETTINGS_WINDOW = "Road Build Settings"


def build_street():
    scenes.new_stage()
    copy = bs.street("Street", (-20.0, 0.0), (20.0, 0.0))
    S["scene"] = scenes.Scene(copy.actors, copy.roads)


r.run([
    r.window(),
    *bs.preview_still(S, "density", build_density, density_camera, wireframe=True),
    *pair_stills(("overlap_max", "overlap_min"), build_overlap, (0.0, 0.0, OVER_HEIGHT_M / 2.0), OVER_VIEW_M,
                 OVER_PITCH, OVER_YAW),
    r.camera(look_at(_moved((0.0, 0.0, OVER_HEIGHT_M / 2.0), PROBE_AT), OVER_VIEW_M, OVER_PITCH, OVER_YAW), settle=10),
    r.wait(bs.PREVIEW_FRAMES),
    r.still("probe_min_no_decals"),
    r.camera(look_at(_moved((0.0, 0.0, OVER_HEIGHT_M / 2.0), PAIR_AT[1]), OVER_VIEW_M, OVER_PITCH, OVER_YAW), settle=10),
    r.call(bs.visibility, bShowWireframe=True),
    r.wait(bs.PREVIEW_FRAMES),
    r.still("probe_min_wireframe"),
    r.call(bs.visibility, bShowWireframe=False),
    *bs.preview_still(S, "gutter", build_gutter, look_at(GUTTER_FOCUS_M, GUTTER_VIEW_M, GUTTER_PITCH, GUTTER_YAW)),
    r.camera(look_at(GUTTER_FOCUS_M, GUTTER_VIEW_M, GUTTER_PITCH, GUTTER_SIDE_YAW), settle=10),
    r.wait(bs.PREVIEW_FRAMES),
    r.still("gutter_side"),
    *pair_stills(("smooth_off", "smooth_on"), build_smooth, (0.0, 0.0, SMOOTH_LEVEL_M), SMOOTH_VIEW_M,
                 SMOOTH_PITCH, SMOOTH_YAW),
    r.call(build_street),
    *mr.enter(),
    r.open_tab(DETAILS_TAB_ID),
    *mr.select_actors(S),
    r.wait(20),
    r.check(r.text_visible(EDIT_BUTTON, DETAILS), f"no '{EDIT_BUTTON}' button in Details"),
    *bs.window_still("build_settings", BUILD_SETTINGS_WINDOW, r.Text(EDIT_BUTTON, tab=DETAILS)),
], out_dir=OUT_DIR, name=NAME, on_finish=[bs.restore_settings], deliver=[
    r.picture("build_settings", "img/bake/triangulation-build-settings.png", crop="dialog"),
    r.picture("density", "img/bake/triangulation-density-modes.png", crop="viewport"),
    r.side_by_side(["overlap_max", "overlap_min"], "img/bake/triangulation-overlap-strategy.png", crop="viewport"),
    r.picture("gutter", "img/bake/triangulation-edge-profile.png", crop="viewport"),
    r.side_by_side(["smooth_off", "smooth_on"], "img/bake/triangulation-smooth.png", crop="viewport"),
])
