"""The pictures of traffic/TrafficController.md (shot list: docs/capture/shots/junctions/TrafficController.json).

traffic-controller-preview: the crossing of model/crossing.mrn with a vehicle light on the last metre of every entering
lane and a Meta Traffic Controller on the junction's actor that links all four, two phases (north-south green,
east-west green) -- read from a copy of the model document that adds them (a script cannot set a signal's id or a
controller's links). The controller component selected by a click on its row in the Details panel's components tree.
Three-quarter camera, schematic view, the viewport.
"""

import importlib
import os
import sys

import unreal

CAPTURE_ROOT = os.environ.get("DOCS_CAPTURE_ROOT") or os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(CAPTURE_ROOT, "py"))
# The scenes laid through the plugin's library or a model document, shared with the roads pages.
sys.path.insert(0, os.path.join(CAPTURE_ROOT, "storyboards", "roads"))

import docs_capture.ue
import docs_capture.runner
import docs_capture.scenes
import docs_capture.cameras
import docs_capture.metaroad
import roads_scenes
for module in (docs_capture.ue, docs_capture.runner, docs_capture.scenes, docs_capture.cameras, docs_capture.metaroad,
               roads_scenes):
    importlib.reload(module)   # Several boards run in one editor: each reloads the library.
from docs_capture import cameras
from docs_capture import metaroad as mr
from docs_capture import runner as r
from docs_capture.ue import CaptureError

NAME = "TrafficController"
OUT_DIR = r.default_out_dir(os.path.join(CAPTURE_ROOT, "out", NAME))
CENTRE = (0.0, 0.0, 0.0)
FRAME_CM = 4400.0
SELECT_FRAMES = 10
REST = r.ViewportFrac(0.98, 0.97)
S = {"scene": None}


def build():
    docs_capture.scenes.new_stage()
    S["scene"] = roads_scenes.crossing_with_signals(OUT_DIR)


DETAILS_TAB_ID = "LevelEditorSelectionDetails"
DETAILS_TAB = "Details"
# The tree begins this far (window pixels) under the panel's title.
TREE_BELOW_TITLE_PX = 50.0
TREE_SCROLL_NOTCHES = 3
TREE_SCROLLS = 10


def select_junction_actor():
    controller = S["scene"].controller
    unreal.get_editor_subsystem(unreal.EditorActorSubsystem).set_selected_level_actors([controller.get_owner()])
    unreal.log(f"[docs_capture] controller {controller.get_name()} on {controller.get_owner().get_actor_label()}")


def _controller_rect(rn):
    controller = S["scene"].controller
    for name in (controller.get_name(), roads_scenes.CONTROLLER_NAME):
        rect = rn.ed.find_text(name, DETAILS_TAB, 0)
        if rect is not None:
            return rect
    return None


def controller_row(rn):
    """The controller's row in the Details panel's components tree."""
    rect = _controller_rect(rn)
    if rect is None:
        raise CaptureError(f"no row of the controller {S['scene'].controller.get_name()} in the Details panel")
    x, y, w, h = rect
    return (x + w / 2.0, y + h / 2.0)


def controller_row_hidden():
    controller = S["scene"].controller
    return not any(r.text_visible(name, DETAILS_TAB)() for name in (controller.get_name(), roads_scenes.CONTROLLER_NAME))


def over_the_tree(rn):
    """A point over the components tree: under the Details panel's title, the label of the selected actor."""
    x, y, w, h = rn.ed.find_text(S["scene"].controller.get_owner().get_actor_label(), DETAILS_TAB, 0)
    return (x + w / 2.0, y + h + TREE_BELOW_TITLE_PX)


def scroll_tree_down():
    """The components tree scrolled down a step, as the wheel over it does: the roads' rows come first."""
    return r.when(controller_row_hidden, r.wheel(-TREE_SCROLL_NOTCHES, over_the_tree))


def controller_selected():
    selected = [type(o).__name__ for o in unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
                .get_selection_set().get_selected_objects(unreal.ActorComponent)]
    unreal.log(f"[docs_capture] selected components {selected}")
    return "MetaTrafficController" in selected


preview = [
    r.call(build),
    *mr.enter(),
    r.camera(*cameras.three_quarter(CENTRE, FRAME_CM), settle=10),
    *mr.view(mr.VIEW_SCHEMATIC),
    # The controller selected as a person selects it: its actor, then its row in the Details panel's components tree.
    r.call(select_junction_actor),
    r.open_tab(DETAILS_TAB_ID),
    r.wait(SELECT_FRAMES),
    *[scroll_tree_down() for _ in range(TREE_SCROLLS)],
    r.click(controller_row),
    r.wait(SELECT_FRAMES),
    # The Details panel closed again: docked beside the viewport it narrows the view.
    r.close_tabs(DETAILS_TAB),
    r.wait(SELECT_FRAMES),
    r.check(controller_selected, "the click in the components tree did not select the controller"),
    r.jump(REST),
    r.wait(SELECT_FRAMES),
    r.still("preview"),
]


r.run([r.window()] + preview, out_dir=OUT_DIR, name=NAME, deliver=[
    r.picture("preview", "img/junctions/traffic-controller-preview.png", crop="viewport"),
])
