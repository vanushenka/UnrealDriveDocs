"""The PCG graph of the picture pcg-roads-from-input: one Get Road Info node choosing the roads, its output wired into
Get Road Lane Data, Get Road Surface and Project To Road, each with Actor Filter set to From Input.

The graph is made in memory only and never saved: a new graph object as the editor's graph factory makes one without a
template (the asset tools would ask about the package path in a dialog, the factory for a template in another). Its
nodes are added and wired through the engine's PCG graph calls (UPCGGraph: add a node, add an edge, by pin labels),
then its editor is opened as a double-click opens it. A node's settings are written before the node is made from them,
so the node comes with the pin From Input adds (In on the Get Road nodes, Roads on Project To Road), as the editor
makes it when a person picks From Input.

The editor opens a graph zoomed to fit all of its nodes, the graph's own Input and Output nodes too: they are laid
beside the four (Input above Get Road Info, Output right of the column), so the fit stays near a zoom of 1. The editor's
side tabs (its preview viewport, Debug Object, Attributes and the tabs behind them) are closed, so the graph and the
Details of the selected node take the window.
"""

import unreal

from docs_capture import runner as r
from docs_capture import callouts as co
from docs_capture.ue import CaptureError

import profile_windows

GRAPH_NAME = "PCG_RoadsFromInput"
STILL = "pcg-roads-from-input"
FILE = "img/integrations/pcg-roads-from-input.png"
FRAMES = 20
# EPCGActorFilter: Self, Parent, Root, AllWorldActors, Original, FromInput.
ACTOR_FILTER_FROM_INPUT = 5

GET_ROAD_INFO = "Get Road Info"
LANE_DATA = "Get Road Lane Data"
SURFACE = "Get Road Surface"
PROJECT = "Project To Road"
# The node whose Details the picture shows (its Actor Filter).
SHOWN_NODE = LANE_DATA
ACTOR_FILTER = "Actor Filter"
FROM_INPUT = "From Input"
ROADS_PIN = "Roads"
DETAILS_TAB = "Details"
GRAPH_TAB = "Graph"
OUT_PIN = "Out"
IN_PIN = "In"

# Graph positions (graph units; a zoom of 1 is a window pixel): the source on the left, the three road nodes in a
# column, the graph's Input above the source and its Output right of the column.
SOURCE_AT = (0, 150)
COLUMN_X = 300
ROW_Y = (0, 150, 300)
INPUT_AT = (0, 0)
OUTPUT_AT = (560, 150)
# The PCG editor's tabs beside the graph and its Details, closed for the picture.
SIDE_TABS = ("Viewport", "Debug Object", "Attributes", "Graph Parameters", "Profiling", "Find", "Message Log")
CLOSE_ROUNDS = 8

# name -> (settings class, position, Actor Filter From Input, the pin Get Road Info is wired into)
NODES = {
    GET_ROAD_INFO: ("PCGGetRoadInfoSettings", SOURCE_AT, False, None),
    LANE_DATA: ("PCGGetRoadLaneDataSettings", (COLUMN_X, ROW_Y[0]), True, IN_PIN),
    SURFACE: ("PCGGetRoadSurfaceDataSettings", (COLUMN_X, ROW_Y[1]), True, IN_PIN),
    PROJECT: ("PCGProjectToRoadSettings", (COLUMN_X, ROW_Y[2]), True, ROADS_PIN),
}

S = {"graph": None, "nodes": {}, "made": 0}


class GraphEditor(profile_windows.AssetEditor):
    """The asset editor of the graph made here: the graph is held, not loaded by its path."""

    def asset(self):
        if S["graph"] is None:
            raise CaptureError("no PCG graph made yet")
        return S["graph"]


editor = GraphEditor(None)


def _from_input():
    """Actor Filter's From Input, by its Python enum or, where the enum has none, by its value."""
    actor_filter = getattr(unreal, "PCGActorFilter", None)
    return actor_filter.FROM_INPUT if actor_filter is not None else ACTOR_FILTER_FROM_INPUT


def _settings_class(name):
    cls = getattr(unreal, name, None)
    if cls is None:
        raise CaptureError(f"no class unreal.{name}; PCG road settings known: "
                           f"{sorted(n for n in dir(unreal) if n.startswith('PCG') and 'Road' in n)}")
    return cls


def new_graph():
    S["made"] += 1
    name = GRAPH_NAME if S["made"] == 1 else f"{GRAPH_NAME}_{S['made']}"
    graph = unreal.new_object(unreal.PCGGraph, name=name)
    if graph is None:
        raise CaptureError("no PCG graph made")
    S["graph"] = graph
    editor.path = graph.get_path_name()
    unreal.log(f"[docs_capture] PCG graph made in memory: {editor.path}")


def _node(graph, name):
    class_name, at, from_input, _ = NODES[name]
    template = unreal.new_object(_settings_class(class_name), outer=graph)
    if from_input:
        selector = template.get_editor_property("actor_selector")
        selector.set_editor_property("actor_filter", _from_input())
        template.set_editor_property("actor_selector", selector)
    made = graph.add_node_copy(template)
    node = made[0] if isinstance(made, tuple) else made
    if node is None:
        raise CaptureError(f"no node {name} added")
    node.set_node_position(int(at[0]), int(at[1]))
    return node


def add_nodes():
    graph = S["graph"]
    S["nodes"] = {name: _node(graph, name) for name in NODES}
    graph.get_input_node().set_node_position(*INPUT_AT)
    graph.get_output_node().set_node_position(*OUTPUT_AT)
    for name, node in S["nodes"].items():
        selector = node.get_settings().get_editor_property("actor_selector")
        unreal.log(f"[docs_capture] PCG node {name}: Actor Filter {selector.get_editor_property('actor_filter')}")


def wire():
    graph, nodes = S["graph"], S["nodes"]
    for name, (_, _, _, pin) in NODES.items():
        if pin is not None:
            graph.add_edge(nodes[GET_ROAD_INFO], OUT_PIN, nodes[name], pin)
    edges = graph.get_all_edges()
    wired = len([pin for (_, _, _, pin) in NODES.values() if pin])
    unreal.log(f"[docs_capture] PCG graph: {len(edges)} edges (want {wired})")
    if len(edges) != wired:
        raise CaptureError(f"the PCG graph has {len(edges)} edges, not {wired}: a pin label is wrong (see the log)")


def log_tabs(rn):
    unreal.log(f"[docs_capture] PCG editor: windows {rn.ed.other_windows()}; tabs {rn.ed.visible_tabs()}")
    return
    yield


def close_side_tabs(rn):
    """Closes the side tabs; a tab that stood behind a closed one comes to the front, so it rounds until none is left."""
    for _ in range(CLOSE_ROUNDS):
        shown = [label for label in SIDE_TABS if label in rn.ed.visible_tabs()]
        if not shown:
            return
        for label in shown:
            rn.ed.close_tab(label)
        for _ in range(3):
            yield
    raise CaptureError(f"side tabs still open: {[label for label in SIDE_TABS if label in rn.ed.visible_tabs()]}")


def steps():
    """The graph made, its editor opened, the shown node selected (its Details show Actor Filter), the window taken
    with its three callouts, the editor closed."""
    return [
        r.call(new_graph),
        r.call(add_nodes),
        r.call(wire),
        editor.open(),
        close_side_tabs,
        r.wait(FRAMES),
        log_tabs,
        r.click(r.Text(SHOWN_NODE, tab=GRAPH_TAB)), r.wait(FRAMES),
        *profile_windows.editor_still(editor, STILL),
        co.mark(STILL,
                co.Callout(r.Text(GET_ROAD_INFO, tab=GRAPH_TAB), side="above"),
                co.Callout(co.Around(r.Text(ACTOR_FILTER, tab=DETAILS_TAB), r.Text(FROM_INPUT, tab=DETAILS_TAB)),
                           box=True),
                co.Callout(r.Text(ROADS_PIN, tab=GRAPH_TAB), side="right")),
        editor.close(),
    ]


def picture():
    return r.picture(STILL, FILE, crop="dialog")
