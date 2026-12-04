"""The pictures of introduction/Upgrading.md (shot list: docs/capture/shots/intro/Upgrading.json).

  img/intro/upgrading-find-junctions.png   a level saved by MetaRoad 3.3 opened in 4.0: Edit > Junction, Find Junctions,
                                           the 3.x junctions dashed orange, the panel with Create All N (callouts on
                                           Find Junctions and Create All N)
  img/intro/upgrading-convert-notice.png   the viewport with the notice "3 roads not on MetaRoad actors" and Convert
                                           (its callout on Convert)

The first scene is a level saved by MetaRoad 3.3 whose junctions the 3.x solver built (the Komenda sample as 3.3 saved
it), at OLD_LEVEL in the capture project's own content; it is opened and never saved. The second: three straight streets
with sidewalks on a plain Actor (not a MetaRoad actor), as a level of an older version may hold them; the Meta Road mode's
viewport notice counts them and offers Convert.

Run through capture.py (docs/capture/README.md); output: DOCS_CAPTURE_OUT, else docs/capture/out/<name>.
"""

import importlib
import os
import sys

import unreal

CAPTURE_ROOT = os.environ.get("DOCS_CAPTURE_ROOT") or os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(CAPTURE_ROOT, "py"))

import docs_capture.ue
import docs_capture.runner
import docs_capture.scenes
import docs_capture.cameras
import docs_capture.metaroad
import docs_capture.callouts
for module in (docs_capture.ue, docs_capture.runner, docs_capture.scenes, docs_capture.cameras, docs_capture.metaroad,
               docs_capture.callouts):
    importlib.reload(module)   # Several boards run in one editor: each reloads the library.
from docs_capture import callouts as co
from docs_capture import cameras, scenes
from docs_capture import metaroad as mr
from docs_capture import runner as r
from docs_capture.ue import CaptureError

NAME = "Upgrading"
OUT_DIR = r.default_out_dir(os.path.join(CAPTURE_ROOT, "out", NAME))
CM = 100.0
OWNER_LABEL = "OldRoads"
# Three parallel streets along x, 16 m apart (metres; y south as the level has it).
ROAD_HALF_M = 20.0
ROAD_SPACING_M = 16.0
ROADS_Y_M = (-ROAD_SPACING_M, 0.0, ROAD_SPACING_M)
VIEW_CENTRE = unreal.Vector(0.0, 0.0, 0.0)
VIEW_WIDTH_CM = 50.0 * CM
TEMPLATE_LABEL = "LanesTemplate"
# The Convert button's icon stands left of its label: the box reaches this far left of the label (window pixels).
CONVERT_ICON_PX = 20
CONVERT_BUTTON = "Convert"
# The picture: the viewport's top-right part, the notice with a part of the first road beside and under it, as
# fractions of the viewport (its top-right corner just inside, the toolbar left out; down past the first road, short of
# the second).
NOTICE_FRAME_TOP_RIGHT = (0.995, 0.006)
NOTICE_FRAME_BOTTOM_LEFT = (0.5, 0.36)
NOTICE_FRAME_PAD_PX = 0
NOTICE_FRAMES = 30

S = {"scene": None}

# A level saved by MetaRoad 3.3 with junctions built by 3.x (needs to be in the capture project; not shipped).
OLD_LEVEL = "/Game/DocsUpgrade/Samples3/Komenda"
P = mr.PANEL_TAB
FIND_JUNCTIONS = "Find Junctions"
CREATE_ALL = "Create All {}"
# The most suggestions the panel's Create All button is looked for with.
MOST_SUGGESTIONS = 99
# The roads the 3.x solver laid inside its junctions are short: the camera frames the roads shorter than this.
INSIDE_ROAD_M = 20.0
# The whole level, then the junctions, framed this many times their extent.
LEVEL_MARGIN = 1.2
FIND_MARGIN = 1.3
# Frames for the level's load and upgrade, and for the suggestions to be drawn.
LOAD_FRAMES = 60
FOUND_FRAMES = 30
OLD = {"scene": None, "inside": [], "create_all": r.Text("", tab=P)}
PICKED_ROAD = "picked"
REST = r.ViewportFrac(0.98, 0.97)
# The folded notices' badge: this far in from the viewport's top right corner (window pixels at scale 1).
BADGE_FROM_RIGHT_PX = 36
BADGE_FROM_TOP_PX = 21


def notice_badge(rn):
    x, y, width, height = rn.ed.viewport_rect()
    return (x + width - BADGE_FROM_RIGHT_PX, y + BADGE_FROM_TOP_PX)


def convert_icon(rn):
    x, y, width, height = rn.ed.find_text(CONVERT_BUTTON, "", 0)
    return (x - CONVERT_ICON_PX, y + height / 2.0)


def street_layout():
    """The lanes of a two-way street with sidewalks, as the library lays them: laid on a MetaRoad actor made for the
    purpose, read, and that actor removed again."""
    actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    template = actors.spawn_actor_from_class(unreal.MetaRoad, unreal.Vector(0.0, 0.0, 0.0))
    template.set_actor_label(TEMPLATE_LABEL)
    road = scenes.lay_road(template, [(-ROAD_HALF_M, 0.0), (ROAD_HALF_M, 0.0)], scenes.street())
    layout = road.get_editor_property("road_layout")
    actors.destroy_actor(template)
    return layout


def road_on(owner, subobjects, root, y_m, layout):
    """A road spline added to `owner` as the Details panel's Add Component adds one, laid along x at y, with the
    street's lanes."""
    params = unreal.AddNewSubobjectParams(parent_handle=root, new_class=unreal.RoadSplineComponent)
    handle, why = subobjects.add_new_subobject(params)
    if not why.is_empty():
        raise CaptureError(f"no road spline added to {owner.get_actor_label()}: {why}")
    data = unreal.SubobjectDataBlueprintFunctionLibrary.get_data(handle)
    spline = unreal.SubobjectDataBlueprintFunctionLibrary.get_object(data)
    if not isinstance(spline, unreal.RoadSplineComponent):
        raise CaptureError(f"the added component is {spline}, not a road spline")
    spline.set_spline_points([unreal.Vector(-ROAD_HALF_M * CM, y_m * CM, 0.0), unreal.Vector(ROAD_HALF_M * CM, y_m * CM, 0.0)],
                             unreal.SplineCoordinateSpace.WORLD, True)
    spline.set_editor_property("road_layout", layout)
    return spline


def build():
    scenes.new_stage()
    layout = street_layout()
    owner = unreal.get_editor_subsystem(unreal.EditorActorSubsystem).spawn_actor_from_class(unreal.Actor, unreal.Vector(0, 0, 0))
    owner.set_actor_label(OWNER_LABEL)
    subobjects = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
    root = subobjects.k2_gather_subobject_data_for_instance(owner)[0]
    roads = {f"road{index}": road_on(owner, subobjects, root, y, layout) for index, y in enumerate(ROADS_Y_M)}
    unreal.get_editor_subsystem(unreal.EditorActorSubsystem).set_selected_level_actors([])
    S["scene"] = scenes.Scene([owner], roads)


r.run([
    r.window(),
    r.call(build),
    *mr.enter(),
    r.camera(*cameras.top(VIEW_CENTRE, VIEW_WIDTH_CM), settle=10),
    r.wait(NOTICE_FRAMES),
    r.still("collapsed"),
    # The viewport keeps its notices folded into a badge at its top right: a click on the badge unfolds them.
    r.click(notice_badge),
    r.wait(NOTICE_FRAMES),
    r.jump(r.ViewportFrac(0.5, 0.9)),
    r.wait(4),
    r.check(r.text_visible(CONVERT_BUTTON), "the viewport shows no Convert notice"),
    r.still("convert_notice"),
    co.mark("convert_notice", co.Callout(co.Around(convert_icon, r.Text(CONVERT_BUTTON)), box=True, side="below")),
    co.frame("convert_notice", co.Around(r.ViewportFrac(*NOTICE_FRAME_TOP_RIGHT), r.ViewportFrac(*NOTICE_FRAME_BOTTOM_LEFT)),
             pad=NOTICE_FRAME_PAD_PX),
], out_dir=OUT_DIR, name=NAME, deliver=[
    r.picture("convert_notice", "img/intro/upgrading-convert-notice.png", crop="frame"),
])
