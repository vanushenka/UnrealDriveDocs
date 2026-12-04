"""The pictures of getting-started/QuickStartJunction.md (shot list: docs/capture/shots/start/QuickStartJunction.json).

The T of Quick Start: Connect Roads made again (three roads drawn by clicks, the join and the T through the Blueprint
library), then the page's edits in its order. The first road is clicked, Edit > Junction opened and the T picked by its
row in the Junction List, as a person does it; the lane arrow clicked and Left unticked in its menu (recorded). The
edits whose controls are not played here -- the Stop sign (a picture with no label to find it by), a typed Stub
Length, a typed Own Corner Kerb -- are made through the library before the picture of their state: Stop, Stub Length
300 cm, Own corners of 1000 cm; Change Arms... then opens the Junction tool, whose panel reads the corners off the
junction. Top camera on the T, schematic view; the result from three-quarter view in the Preview view.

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

NAME = "QuickStartJunction"
OUT_DIR = r.default_out_dir(os.path.join(CAPTURE_ROOT, "out", NAME))
FIRST, SECOND, THIRD = "road 1", "road 2", "road 3"

P = mr.PANEL_TAB
# The list's title spans the panel's width with its words at the left: its disc goes in the middle of the row, on the
# empty part after the words (a disc to the left or the right of the row falls outside the panel).
TITLE_DISC_OFFSET = (0.0, 0.0)
# Where the selected T's orange outline (its slanted side) and the side road's lane arrow stand in the viewport, as
# fractions of it, under the top camera on the T (measured on the still).
OUTLINE_AT = (0.397, 0.607)
ARROW_AT = (0.52, 0.721)
# The signs of the Traffic Control row end this far in from the panel's right edge (window pixels).
SIGNS_END_INSET = 28.0
STUB_LENGTH = "Stub Length (cm)"
# The lane arrow's menu: its section's title and the box of the left turn.
TRAFFIC_DIRECTION = "Traffic Direction"
LEFT = "Left"
MENU_FRAMES = 8

B = qs.Board()


def signs_end(rn):
    """The right end of the Traffic Control row's signs: its name's height, near the panel's right edge."""
    x, _, w, _ = rn.ed.tab_rect(P)
    _, ty, _, th = rn.ed.find_text("Traffic Control", P, 0)
    return (x + w - SIGNS_END_INSET, ty + th / 2.0)

r.run([
    r.window(),
    B.stage(),
    *mr.enter(),
    *mr.view(mr.VIEW_SCHEMATIC),
    # The T of Quick Start: Connect Roads.
    B.top(qs.TOP_THREE_ROADS),
    *B.draw(FIRST, qs.ROAD_1),
    *B.draw(SECOND, qs.ROAD_2),
    *B.join_ends(SECOND, False, FIRST, True),
    *B.draw(THIRD, qs.ROAD_3),
    *B.land_t(THIRD, FIRST),
    *B.deselect(),
    B.top(qs.TOP_T),
    *B.fresh(),
    # Steps 1-3: the first road clicked, Edit > Junction (its list), the T picked in the Junction List.
    *B.select_junction(FIRST, before=[
        qs.park(),
        qs.wait_seconds(qs.TOAST_SECONDS),
        r.still("list"),
        co.mark("list",
                co.Callout(r.Text("Select", tab=P), side="above", box=True),
                co.Callout(qs.LateText(lambda: B.list_title(FIRST), tab=P), offset=TITLE_DISC_OFFSET, box=True),
                co.Callout(qs.LateText(B.row_label, tab=P), side="right", box=True)),
    ]),
    qs.park(),
    qs.wait_seconds(qs.TOAST_SECONDS),
    r.still("selected"),
    co.mark("selected",
            co.Callout(r.ViewportFrac(*OUTLINE_AT), side="left"),
            co.Callout(r.ViewportFrac(*ARROW_AT), side="right"),
            co.Callout(co.Around(qs.LateText(B.row_label, tab=P), r.Text("Dissolve", tab=P),
                                 r.Text("Technical Details", tab=P)), side="right", box=True)),
    # Step 4: the third road's lane arrow clicked, Left unticked in its menu, a click outside closes it (recorded). Nothing
    # is moved: the selected road's move gizmo stays out of the recording.
    r.gizmo(False),
    r.record("arrow", "window"),
    r.wait(10),
    r.click(r.ViewportFrac(*ARROW_AT)),
    r.wait(MENU_FRAMES),
    r.check(r.text_visible(TRAFFIC_DIRECTION), "the lane arrow's menu did not open"),
    r.click(r.Text(LEFT), frames=16),
    r.wait(30),
    # A played click outside the menu leaves it open; Esc, the menu's own key, closes it.
    r.tap("Escape"),
    r.wait(20),
    r.check(lambda: not r.text_visible(TRAFFIC_DIRECTION)(), "the lane arrow's menu stayed open"),
    qs.park(),
    r.wait(10),
    r.stop(),
    r.gizmo(True),
    r.check(B.authored, "unticking Left wrote nothing on the T"),
    # The arrow's click may leave the T's whole actor selected, which draws its other roads in the dark checker of a
    # selected actor: the T picked again by its row, as in the picture of the selected T.
    *B.select_junction(FIRST),
    # Step 5: Stop.
    *B.control_stop(),
    r.check(r.text_visible("Stop", P), "the card does not read Stop"),
    *B.fresh(),
    qs.park(),
    qs.wait_seconds(qs.TOAST_SECONDS),
    r.still("control"),
    co.mark("control", co.Callout(co.Around(r.Text("Traffic Control", tab=P), r.Text("Stop", tab=P), signs_end),
                                  side="above", box=True)),
    # Step 6: Stub Length (cm) 300, the Shape Options group open; the camera close on the side road's mouth, where the
    # shorter stub between the arm's seam and the inside shows (the through road has no stub).
    *B.stub_length(),
    *B.fresh(),
    B.top(qs.TOP_MOUTH),
    # The group opened once: a card rebuilt keeps it as it was.
    r.when(lambda: not r.text_visible(STUB_LENGTH, P)(), r.click(r.Text(qs.SHAPE_OPTIONS, tab=P))),
    r.wait(qs.SETTLE_FRAMES),
    r.check(r.text_visible(STUB_LENGTH, P), "Shape Options did not open"),
    qs.park(),
    qs.wait_seconds(qs.TOAST_SECONDS),
    r.still("stubs"),
    co.mark("stubs", co.Callout(r.Text(STUB_LENGTH, tab=P), side="right", box=True)),
    # Steps 7-9: Own corners of 1000 cm, Change Arms...: the Junction tool on the T.
    B.top(qs.TOP_T),
    *B.own_corners(),
    *B.open_junction_tool(),
    *B.fresh(),
    qs.park(),
    qs.wait_seconds(qs.TOAST_SECONDS),
    r.still("corners"),
    co.mark("corners",
            co.Callout(r.Text("Corners", tab=P), side="right", box=True),
            co.Callout(r.Text("Own Corner Kerb (cm)", tab=P), side="right", box=True)),
    # Step 10 and the result: the T let go of first (no cut lines across its seams).
    *B.accept(),
    *B.let_go(qs.ROAD_1_LANE, qs.GROUND_T),
    *B.result_view(),
    # Close on the side road's mouth: the wider corners fill the frame.
    B.three_quarter_at(qs.THREE_QUARTER_MOUTH),
    *B.fresh(),
    qs.park(),
    qs.wait_seconds(qs.TOAST_SECONDS),
    r.still("result"),
    r.selection_outline(True),
    *mr.view(mr.VIEW_SCHEMATIC),
], out_dir=OUT_DIR, name=NAME, deliver=[
    r.picture("list", "img/start/quick-start-junction-list.png", crop="panel"),
    r.picture("selected", "img/start/quick-start-junction-selected.png"),
    r.video("arrow", "img/start/quick-start-junction-arrow.mp4"),
    r.picture("control", "img/start/quick-start-junction-control.png", crop="panel"),
    r.picture("stubs", "img/start/quick-start-junction-stubs.png"),
    r.picture("corners", "img/start/quick-start-junction-corners.png"),
    r.picture("result", "img/start/quick-start-junction-result.png", crop="viewport"),
])
