"""The pictures of concepts/Workflow.md (shot list: docs/capture/shots/concepts/Workflow.json).

The scene is the demo T-junction (scenes.t_junction): a main street with sidewalks and a side street from the south
landed on it.

  img/concepts/workflow-schematic.png   the T from the top camera in Schematic, nothing selected
  img/concepts/workflow-preview.png     the T from the three-quarter camera in Preview, the road actors selected (Preview
                                        builds the mesh of the selected actors)

Run through capture.py (docs/capture/README.md); output: DOCS_CAPTURE_OUT, else docs/capture/out/<name>.
"""

import importlib
import os
import sys

import unreal

CAPTURE_ROOT = os.environ.get("DOCS_CAPTURE_ROOT") or os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(CAPTURE_ROOT, "py"))

import docs_capture.ue
import docs_capture.runner
import docs_capture.scenes
import docs_capture.cameras
import docs_capture.metaroad
for module in (docs_capture.ue, docs_capture.runner, docs_capture.scenes, docs_capture.cameras, docs_capture.metaroad):
    importlib.reload(module)   # Several boards run in one editor: each reloads the library.
from docs_capture import cameras, scenes
from docs_capture import metaroad as mr
from docs_capture import runner as r

NAME = "Workflow"
OUT_DIR = r.default_out_dir(os.path.join(CAPTURE_ROOT, "out", NAME))
CM = 100.0

# Top: the junction and the side road's first 25 m, a 3.5 m lane about 55 px wide.
TOP_CENTRE = unreal.Vector(0.0, 10.0 * CM, 0.0)
TOP_WIDTH_CM = 42.0 * CM
# Three-quarter: looking at the junction across the side road.
THREE_QUARTER_CENTRE = unreal.Vector(0.0, 6.0 * CM, 0.0)
THREE_QUARTER_WIDTH_CM = 34.0 * CM
PREVIEW_BUILD_FRAMES = 90

S = {"scene": None}


def build():
    scenes.new_stage()
    S["scene"] = scenes.t_junction()


def deselect():
    unreal.get_editor_subsystem(unreal.EditorActorSubsystem).set_selected_level_actors([])


r.run([
    r.window(),
    r.call(build),
    *mr.enter(),
    r.call(deselect),
    *mr.view(mr.VIEW_SCHEMATIC),
    r.camera(*cameras.top(TOP_CENTRE, TOP_WIDTH_CM), settle=10),
    r.still("schematic"),
    r.camera(*cameras.three_quarter(THREE_QUARTER_CENTRE, THREE_QUARTER_WIDTH_CM), settle=10),
    *mr.result_view(S),
    r.wait(PREVIEW_BUILD_FRAMES),
    r.still("preview"),
    r.selection_outline(True),
], out_dir=OUT_DIR, name=NAME, deliver=[
    r.picture("schematic", "img/concepts/workflow-schematic.png", crop="viewport"),
    r.picture("preview", "img/concepts/workflow-preview.png", crop="viewport"),
])
