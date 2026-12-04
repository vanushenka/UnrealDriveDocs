"""The picture of introduction/Upgrading.md that a script can take (shot list: docs/capture/shots/intro/Upgrading.json).

The scene: three straight streets with sidewalks on a plain Actor (not a MetaRoad actor), as a level of an older version
may hold them; the Meta Road mode's viewport notice counts them and offers Convert.

  img/intro/upgrading-convert-notice.png   the viewport with the notice "3 roads not on MetaRoad actors" and Convert
                                           (its callout on Convert)

Not taken here: img/intro/upgrading-find-junctions.png -- it needs a level made in 3.x whose 3.x junctions open as plain
roads. None of the plugin's levels is one: Find Junctions in the 3.3 test level Upgrade_3_3 (two parallel roads), in the
corpus copy of Komenda and in the Komenda sample says "No place in the level looks like a junction that is not recorded
as one.", with no Create All.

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
NOTICE_FRAMES = 30

S = {"scene": None}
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
], out_dir=OUT_DIR, name=NAME, deliver=[
    r.picture("convert_notice", "img/intro/upgrading-convert-notice.png", crop="viewport"),
])
