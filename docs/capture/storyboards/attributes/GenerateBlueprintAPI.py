"""The pictures of attributes/GenerateBlueprintAPI.md (shot list: docs/capture/shots/attributes/GenerateBlueprintAPI.json).

A Generate profile made for the picture and never saved (a Blueprint whose parent is RoadLaneAttributeGenerateDescriptor)
with its GenerateAsset overridden: Calc Slice Transform At Spline Offset of the segment, then Set Relative Transform on
Add Generated Component (a Static Mesh Component on the Target Actor). Its editor opened on that graph, the whole
graph in view, the graph panel alone.

Run through capture.py (or in the editor: py "<this file>"); output: DOCS_CAPTURE_OUT, else docs/capture/out/<name>.
"""

import importlib
import os
import sys

CAPTURE_ROOT = os.environ.get("DOCS_CAPTURE_ROOT") or os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(CAPTURE_ROOT, "py"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
# The asset editor steps the Profiles boards share (a window of its own opened, taken alone, closed).
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "profiles"))

import docs_capture.ue
import docs_capture.runner
import docs_capture.blueprints
import docs_capture.callouts
import profile_windows
for module in (docs_capture.ue, docs_capture.runner, docs_capture.blueprints, docs_capture.callouts, profile_windows):
    importlib.reload(module)   # Several boards run in one editor: each reloads the library.
import unreal
from docs_capture import blueprints as bp
from docs_capture import callouts as co
from docs_capture import runner as r
from docs_capture.ue import CaptureError
import profile_windows as pw

NAME = "GenerateBlueprintAPI"
OUT_DIR = r.default_out_dir(os.path.join(CAPTURE_ROOT, "out", NAME))

GENERATE = "/Script/MetaRoad.RoadLaneAttributeGenerateDescriptor"
# GenerateAsset is const: a Blueprint overrides it as a function graph, not as an event.
OVERRIDE = "ReceiveGenerateAsset"
# The graph's tab: labelled with the function's name or with its display name; the one in front is taken.
GRAPH_TAB_LABELS = (OVERRIDE, "GenerateAsset")
graph_tab = r.Tab(OVERRIDE)
SET_RELATIVE_TRANSFORM = "/Script/Engine.SceneComponent.K2_SetRelativeTransform"
COMPONENT_CLASS = "/Script/Engine.StaticMeshComponent"
MIDDLE_OF_SEGMENT = "0.5"
GRAPH_STILL = "graph"
GRAPH_FRAMES = 30
GRAPH_CORNER_PX = 30
# Graph positions, in graph units (pixels at zoom 1:1), by the nodes' real sizes (entry 155, slice 281, Set Relative
# Transform 270, Return Node 138 wide): the calls in a row in the flow's order, the component below the slice and the
# Return Node below Set Relative Transform's right half. Under 770 wide, the graph fits the panel at 1:1, so the pin
# text stays readable at the page width.
SLICE_X, PLACE_X, BELOW = 175, 476, 230
RETURN_RIGHT_OF_PLACE, RETURN_BELOW_ADD = 130, 30
# The graph panel's width in physical pixels: the graph (746 wide) and Zoom to Fit's margins (25 a side) fit at 1:1,
# and the picture, the panel framed, is narrow enough that the page shows the pin text at 10 px or more.
PANEL_WIDTH = 812
CALLOUTS = ("Calc Slice Transform at Spline Offset", "Add Generated Component")
editor = pw.AssetEditor(None)
state = {}


def make_graph():
    blueprint = bp.new_blueprint("GenerateSample", unreal.load_class(None, GENERATE))
    g = bp.Graph.override(blueprint, OVERRIDE)
    entry = g.entry()
    entry.set_node_pos(unreal.IntPoint(0, 0))
    # Add Generated Component is const, so a pure node: it runs when Set Relative Transform reads its component.
    add = g.call(f"{GENERATE}.AddGeneratedComponent", (SLICE_X, BELOW))
    g.connect(entry, "TargetActor", add, "TargetActor")
    g.connect(entry, "bIsPreview", add, "bIsPreview")
    g.value(add, "ComponentClass", COMPONENT_CLASS)
    slice_at = g.call(f"{GENERATE}.CalcSliceTransformAtSplineOffset", (SLICE_X, 0))
    g.connect(entry, "then", slice_at, "execute")
    g.connect(entry, "SplineMeshParams", slice_at, "SplineMeshParams")
    g.value(slice_at, "Alpha", MIDDLE_OF_SEGMENT)
    place = g.call(SET_RELATIVE_TRANSFORM, (PLACE_X, 0))
    g.connect(slice_at, "then", place, "execute")
    # The Return Node the override comes with stays unwired (GenerateAsset returns nothing, so the flow may end at Set
    # Relative Transform): wired from Set Relative Transform's right edge back to a node below it, the wire would pass
    # behind that node.
    done = g.result()
    done.set_node_pos(unreal.IntPoint(PLACE_X + RETURN_RIGHT_OF_PLACE, BELOW + RETURN_BELOW_ADD))
    g.connect(add, "ReturnValue", place, "self")
    g.connect(slice_at, "ReturnValue", place, "NewTransform")
    g.compile()
    editor.path = bp.asset_path(blueprint)
    state["graph"] = unreal.BlueprintEditorLibrary.find_graph(blueprint, OVERRIDE)


def open_graph(rn):
    """The override's graph brought to the front of the editor, as a double-click on it in My Blueprint does."""
    rn.ed.focus_in_blueprint_editor(state["graph"])
    for _ in range(GRAPH_FRAMES):
        yield
    shown = [label for label in GRAPH_TAB_LABELS if label in rn.ed.visible_tabs()]
    if len(shown) != 1:
        raise CaptureError(f"no single graph tab of {GRAPH_TAB_LABELS} in front; visible tabs: {rn.ed.visible_tabs()}")
    graph_tab.label = shown[0]

def graph_corner(rn):
    """An empty spot of the graph panel, near its lower left corner."""
    x, y, width, height = rn.ed.tab_rect(graph_tab.label)
    return (x + GRAPH_CORNER_PX, y + height - GRAPH_CORNER_PX)


def close_editor():
    """The editor closed however the board ends: a window left open takes the next board's clicks."""
    if editor.path is not None:
        unreal.get_editor_subsystem(unreal.AssetEditorSubsystem).close_all_editors_for_asset(editor.asset())


r.run([
    r.window(),
    r.call(make_graph),
    editor.open(),
    open_graph,
    bp.fit_panel(editor.window, graph_tab, PANEL_WIDTH),
    r.click(graph_corner), r.wait(GRAPH_FRAMES),       # A click on the empty graph: Home goes to the graph.
    bp.close_compiler_results, r.wait(GRAPH_FRAMES),
    r.tap("Home"), r.wait(GRAPH_FRAMES),      # The graph's Zoom to Fit: every node in view.
    *pw.editor_still(editor, GRAPH_STILL),
    co.frame(GRAPH_STILL, graph_tab, pad=0),      # The graph panel alone: the nodes, not the editor round them.
    co.mark(GRAPH_STILL, *[r.Text(title) for title in CALLOUTS]),
    editor.close(),
], out_dir=OUT_DIR, name=NAME, on_finish=[close_editor], deliver=[
    r.picture(GRAPH_STILL, "img/attributes/generate-blueprint-graph.png", crop="frame"),
])
