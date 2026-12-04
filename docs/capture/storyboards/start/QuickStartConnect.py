"""The pictures of getting-started/QuickStartConnect.md (shot list: docs/capture/shots/start/QuickStartConnect.json).

The road of Quick Start: Your First Road drawn again, a second road drawn by clicks a few metres past its end, then the
two ends joined and a third road brought onto the first road's side as a T. The join and the T are made through the
Blueprint library, as the drags of the page would make them: a drag of the move gizmo under the top camera cannot be
played yet, so the two videos of the drags are not taken here. The Junction tool over the T is opened by Change Arms...
on its card. Top camera, schematic view; the result from three-quarter view in the Preview view.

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
import docs_capture.callouts
import quick_start_scenes
for module in (docs_capture.ue, docs_capture.runner, docs_capture.scenes, docs_capture.cameras, docs_capture.metaroad,
               docs_capture.callouts, quick_start_scenes):
    importlib.reload(module)   # Several boards run in one editor: each reloads the library.
from docs_capture import callouts as co
from docs_capture import metaroad as mr
from docs_capture import runner as r
import quick_start_scenes as qs

NAME = "QuickStartConnect"
OUT_DIR = r.default_out_dir(os.path.join(CAPTURE_ROOT, "out", NAME))
FIRST, SECOND, THIRD = "road 1", "road 2", "road 3"

P = mr.PANEL_TAB

B = qs.Board()

r.run([
    r.window(),
    B.stage(),
    *mr.enter(),
    *mr.view(mr.VIEW_SCHEMATIC),
    B.top(qs.TOP_THREE_ROADS),
    # The road of the first quick start.
    *B.draw(FIRST, qs.ROAD_1),
    # Step 1: a second road from a few metres past its end, Create New Actor; step 2 opens Edit > Spline on it.
    *B.draw(SECOND, qs.ROAD_2),
    *mr.open_tile(qs.EDIT_PALETTE, qs.SPLINE_TILE),
    *B.fresh(),
    qs.park(),
    qs.wait_seconds(qs.TOAST_SECONDS),
    r.still("second-road"),
    # Steps 2-3: the second road's end joined to the first road's end.
    *B.join_ends(SECOND, False, FIRST, True),
    # Steps 4-6: a third road towards the first road's side, landed on it as a T.
    *B.draw(THIRD, qs.ROAD_3),
    *B.land_t(THIRD, FIRST),
    # Step 7: the Junction tool over the T, Accept and Cancel at the bottom of the viewport.
    *B.select_junction(FIRST),
    *B.open_junction_tool(),
    B.top(qs.TOP_T),
    *B.fresh(),
    qs.park(),
    qs.wait_seconds(qs.TOAST_SECONDS),
    r.still("accept"),
    co.mark("accept", co.Callout(r.Text(qs.ACCEPT), side="above", box=True)),
    *B.accept(),
    # Steps 8-9: every MetaRoad actor selected, Preview, the selection's outline off.
    *B.result_view(),
    B.three_quarter(),
    *B.fresh(),
    qs.park(),
    qs.wait_seconds(qs.TOAST_SECONDS),
    r.still("result"),
    r.selection_outline(True),
    *mr.view(mr.VIEW_SCHEMATIC),
], out_dir=OUT_DIR, name=NAME, deliver=[
    r.picture("second-road", "img/start/quick-start-connect-second-road.png"),
    r.picture("accept", "img/start/quick-start-connect-accept.png"),
    r.picture("result", "img/start/quick-start-connect-result.png", crop="viewport"),
])
