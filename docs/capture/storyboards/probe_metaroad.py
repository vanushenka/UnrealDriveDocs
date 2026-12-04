"""Probe of the capture tooling with MetaRoad: enters the Meta Road editor mode, captures its panel, opens the Edit
palette and presses its Spline tile by their labels, and selects a road actor when the level has one.

Run in the editor of a project with MetaRoad enabled: py "<repo>/docs/capture/storyboards/probe_metaroad.py"
Output: DOCS_CAPTURE_OUT, else docs/capture/out/probe_metaroad/.
When the panel capture fails, the Output Log (LogDocsCapture) lists the labels of the visible tabs: set PANEL_TAB.
"""

import importlib
import os
import sys

import unreal

CAPTURE_ROOT = os.environ.get("DOCS_CAPTURE_ROOT") or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(CAPTURE_ROOT, "py"))

import docs_capture.ue
import docs_capture.runner
importlib.reload(docs_capture.ue)
importlib.reload(docs_capture.runner)
from docs_capture import runner as r

NAME = "probe_metaroad"
WINDOW_SIZE = (1600, 900)
MODE_ID = "EM_MetaRoadEditorMode"
PANEL_TAB = "Meta Road"
DETAILS_TAB = "Details"
EDIT_PALETTE = "Edit"        # The panel's palette tab of the editing sub-modes.
EDIT_ONLY_TILE = "Offset"    # A tile only the Edit palette has.
SPLINE_TILE = "Spline"       # The Spline sub-mode's tile on the Edit palette.
ROAD_CLASS = "MetaRoad"  # The road actor's class as editor Python names it.

OUT_DIR = r.default_out_dir(os.path.join(CAPTURE_ROOT, "out", NAME))
actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
state = {"road": None}


def select_first_road():
    road_class = getattr(unreal, ROAD_CLASS, None)
    if road_class is None:
        raise r.CaptureError(f"unreal.{ROAD_CLASS} is missing: is the MetaRoad plugin enabled?")
    roads = [a for a in actors.get_all_level_actors() if isinstance(a, road_class)]
    if not roads:
        unreal.log_warning("[docs_capture] probe_metaroad: the level has no road actor; selection skipped")
        return
    state["road"] = roads[0]
    actors.set_selected_level_actors([roads[0]])
    unreal.log(f"[docs_capture] probe_metaroad: selected {roads[0].get_actor_label()} of {len(roads)} roads")


def road_selected():
    return state["road"] is not None


r.run([
    r.window(*WINDOW_SIZE),
    r.mode(MODE_ID, settle=20),
    r.still("mode_window", target="window"),
    r.still("mode_panel", target=r.Tab(PANEL_TAB)),
    # A tile clicked through the panel: the Edit palette opens, its Spline tile is pressed.
    r.record("tile_click", target="window"),
    r.click(r.Text(EDIT_PALETTE, tab=PANEL_TAB)),
    r.wait(5),
    r.check(r.text_visible(EDIT_ONLY_TILE, PANEL_TAB), f"the Edit palette did not open: no '{EDIT_ONLY_TILE}' tile"),
    r.click(r.Text(SPLINE_TILE, tab=PANEL_TAB)),
    r.wait(15),
    r.stop(),
    r.still("edit_spline_panel", target=r.Tab(PANEL_TAB)),
    r.call(select_first_road),
    r.wait(10),
    r.still("road_selected_window", target="window"),
    r.still("road_selected_viewport", target="viewport"),
    r.when(road_selected, r.still("road_details", target=r.Tab(DETAILS_TAB))),
], out_dir=OUT_DIR, name=NAME)
