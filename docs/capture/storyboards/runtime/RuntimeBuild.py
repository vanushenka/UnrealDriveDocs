"""The picture of runtime/RuntimeBuild.md (shot list: docs/capture/shots/runtime/RuntimeBuild.json).

An actor Blueprint, made for the picture and never saved, whose BeginPlay spawns a runtime road, adds a road spline,
writes its lanes (Make Road Lane, Make Lane Section, Replace Layout) and builds it with a Meta Road Runtime Build Host;
its editor opened on the Event Graph, the whole graph in view, the window alone.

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

NAME = "RuntimeBuild"
OUT_DIR = r.default_out_dir(os.path.join(CAPTURE_ROOT, "out", NAME))
STILL = "runtime-build-blueprint-graph"
EVENT_GRAPH_TAB = "EventGraph"
NETWORK = "/Script/MetaRoad.MetaRoadNetworkLibrary"
HOST = "/Script/MetaRoadMeshBuild.MetaRoadRuntimeBuildHost"
HOST_VARIABLE = "BuildHost"
ROAD_END_CM = "10000.0,0.0,0.0"
ORIGIN = "0.0,0.0,0.0"
# Spawn Runtime Road takes its transform by reference: a pin that must be wired, here to the Blueprint's own.
ACTOR_TRANSFORM = "/Script/Engine.Actor.GetTransform"
LANE_WIDTH_CM = "350.0"
# Graph positions: the calls in a row, what feeds them in the rows below.
ROW, DATA, DATA2 = 0, 260, 460
FRAMES = 20
# The shot list's callouts: the four calls, by the titles their nodes draw.
CALLOUTS = ("Spawn Runtime Road", "Add Road Spline", "Replace Layout", "Build Road")

editor = profile_windows.AssetEditor(None)


def make_graph():
    blueprint = bp.new_blueprint("BP_RuntimeRoad", unreal.Actor)
    g = bp.Graph(blueprint)
    g.remove_events("ReceiveActorBeginOverlap", "ReceiveTick")
    make_array = g.type_id("MakeArray")

    begin = g.event("ReceiveBeginPlay", (0, ROW))
    spawn = g.call(f"{HOST}.SpawnRuntimeRoad", (240, ROW))
    where = g.call(ACTOR_TRANSFORM, (0, DATA))
    g.connect(where, "ReturnValue", spawn, "Transform")
    g.connect(begin, "then", spawn, "execute")

    points = g.node(make_array, (560, DATA))
    g.add_pin(points)
    add = g.call(f"{NETWORK}.AddRoadSpline", (640, ROW))
    g.connect(spawn, "then", add, "execute")
    g.connect(spawn, "ReturnValue", add, "Actor")
    g.connect(points, "Array", add, "WorldPoints")
    g.value(points, "[0]", ORIGIN)
    g.value(points, "[1]", ROAD_END_CM)

    zone = g.node(g.type_id("MakeRoadZoneDriving"), (560, DATA2))
    instanced = g.node(g.type_id("MakeInstancedStruct"), (820, DATA2))
    g.connect(zone, "RoadZoneDriving", instanced, "Value")
    lane = g.call(f"{NETWORK}.MakeRoadLane", (1060, DATA2))
    g.connect(instanced, "ReturnValue", lane, "Zone")
    g.value(lane, "WidthCm", LANE_WIDTH_CM)
    left = g.node(make_array, (1320, DATA))
    right = g.node(make_array, (1320, DATA2))
    for side in (left, right):
        g.connect(lane, "ReturnValue", side, "[0]")
    section = g.call(f"{NETWORK}.MakeLaneSection", (1540, DATA))
    g.connect(left, "Array", section, "LeftLanes")
    g.connect(right, "Array", section, "RightLanes")
    sections = g.node(make_array, (1800, DATA))
    g.connect(section, "ReturnValue", sections, "[0]")

    replace = g.call(f"{NETWORK}.ReplaceLayout", (1080, ROW))
    g.connect(add, "then", replace, "execute")
    g.connect(add, "OutRoad", replace, "Road")
    g.connect(sections, "Array", replace, "Sections")

    g.variable(HOST_VARIABLE, unreal.BlueprintEditorLibrary.get_object_reference_type(
        unreal.MetaRoadRuntimeBuildHost.static_class()))
    construct = g.node(g.type_id("ConstructObjectfromClass"), (1500, ROW))
    g.value(construct, "Class", HOST)
    g.connect(replace, "then", construct, "execute")
    store = g.set(HOST_VARIABLE, (1840, ROW))
    g.connect(construct, "then", store, "execute")
    g.connect(construct, "ReturnValue", store, HOST_VARIABLE)
    build = g.call(f"{HOST}.BuildRoad", (2120, ROW))
    g.connect(store, "then", build, "execute")
    g.connect(store, "Output_Get", build, "self")
    g.connect(spawn, "ReturnValue", build, "Road")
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
], out_dir=OUT_DIR, name=NAME, deliver=[r.picture(STILL, "img/runtime/runtime-build-blueprint-graph.png", crop="frame")])
