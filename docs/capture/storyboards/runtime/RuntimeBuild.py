"""The pictures of runtime/RuntimeBuild.md (shot list: docs/capture/shots/runtime/RuntimeBuild.json).

An actor Blueprint, made for the pictures and never saved, whose BeginPlay spawns a runtime road, adds a road spline,
writes its lanes (Make Road Lane, Make Lane Section, Replace Layout) and builds it with a Meta Road Runtime Build Host.
The graph is laid out in two parts side by side, each read left to right in rows: the page's steps 1-4 (Spawn Runtime
Road to Make Road Lane) and steps 5-8 (Make Lane Section to Build Road). Each part fills the graph panel at zoom 1:1, so
the pin text stays readable at the page width; a picture each, the graph panel alone, its discs numbered with the page's
steps. Wires that go back left or round a node run through reroute nodes; the wires between the parts cross the gap
between them, which neither picture shows.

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
STILLS = ("runtime-build-blueprint-graph", "runtime-build-blueprint-graph-2")
EVENT_GRAPH_TAB = "EventGraph"
graph_tab = r.Tab(EVENT_GRAPH_TAB)
NETWORK = "/Script/MetaRoad.MetaRoadNetworkLibrary"
HOST = "/Script/MetaRoadMeshBuild.MetaRoadRuntimeBuildHost"
HOST_VARIABLE = "BuildHost"
ROAD_END_CM = "10000.0,0.0,0.0"
ORIGIN = "0.0,0.0,0.0"
# Spawn Runtime Road takes its transform by reference: a pin that must be wired, here to the Blueprint's own.
ACTOR_TRANSFORM = "/Script/Engine.Actor.GetTransform"
LANE_WIDTH_CM = "350.0"
# The graph panel in physical pixels: each part of the graph (under 800 x 660 graph units) fits it at 1:1, and a
# picture of it is narrow enough that the page shows the pin text at 10 px or more.
PANEL_SIZE = (812, 690)
# Graph positions (top-left corners), in graph units (pixels at zoom 1:1), by the nodes' real sizes. Steps 1-4 at x
# 0-791: BeginPlay and Get Actor Transform feeding Spawn Runtime Road; the points' Make Array feeding Add Road Spline;
# Make Road Zone Driving, Make Instanced Struct and Make Road Lane. Steps 5-8 at x 1000-1779: the lanes' Make Array, Make
# Lane Section and the sections' Make Array; Replace Layout; Construct Object from Class, the host's SET and Build Road.
PART_2_X = 1000
# The two parts' centres, where the view is centred for their pictures.
PART_CENTRES = ((395, 295), (1390, 325))
FRAMES = 20
CORNER_PX = 30
# The shot list's callouts by the titles their nodes draw, numbered with the page's steps.
CALLOUTS = (("Spawn Runtime Road", "Add Road Spline", "Make Road Zone Driving", "Make Road Lane"),
            ("Make Lane Section", "Replace Layout", "Construct Meta Road Runtime Build Host", "Build Road"))
FIRST_STEPS = (1, 5)

editor = profile_windows.AssetEditor(None)
state = {}


def make_graph():
    blueprint = bp.new_blueprint("BP_RuntimeRoad", unreal.Actor)
    g = bp.Graph(blueprint)
    state["graph"] = g
    g.remove_events("ReceiveActorBeginOverlap", "ReceiveTick")
    make_array = g.type_id("MakeArray")

    # Steps 1-2.
    begin = g.event("ReceiveBeginPlay", (0, 0))
    where = g.call(ACTOR_TRANSFORM, (0, 90))
    spawn = g.call(f"{HOST}.SpawnRuntimeRoad", (236, 0))
    g.connect(begin, "then", spawn, "execute")
    g.connect(where, "ReturnValue", spawn, "Transform")
    points = g.node(make_array, (0, 215))
    g.add_pin(points)
    add = g.call(f"{NETWORK}.AddRoadSpline", (420, 200))
    g.connect(spawn, "then", add, "execute")
    g.connect(spawn, "ReturnValue", add, "Actor")
    # A Make Array's pins take a type from what they are wired to: wired first, then their values.
    g.connect(points, "Array", add, "WorldPoints")
    g.value(points, "[0]", ORIGIN)
    g.value(points, "[1]", ROAD_END_CM)

    # Steps 3-4. Make Instanced Struct runs in the chain (a node with an exec pin that is not wired is pruned by the
    # compiler): the chain goes back left from Add Road Spline under it.
    zone = g.node(g.type_id("MakeRoadZoneDriving"), (0, 425))
    instanced = g.node(g.type_id("MakeInstancedStruct"), (316, 425))
    g.connect_through(add, "then", ((770, 400), (280, 400)), instanced, "execute")
    g.connect(zone, "RoadZoneDriving", instanced, "Value")
    lane = g.call(f"{NETWORK}.MakeRoadLane", (528, 425))
    g.connect(instanced, "ReturnValue", lane, "Zone")
    g.value(lane, "WidthCm", LANE_WIDTH_CM)

    # Step 5. One lane a side: the same list feeds both sides.
    lanes = g.node(make_array, (PART_2_X, 20))
    g.connect(lane, "ReturnValue", lanes, "[0]")
    section = g.call(f"{NETWORK}.MakeLaneSection", (PART_2_X + 165, 0))
    g.connect(lanes, "Array", section, "LeftLanes")
    g.connect(lanes, "Array", section, "RightLanes")
    sections = g.node(make_array, (PART_2_X + 405, 20))
    g.connect(section, "ReturnValue", sections, "[0]")

    # Step 6. The chain comes on from Make Instanced Struct under Make Road Lane and up the gap between the parts, into
    # Replace Layout from the left. The sections go back left between the rows and down into their pin.
    replace = g.call(f"{NETWORK}.ReplaceLayout", (PART_2_X + 380, 150))
    g.connect_through(instanced, "then", ((540, 575), (940, 575), (940, 190)), replace, "execute")
    g.connect(add, "OutRoad", replace, "Road")
    g.connect_through(sections, "Array", ((PART_2_X + 590, 120), (PART_2_X + 320, 120)), replace, "Sections")

    # Steps 7-8, a row under Replace Layout: the chain goes back left to it through the gap.
    g.variable(HOST_VARIABLE, unreal.BlueprintEditorLibrary.get_object_reference_type(
        unreal.MetaRoadRuntimeBuildHost.static_class()))
    construct = g.node(g.type_id("ConstructObjectfromClass"), (PART_2_X, 440))
    g.value(construct, "Class", HOST)
    g.connect_through(replace, "then", ((PART_2_X + 775, 410), (965, 410)), construct, "execute")
    store = g.set(HOST_VARIABLE, (PART_2_X + 330, 440))
    g.connect(construct, "then", store, "execute")
    g.connect(construct, "ReturnValue", store, HOST_VARIABLE)
    build = g.call(f"{HOST}.BuildRoad", (PART_2_X + 506, 440))
    g.connect(store, "then", build, "execute")
    g.connect(store, "Output_Get", build, "self")
    # The spawned road goes right over steps 1-2, down the gap and under steps 7-8 into Build Road: its last turn stands
    # under SET, far enough left of Build Road that the wire rises into the Road pin from the left, clear of the node.
    g.connect_through(spawn, "ReturnValue", ((900, 60), (900, 640), (PART_2_X + 435, 640)), build, "Road")
    g.compile()
    editor.path = bp.asset_path(blueprint)


def panel_corner(rn):
    """An empty spot of the graph panel near its upper right corner (above both parts' first rows)."""
    x, y, width, height = rn.ed.tab_rect(graph_tab.label)
    return (x + width - CORNER_PX, y + CORNER_PX)


def picture_of(part):
    still = STILLS[part]
    return [
        bp.centre_on(lambda: state["graph"], PART_CENTRES[part]),
        r.click(panel_corner), r.wait(FRAMES),      # Nothing selected: no node drawn with a selection outline.
        *profile_windows.editor_still(editor, still),
        co.frame(still, graph_tab, pad=0),         # The graph panel alone: the nodes, not the editor round them.
        co.mark(still, *[r.Text(title) for title in CALLOUTS[part]], first=FIRST_STEPS[part]),
    ]


r.run([
    r.window(),
    r.call(make_graph),
    editor.open(),
    r.click(r.Text(EVENT_GRAPH_TAB)), r.wait(FRAMES),
    bp.close_compiler_results, r.wait(FRAMES),
    bp.fit_panel(editor.window, graph_tab, *PANEL_SIZE),
    *picture_of(0),
    *picture_of(1),
    editor.close(),
], out_dir=OUT_DIR, name=NAME, deliver=[
    r.picture(STILLS[0], "img/runtime/runtime-build-blueprint-graph.png", crop="frame"),
    r.picture(STILLS[1], "img/runtime/runtime-build-blueprint-graph-2.png", crop="frame"),
])
