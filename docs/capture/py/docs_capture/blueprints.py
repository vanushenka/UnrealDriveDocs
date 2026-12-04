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

import unreal

from .ue import CaptureError

# A package path no save reaches: the Blueprint lives in memory for the session only.
TEMP_DIR = "/Temp/DocsCapture"
STANDARD_MACROS = "/Engine/EditorBlueprintResources/StandardMacros.StandardMacros"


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
            self.editor = unreal.BlueprintGraphEditor.get_graph_editor_by_name(blueprint, graph_name)
        if self.editor is None:
            raise CaptureError(f"no graph editor for {blueprint.get_name()}'s graph {graph_name or 'EventGraph'}")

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

    def value(self, node, pin, text):
        """An input pin's default value as the editor types it ("350", "true", an object path)."""
        if not self.pin(node, pin).set_pin_value(text):
            raise CaptureError(f"{node.get_node_title()}.{pin} does not take {text!r}")

    def compile(self):
        """Compiles the Blueprint, so the graph shows no stale-node warnings."""
        unreal.BlueprintEditorLibrary.compile_blueprint(self.blueprint)
