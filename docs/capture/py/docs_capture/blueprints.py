"""Blueprint graphs laid by a script for a picture of the Blueprint editor: a Blueprint made in a package that is never
saved, nodes added to its event graph and wired by pin names, then its editor opened and its window taken.

    from docs_capture import blueprints as bp
    graph = bp.Graph(bp.new_blueprint("BP_RuntimeRoad", unreal.Actor))
    begin = graph.event("ReceiveBeginPlay", (0, 0))
    spawn = graph.call("/Script/MetaRoad.MetaRoadRuntimeBuildHost.SpawnRuntimeRoad", (300, 0))
    graph.connect(begin, "then", spawn, "execute")
    graph.compile()

The nodes are the engine's own (UBlueprintGraphEditor, UBlueprintEditorLibrary: what the editor's Blueprint scripting
offers); a node's pins are named as the engine names them (PinName, not the label a node draws: "then", "execute",
"ReturnValue", a parameter's name). Every call fails loudly with the names it could have used. The editor is opened and
closed as any asset editor (storyboards/profiles/profile_windows.py: AssetEditor, editor_still).
"""

import re

import unreal

from .ue import CaptureError

# A package path no save reaches: the Blueprint lives in memory for the session only.
TEMP_DIR = "/Temp/DocsCapture"
STANDARD_MACROS = "/Engine/EditorBlueprintResources/StandardMacros.StandardMacros"
# A reroute node's size in graph units (SGraphNodeKnot's spacer): its position is its top-left corner.
REROUTE_SIZE = (42, 24)


def new_blueprint(name, parent_class):
    """A Blueprint of `parent_class` (a class, e.g. unreal.Actor) named `name`, in a package that is never saved. A second
    one of the same name in the same session gets a number after it."""
    path, number = f"{TEMP_DIR}/{name}", 1
    while unreal.EditorAssetLibrary.does_asset_exist(path):
        number += 1
        path = f"{TEMP_DIR}/{name}_{number}"
    made = unreal.BlueprintEditorLibrary.create_blueprint_asset_with_parent(path, parent_class)
    if made is None:
        raise CaptureError(f"no Blueprint of {parent_class} at {path} (the Output Log under LogBlueprintEditorLib says why)")
    return made


def asset_path(blueprint):
    """The object path an asset editor opens (profile_windows.AssetEditor(path))."""
    return blueprint.get_path_name()


COMPILER_RESULTS_TAB = "Compiler Results"


def close_compiler_results(rn):
    """A step: the Blueprint editor's Compiler Results tab closed, so the graph panel takes its height. The editor opens
    it after a compile and the host's layout keeps it, so it may be open or not."""
    if COMPILER_RESULTS_TAB in rn.ed.visible_tabs():
        rn.ed.close_tab(COMPILER_RESULTS_TAB)
    return
    yield


_WINDOW_LINE = re.compile(r"^'(.*)' at \([-\d]+, [-\d]+\), (\d+) x (\d+)$")
FIT_FRAMES = 30
FIT_SLACK_PX = 6


def _window_size(rn, title):
    sizes = [(int(m.group(2)), int(m.group(3))) for m in (_WINDOW_LINE.match(line) for line in rn.ed.other_windows())
             if m and m.group(1) == title]
    if len(sizes) != 1:
        raise CaptureError(f"no single window {title!r}: {rn.ed.other_windows()}")
    return sizes[0]


def fit_panel(window, tab, width, height=None):
    """A step: the editor's window (a runner.Window whose title is known by now) resized so the graph panel, the tab
    `tab` (a runner.Tab), is `width` x `height` physical pixels (height None: the window's height kept). A graph laid
    out to fit that panel at 1:1 keeps its pin text readable in a picture of the panel at the page width. The panel's
    size follows the window's along a line (the columns beside it are fixed or proportional): a trial size measures
    the line, the second size lands on the target."""
    def step(rn):
        title = window.title
        size = list(_window_size(rn, title))
        panel = list(rn.ed.tab_rect(tab.label)[2:])
        target = [width, panel[1] if height is None else height]
        trial = [size[i] + target[i] - panel[i] for i in (0, 1)]
        rn.ed.reshape_titled_window(title, *trial)
        for _ in range(FIT_FRAMES):
            yield
        trial_panel = list(rn.ed.tab_rect(tab.label)[2:])
        final = list(size)
        for i in (0, 1):
            if target[i] == panel[i]:
                continue
            if trial_panel[i] == panel[i]:
                raise CaptureError(f"the graph panel kept its size {panel} when the window went from {size} to {trial}")
            final[i] = round(size[i] + (target[i] - panel[i]) * (trial[i] - size[i]) / (trial_panel[i] - panel[i]))
        rn.ed.reshape_titled_window(title, *final)
        for _ in range(FIT_FRAMES):
            yield
        landed = list(rn.ed.tab_rect(tab.label)[2:])
        unreal.log(f"[docs_capture] graph panel {panel} -> {trial_panel} -> {landed} (window {size} -> {trial} -> {final})")
        if any(abs(landed[i] - target[i]) > FIT_SLACK_PX for i in (0, 1)):
            raise CaptureError(f"the graph panel is {landed}, not {target}")
    return step


CENTRE_FRAMES = 40
CENTRE_SETTLE_FRAMES = 20


def centre_on(graph, at):
    """A step: the graph panel's view centred on the graph position `at` at the zoom it has (a new graph opens at 1:1).
    `graph` is a function returning the Graph, made by an earlier step. A reroute node put at `at` is brought into focus
    (the view scrolls to it and selects it), then taken out again; click an empty spot afterwards to leave nothing
    selected."""
    def step(rn):
        g = graph()
        anchor = g.reroute(at)
        rn.ed.focus_in_blueprint_editor(anchor)
        for _ in range(CENTRE_FRAMES):
            yield
        g.editor.remove_nodes([anchor])
        for _ in range(CENTRE_SETTLE_FRAMES):
            yield
    return step


def _point(at):
    return unreal.IntPoint(int(at[0]), int(at[1]))


class Graph:
    """The event graph of a Blueprint (or its graph named `graph_name`), its nodes added at graph positions (x, y)."""

    def __init__(self, blueprint, graph_name=None):
        self.blueprint = blueprint
        if graph_name is None:
            graph = unreal.BlueprintEditorLibrary.find_event_graph(blueprint)
            if graph is None:
                raise CaptureError(f"{blueprint.get_name()} has no event graph")
            self.editor = unreal.BlueprintGraphEditor.get_graph_editor(graph)
        else:
            graph = unreal.BlueprintEditorLibrary.find_graph(blueprint, graph_name)
            self.editor = unreal.BlueprintGraphEditor.get_graph_editor_by_name(blueprint, graph_name)
        self.graph = graph
        if self.editor is None or graph is None:
            raise CaptureError(f"no graph editor for {blueprint.get_name()}'s graph {graph_name or 'EventGraph'}")

    @classmethod
    def override(cls, blueprint, function_name):
        """The graph of a parent function the Blueprint overrides as a function, not as an event: one that is const or
        has outputs (a Generate profile's "ReceiveGenerateAsset"). Its entry node is entry()."""
        graph = unreal.BlueprintEditorLibrary.add_function_override(blueprint, unreal.Name(function_name))
        if graph is None:
            raise CaptureError(f"{blueprint.get_name()}: its parent has no overridable function {function_name}")
        return cls(blueprint, graph.get_name())

    def entry(self):
        """The function graph's entry node: its pins are the function's parameters and "then"."""
        return self._only(unreal.K2Node_FunctionEntry, "function entry")

    def result(self):
        """The function graph's Return Node ("execute" and the function's outputs)."""
        return self._only(unreal.K2Node_FunctionResult, "return")

    def _only(self, node_class, what):
        found = list(self.editor.list_nodes_of_class(node_class))
        if len(found) != 1:
            raise CaptureError(f"{self.blueprint.get_name()}: {len(found)} {what} nodes in the graph")
        return found[0]

    def _placed(self, node, what, at):
        if node is None:
            raise CaptureError(f"{self.blueprint.get_name()}: no node {what}")
        node.set_node_pos(_point(at))
        return node

    def event(self, name, at):
        """An event the parent class lets a Blueprint implement ("ReceiveBeginPlay", a profile's "GenerateAsset"): the node
        the default graph already holds for it, else a new override."""
        found = self.editor.find_event_node(unreal.Name(name))
        if found is None:
            found = unreal.BlueprintEditorLibrary.add_event_override(self.blueprint, unreal.Name(name), _point(at))
        return self._placed(found, f"for the event {name}", at)

    def remove_events(self, *names):
        """Takes out the greyed event nodes a new Blueprint's graph starts with ("ReceiveActorBeginOverlap",
        "ReceiveTick"), where the picture shows only its own nodes."""
        for name in names:
            found = self.editor.find_event_node(unreal.Name(name))
            if found is None:
                raise CaptureError(f"{self.blueprint.get_name()}'s graph has no event node {name}")
            self.editor.remove_nodes([found])

    def call(self, function_path, at):
        """A call of a function by its path, "/Script/<Module>.<Class>.<Function>" (the class without its U prefix)."""
        return self._placed(self.editor.add_call_function_node(function_path), f"calling {function_path}", at)

    def macro(self, name, at):
        """A standard macro (ForEachLoop, ForLoop, ...)."""
        return self._placed(self.editor.add_macro_node(f"{STANDARD_MACROS}.{name}"), f"for the macro {name}", at)

    def branch(self, at):
        return self._placed(self.editor.add_branch_node(), "Branch", at)

    def reroute(self, at):
        """A reroute node centred on `at`: a wire that must go back left, or round a node, goes through one or two
        (pins "InputPin" and "OutputPin"; the first wire gives them its type). The action menu does not list it, so the
        capture helper adds it as a double-click on a wire does."""
        top_left = (at[0] - REROUTE_SIZE[0] / 2, at[1] - REROUTE_SIZE[1] / 2)
        sub = unreal.get_editor_subsystem(unreal.DocsCaptureSubsystem)
        node = sub.add_reroute_node(self.graph, _point(top_left))
        if node is None:
            raise CaptureError(f"{self.blueprint.get_name()}: no reroute node (the Output Log under LogDocsCapture says why)")
        return node

    def node(self, type_id, at, declaring_class=None):
        """Any node by the action menu's category and title, e.g. "Utilities|Array|MakeArray" (available_nodes lists
        them)."""
        node = self.editor.create_node_from_name(type_id, unreal.Vector2D(at[0], at[1]), [], declaring_class)
        return self._placed(node, f"of the type {type_id}", at)

    def available_nodes(self, containing=""):
        """The type ids the graph's action menu offers, those containing `containing` (case-insensitive)."""
        return [n for n in self.editor.list_available_nodes([]) if containing.lower() in n.lower()]

    def type_id(self, title):
        """The one type id whose title (the part after the last '|') is `title` without spaces, e.g. "MakeArray",
        "ConstructObjectfromClass"; fails naming the near ones."""
        wanted = title.replace(" ", "").lower()
        ids = list(self.editor.list_available_nodes([]))
        exact = sorted({n for n in ids if n.rsplit("|", 1)[-1].lower() == wanted})
        if len(exact) != 1:
            near = sorted({n for n in ids if wanted in n.lower()})[:12]
            raise CaptureError(f"{len(exact)} node types titled {title!r}: {exact or near}")
        return exact[0]

    def variable(self, name, pin_type):
        """A member variable of the Blueprint (pin_type: unreal.BlueprintEditorLibrary.get_object_reference_type(cls),
        get_struct_type(struct) ...)."""
        if not unreal.BlueprintEditorLibrary.add_member_variable(self.blueprint, unreal.Name(name), pin_type):
            raise CaptureError(f"{self.blueprint.get_name()}: no member variable {name}")

    def get(self, variable, at):
        return self._placed(self.editor.add_get_member_variable_node(unreal.Name(variable)), f"getting {variable}", at)

    def set(self, variable, at):
        return self._placed(self.editor.add_set_member_variable_node(unreal.Name(variable)), f"setting {variable}", at)

    def add_pin(self, node):
        """One more pin on a node that grows them (Make Array, Sequence, a commutative operator)."""
        if not self.editor.add_node_pin(node):
            raise CaptureError(f"{node.get_node_title()} takes no more pins")

    @staticmethod
    def pin(node, name):
        """The node's pin named `name` (its PinName)."""
        pins = list(node.list_all_pins())
        for each in pins:
            if str(each.get_pin_name()) == name:
                return each
        raise CaptureError(f"{node.get_node_title()} has no pin {name!r}; its pins: "
                           f"{[str(p.get_pin_name()) for p in pins]}")

    def connect(self, from_node, from_pin, to_node, to_pin):
        """A wire from an output pin to an input pin."""
        out, into = self.pin(from_node, from_pin), self.pin(to_node, to_pin)
        if not out.try_create_connection(into):
            raise CaptureError(f"{from_node.get_node_title()}.{from_pin} does not connect to "
                               f"{to_node.get_node_title()}.{to_pin} (the pin types differ)")

    def connect_through(self, from_node, from_pin, reroutes, to_node, to_pin):
        """A wire from an output pin to an input pin through reroute nodes centred on the positions `reroutes`, in
        order: the way a wire goes back left, or round a node."""
        knots = [self.reroute(at) for at in reroutes]
        self.connect(from_node, from_pin, knots[0], "InputPin")
        for before, after in zip(knots, knots[1:]):
            self.connect(before, "OutputPin", after, "InputPin")
        self.connect(knots[-1], "OutputPin", to_node, to_pin)

    def value(self, node, pin, text):
        """An input pin's default value as the editor types it ("350", "true", an object path)."""
        if not self.pin(node, pin).set_pin_value(text):
            raise CaptureError(f"{node.get_node_title()}.{pin} does not take {text!r}")

    def compile(self):
        """Compiles the Blueprint, so the graph shows no stale-node warnings."""
        unreal.BlueprintEditorLibrary.compile_blueprint(self.blueprint)
