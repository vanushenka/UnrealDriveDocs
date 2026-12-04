"""Decals (baking/Decals.md): a Preview still of a crossing with the decal layer on -- the Driving zone type's decal
material, the plugin's tire track, set on the actor's Override Materials -- at the three-quarter camera.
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
# The junction and the near half of its arms fill the view.
DECAL_VIEW_MARGIN = 0.7


def build():
    scenes.new_stage()
    copy = bs.crossing("Decals")
    bs.set_build(copy, bs.TRIANGULATION, overrideMaterials=bs.zone_materials([bs.ZONE_DRIVING], decal=TIRE_TRACK))
    S["scene"] = bs.realize([copy], OUT_DIR, "decals")


r.run([
    r.window(),
    *bs.preview_still(S, "decals", build, cameras.three_quarter_of(S, margin=DECAL_VIEW_MARGIN)),
], out_dir=OUT_DIR, name=NAME, on_finish=[bs.restore_settings], deliver=[
    r.picture("decals", "img/bake/decals-junction.png", crop="viewport"),
])
