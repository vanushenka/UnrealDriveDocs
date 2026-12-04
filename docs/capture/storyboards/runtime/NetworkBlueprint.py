"""The pictures of runtime/NetworkBlueprint.md (shot list: docs/capture/shots/runtime/NetworkBlueprint.json).

An actor Blueprint, made for the pictures and never saved, with three road spline variables (Road A, Road B, Road C):
three Road End nodes into a Make Array, into Make Junction; the result broken, a Branch on Done prints the Verdict when
it is off, and a For Each Loop over Actors to Rebuild runs Build Road on a Meta Road Runtime Build Host variable. The
graph is laid out in two parts side by side, each read left to right in rows: the page's steps 1-2 (Road End to Make
Junction) and steps 3-4 (Break to Build Road). Each part fills the graph panel at zoom 1:1, so the pin text stays
readable at the page width; a picture each, the graph panel alone, its discs numbered with the page's steps. Wires that
go back left or round a node run through reroute nodes; the wires between the parts cross the gap between them, which
neither picture shows.

Run through capture.py (or in the editor: py "<this file>"); output: DOCS_CAPTURE_OUT, else docs/capture/out/<name>.
"""

import importlib
import os
import sys

import unreal

CAPTURE_ROOT = os.environ.get("DOCS_CAPTURE_ROOT") or os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(CAPTURE_ROOT, "py"))
sys.path.insert(0, os.path.join(CAPTURE_ROOT, "storyboards", "profiles"))

import docs_capture.ue
import docs_capture.runner
import docs_capture.blueprints
import docs_capture.callouts
for module in (docs_capture.ue, docs_capture.runner, docs_capture.blueprints, docs_capture.callouts):
    importlib.reload(module)   # Re-running in the same editor picks up edits.
import profile_windows
importlib.reload(profile_windows)
from docs_capture import blueprints as bp
from docs_capture import callouts as co
from docs_capture import runner as r

NAME = "NetworkBlueprint"
OUT_DIR = r.default_out_dir(os.path.join(CAPTURE_ROOT, "out", NAME))
STILLS = ("network-blueprint-make-junction-graph", "network-blueprint-make-junction-graph-2")
EVENT_GRAPH_TAB = "EventGraph"
graph_tab = r.Tab(EVENT_GRAPH_TAB)
NETWORK = "/Script/MetaRoad.MetaRoadNetworkLibrary"
HOST_CLASS = "/Script/MetaRoadMeshBuild.MetaRoadRuntimeBuildHost"
PRINT_STRING = "/Script/Engine.KismetSystemLibrary.PrintString"
HOST_VARIABLE = "BuildHost"
# The roads and which of their ends meets the others: Road A's far end, the starts of B and C.
ROADS = (("RoadA", "true"), ("RoadB", "false"), ("RoadC", "false"))
FRAMES = 20
CORNER_PX = 30
# The graph panel in physical pixels: each part (under 800 x 680 graph units) fits it at 1:1 below the panel's title
# bar, and a picture of it is narrow enough that the page shows the pin text at 10 px or more.
PANEL_SIZE = (812, 740)
# Graph positions (top-left corners), in graph units (pixels at zoom 1:1), by the nodes' real sizes (a road variable
# 117 wide, Road End 225 x 96, the Make Array 146, BeginPlay 156, Make Junction 315 x 225, Break 355 x 138, Branch 177 x
# 89, Print String 140, For Each Loop 195 x 151, Build Road 280 x 167). Steps 1-2 at x 0-800: the road variables and
# their Road End nodes stacked, the Make Array, BeginPlay at the right; Make Junction in a second row, its Ends and its
# chain coming back left between the rows. Steps 3-4 at x 1000-1712: Break, Branch on Done, Print String of the Verdict
# below Branch's right; For Each Loop under Break's right, Build Road beside it, the host variable below.
ROAD_X, END_X, ENDS_Y, ROAD_STEP, ROAD_BELOW_END = 40, 162, 40, 100, 22
ARRAY_AT, BEGIN_AT, JUNCTION_AT = (402, 130), (590, 40), (60, 400)
ENDS_BACK = ((570, 365), (20, 365))        # The Make Array back left to Make Junction's Ends, the outer of the two.
CHAIN_BACK = ((770, 380), (38, 380))       # BeginPlay's chain back left to Make Junction, inside the Ends' wire.
PART_2_X = 1000
RESULT_AT, BRANCH_AT, SAY_AT = (PART_2_X, 60), (PART_2_X + 375, 29), (PART_2_X + 572, 150)
LOOP_AT, BUILD_AT, HOST_AT = (PART_2_X + 160, 300), (PART_2_X + 375, 300), (PART_2_X + 200, 470)
# Make Junction's outputs leave steps 1-2 to the right along their pins' rows; its chain goes over Break into Branch.
CHAIN_OVER = ((880, 415), (960, 20), (PART_2_X + 360, 20))
RESULT_ACROSS = ((880, 471),)
# The two parts' centres, where the view is centred for their pictures.
PART_CENTRES = ((400, 320), (1356, 270))
# The callouts by the titles their nodes draw, numbered with the page's steps: Done and Verdict, the broken result's
# two pins, in one box.
RESULT_PINS = ("Done", "Verdict")

editor = profile_windows.AssetEditor(None)
state = {}


def make_graph():
    blueprint = bp.new_blueprint("BP_MakeJunction", unreal.Actor)
    g = bp.Graph(blueprint)
    state["graph"] = g
    g.remove_events("ReceiveActorBeginOverlap", "ReceiveTick")
    road_type = unreal.BlueprintEditorLibrary.get_object_reference_type(unreal.RoadSplineComponent.static_class())

    # Steps 1-2.
    ends = g.node(g.type_id("MakeArray"), ARRAY_AT)
    g.add_pin(ends)
    g.add_pin(ends)
    for number, (name, high_s) in enumerate(ROADS):
        g.variable(name, road_type)
        end_y = ENDS_Y + number * ROAD_STEP
        road = g.get(name, (ROAD_X, end_y + ROAD_BELOW_END))
        end = g.call(f"{NETWORK}.RoadEnd", (END_X, end_y))
        g.connect(road, name, end, "Road")
        g.value(end, "bHighS", high_s)
        g.connect(end, "ReturnValue", ends, f"[{number}]")
    begin = g.event("ReceiveBeginPlay", BEGIN_AT)
    junction = g.call(f"{NETWORK}.MakeJunction", JUNCTION_AT)
    g.connect_through(begin, "then", CHAIN_BACK, junction, "execute")
    g.connect_through(ends, "Array", ENDS_BACK, junction, "Ends")

    # Step 3.
    result = g.node(g.type_id("BreakRoadNetworkOperationResult"), RESULT_AT)
    g.connect_through(junction, "ReturnValue", RESULT_ACROSS, result, "RoadNetworkOperationResult")
    branch = g.branch(BRANCH_AT)
    g.connect_through(junction, "then", CHAIN_OVER, branch, "execute")
    g.connect(result, "bDone", branch, "Condition")
    say = g.call(PRINT_STRING, SAY_AT)
    g.connect(branch, "else", say, "execute")
    g.connect(result, "Verdict", say, "InString")

    # Step 4.
    loop = g.macro("ForEachLoop", LOOP_AT)
    g.connect(branch, "then", loop, "Exec")
    g.connect(result, "ActorsToRebuild", loop, "Array")
    g.variable(HOST_VARIABLE, unreal.BlueprintEditorLibrary.get_object_reference_type(
        unreal.MetaRoadRuntimeBuildHost.static_class()))
    host = g.get(HOST_VARIABLE, HOST_AT)
    build = g.call(f"{HOST_CLASS}.BuildRoad", BUILD_AT)
    g.connect(loop, "LoopBody", build, "execute")
    g.connect(loop, "Array Element", build, "Road")
    g.connect(host, HOST_VARIABLE, build, "self")
    g.compile()
    editor.path = bp.asset_path(blueprint)


def panel_corner(rn):
    """An empty spot of the graph panel near its lower right corner."""
    x, y, width, height = rn.ed.tab_rect(graph_tab.label)
    return (x + width - CORNER_PX, y + height - CORNER_PX)


def picture_of(part, *callouts, first):
    still = STILLS[part]
    return [
        bp.centre_on(lambda: state["graph"], PART_CENTRES[part]),
        r.click(panel_corner), r.wait(FRAMES),      # Nothing selected: no node drawn with a selection outline.
        *profile_windows.editor_still(editor, still),
        co.frame(still, graph_tab, pad=0),         # The graph panel alone: the nodes, not the editor round them.
        co.mark(still, *callouts, first=first),
    ]


r.run([
    r.window(),
    r.call(make_graph),
    editor.open(),
    r.click(r.Text(EVENT_GRAPH_TAB)), r.wait(FRAMES),
    bp.close_compiler_results, r.wait(FRAMES),
    bp.fit_panel(editor.window, graph_tab, *PANEL_SIZE),
    *picture_of(0, r.Text("Road End"), r.Text("Make Junction"), first=1),
    *picture_of(1, co.Callout(co.Around(*[r.Text(pin) for pin in RESULT_PINS]), box=True), r.Text("Build Road"), first=3),
    editor.close(),
], out_dir=OUT_DIR, name=NAME, deliver=[
    r.picture(STILLS[0], "img/runtime/network-blueprint-make-junction-graph.png", crop="frame"),
    r.picture(STILLS[1], "img/runtime/network-blueprint-make-junction-graph-2.png", crop="frame"),
])
