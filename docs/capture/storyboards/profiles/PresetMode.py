"""The pictures of editing/PresetMode.md (shot list: docs/capture/shots/profiles/PresetMode.json).

The still: two road actors with sidewalks, both selected; Edit > Preset; the roads in Preview from three-quarter;
callouts on the preset button, the build settings' search box and the Apply bar. The video: one straight road
selected, Edit > Preset; the preset button's list opens, UV0_Debug is clicked in it (the list is short: no search typed),
the Preview shows the debug texture, Apply.

Run through capture.py (or in the editor: py "<this file>"); output: DOCS_CAPTURE_OUT, else docs/capture/out/<name>.
"""

import importlib
import os
import sys

CAPTURE_ROOT = os.environ.get("DOCS_CAPTURE_ROOT") or os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(CAPTURE_ROOT, "py"))
sys.path.insert(0, os.path.join(CAPTURE_ROOT, "storyboards", "details"))

import docs_capture.ue
import docs_capture.runner
import docs_capture.scenes
import docs_capture.cameras
import docs_capture.metaroad
import docs_capture.callouts
import details_scenes
for module in (docs_capture.ue, docs_capture.runner, docs_capture.scenes, docs_capture.cameras, docs_capture.metaroad,
               docs_capture.callouts, details_scenes):
    importlib.reload(module)   # Several boards run in one editor: each reloads the library.
from docs_capture import callouts as co
from docs_capture import cameras, scenes
from docs_capture import metaroad as mr
from docs_capture import runner as r
import details_scenes as ds

NAME = "PresetMode"
OUT_DIR = r.default_out_dir(os.path.join(CAPTURE_ROOT, "out", NAME))
S = {"scene": None}

PRESET_TILE = "Preset"
PRESET_BUTTON = "None Selected"      # the preset button's text before a preset is picked
APPLY = "Apply"
# Three-quarter cameras (scene metres) that keep each road whole above the Apply bar: the near road's end no longer
# runs out of the frame, the far road as large as that allows.
STILL_VIEW_CENTRE, STILL_VIEW_WIDTH_M = (-12.0, -3.0), 26.0     # the two roads
VIDEO_VIEW_CENTRE, VIDEO_VIEW_WIDTH_M = (-7.0, -3.0), 22.0      # the one road of the video
PICKED_PRESET = "UV0_Debug"
ROAD_HALF_M = 15.0
MENU_FRAMES = 15
PREVIEW_FRAMES = 45


def build(scene_function, *args):
    def make():
        scenes.new_stage()
        S["scene"] = scene_function(*args)
    return r.call(make)


def preset_button(rn):
    """The preset button: its star, its text and its arrow."""
    return ds.widget_holding(rn, PRESET_BUTTON, ("SComboButton", "SButton"))


def search_box(rn):
    """The build settings' search box, under the preset button: a point in its empty right part."""
    x, y, w, h = ds.widget_from(rn, PRESET_BUTTON, "SSearchBox", down=True)
    return (x + w * 0.8, y + h / 2.0)


r.run([
    r.window(),
    build(ds.two_actors),
    *mr.enter(),
    r.camera(lambda: cameras.three_quarter(ds.at(*STILL_VIEW_CENTRE), STILL_VIEW_WIDTH_M * ds.CM), settle=10),
    *mr.select_actors(S),
    *mr.open_tile(mr.EDIT_PALETTE, PRESET_TILE),
    *mr.view(mr.VIEW_PREVIEW),
    r.move(r.ViewportFrac(0.5, 0.5), frames=4),
    r.wait(6),
    r.still("preset_mode"),
    co.mark("preset_mode",
            co.Callout(co.Around(*ds.corners_of(preset_button)), box=True),
            co.Callout(search_box, side="right"),
            co.Callout(r.Text(APPLY), box=True, side="above")),
    # -- the video --
    *mr.open_spline_mode(),                             # out of Preset mode before the scene changes
    build(ds.straight_road, ROAD_HALF_M),
    *mr.enter(),
    r.gizmo(False),                                     # the road actor stands at the origin, in the frame
    r.camera(lambda: cameras.three_quarter(ds.at(*VIDEO_VIEW_CENTRE), VIDEO_VIEW_WIDTH_M * ds.CM), settle=10),
    *mr.select_actors(S),
    *mr.open_tile(mr.EDIT_PALETTE, PRESET_TILE),
    *mr.view(mr.VIEW_PREVIEW),
    r.move(r.ViewportFrac(0.5, 0.6), frames=4),
    r.record("preset_apply", "window"),
    r.wait(10),
    r.click(r.Text(PRESET_BUTTON, tab=mr.PANEL_TAB)),
    r.wait(MENU_FRAMES),
    r.click(r.Text(PICKED_PRESET)),
    r.wait(PREVIEW_FRAMES),
    r.click(r.Text(APPLY)),
    r.wait(PREVIEW_FRAMES),
    r.stop(),
], out_dir=OUT_DIR, name=NAME, deliver=[
    r.picture("preset_mode", "img/profiles/preset-mode.png", crop="panel+viewport"),
    r.video("preset_apply", "img/profiles/preset-mode-apply.mp4", crop="panel+viewport"),
])
