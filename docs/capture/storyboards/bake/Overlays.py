"""Overlays and Surface Mode (baking/Overlays.md): a Preview still from above, in wireframe, of two streets side by
side, each with a crosswalk across its driving lanes: Surface Mode Surface on the west one (its stripes cut the lane
edges), Overlay on the east one (the lane edges run whole under the stripes).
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
import unreal
from docs_capture import cameras, scenes
from docs_capture import runner as r
import bake_scenes as bs

NAME = "Overlays"
OUT_DIR = r.default_out_dir(os.path.join(CAPTURE_ROOT, "out", NAME))
S = {"scene": None}
STREET_HALF_M = 20.0        # streets run north-south past the view's top and bottom edges
STREET_SPACING_M = 14.0     # a 3 m gap between the two 11 m streets
CROSSWALK_HALF_M = 3.5      # across the two driving lanes, curb to curb
MODES = ("SURFACE", "OVERLAY")   # Surface Mode of each crosswalk, west to east


def camera():
    span_m = STREET_SPACING_M + bs.STREET_WIDTH_M
    return cameras.top(bs.world_point((0.0, 0.0)), span_m * bs.CM)


def build():
    scenes.new_stage()
    copies = []
    for index, mode in enumerate(MODES):
        east = STREET_SPACING_M * (index - 0.5)
        copy = bs.street(f"Crosswalk {mode.title()}", (east, -STREET_HALF_M), (east, STREET_HALF_M))
        bs.crosswalk(copy.actors[0], (east - CROSSWALK_HALF_M, 0.0), (east + CROSSWALK_HALF_M, 0.0),
                     getattr(unreal.RoadSurfaceMode, mode))
        copies.append(copy)
    bs.rebuild()
    S["scene"] = scenes.Scene([a for c in copies for a in c.actors],
                              {f"{c.label}/{n}": road for c in copies for n, road in c.roads.items()})


r.run([
    r.window(),
    *bs.preview_still(S, "surface_modes", build, camera, wireframe=True),
], out_dir=OUT_DIR, name=NAME, on_finish=[bs.restore_settings], deliver=[
    r.picture("surface_modes", "img/bake/overlays-surface-modes.png", crop="viewport"),
])
