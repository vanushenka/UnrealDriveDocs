"""Triangulation (baking/Triangulation.md): two Preview stills of an actor's Triangulation settings -- the three
Surface Density Modes in wireframe, and Use Max Z against Use Min Z where a street crosses over another.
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


# -- Overlap Strategy: a street crossing over another 1.5 m higher, Use Max Z (left) and Use Min Z (right) ---------------
OVER_HALF_M = 12.0
OVER_HEIGHT_M = 1.5         # above Overlap Blend Height (60 cm): the two surfaces are not averaged
# The copies stand along the camera's right, across the streets' diagonal: a square of 2 x 12 m reaches 17 m each way.
OVER_SPACING_M = 37.0


def build_overlap():
    scenes.new_stage()
    copies = []
    strategies = ("useMaxZ", "useMinZ")   # Overlap Strategy, as the document words it; left to right in the view
    for index, strategy in enumerate(strategies):
        copy = bs.lay_copy(f"Overlap {strategy}", [
            ("low", [(-OVER_HALF_M, 0.0, 0.0), (OVER_HALF_M, 0.0, 0.0)], scenes.street()),
            ("high", [(0.0, -OVER_HALF_M, OVER_HEIGHT_M), (0.0, OVER_HALF_M, OVER_HEIGHT_M)], scenes.street()),
        ], at=bs.beside(index, len(strategies), OVER_SPACING_M))
        bs.set_build(copy, bs.TRIANGULATION, overlapStrategy=strategy)
        copies.append(copy)
    S["scene"] = bs.realize(copies, OUT_DIR, "overlap")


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
    *bs.preview_still(S, "overlap", build_overlap, cameras.three_quarter_of(S, margin=1.0)),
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
    r.picture("overlap", "img/bake/triangulation-overlap-strategy.png", crop="viewport"),
])
