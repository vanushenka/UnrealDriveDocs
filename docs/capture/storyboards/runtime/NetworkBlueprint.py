"""The pictures of runtime/NetworkBlueprint.md (shot list: docs/capture/shots/runtime/NetworkBlueprint.json).

An actor Blueprint, made for the pictures and never saved, with three road spline variables (Road A, Road B, Road C):
three Road End nodes into a Make Array, into Make Junction; the result broken, a Branch on Done prints the Verdict when
it is off, and a For Each Loop over Actors to Rebuild runs Build Road on a Meta Road Runtime Build Host variable. The
graph is laid out in two parts side by side, each read left to right in rows: the page's steps 1-2 (Road End to Make
Junction) and steps 3-4 (Break to Build Road). Each part fills the graph panel at zoom 1:1, so the pin text stays
readable at the page width; a picture each, the graph panel alone, its discs numbered with the page's steps. Wires that
go back left or round a node run through reroute nodes; the wires between the parts cross the gap between them, which
neither picture shows.

The outcome: three streets whose ends meet at one point (Road A's far end, the starts of Road B and Road C), an instance
of the same Blueprint in the level with its road variables on them and a Meta Road Runtime Build Host in its Build Host
variable, its BeginPlay graph run in the editor's world. The picture is the level with the Meta Road mode off, as the
graph's Build Road left it: one T-junction built where the ends met.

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
import docs_capture.scenes
import docs_capture.cameras
import docs_capture.metaroad
for module in (docs_capture.ue, docs_capture.runner, docs_capture.blueprints, docs_capture.callouts,
               docs_capture.scenes, docs_capture.cameras, docs_capture.metaroad):
    importlib.reload(module)   # Re-running in the same editor picks up edits.
import profile_windows
importlib.reload(profile_windows)
from docs_capture import blueprints as bp
from docs_capture import callouts as co
from docs_capture import cameras, scenes
from docs_capture import metaroad as mr
from docs_capture import runner as r
from docs_capture.ue import CaptureError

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
# The outcome: each street this long (m), their ends at the origin -- Road A from the west, Road B to the east, Road C to
# the south.
OUTCOME = "network-blueprint-make-junction-result"
STREET_M = 40.0
STREETS = (("RoadA", [(-STREET_M, 0.0), (0.0, 0.0)]),
           ("RoadB", [(0.0, 0.0), (STREET_M, 0.0)]),
           ("RoadC", [(0.0, 0.0), (0.0, -STREET_M)]))
# The picture is cut round the streets: their far corners (a street is 5.5 m each side of its line: a lane and a
# sidewalk), with this margin (window pixels).
STREET_HALF_M = 5.5
STREET_CORNERS = [(-STREET_M, side) for side in (-STREET_HALF_M, STREET_HALF_M)] \
    + [(STREET_M, side) for side in (-STREET_HALF_M, STREET_HALF_M)] \
    + [(side, -STREET_M) for side in (-STREET_HALF_M, STREET_HALF_M)]
OUTCOME_PAD_PX = 48
BEGIN_PLAY = "ReceiveBeginPlay"
BUILT_FRAMES = 30
S = {"scene": None}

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


def lay_streets():
    scenes.new_stage()
    S["scene"] = scenes.lay_roads([(name, points, scenes.street()) for name, points in STREETS])


def run_graph():
    """The Blueprint placed in the level as a person places it, its variables set as on the page (the three roads, a
    build host), and its BeginPlay graph run."""
    blueprint = state["graph"].blueprint
    for name in [name for name, _ in STREETS] + [HOST_VARIABLE]:
        unreal.BlueprintEditorLibrary.set_blueprint_variable_instance_editable(blueprint, unreal.Name(name), True)
    if not unreal.BlueprintEditorLibrary.compile_blueprint(blueprint):
        raise CaptureError(f"{blueprint.get_name()} did not compile with its variables editable on the instance")
    actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    placed = actors.spawn_actor_from_class(unreal.BlueprintEditorLibrary.generated_class(blueprint),
                                           unreal.Vector(0.0, 0.0, 0.0))
    for name, _ in STREETS:
        placed.set_editor_property(name, S["scene"].road(name))
    placed.set_editor_property(HOST_VARIABLE, unreal.new_object(unreal.MetaRoadRuntimeBuildHost, placed))
    placed.call_method(BEGIN_PLAY)
    actors.set_selected_level_actors([])


def junctions_in_level():
    return sum(len(actor.get_editor_property("junctions"))
               for actor in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()
               if isinstance(actor, unreal.MetaRoad))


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
    r.call(lay_streets),
    *mr.enter(),                                # the docked tabs and floating windows closed
    r.leave_mode(mr.MODE_ID, settle=20),        # the level as a game shows it: no Preview, no schematic
    r.check(lambda: junctions_in_level() == 0, "the streets stand joined before the graph ran"),
    r.call(run_graph),
    r.wait(BUILT_FRAMES),
    r.check(lambda: junctions_in_level() == 1, "the graph made no junction (its Verdict is in the log)"),
    r.camera(cameras.three_quarter_of(S), settle=10),
    r.selection_outline(False),
    r.still(OUTCOME),
    co.frame(OUTCOME, co.Around(*[r.World(scenes.world_point(corner)) for corner in STREET_CORNERS]),
             pad=OUTCOME_PAD_PX),
    r.selection_outline(True),
], out_dir=OUT_DIR, name=NAME, deliver=[
    r.picture(STILLS[0], "img/runtime/network-blueprint-make-junction-graph.png", crop="frame"),
    r.picture(STILLS[1], "img/runtime/network-blueprint-make-junction-graph-2.png", crop="frame"),
    r.picture(OUTCOME, "img/runtime/network-blueprint-make-junction-result.png", crop="frame"),
])
