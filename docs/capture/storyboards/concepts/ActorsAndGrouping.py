"""The pictures of concepts/ActorsAndGrouping.md (shot list: docs/capture/shots/concepts/ActorsAndGrouping.json).

Scenes: actors_and_grouping_scenes. Each still of a result is the Preview of every MetaRoad actor of its scene, built
from a level of its own, the camera the same for the two pictures of a pair:

  img/concepts/actors-and-grouping-one-actor-paved.png   the block of streets in one actor and Sub Group, from above:
                                                          the square inside the block is paved
  img/concepts/actors-and-grouping-own-actors.png        the same block, each junction and each road between junctions in
                                                          an actor of its own: the square stays empty ground
  img/concepts/actors-and-grouping-bridge-one-group.png  the two-level crossing on one actor and Sub Group: the lower
                                                          street climbs to the deck
  img/concepts/actors-and-grouping-bridge-split.png      the same with the bridge on an actor of its own: the lower street
                                                          stays flat and passes under the deck
  img/concepts/actors-and-grouping-sub-group.png         the Sub Group row of the lower street's Details with its list
                                                          open: (none), a separator, Deck (the bridge's Sub Group)

Run through capture.py (docs/capture/README.md); output: DOCS_CAPTURE_OUT, else docs/capture/out/<name>.
"""

import importlib
import os
import re
import sys

CAPTURE_ROOT = os.environ.get("DOCS_CAPTURE_ROOT") or os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(CAPTURE_ROOT, "py"))
sys.path.insert(0, os.path.join(CAPTURE_ROOT, "storyboards", "bake"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import docs_capture.ue
import docs_capture.runner
import docs_capture.scenes
import docs_capture.cameras
import docs_capture.metaroad
import docs_capture.callouts
import bake_scenes
import actors_and_grouping_scenes
for module in (docs_capture.ue, docs_capture.runner, docs_capture.scenes, docs_capture.cameras, docs_capture.metaroad,
               docs_capture.callouts, bake_scenes, actors_and_grouping_scenes):
    importlib.reload(module)   # Several boards run in one editor: each reloads the library.
import unreal
from docs_capture import callouts as co
from docs_capture import cameras
from docs_capture import metaroad as mr
from docs_capture import runner as r
from docs_capture.ue import CaptureError
import actors_and_grouping_scenes as gs
import bake_scenes as bs

NAME = "ActorsAndGrouping"
OUT_DIR = r.default_out_dir(os.path.join(CAPTURE_ROOT, "out", NAME))
S = {"scene": None}

# -- the block pair: one camera straight down over the block's middle --------------------------------------------------
# The view's width on the ground: the square inside the block, its four streets and a little of each street beyond.
BLOCK_VIEW_M = 175.0


def block_camera():
    return cameras.top(bs.world_point((0.0, 0.0)), BLOCK_VIEW_M * bs.CM * cameras.SUBJECT_FILL)


def build_block(own_actors, sub_groups=False, cut_through=False):
    def build():
        docs_capture.scenes.new_stage()
        copy = gs.block(own_actors, sub_groups, cut_through)
        name = "block_" + ("own" if own_actors else "cut_sub_groups" if cut_through else "sub_groups" if sub_groups
                           else "one")
        S["scene"] = bs.realize([copy], OUT_DIR, name)
        groups = gs.sub_groups_of(S["scene"])
        unreal.log(f"[docs_capture] {name}: {len(S['scene'].actors)} actors read, Sub Groups {groups}")
        if sub_groups and set(groups) != {gs.JUNCTIONS_GROUP, gs.STREETS_GROUP}:
            raise CaptureError(f"the Sub Groups were not read back: {groups}")
    return build


# -- the bridge pair: one three-quarter camera on the crossing ---------------------------------------------------------
# Looking from the south-west across the lower street at the crossing: the deck's shadow on the lower street shows
# the gap under it; the horizon stays above the frame.
BRIDGE_FOCUS_M = (0.0, 0.0, gs.BRIDGE_HEIGHT_M / 3.0)
BRIDGE_VIEW_M = 46.0
BRIDGE_PITCH, BRIDGE_YAW = -34.0, -50.0


def build_two_level(bridge_own_actor):
    def build():
        docs_capture.scenes.new_stage()
        copy = gs.two_level(bridge_own_actor)
        S["scene"] = bs.realize([copy], OUT_DIR, "bridge_" + ("split" if bridge_own_actor else "one"))
    return build


def bridge_still(name, build):
    return bs.preview_still(S, name, build, bs.look_at(BRIDGE_FOCUS_M, BRIDGE_VIEW_M, BRIDGE_PITCH, BRIDGE_YAW))


# -- the Sub Group row of a road's Details, its list open ---------------------------------------------------------------
DETAILS_TAB_ID = "LevelEditorSelectionDetails"
DT = "Details"
SUB_GROUP = "Sub Group"
NONE_ENTRY = "(none)"
DETAILS_FRAMES = 30
MENU_FRAMES = 15
# The lower street is clicked this far east of the crossing, clear of the bridge.
LOW_CLICK_M = (30.0, 0.0, 0.0)
# Wheel notches a step and steps at most while the Details tab scrolls the Sub Group row into its upper half.
WHEEL_NOTCHES = 2
WHEEL_STEPS = 40
WHEEL_FRAMES = 3
# The arrow button at the right end of the Sub Group field is found by walking left along the row from the tab's right
# edge, this many window pixels a step, asking which widgets stand there.
ARROW_SCAN_STEP_PX = 3
WIDGET_LINE = re.compile(r"^\s*\d+\s+(\S+)\s.*rect=\(([-\d.]+), ([-\d.]+), ([-\d.]+) x ([-\d.]+)\)")
# The picture: from the Road category's header above Sub Group to just under the list, the Details tab's width.
FRAME_ROWS_ABOVE_PX = 36.0
FRAME_LEFT_OF_LABEL_PX = 14.0
FRAME_BELOW_LIST_PX = 14.0


def build_deck_group():
    docs_capture.scenes.new_stage()
    S["scene"] = gs.two_level_deck_group()


def low_road_selected():
    addresses = mr.selection()
    ok = len(addresses) == 1 and "/P#" not in addresses[0]
    if not ok:
        unreal.log_warning(f"[docs_capture] selection is {addresses}")
    return ok


def scroll_sub_group_up(rn):
    x, y, width, height = rn.ed.tab_rect(DT)
    for _ in range(WHEEL_STEPS):
        found = rn.ed.find_text(SUB_GROUP, DT)
        if found is not None and found[1] < y + height / 2.0:
            return
        rn.ed.wheel(x + width / 2.0, y + height / 2.0, -WHEEL_NOTCHES)
        for _ in range(WHEEL_FRAMES):
            yield
    if rn.ed.find_text(SUB_GROUP, DT) is None:
        raise CaptureError("the Details tab shows no Sub Group row")


def sub_group_arrow(rn):
    """The centre of the arrow button at the right end of the Sub Group field."""
    label = rn.ed.find_text(SUB_GROUP, DT)
    if label is None:
        raise CaptureError("no Sub Group row in Details")
    tab_x, _, tab_width, _ = rn.ed.tab_rect(DT)
    row_y = label[1] + label[3] / 2.0
    x = tab_x + tab_width - 1.0
    while x > label[0] + label[2]:
        for line in rn.ed.describe_widgets_at(x, row_y).splitlines():
            match = WIDGET_LINE.match(line)
            if match and match.group(1) == "SButton":
                bx, by, bw, bh = (float(v) for v in match.groups()[1:])
                unreal.log(f"[docs_capture] the Sub Group arrow: {line.strip()}")
                return (bx + bw / 2.0, by + bh / 2.0)
        x -= ARROW_SCAN_STEP_PX
    raise CaptureError(f"no button on the Sub Group row: {rn.ed.describe_widgets_at(tab_x + tab_width - 20.0, row_y)}")


def frame_top_left(rn):
    label = rn.ed.find_text(SUB_GROUP, DT)
    return (label[0] - FRAME_LEFT_OF_LABEL_PX, label[1] - FRAME_ROWS_ABOVE_PX)


def frame_bottom_right(rn):
    tab_x, _, tab_width, _ = rn.ed.tab_rect(DT)
    deck = rn.ed.find_text(gs.DECK_GROUP)
    if deck is None:
        raise CaptureError("the Sub Group list shows no Deck")
    return (tab_x + tab_width, deck[1] + deck[3] + FRAME_BELOW_LIST_PX)


r.run([
    r.window(),
    # The block pair; then two trials, not published: one actor with the junctions' roads and the streets in Sub Groups
    # of their own, as the crossings leave them and after Cut Through Roads.
    *bs.preview_still(S, "block_one", build_block(False), block_camera),
    *bs.preview_still(S, "block_own", build_block(True), block_camera),
    *bs.preview_still(S, "block_sub_groups", build_block(False, sub_groups=True), block_camera),
    *bs.preview_still(S, "block_cut_sub_groups", build_block(False, sub_groups=True, cut_through=True), block_camera),
    *bs.preview_still(S, "block_cut_sub_groups_wire", build_block(False, sub_groups=True, cut_through=True),
                      block_camera, wireframe=True),
    # The bridge pair.
    *bridge_still("bridge_one", build_two_level(False)),
    *bridge_still("bridge_split", build_two_level(True)),
    r.selection_outline(True),
    # The Sub Group list of the lower street.
    r.call(build_deck_group),
    *mr.enter(),
    *mr.view(mr.VIEW_SCHEMATIC),
    r.camera(cameras.top_of(S, margin=1.2), settle=10),
    r.click(r.World(bs.world_point(LOW_CLICK_M))),
    r.wait(mr.SELECT_FRAMES),
    r.check(low_road_selected, "the click did not select the lower street alone"),
    r.open_tab(DETAILS_TAB_ID),
    r.wait(DETAILS_FRAMES),
    scroll_sub_group_up,
    r.jump(r.ViewportFrac(0.5, 0.95)),
    r.wait(DETAILS_FRAMES),
    r.click(sub_group_arrow),
    r.wait(MENU_FRAMES),
    r.check(r.text_visible(NONE_ENTRY), "the Sub Group list did not open"),
    r.check(r.text_visible(gs.DECK_GROUP), "the Sub Group list shows no Deck"),
    r.jump(r.ViewportFrac(0.5, 0.95)),
    r.wait(MENU_FRAMES),
    r.still("sub_group"),
    co.frame("sub_group", co.Around(frame_top_left, frame_bottom_right), pad=0),
    r.tap("Escape"),
    r.wait(MENU_FRAMES),
    r.close_tabs(DT),
], out_dir=OUT_DIR, name=NAME, on_finish=[bs.restore_settings], deliver=[
    r.picture("block_one", "img/concepts/actors-and-grouping-one-actor-paved.png", crop="viewport"),
    r.picture("block_own", "img/concepts/actors-and-grouping-own-actors.png", crop="viewport"),
    r.picture("bridge_one", "img/concepts/actors-and-grouping-bridge-one-group.png", crop="viewport"),
    r.picture("bridge_split", "img/concepts/actors-and-grouping-bridge-split.png", crop="viewport"),
    r.picture("sub_group", "img/concepts/actors-and-grouping-sub-group.png", crop="frame"),
])
