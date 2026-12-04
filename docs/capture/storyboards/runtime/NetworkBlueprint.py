"""The picture of runtime/NetworkBlueprint.md (shot list: docs/capture/shots/runtime/NetworkBlueprint.json).

An actor Blueprint, made for the picture and never saved, with three road spline variables (Road A, Road B, Road C):
three Road End nodes into a Make Array, into Make Junction; the result broken, a Branch on Done prints the Verdict when
it is off, and a For Each Loop over Actors to Rebuild runs Build Road on a Meta Road Runtime Build Host variable. Its
editor opened on the Event Graph, the whole graph in view, the graph panel alone.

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
STILL = "network-blueprint-make-junction-graph"
EVENT_GRAPH_TAB = "EventGraph"
NETWORK = "/Script/MetaRoad.MetaRoadNetworkLibrary"
HOST_CLASS = "/Script/MetaRoadMeshBuild.MetaRoadRuntimeBuildHost"
PRINT_STRING = "/Script/Engine.KismetSystemLibrary.PrintString"
HOST_VARIABLE = "BuildHost"
# The roads and which of their ends meets the others: Road A's far end, the starts of B and C.
ROADS = (("RoadA", "true"), ("RoadB", "false"), ("RoadC", "false"))
FRAMES = 20
# The shot list's callouts, by the titles their nodes draw (Done and Verdict: the broken result's two pins).
CALLOUTS = ("Road End", "Make Junction", "Break RoadNetworkOperationResult", "Build Road")
COLUMN = 300

editor = profile_windows.AssetEditor(None)


def make_graph():
    blueprint = bp.new_blueprint("BP_MakeJunction", unreal.Actor)
    g = bp.Graph(blueprint)
    g.remove_events("ReceiveActorBeginOverlap", "ReceiveTick")
    road_type = unreal.BlueprintEditorLibrary.get_object_reference_type(unreal.RoadSplineComponent.static_class())
    ends = g.node(g.type_id("MakeArray"), (2 * COLUMN, 160))
    g.add_pin(ends)
    g.add_pin(ends)
    for number, (name, high_s) in enumerate(ROADS):
        g.variable(name, road_type)
        road = g.get(name, (0, 120 + number * 110))
        end = g.call(f"{NETWORK}.RoadEnd", (COLUMN, 100 + number * 110))
        g.connect(road, name, end, "Road")
        g.value(end, "bHighS", high_s)
        g.connect(end, "ReturnValue", ends, f"[{number}]")

    begin = g.event("ReceiveBeginPlay", (2 * COLUMN, -120))
    junction = g.call(f"{NETWORK}.MakeJunction", (3 * COLUMN, -120))
    g.connect(begin, "then", junction, "execute")
    g.connect(ends, "Array", junction, "Ends")
    result = g.node(g.type_id("BreakRoadNetworkOperationResult"), (4 * COLUMN + 60, 120))
    g.connect(junction, "ReturnValue", result, "RoadNetworkOperationResult")
    branch = g.branch((5 * COLUMN, -120))
    g.connect(junction, "then", branch, "execute")
    g.connect(result, "bDone", branch, "Condition")
    say = g.call(PRINT_STRING, (6 * COLUMN, 120))
    g.connect(branch, "else", say, "execute")
    g.connect(result, "Verdict", say, "InString")
    loop = g.macro("ForEachLoop", (6 * COLUMN, -160))
    g.connect(branch, "then", loop, "Exec")
    g.connect(result, "ActorsToRebuild", loop, "Array")
    g.variable(HOST_VARIABLE, unreal.BlueprintEditorLibrary.get_object_reference_type(
        unreal.MetaRoadRuntimeBuildHost.static_class()))
    host = g.get(HOST_VARIABLE, (6 * COLUMN + 40, -260))
    build = g.call(f"{HOST_CLASS}.BuildRoad", (7 * COLUMN + 40, -160))
    g.connect(loop, "LoopBody", build, "execute")
    g.connect(loop, "Array Element", build, "Road")
    g.connect(host, HOST_VARIABLE, build, "self")
    g.compile()
    editor.path = bp.asset_path(blueprint)


r.run([
    r.window(),
    r.call(make_graph),
    editor.open(),
    r.click(r.Text(EVENT_GRAPH_TAB)), r.wait(FRAMES),
    r.tap("Home"), r.wait(FRAMES),        # The graph's Zoom to Fit: every node in view.
    *profile_windows.editor_still(editor, STILL),
    co.frame(STILL, r.Tab(EVENT_GRAPH_TAB), pad=0),       # The graph panel alone: the nodes, not the editor round them.
    co.mark(STILL, *[r.Text(title) for title in CALLOUTS]),
    editor.close(),
], out_dir=OUT_DIR, name=NAME,
    deliver=[r.picture(STILL, "img/runtime/network-blueprint-make-junction-graph.png", crop="frame")])
