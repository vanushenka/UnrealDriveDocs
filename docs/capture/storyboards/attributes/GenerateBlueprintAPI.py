"""The pictures of attributes/GenerateBlueprintAPI.md (shot list: docs/capture/shots/attributes/GenerateBlueprintAPI.json).

The plugin's sample Generate profile InstancedmeshSample opened in the Blueprint editor, a window of its own, on its
GenerateAsset graph (Calc Slice Transform At Spline Offset and Add Generated Component): the window alone. The graph
is the sample's own, as it ships: nothing is laid by script.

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
import docs_capture.metaroad
import profile_windows
for module in (docs_capture.ue, docs_capture.runner, docs_capture.metaroad, profile_windows):
    importlib.reload(module)   # Several boards run in one editor: each reloads the library.
import unreal
from docs_capture import metaroad as mr
from docs_capture import runner as r
from docs_capture.ue import CaptureError
import profile_windows as pw

NAME = "GenerateBlueprintAPI"
OUT_DIR = r.default_out_dir(os.path.join(CAPTURE_ROOT, "out", NAME))

SAMPLE = pw.PROFILES + "/Custom/InstancedmeshSample"
# The graph of the GenerateAsset override: the event's function name, or its display name.
GRAPH_NAMES = ("ReceiveGenerateAsset", "GenerateAsset")
OPENED_STILL = "opened"
GRAPH_STILL = "graph"
GRAPH_FRAMES = 30
editor = pw.AssetEditor(SAMPLE)


def open_graph():
    """The GenerateAsset graph brought to the front of the sample's editor, as a double-click on it in My Blueprint
    does."""
    blueprint = editor.asset()
    graphs = [unreal.BlueprintEditorLibrary.find_graph(blueprint, name) for name in GRAPH_NAMES]
    graph = next((g for g in graphs if g is not None), None)
    if graph is None:
        raise CaptureError(f"{SAMPLE} has no graph named {GRAPH_NAMES}")
    unreal.log(f"[docs_capture] opening the graph {graph.get_name()} of {SAMPLE}")
    unreal.get_editor_subsystem(unreal.AssetEditorSubsystem).open_editor_for_assets([graph])


def follow_title(rn):
    """The Blueprint editor's window takes the title of the graph in front: the still follows it, the one window beside
    the main one."""
    titles = pw.window_titles(rn)
    if len(titles) != 1:
        raise CaptureError(f"{len(titles)} windows beside the main one after opening the graph: {rn.ed.other_windows()}")
    editor.window.title = titles[0]
    return
    yield


def close_editor():
    """The editor closed however the board ends: a window left open takes the next board's clicks."""
    unreal.get_editor_subsystem(unreal.AssetEditorSubsystem).close_all_editors_for_asset(editor.asset())


r.run([
    r.window(),
    *mr.enter(),
    editor.open(),
    *pw.editor_still(editor, OPENED_STILL),
    r.call(open_graph),
    r.wait(GRAPH_FRAMES),
    follow_title,
    *pw.editor_still(editor, GRAPH_STILL),
    editor.close(),
], out_dir=OUT_DIR, name=NAME, on_finish=[close_editor], deliver=[
    r.picture(GRAPH_STILL, "img/attributes/generate-blueprint-graph.png", crop="dialog"),
])
