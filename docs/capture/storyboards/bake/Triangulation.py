"""Triangulation (baking/Triangulation.md): Preview stills of an actor's Triangulation settings -- the three Surface
Density Modes in wireframe; Use Max Z against Use Min Z where a street crosses over another (side by side); Edge
Profile, the cut end of a street whose driving surface sinks into a gutter at both curbs; Error Tolerance 5 cm against
1 cm on a bend, from above in wireframe; Overlap Radius 0 against 1000 cm where a street crosses over another (side by
side).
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


look_at = bs.look_at


def pair_stills(names, build, center_m, width_m, pitch, yaw):
    """Two Preview stills of one scene, each of the copy standing at PAIR_AT[i], the camera the same about it."""
    steps = bs.preview_still(S, names[0], build, look_at(_moved(center_m, PAIR_AT[0]), width_m, pitch, yaw))
    steps += [r.camera(look_at(_moved(center_m, PAIR_AT[1]), width_m, pitch, yaw), settle=10),
              r.wait(bs.PREVIEW_FRAMES), r.still(names[1])]
    return steps


def _moved(point, at):
    return (point[0] + at[0], point[1] + at[1]) + tuple(point[2:])


# -- Overlap Strategy: a street crossing over another 1.5 m higher, Use Max Z (left) and Use Min Z (right) ---------------
# Both stand raised: inside the overlap Use Min Z's surface comes out a few centimetres under the lower street's own
# height, and the stage's ground, 2 cm under a street at zero, would show through it in patches.
OVER_BASE_M = 1.0
OVER_HALF_M = 20.0
OVER_HEIGHT_M = 1.5         # above Overlap Blend Height (60 cm): the two surfaces are not averaged
OVER_STRATEGIES = ("useMaxZ", "useMinZ")   # Overlap Strategy, as the document words it; left to right in the picture
OVER_VIEW_M = 24.0          # the crossing and the ramps either side of it
# Looking along the upper street, so the lower one crosses the view side on and each street's slope shows against the
# ground and its shadow; as low as the stage allows (the viewport sees 32 degrees above its axis and the stage has no
# sky above the horizon).
OVER_PITCH, OVER_YAW = -34.0, -70.0


def overlap_builder(name, settings):
    """A build step: two copies of the crossing, at PAIR_AT left to right, each taking one dict of `settings` (the
    Triangulation section's fields)."""
    def build():
        scenes.new_stage()
        copies = []
        for index, (fields, at) in enumerate(zip(settings, PAIR_AT)):
            copy = bs.lay_copy(f"{name} {index}", [
                ("low", [(-OVER_HALF_M, 0.0, OVER_BASE_M), (OVER_HALF_M, 0.0, OVER_BASE_M)], scenes.street()),
                ("high", [(0.0, -OVER_HALF_M, OVER_BASE_M + OVER_HEIGHT_M),
                          (0.0, OVER_HALF_M, OVER_BASE_M + OVER_HEIGHT_M)], scenes.street()),
            ], at=at)
            bs.set_build(copy, bs.TRIANGULATION, **fields)
            copies.append(copy)
        S["scene"] = bs.realize(copies, OUT_DIR, name)
    return build


build_overlap = overlap_builder("overlap", [{"overlapStrategy": strategy} for strategy in OVER_STRATEGIES])
# Overlap Radius: Use Max Z on both, a step at 0 (left), a long ramp at 1000 cm (right). The ramp needs vertices inside
# the lower street to climb through: Surface Density Mode Refined (Delaunay).
OVER_RADII_CM = (0, 1000)
OVER_RADIUS_TRIANGLE_CM = 50   # small triangles: the step at 0 stands nearly upright
build_overlap_radius = overlap_builder("overlap_radius", [{"overlapStrategy": "useMaxZ", "overlapRadius": radius,
                                                           "surfaceDensityMode": "refined",
                                                           "triangleSize": OVER_RADIUS_TRIANGLE_CM}
                                                          for radius in OVER_RADII_CM])


# -- Error Tolerance: one bend, two copies side by side, 5 cm (left) and 1 cm (right), Surface Density Mode None ----------
BEND_RADIUS_M = 20.0
BEND_LEAD_M = 12.0          # a straight run into and out of the bend
BEND_STEPS = 4              # points along the quarter circle, a smooth curve through them
TOLERANCES_CM = (5.0, 1.0)
BEND_SPACING_M = 52.0       # between the copies, east-west: the bends (14 m wide) never touch
# The top camera frames the copies' reference lines at this share of their width: the streets' own width then fills
# about 85 % of the view.
BEND_MARGIN = 0.74
BEND_HALF_WIDTH_M = 7.0     # two lanes each way



def bend_points():
    """A street heading east that turns north on a quarter circle of BEND_RADIUS_M (east, north metres)."""
    arc = [(BEND_RADIUS_M * math.sin(math.radians(90.0 * k / BEND_STEPS)),
            BEND_RADIUS_M * (1.0 - math.cos(math.radians(90.0 * k / BEND_STEPS)))) for k in range(BEND_STEPS + 1)]
    return [(-BEND_LEAD_M, 0.0)] + arc + [(BEND_RADIUS_M, BEND_RADIUS_M + BEND_LEAD_M)]


def tolerance_camera():
    """The top camera over both bends, centred on the streets' extent: a bend's street reaches half its width past its
    reference line east of the bend and south of the lead-in."""
    centre, width, _ = S["scene"].bounds()
    shift = bs.world_point((BEND_HALF_WIDTH_M / 2.0, -BEND_HALF_WIDTH_M / 2.0))
    return cameras.top(unreal.Vector(centre.x + shift.x, centre.y + shift.y, centre.z), width * BEND_MARGIN)


def build_tolerance():
    scenes.new_stage()
    copies = []
    middle = (BEND_RADIUS_M - BEND_LEAD_M) / 2.0
    for index, tolerance in enumerate(TOLERANCES_CM):
        at = (BEND_SPACING_M * (index - 0.5) - middle, -(BEND_RADIUS_M + BEND_LEAD_M) / 2.0)
        copy = bs.lay_copy(f"Tolerance {index}", [("road", bend_points(), scenes.street(lanes_each_way=2,
                                                                                         sidewalk=False))],
                           at=at, point_type=unreal.RoadSplinePointType.CURVE)
        bs.set_build(copy, bs.TRIANGULATION, errorTolerance=tolerance)
        copies.append(copy)
    S["scene"] = bs.realize(copies, OUT_DIR, "tolerance")


# -- Edge Profile: the cut end of a raised street, its driving surface sinking into a gutter at both curbs -------------
# Edge Profile lowers everything outside the driving surface by the full depth, the sidewalks too: the street stands
# this high, so they stay above the stage's ground.
GUTTER_HEIGHT_M = 0.6
GUTTER_HALF_M = 20.0
GUTTER_DEPTH_CM = 50.0      # the Cross Section key's Depth: the Details' slider top
GUTTER_TRIANGLE_CM = 50     # Triangle Size: the gutter's 150 cm falloff gets vertices to curve through
# The camera looks along the street at its west (cut) end, low, so the end's cross section faces it; the focus a few
# metres in from the end puts the cut edge in the lower part of the frame and the street fills about 70 % of its width.
GUTTER_FOCUS_M = (-GUTTER_HALF_M + 4.0, 0.0, GUTTER_HEIGHT_M)
GUTTER_VIEW_M = 10.0
GUTTER_PITCH, GUTTER_YAW = -33.0, 0.0     # the horizon above the frame


def build_gutter():
    scenes.new_stage()
    copy = bs.street("Gutter", (-GUTTER_HALF_M, 0.0, GUTTER_HEIGHT_M), (GUTTER_HALF_M, 0.0, GUTTER_HEIGHT_M))
    bs.set_build(copy, bs.TRIANGULATION, surfaceDensityMode="refined", triangleSize=GUTTER_TRIANGLE_CM,
                 edgeProfile=True)
    cross_section = {"keys": [{"s": 0, "value": {"profile": {"depth": GUTTER_DEPTH_CM}}}]}
    S["scene"] = bs.realize([copy], OUT_DIR, "gutter", edit=lambda document, ids: bs.road_attribute(
        document, [ids["Gutter/road"]], "CrossSection", cross_section))


# -- the Road Build Settings window: Details > Meta Road > Build Settings Edit... on a street's actor --------------------
DETAILS_TAB_ID = "LevelEditorSelectionDetails"
DETAILS = "Details"
EDIT_BUTTON = "Edit..."
BUILD_SETTINGS_WINDOW = "Road Build Settings"


# The window opens 420 px wide, too narrow for its longest names: the splitter between the name and the value column is
# dragged right first (the window's own details view keeps no column width, so nothing outlives the window). The
# splitter is found from a row's name: it stands this far right of the name's left edge (window pixels).
SPLITTER_ROW = "Vertex Snap Tolerance"
SPLITTER_FROM_LABEL_PX = 124.0
NAME_COLUMN_WIDER_PX = 72.0
# Where the row's name stood in the window as it opened before (window pixels): used only if the text is not found.
SPLITTER_ROW_FALLBACK = (573.0, 402.0, 125.0, 14.0)


def name_column_splitter(wider):
    def at(rn):
        found = rn.ed.find_text(SPLITTER_ROW)
        if found is None:
            unreal.log_warning(f"[docs_capture] '{SPLITTER_ROW}' not found in the window: its last known place used")
            found = SPLITTER_ROW_FALLBACK
        x, y, _, height = found
        return (x + SPLITTER_FROM_LABEL_PX + (NAME_COLUMN_WIDER_PX if wider else 0.0), y + height / 2.0)
    return at


def build_street():
    scenes.new_stage()
    copy = bs.street("Street", (-20.0, 0.0), (20.0, 0.0))
    S["scene"] = scenes.Scene(copy.actors, copy.roads)


r.run([
    r.window(),
    *bs.preview_still(S, "tolerance", build_tolerance, tolerance_camera, wireframe=True),
    *pair_stills(("radius_step", "radius_ramp"), build_overlap_radius, (0.0, 0.0, OVER_BASE_M + OVER_HEIGHT_M / 2.0),
                 OVER_VIEW_M, OVER_PITCH, OVER_YAW),
    *bs.preview_still(S, "density", build_density, density_camera, wireframe=True),
    *pair_stills(("overlap_max", "overlap_min"), build_overlap, (0.0, 0.0, OVER_BASE_M + OVER_HEIGHT_M / 2.0),
                 OVER_VIEW_M, OVER_PITCH, OVER_YAW),
    *bs.preview_still(S, "gutter", build_gutter, look_at(GUTTER_FOCUS_M, GUTTER_VIEW_M, GUTTER_PITCH, GUTTER_YAW)),
    r.call(build_street),
    *mr.enter(),
    r.open_tab(DETAILS_TAB_ID),
    *mr.select_actors(S),
    r.wait(20),
    r.check(r.text_visible(EDIT_BUTTON, DETAILS), f"no '{EDIT_BUTTON}' button in Details"),
    *bs.window_still("build_settings", BUILD_SETTINGS_WINDOW, r.Text(EDIT_BUTTON, tab=DETAILS), before=[
        r.drag(name_column_splitter(False), name_column_splitter(True), frames=15),
        r.jump(r.ViewportFrac(0.05, 0.95)),
        r.wait(10),
    ]),
], out_dir=OUT_DIR, name=NAME, on_finish=[bs.restore_settings], deliver=[
    r.picture("build_settings", "img/bake/triangulation-build-settings.png", crop="dialog"),
    r.picture("density", "img/bake/triangulation-density-modes.png", crop="viewport"),
    r.side_by_side(["overlap_max", "overlap_min"], "img/bake/triangulation-overlap-strategy.png", crop="viewport"),
    r.picture("gutter", "img/bake/triangulation-edge-profile.png", crop="viewport"),
    r.picture("tolerance", "img/bake/triangulation-error-tolerance.png", crop="viewport"),
    r.side_by_side(["radius_step", "radius_ramp"], "img/bake/triangulation-overlap-radius.png", crop="viewport"),
])
