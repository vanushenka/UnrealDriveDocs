"""An example of stills and screenshots: the built T-junction of model/t-junction.mrn seen from the top camera, a
viewport still in each view, and the mode panel with Edit > Junction open.

Pictures (from the shot lists of editor/MetaRoadEditorMode and start/QuickStartJunction):
  img/editor/editor-mode-schematic.png     viewport still, Schematic
  img/editor/editor-mode-preview.png       viewport still, Preview
  img/start/quick-start-junction-list.png  panel screenshot, Edit > Junction

Run through capture.py (docs/capture/README.md); output: DOCS_CAPTURE_OUT, else docs/capture/out/<name>.
"""

import importlib
import os
import sys

CAPTURE_ROOT = os.environ.get("DOCS_CAPTURE_ROOT") or os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(CAPTURE_ROOT, "py"))

import docs_capture.ue
import docs_capture.runner
import docs_capture.scenes
import docs_capture.cameras
import docs_capture.metaroad
for module in (docs_capture.ue, docs_capture.runner, docs_capture.scenes, docs_capture.cameras, docs_capture.metaroad):
    importlib.reload(module)   # Re-running in the same editor picks up edits.
from docs_capture import cameras, scenes
from docs_capture import metaroad as mr
from docs_capture import runner as r

NAME = "TJunctionStills"
OUT_DIR = r.default_out_dir(os.path.join(CAPTURE_ROOT, "out", NAME))

S = {"scene": None}


def build():
    scenes.new_stage()
    S["scene"] = scene = scenes.t_junction()
    # The model names its roads by document ids; the longest is an arm of the main road, which the side road joins.
    scene.roads["main"] = max(scene.roads.values(), key=lambda spline: spline.get_spline_length())


r.run([
    r.window(),
    r.call(build),
    *mr.enter(),
    r.camera(cameras.top_of(S, margin=1.2), settle=10),
    *mr.select_actors(S),
    *mr.view(mr.VIEW_SCHEMATIC),
    r.still("schematic"),
    *mr.view(mr.VIEW_PREVIEW),
    r.still("preview"),
    *mr.view(mr.VIEW_SCHEMATIC),
    *mr.select_road(S, "main"),
    *mr.open_tile(mr.EDIT_PALETTE, mr.JUNCTION_TILE),
    r.still("junction_list"),
], out_dir=OUT_DIR, name=NAME, deliver=[
    r.picture("schematic", "img/editor/editor-mode-schematic.png", crop="viewport"),
    r.picture("preview", "img/editor/editor-mode-preview.png", crop="viewport"),
    r.picture("junction_list", "img/start/quick-start-junction-list.png", crop="panel"),
])
