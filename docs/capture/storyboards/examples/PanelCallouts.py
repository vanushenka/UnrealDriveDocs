"""An example of callouts: the mode panel with Edit > Junction open and three numbered controls -- the palette row and
the view switch, each in a box with its disc on the left, and the Find Junctions button with its disc above (its icon
is on the left of its label and a help button close on the right).

Picture: img/_examples/panel-callouts.png, a panel screenshot. It belongs to no page: look at it, do not publish it.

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
import docs_capture.callouts
for module in (docs_capture.ue, docs_capture.runner, docs_capture.scenes, docs_capture.cameras, docs_capture.metaroad,
               docs_capture.callouts):
    importlib.reload(module)   # Re-running in the same editor picks up edits.
from docs_capture import callouts as co
from docs_capture import cameras, scenes
from docs_capture import metaroad as mr
from docs_capture import runner as r

NAME = "PanelCallouts"
OUT_DIR = r.default_out_dir(os.path.join(CAPTURE_ROOT, "out", NAME))
P = mr.PANEL_TAB

S = {"scene": None}


def build():
    scenes.new_stage()
    S["scene"] = scenes.t_junction()


r.run([
    r.window(),
    r.call(build),
    *mr.enter(),
    r.camera(cameras.top_of(S, margin=1.2), settle=10),
    *mr.select_actors(S),
    *mr.view(mr.VIEW_SCHEMATIC),
    *mr.open_tile(mr.EDIT_PALETTE, mr.JUNCTION_TILE),
    r.jump(r.ViewportFrac(0.9, 0.9)),   # The pointer off the panel: no tooltip, no hover highlight.
    r.wait(10),
    r.still("panel"),
    co.mark("panel",
            co.Callout(co.Around(r.Text("Create", tab=P), r.Text("Misc", tab=P)), box=True),
            co.Callout(co.Around(r.Text(mr.VIEW_SCHEMATIC, tab=P), r.Text(mr.VIEW_PREVIEW, tab=P)), box=True),
            co.Callout(r.Text("Find Junctions", tab=P), side="above")),
], out_dir=OUT_DIR, name=NAME, deliver=[
    r.picture("panel", "img/_examples/panel-callouts.png", crop="panel"),
])
