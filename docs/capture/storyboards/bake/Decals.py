"""Decals (baking/Decals.md): two Preview stills of the centre of a crossing joined side by side, the Decals layer off
(its Build unticked) and on -- the Driving zone type's decal material, the plugin's tire track, set on the actor's
Override Materials: the asphalt has dark streaks of its own, the pair tells the tracks from them.
Each is a copy of its own, framed the same way.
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
from docs_capture import runner as r
import bake_scenes as bs

NAME = "Decals"
OUT_DIR = r.default_out_dir(os.path.join(CAPTURE_ROOT, "out", NAME))
S = {"scene": None}
TIRE_TRACK = "/MetaRoad/MetaRoad/Materials/MI_TireTrack"
# The copies stand this far apart across the three-quarter camera's view: a still of one shows nothing of the other.
SPACING_M = 150.0
COPIES = (("No Decals", bs.beside(0, 2, SPACING_M), None), ("Decals", bs.beside(1, 2, SPACING_M), TIRE_TRACK))
# The junction's centre and the start of its arms fill the view.
VIEW_M = 22.0


def camera_at(at):
    def framing():
        return cameras.three_quarter(bs.world_point((0.0, 0.0), at), VIEW_M * bs.CM)
    return framing


def build():
    scenes.new_stage()
    copies = []
    for label, at, decal in COPIES:
        copy = bs.crossing(label, at=at)
        if decal is None:
            bs.set_build(copy, bs.DECALS, build=False)
        else:
            bs.set_build(copy, bs.TRIANGULATION, overrideMaterials=bs.zone_materials([bs.ZONE_DRIVING], decal=decal))
        copies.append(copy)
    S["scene"] = bs.realize(copies, OUT_DIR, "decals")


r.run([
    r.window(),
    *bs.preview_still(S, "decals_off", build, camera_at(COPIES[0][1])),
    r.camera(camera_at(COPIES[1][1]), settle=10),
    r.wait(bs.PREVIEW_FRAMES),
    r.still("decals_on"),
], out_dir=OUT_DIR, name=NAME, on_finish=[bs.restore_settings], deliver=[
    r.side_by_side(["decals_off", "decals_on"], "img/bake/decals-junction.png", crop="viewport"),
])
