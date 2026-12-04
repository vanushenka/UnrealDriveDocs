"""The pictures of traffic/TrafficController.md (shot list: docs/capture/shots/junctions/TrafficController.json).

The crossing of model/crossing.mrn with a vehicle light on the last metre of every entering lane and a Meta Traffic
Controller on the approaches' actor, two phases (north-south green, east-west green) -- read from a copy of the model
document that adds them (a script cannot set a signal's id or a controller's links). The controller is selected as a
person selects it: its actor, then its row in the Details panel's components tree.

traffic-controller-preview: all four lights linked; three-quarter camera, schematic view, the viewport.
traffic-controller-phases: the same controller's Details panel, cut to its phase editor (the first phase is the one
previewed, selected in the list).
traffic-controller-link: the crossing laid again with the west approach's light not linked; it is right-clicked and
linked with Link to; it takes its colour in the previewed phase.
"""

import importlib
import os
import sys

import unreal

CAPTURE_ROOT = os.environ.get("DOCS_CAPTURE_ROOT") or os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(CAPTURE_ROOT, "py"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
# The signal and controller types, shared with the roads pages.
sys.path.insert(0, os.path.join(CAPTURE_ROOT, "storyboards", "roads"))

import docs_capture.ue
import docs_capture.runner
import docs_capture.scenes
import docs_capture.cameras
import docs_capture.metaroad
import docs_capture.callouts
import roads_scenes
import junction_scenes
for module in (docs_capture.ue, docs_capture.runner, docs_capture.scenes, docs_capture.cameras, docs_capture.metaroad,
               docs_capture.callouts, roads_scenes, junction_scenes):
    importlib.reload(module)   # Several boards run in one editor: each reloads the library.
from docs_capture import cameras
from docs_capture import callouts as co
from docs_capture import metaroad as mr
from docs_capture import runner as r
from docs_capture.ue import CaptureError

NAME = "TrafficController"
OUT_DIR = r.default_out_dir(os.path.join(CAPTURE_ROOT, "out", NAME))
CENTRE = (0.0, 0.0, 0.0)
# The crossing framed close: its four lights fill most of the viewport. A head is a disc of a fixed size on screen,
# so a closer camera makes the poles, the lanes and the lines along them bigger, not the heads.
FRAME_CM = 3000.0
SELECT_FRAMES = 10
REST = r.ViewportFrac(0.98, 0.97)
S = {"scene": None}

DETAILS_TAB_ID = "LevelEditorSelectionDetails"
DETAILS_TAB = "Details"
# The tree begins this far (window pixels) under the panel's title.
TREE_BELOW_TITLE_PX = 50.0
TREE_SCROLL_NOTCHES = 3
TREE_SCROLLS = 10
# The property list is scrolled over this point of the Details tab (fractions of its size): below the components tree.
PROPERTIES_AT = (0.5, 0.75)
PROPERTY_SCROLL_NOTCHES = 3
PROPERTY_SCROLLS = 12
# The phase editor's texts.
CATEGORY = "Traffic Controller"
PHASES_CAPTION = "Phases"
ADD = "Add"
DUPLICATE = "Duplicate"
STATES_CAPTION = f"Signal States — {junction_scenes.PHASE_NAMES[0]}"
STATES = ("Green", "Red")
MAX_SIGNAL_ROWS = 8
# Window pixels: two texts on one row differ in height by less than this; the cut keeps this much round the editor.
SAME_ROW_PX = 8.0
CROP_PAD_PX = 8.0
# The disc of the first phase's row sits on the caption's row this far right of the caption's left (the caption's
# text block fills the row up to Add).
PHASE_DISC_AFTER_CAPTION_PX = 80.0
# Above the category's header the cut keeps room for the disc that marks Add and Duplicate from above.
CROP_TOP_PX = 16.0
# The west approach's light is the one linked in the video: the nearest to the three-quarter camera.
UNLINKED_APPROACH = 2
LINK_TO = f"Link to {roads_scenes.CONTROLLER_NAME}"
LINKED_STATE = "RED"
# Where the light is right-clicked: the pixel nearest its head that hits the light (its pole is a thin line), searched
# this many window pixels round the head and down its pole.
SIGNAL_PROXY = "HMetaTrafficSignalProxy"
SEARCH_SIDE_PX = 4
SEARCH_STEP_PX = 2
GLIDE_FRAMES = 14
MENU_FRAMES = 18
SHOWN_FRAMES = 20
# In the video the pointer waits on the ground beside the light it links, this far (window pixels) right of and below
# the light's head, and comes back there once it is linked.
BESIDE_LIGHT_PX = (110.0, 90.0)

PHASES_PICTURE = r.picture("phases", "img/junctions/traffic-controller-phases.png", crop="frame")


def build(unlinked=()):
    def run():
        docs_capture.scenes.new_stage()
        S["scene"] = junction_scenes.crossing_with_signals(OUT_DIR, unlinked)
    return run


def select_controller_actor():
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


def controller_selected():
    selected = [type(o).__name__ for o in unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
                .get_selection_set().get_selected_objects(unreal.ActorComponent)]
    unreal.log(f"[docs_capture] selected components {selected}")
    return "MetaTrafficController" in selected


def select_controller():
    """The controller selected as a person selects it: its actor, then its row in the Details panel's components tree
    (scrolled down a step at a time, as the wheel over it does, until the row shows). The Details panel stays open."""
    return [
        r.call(select_controller_actor),
        r.open_tab(DETAILS_TAB_ID),
        r.wait(SELECT_FRAMES),
        *[r.when(controller_row_hidden, r.wheel(-TREE_SCROLL_NOTCHES, over_the_tree)) for _ in range(TREE_SCROLLS)],
        r.click(controller_row),
        r.wait(SELECT_FRAMES),
        r.check(controller_selected, "the click in the components tree did not select the controller"),
    ]


# -- the phase editor in the Details panel ----------------------------------------------------------------------------

def _texts(rn, text):
    """Every rectangle of a text on screen in the Details tab."""
    found = []
    for index in range(MAX_SIGNAL_ROWS * 2):
        rect = rn.ed.find_text(text, DETAILS_TAB, index)
        if rect is None:
            break
        found.append(rect)
    return found


def _on_the_row_of(rn, text, anchor):
    """The rectangle of `text` on the row of the text `anchor` (the Details panel shows some labels twice)."""
    anchors = _texts(rn, anchor)
    for rect in _texts(rn, text):
        if any(abs(rect[1] - a[1]) < SAME_ROW_PX for a in anchors):
            return rect
    return None


def _phase_editor(rn):
    """The phase editor's rectangles: the Phases caption, Add, Duplicate, the Signal States caption, and the state
    drop-downs' texts from top to bottom; None while a part of it is off the panel."""
    caption = _on_the_row_of(rn, PHASES_CAPTION, ADD)
    states_caption = rn.ed.find_text(STATES_CAPTION, DETAILS_TAB, 0)
    states = sorted((rect for text in STATES for rect in _texts(rn, text)
                     if states_caption is not None and rect[1] > states_caption[1]), key=lambda rect: rect[1])
    if caption is None or states_caption is None or not states:
        return None
    tab = rn.ed.tab_rect(DETAILS_TAB)
    if states[-1][1] + states[-1][3] + CROP_PAD_PX > tab[1] + tab[3]:
        return None
    return {"caption": caption, "add": _on_the_row_of(rn, ADD, PHASES_CAPTION),
            "duplicate": _on_the_row_of(rn, DUPLICATE, PHASES_CAPTION), "states_caption": states_caption,
            "states": states, "tab": tab}


def show_phase_editor():
    """The Details panel's property list scrolled, as the wheel over it does, until the whole phase editor shows."""
    def step(rn):
        for _ in range(PROPERTY_SCROLLS):
            if _phase_editor(rn) is not None:
                return
            x, y, w, h = rn.ed.tab_rect(DETAILS_TAB)
            rn.ed.wheel(x + w * PROPERTIES_AT[0], y + h * PROPERTIES_AT[1], -PROPERTY_SCROLL_NOTCHES)
            for _ in range(SELECT_FRAMES):
                yield
        raise CaptureError("the phase editor did not come whole into the Details panel")
    return step


def mark_and_cut_phases():
    """The callouts of the phase editor, and the frame the picture is cut to: the Details panel's width, from the
    Traffic Controller category's header to the last signal's state."""
    def step(rn):
        editor = _phase_editor(rn)
        if editor is None:
            raise CaptureError("the phase editor is not whole on screen at the still")
        caption, states_caption, states, tab = editor["caption"], editor["states_caption"], editor["states"], editor["tab"]
        add, duplicate = editor["add"], editor["duplicate"]
        # The first phase's row: under the Phases caption, as tall as the caption's row, across the panel. Its disc sits
        # on the caption's row, between the caption's text and Add.
        row_top = caption[1] + caption[3] + CROP_PAD_PX
        first_phase = (caption[0], row_top, tab[0] + tab[2] - caption[0] - CROP_PAD_PX * 4, caption[3] + CROP_PAD_PX)
        phase_disc = (caption[0] + PHASE_DISC_AFTER_CAPTION_PX - (first_phase[0] + first_phase[2] / 2.0),
                      (caption[1] + caption[3] / 2.0) - (first_phase[1] + first_phase[3] / 2.0))
        # Signal States: a row per linked light, from the first state drop-down to the last; the caption stays above
        # the box, so the drop-down's disc can sit on the caption's row.
        first, last = states[0], states[-1]
        states_box = co.Rect(states_caption[0], first[1], states_caption[2], last[1] + last[3] - first[1])
        yield from co.mark(
            "phases",
            co.Callout(co.Around(co.Rect(*add), co.Rect(*duplicate)), box=True, side="above"),
            co.Callout(co.Rect(*first_phase), box=True, offset=phase_disc),
            co.Callout(states_box, box=True, side="right"),
            co.Callout(co.Rect(*first), side="above"))(rn)
        category = _on_the_row_of(rn, CATEGORY, CATEGORY)
        top = (category[1] if category is not None and category[1] < caption[1] else caption[1]) - CROP_TOP_PX
        bottom = last[1] + last[3] + CROP_PAD_PX
        yield from co.frame("phases", co.Rect(tab[0], top, tab[2], bottom - top), pad=0)(rn)
    return step


# -- the light linked by its right-click menu -------------------------------------------------------------------------

def unlinked_light(rn):
    """The pixel nearest the head of the light not linked that hits it."""
    base, head = S["scene"].signals[S["scene"].approaches[UNLINKED_APPROACH]]
    hx, hy = rn.ed.world_to_window(head)
    bx, by = rn.ed.world_to_window(base)
    steps = max(1, int(abs(by - hy) / SEARCH_STEP_PX))
    for k in range(steps + 1):
        t = k / steps
        px, py = hx + (bx - hx) * t, hy + (by - hy) * t
        for dx in range(-SEARCH_SIDE_PX, SEARCH_SIDE_PX + 1, SEARCH_STEP_PX):
            if SIGNAL_PROXY in rn.ed.describe_hit_proxy_at(px + dx, py):
                unreal.log(f"[docs_capture] the light hit at ({px + dx:.0f}, {py:.0f}), head at ({hx:.0f}, {hy:.0f})")
                return (px + dx, py)
    raise CaptureError(f"no pixel between the light's head ({hx:.0f}, {hy:.0f}) and its foot ({bx:.0f}, {by:.0f}) "
                       f"hits it: {rn.ed.describe_hit_proxy_at(hx, hy)}")


def unlinked_light_state():
    """The state the controller gives the light not linked yet: Off while it is not linked; Red once linked (a light
    starts Red in every phase)."""
    signal_id = S["scene"].signal_ids[S["scene"].approaches[UNLINKED_APPROACH]]
    guid, parsed = unreal.GuidLibrary.parse_string_to_guid(signal_id)
    if not parsed:
        raise CaptureError(f"the light's id {signal_id} is no guid")
    state = str(S["scene"].controller.get_signal_state(guid))
    unreal.log(f"[docs_capture] the west light's state: {state}")
    return state


def beside_the_light(rn):
    """The pointer's place before and after the link: on the ground beside the light not linked, not over its head."""
    base, head = S["scene"].signals[S["scene"].approaches[UNLINKED_APPROACH]]
    hx, hy = rn.ed.world_to_window(head)
    return (hx + BESIDE_LIGHT_PX[0], hy + BESIDE_LIGHT_PX[1])


def light_turned_red():
    return LINKED_STATE in unlinked_light_state().upper()


def light_not_red():
    return not light_turned_red()


preview = [
    r.call(build()),
    *mr.enter(),
    r.camera(*cameras.three_quarter(CENTRE, FRAME_CM), settle=10),
    *mr.view(mr.VIEW_SCHEMATIC),
    *select_controller(),
    # The Details panel closed for the viewport still: docked beside the viewport it narrows the view.
    r.close_tabs(DETAILS_TAB),
    r.wait(SELECT_FRAMES),
    r.check(controller_selected, "the controller is no longer selected"),
    r.jump(REST),
    r.wait(SELECT_FRAMES),
    r.still("preview"),
]

phases = [
    r.open_tab(DETAILS_TAB_ID),
    r.wait(SELECT_FRAMES),
    r.check(controller_selected, "the controller is no longer selected"),
    show_phase_editor(),
    r.jump(REST),
    r.wait(SELECT_FRAMES),
    r.still("phases"),
    mark_and_cut_phases(),
    r.close_tabs(DETAILS_TAB),
]

link = [
    r.call(build(unlinked=(UNLINKED_APPROACH,))),
    *mr.enter(),
    r.camera(*cameras.three_quarter(CENTRE, FRAME_CM), settle=10),
    *mr.view(mr.VIEW_SCHEMATIC),
    *select_controller(),
    r.close_tabs(DETAILS_TAB),
    r.wait(SELECT_FRAMES),
    r.check(controller_selected, "the controller is no longer selected"),
    r.check(light_not_red, "the west light is linked before Link to"),
    r.jump(beside_the_light),
    r.gizmo(False),
    r.wait(SELECT_FRAMES),
    r.record("link", "window"),
    r.click(unlinked_light, button="right", frames=GLIDE_FRAMES),
    r.wait(MENU_FRAMES),
    r.click(r.Text(LINK_TO), frames=GLIDE_FRAMES),
    r.wait(SHOWN_FRAMES),
    r.move(beside_the_light, frames=GLIDE_FRAMES),
    r.wait(SHOWN_FRAMES),
    r.stop(),
    r.check(light_turned_red, "Link to did not link the west light"),
]


r.run([r.window()] + preview + phases + link, out_dir=OUT_DIR, name=NAME, deliver=[
    r.picture("preview", "img/junctions/traffic-controller-preview.png", crop="viewport"),
    PHASES_PICTURE,
    r.video("link", "img/junctions/traffic-controller-link.mp4", crop="panel+viewport"),
])
