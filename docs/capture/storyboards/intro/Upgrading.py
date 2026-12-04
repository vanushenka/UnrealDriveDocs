"""The pictures of introduction/Upgrading.md (shot list: docs/capture/shots/intro/Upgrading.json).

  img/intro/upgrading-find-junctions.png   a level saved by MetaRoad 3.3 opened in 4.0: Edit > Junction, Find Junctions,
                                           the 3.x junctions dashed orange, the panel with Create All N (callouts on
                                           Find Junctions and Create All N)
  img/intro/upgrading-create-all.png       the same spot after Create All N: the suggestion made a junction, its seams
                                           drawn, the panel listing the selected actor's junctions
  img/intro/upgrading-convert-notice.png   the viewport with the notice "3 roads not on MetaRoad actors" and Convert
                                           (its callout on Convert)

The first scene is a level saved by MetaRoad 3.3 whose junctions the 3.x solver built (the Komenda sample as 3.3 saved
it), at OLD_LEVEL in the capture project's own content; it is opened and never saved. The second: three straight streets
with sidewalks on a plain Actor (not a MetaRoad actor), as a level of an older version may hold them; the Meta Road mode's
viewport notice counts them and offers Convert.

Run through capture.py (docs/capture/README.md); output: DOCS_CAPTURE_OUT, else docs/capture/out/<name>.
"""

import importlib
import math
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
# ... and of those, the ones this near the middle of them all (the level's main crossing).
JUNCTIONS_RADIUS_M = 150.0
# The whole level framed this many times its extent.
LEVEL_MARGIN = 1.2
# The suggestion framed: Find Junctions draws a dashed outline round the selected actor's short road whose end meets a
# road end of another actor (two ends this near); the leftmost such road in the top view, from this wide a view -- the
# outline fills about a third of the viewport and its dashes read. The 3.3 sample's road carries its four lanes on the
# right of its line: the view is centred this far right of the line's middle, on the lanes (measured on the picture).
SEAM_ENDS_CM = 50.0
SUGGESTION_VIEW_WIDTH_CM = 30.0 * CM
LANES_RIGHT_OF_LINE_CM = 6.5 * CM
# Frames for the level's load and upgrade, and for the suggestions to be drawn.
LOAD_FRAMES = 60
FOUND_FRAMES = 30
OLD = {"scene": None, "inside": [], "framed": [], "create_all": r.Text("", tab=P)}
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


def unstepped(fn):
    """A call that may show the editor's progress window (a level load): that window ticks Slate, and Slate's tick steps
    the runner, which would step into this very call again. The runner's stepping is held while it runs."""
    def step(rn):
        rn._advance = lambda: None
        try:
            fn()
        finally:
            del rn._advance
        return
        yield
    return step


def open_old_level():
    """The 3.3 level, as a person opens it in 4.0: its road links become junctions on load (MRMIGRATE in the log)."""
    world = unreal.EditorLoadingAndSavingUtils.load_map(OLD_LEVEL)
    if world is None:
        raise CaptureError(f"{OLD_LEVEL} did not open: the capture project needs a level saved by MetaRoad 3.3 there")
    owners = [a for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()
              if isinstance(a, unreal.MetaRoad)]
    roads = {f"{owner.get_actor_label()}/{spline.get_name()}": spline
             for owner in owners for spline in owner.get_components_by_class(unreal.RoadSplineComponent)}
    if not roads:
        raise CaptureError(f"{OLD_LEVEL} holds no road on a MetaRoad actor")
    short = {name: middle(spline) for name, spline in roads.items() if spline.get_spline_length() < INSIDE_ROAD_M * CM}
    if not short:
        raise CaptureError(f"{OLD_LEVEL} holds no road shorter than {INSIDE_ROAD_M} m: no 3.x junction to frame")
    # The busiest place: the short roads round the median of their middles.
    centre_x = sorted(at.x for at in short.values())[len(short) // 2]
    centre_y = sorted(at.y for at in short.values())[len(short) // 2]
    OLD["inside"][:] = [name for name, at in short.items()
                        if math.hypot(at.x - centre_x, at.y - centre_y) < JUNCTIONS_RADIUS_M * CM]
    OLD["scene"] = scenes.Scene(owners, roads)
    unreal.log(f"[docs_capture] {OLD_LEVEL}: {len(owners)} MetaRoad actors, {len(roads)} roads, "
               f"{len(OLD['inside'])} shorter than {INSIDE_ROAD_M} m")
    unreal.SystemLibrary.execute_console_command(world, f"r.BackbufferQuantizationDitheringOverride {scenes.DITHER_BITS}")


def middle(spline):
    return spline.get_location_at_distance_along_spline(spline.get_spline_length() / 2.0, unreal.SplineCoordinateSpace.WORLD)


def select_busiest_actor():
    """The MetaRoad actor that holds most of the junctions' roads selected, as a click in the Outliner selects it: the
    panel shows the mode's tools for one selected actor, and the suggestions on its roads are drawn."""
    held = {}
    for name in OLD["inside"]:
        owner = OLD["scene"].road(name).get_owner()
        held[owner] = held.get(owner, 0) + 1
    busiest = max(held, key=held.get)
    unreal.log(f"[docs_capture] {busiest.get_actor_label()} holds {held[busiest]} of the {len(OLD['inside'])} roads framed")
    OLD["framed"][:] = [name for name in OLD["inside"] if OLD["scene"].road(name).get_owner() == busiest]
    unreal.get_editor_subsystem(unreal.EditorActorSubsystem).set_selected_level_actors([busiest])


def road_ends(spline):
    last = spline.get_number_of_spline_points() - 1
    return [spline.get_location_at_spline_point(index, unreal.SplineCoordinateSpace.WORLD) for index in (0, last)]


def suggested_road():
    """The middle of the lanes of the selected actor's road whose end meets a road end of another actor -- a 3.x link the upgrade
    made no junction of, the road a Find Junctions suggestion outlines -- the leftmost in the top view (+x right)."""
    selected = OLD["scene"].road(OLD["framed"][0]).get_owner()
    others = [end for spline in OLD["scene"].roads.values() if spline.get_owner() != selected for end in road_ends(spline)]
    meeting = [spline for spline in OLD["scene"].roads.values() if spline.get_owner() == selected
               and any((end - other).length() < SEAM_ENDS_CM for end in road_ends(spline) for other in others)]
    if not meeting:
        raise CaptureError(f"no road end of {selected.get_actor_label()} meets another actor's road end")
    road = min(meeting, key=lambda spline: middle(spline).x)
    right = road.get_right_vector_at_distance_along_spline(road.get_spline_length() / 2.0,
                                                           unreal.SplineCoordinateSpace.WORLD)
    line = middle(road)
    at = unreal.Vector(line.x + right.x * LANES_RIGHT_OF_LINE_CM, line.y + right.y * LANES_RIGHT_OF_LINE_CM, line.z)
    unreal.log(f"[docs_capture] {len(meeting)} roads of {selected.get_actor_label()} meet another actor's; framed "
               f"{road.get_name()} ({road.get_spline_length() / CM:.1f} m) at ({at.x:.0f}, {at.y:.0f})")
    return at


def lay_ground():
    """The other pictures' stage under the old level's roads, in memory only: every actor of the level but its MetaRoad
    actors (its ground, lights, sky, fog and tile window) hidden in the editor, and the stage's grey ground, sun and
    exposure laid in their place."""
    for actor in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
        if not isinstance(actor, unreal.MetaRoad):
            actor.set_is_temporarily_hidden_in_editor(True)
    centre, width, depth = OLD["scene"].bounds()
    lowest = min(spline.get_location_at_spline_point(index, unreal.SplineCoordinateSpace.WORLD).z
                 for spline in OLD["scene"].roads.values() for index in range(spline.get_number_of_spline_points()))
    scenes.dress_stage(unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world(),
                       unreal.Vector(centre.x, centre.y, lowest + scenes.GROUND_BELOW_ROADS_CM))


def level_road_actors():
    return [a for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()
            if isinstance(a, unreal.MetaRoad)]


def count_junctions(when):
    owners = level_road_actors()
    count = sum(len(owner.get_editor_property("junctions")) for owner in owners)
    unreal.log(f"[docs_capture] {OLD_LEVEL} {when}: {count} junction records on {len(owners)} MetaRoad actors")


def find_create_all():
    """The panel's Create All button reads the number of suggestions: found and kept for the callout."""
    for count in range(1, MOST_SUGGESTIONS + 1):
        if r.text_visible(CREATE_ALL.format(count), P)():
            OLD["create_all"].text = CREATE_ALL.format(count)
            unreal.log(f"[docs_capture] Find Junctions suggests {count}")
            return
    raise CaptureError(f"Find Junctions in {OLD_LEVEL} suggests nothing: no Create All in the panel")


find_junctions = [
    unstepped(open_old_level),
    r.wait(LOAD_FRAMES),
    *mr.enter(),
    # The level's tile window draws a map service's imagery: the Visibility panel's Tiles Visibility off.
    mr.tiles_visibility(False),
    r.camera(cameras.top_of(OLD, margin=LEVEL_MARGIN), settle=10),
    *mr.view(mr.VIEW_SCHEMATIC),
    r.call(select_busiest_actor),
    r.wait(FOUND_FRAMES),
    *mr.open_tile(mr.EDIT_PALETTE, mr.JUNCTION_TILE),
    r.gizmo(False),
    r.click(r.Text(FIND_JUNCTIONS, tab=P)),
    r.wait(FOUND_FRAMES),
    r.call(find_create_all),
    r.camera(lambda: cameras.top(suggested_road(), SUGGESTION_VIEW_WIDTH_CM), settle=10),
    r.jump(REST),
    r.wait(FOUND_FRAMES),
    r.call(lay_ground),
    r.wait(FOUND_FRAMES),
    r.still("found"),
    co.mark("found", co.Callout(r.Text(FIND_JUNCTIONS, tab=P), box=True, side="above"),
            co.Callout(OLD["create_all"], box=True, side="right")),
]

# The same spot after Create All N: every suggestion of the level made a junction. The same camera, selection and view:
# the dashed suggestion is now a junction's seams, the panel lists the selected actor's junctions. (Its Preview from this
# close shows only asphalt, no sign of the junction.)
created = [
    r.call(count_junctions, "before Create All"),
    r.click(OLD["create_all"]),
    r.wait(FOUND_FRAMES),
    r.check(lambda: not r.text_visible(OLD["create_all"].text, P)(), "the panel still offers Create All N"),
    r.call(count_junctions, "after Create All"),
    r.jump(REST),
    r.wait(FOUND_FRAMES),
    r.still("created"),
]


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
    *find_junctions,
    *created,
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
    r.picture("found", "img/intro/upgrading-find-junctions.png", crop="panel+viewport"),
    r.picture("convert_notice", "img/intro/upgrading-convert-notice.png", crop="frame"),
    r.picture("created", "img/intro/upgrading-create-all.png", crop="panel+viewport"),
])
