"""Scenes and steps the Surface Details and Profiles storyboards share.

The scenes are the capture library's streets (one driving lane each way, a 2 m sidewalk at each edge) laid through the
network's own library: a straight road, the T, the crossing, a slip road leaving a road of two lanes each way, two road
actors. Coordinates are scene metres: x east, y north. The road actors stand at the origin: a tool video hides the move
gizmo of the selected actor with r.gizmo(False), a still hides it by itself.

A detail spline's per-point settings (a point's Curb Cut, its link to a lane corner, its Magnetic Segment) have no script
setter: a storyboard draws the spline with its tool, writes the level as an MR Network document (the eyes' `document`
door), sets those members in the document and reads it back into a new level (write_level, read_back).
"""

import json
import math
import os
import re

import unreal

from docs_capture import scenes
from docs_capture import metaroad as mr
from docs_capture import runner as r
from docs_capture.ue import CaptureError

LIB = unreal.MetaRoadNetworkLibrary
DETAILS = unreal.MetaRoadDetailSplineLibrary
CM = scenes.CM
LANE_M = scenes.LANE_M
WALK_M = scenes.SIDEWALK_M

SLIP_START = (0.0, -1.5 * LANE_M)   # the middle of the main road's outer south lane
SLIP_ANGLE_DEG = 20.0
SLIP_LENGTH_M = 30.0
SLIP_MAIN_WEST_M = -30.0
SLIP_MAIN_EAST_M = 45.0
TWO_ACTORS_GAP_M = 6.0
TWO_ACTORS_ROAD_M = 20.0

PROFILES = "/MetaRoad/MetaRoad/Profiles"


def at(x, y, z=0.0):
    """A scene point in metres as a world location (cm)."""
    return scenes.world_point((x, y, z))


def world(x, y):
    """A runner position: the scene point as the viewport shows it."""
    return r.World(at(x, y))


def scene_point(location):
    """A world location (cm) as a scene point in metres."""
    return (location.x / CM, -location.y / CM)


def mark_profile(name):
    return unreal.load_asset(f"{PROFILES}/Marks/{name}")


def polygon_profile(name):
    return unreal.load_asset(f"{PROFILES}/Arrows/{name}")


# -- scenes -------------------------------------------------------------------------------------------------------------

def straight_road(half_m):
    """One street along x, centred on the origin."""
    return scenes.lay_roads([("main", [(-half_m, 0.0), (half_m, 0.0)], scenes.street())])


def slip_point(t, offset=0.0):
    """A point of the slip road as it is laid: `t` metres along it from its start, `offset` metres to its left."""
    angle = math.radians(SLIP_ANGLE_DEG)
    return (SLIP_START[0] + t * math.cos(angle) + offset * math.sin(angle),
            SLIP_START[1] - t * math.sin(angle) + offset * math.cos(angle))


def _land_slip(roads, world_):
    """The slip road's start landed on the main road's south side, as the end drag lands a slip road there."""
    scenes._done(LIB.land_end(LIB.road_end(roads["slip"], False), roads["main"], unreal.BodyCut.ONE_SIDE),
                 "the slip road's start landed on main")


def slip_road(out_dir=None):
    """A road of two lanes each way along x, no sidewalks, and a one-way road of one lane leaving its outer south lane
    at 20 degrees to the south-east, landed on that side. Roads "main" and "slip"."""
    return scenes.lay_roads([
        ("main", [(SLIP_MAIN_WEST_M, 0.0), (SLIP_MAIN_EAST_M, 0.0)], scenes.street(2, sidewalk=False)),
        ("slip", [SLIP_START, slip_point(SLIP_LENGTH_M)], scenes.one_way_street()),
    ], join=_land_slip)


def two_actors():
    """Two streets in line along x, 6 m apart, each on a road actor of its own. Roads "A" and "B"."""
    half = TWO_ACTORS_GAP_M / 2.0
    first = scenes.lay_roads([("A", [(-half - TWO_ACTORS_ROAD_M, 0.0), (-half, 0.0)], scenes.street())], label="RoadA")
    both = scenes.lay_roads([("B", [(half, 0.0), (half + TWO_ACTORS_ROAD_M, 0.0)], scenes.street())], label="RoadB")
    return scenes.Scene(both.actors, {**first.roads, **both.roads})


def home(scene_ref, road):
    """The road actor that holds a road of the scene (a junction's build may move a road to an actor of its own)."""
    return scene_ref["scene"].road(road).get_owner()


# -- steps --------------------------------------------------------------------------------------------------------------

def select_actor(scene_ref, road="main"):
    """The road actor holding a road of the scene selected (the detail tools draw on the one selected), as the Outliner
    selects it."""
    def select():
        unreal.get_editor_subsystem(unreal.EditorActorSubsystem).set_selected_level_actors([home(scene_ref, road)])
    return [r.call(select), r.wait(mr.SELECT_FRAMES)]


def select_road(scene_ref, road):
    """A road clicked, as a person selects it: its actor is the one the detail tools draw on, and the road keeps its zone
    colours (an actor's roads that are not selected draw in a dark checker)."""
    def actor_selected():
        selected = unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_selected_level_actors()
        unreal.log(f"[docs_capture] actors selected after the click on road {road}: {[a.get_name() for a in selected]}")
        return list(selected) == [home(scene_ref, road)]
    return [*mr.select_road(scene_ref, road), r.check(actor_selected, f"the click on road {road} did not select its actor")]


def log_homes(scene_ref):
    """The actor holding each road of the scene, logged (a build may move a road to an actor of its own)."""
    def log():
        for name, spline in scene_ref["scene"].roads.items():
            unreal.log(f"[docs_capture] road {name} is on {spline.get_owner().get_name()}")
    return r.call(log)


def select_none():
    def select():
        unreal.get_editor_subsystem(unreal.EditorActorSubsystem).set_selected_level_actors([])
    return [r.call(select), r.wait(mr.SELECT_FRAMES)]


def accept():
    """The tool's Accept, checked on screen first (the widgets under it logged)."""
    return [r.check(r.text_visible("Accept"), "the tool shows no Accept"), r.describe(r.Text("Accept")),
            r.click(r.Text("Accept")), r.wait(10)]


def clicks(points, wait=4):
    """A click on each scene point in turn."""
    steps = []
    for x, y in points:
        steps += [r.click(world(x, y)), r.wait(wait)]
    return steps


_WIDGET_LINE = re.compile(r"^\d+ (\S+) tag=\S* rect=\(([-\d.]+), ([-\d.]+), ([-\d.]+) x ([-\d.]+)\)")
WIDGET_SCAN_PX = 6


def widget_from(rn, label, widget_type, tab=mr.PANEL_TAB, index=0, down=False):
    """(x, y, w, h) of the first widget of a Slate type met going right of a label (or down from it), inside the tab."""
    rect = rn.ed.find_text(label, tab, index)
    if rect is None:
        raise CaptureError(f"no text {label!r} in tab {tab!r}")
    x, y, w, h = rect
    tab_x, tab_y, tab_w, tab_h = rn.ed.tab_rect(tab)
    px, py = (x + w / 2.0, y + h + WIDGET_SCAN_PX) if down else (x + w + WIDGET_SCAN_PX, y + h / 2.0)
    while px < tab_x + tab_w and py < tab_y + tab_h:
        for line in rn.ed.describe_widgets_at(px, py).splitlines():
            found = _WIDGET_LINE.match(line.strip())
            if found and found.group(1) == widget_type:
                return tuple(float(v) for v in found.groups()[1:])
        if down:
            py += WIDGET_SCAN_PX
        else:
            px += WIDGET_SCAN_PX
    raise CaptureError(f"no {widget_type} {'below' if down else 'right of'} {label!r}")


def widget_holding(rn, label, widget_types, tab=mr.PANEL_TAB, index=0):
    """(x, y, w, h) of the outermost widget of the first of these Slate types that holds a label (the button a text is
    on)."""
    rect = rn.ed.find_text(label, tab, index)
    if rect is None:
        raise CaptureError(f"no text {label!r} in tab {tab!r}")
    x, y, w, h = rect
    lines = [_WIDGET_LINE.match(line.strip()) for line in rn.ed.describe_widgets_at(x + w / 2.0, y + h / 2.0).splitlines()]
    for widget_type in widget_types:
        for found in lines:
            if found and found.group(1) == widget_type:
                return tuple(float(v) for v in found.groups()[1:])
    raise CaptureError(f"none of {widget_types} holds {label!r}")


def corners_of(rect_of):
    """Two positions, the top-left and bottom-right corners of a rectangle found when they resolve (for a callout's
    co.Around)."""
    def top_left(rn):
        x, y, _, _ = rect_of(rn)
        return (x, y)

    def bottom_right(rn):
        x, y, w, h = rect_of(rn)
        return (x + w, y + h)
    return top_left, bottom_right


def checkbox_beside(label, tab=mr.PANEL_TAB, index=0):
    """A position: the check box of the property row labelled `label` (its index-th on screen)."""
    def position(rn):
        bx, by, bw, bh = widget_from(rn, label, "SCheckBox", tab, index)
        return (bx + bw / 2.0, by + bh / 2.0)
    return position


def tool_settings(class_name, running=True, **values):
    """Sets members of every live object of a tool's settings class (the running tool's, and the copy the tool keeps
    between runs), so a picture does not depend on what an earlier board left there. `running`: the tool runs now, so
    at least one object must be there."""
    def apply():
        # The tools' settings classes have no Python type of their own: they are found among all tool property sets.
        base = getattr(unreal, "InteractiveToolPropertySet", unreal.Object)
        count = 0
        for settings in unreal.ObjectIterator(base):
            if settings.get_class().get_name() != class_name or settings.get_name().startswith("Default__"):
                continue
            for key, value in values.items():
                settings.set_editor_property(key, value)
            count += 1
        unreal.log(f"[docs_capture] {class_name}: {values} on {count} objects")
        if running and not count:
            raise CaptureError(f"no {class_name} object: the tool is not running")
    return r.call(apply)


def add_mark(scene_ref, points, profile="solid_150", closed=False, tangents=None, road="main", **members):
    """A mark spline through scene points on the actor holding `road`, as the Mark tool commits one, then its members set:
    `polygon` (an arrow's name), `interval`, `no_stripe`, `looped_zone` (a zone type), `inlay`, `fill_mark` (a fill
    pattern's mark name)."""
    def make():
        kind = tangents or unreal.MagneticSplineDrawTangentType.LINEAR
        result, mark = DETAILS.add_mark_spline(home(scene_ref, road), [at(x, y) for x, y in points], mark_profile(profile),
                                               closed, kind)
        scenes._done(result, "mark spline")
        if "polygon" in members:
            stamp = mark.get_editor_property("polygon_profile")
            stamp.set_editor_property("profile", polygon_profile(members["polygon"]))
            stamp.set_editor_property("interval", members.get("interval", 500.0))
            mark.set_editor_property("polygon_profile", stamp)
        if members.get("no_stripe"):
            stripe = mark.get_editor_property("mark_profile")
            stripe.set_editor_property("profile", None)
            mark.set_editor_property("mark_profile", stripe)
        if "looped_zone" in members:
            zone = mark.get_editor_property("looped_road_zone")
            zone_type = unreal.RoadZoneType()
            zone_type.set_editor_property("type_name", members["looped_zone"])
            zone.set_editor_property("zone_type", zone_type)
            mark.set_editor_property("looped_road_zone", zone)
            mark.set_editor_property("draw_looped_zone", True)
            if members.get("inlay"):
                mark.set_editor_property("looped_surface_mode", unreal.RoadSurfaceMode.INLAY)
        if "fill_mark" in members:
            fill = mark.get_editor_property("fill_profile")
            fill.set_editor_property("pattern", unreal.MarkFillPattern.WAFFLE)
            fill_mark = fill.get_editor_property("mark")
            fill_mark.set_editor_property("profile", mark_profile(members["fill_mark"]))
            fill.set_editor_property("mark", fill_mark)
            mark.set_editor_property("fill_profile", fill)
            unreal.log(f"[docs_capture] the fill as set: {mark.get_editor_property('fill_profile')}")
    return r.call(make)


BUILT_SETTLE_FRAMES = 30


class _LevelRoads:
    """Every road actor of the level: a junction's build moves a far half of a road into an actor the scene never
    named, and a picture of the result shows them all."""
    @property
    def actors(self):
        actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()
        return [actor for actor in actors if isinstance(actor, unreal.MetaRoad)]


LEVEL_ROADS = {"scene": _LevelRoads()}


def built_still(scene_ref, name, camera):
    """A still of the result as MetaRoad builds it: every road actor built and selected, the Preview, no selection
    outline (mr.result_view); the outline back after the still. The Meta Road mode is on."""
    return [
        rebuild_scene(LEVEL_ROADS),
        r.camera(camera, settle=10),
        *mr.result_view(LEVEL_ROADS),
        r.move(r.ViewportFrac(0.5, 0.97), frames=4),
        r.wait(BUILT_SETTLE_FRAMES),
        r.still(name),
        r.selection_outline(True),
    ]


def rebuild_scene(scene_ref):
    """The scene's actors built again (a detail spline added by script leaves them out of date)."""
    return r.call(lambda: scenes._rebuild(scene_ref["scene"].actors))


# -- the level through an MR Network document ---------------------------------------------------------------------------

def write_level(out_dir, name):
    """The level as `<out_dir>/<name>.mrn`, written by the eyes' document door; returns the document."""
    world_ = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    folder = os.path.join(out_dir, name + "-written").replace("\\", "/")
    os.makedirs(folder, exist_ok=True)
    written, end_word, lines = unreal.MetaRoadEyesLibrary.look(world_, ["document", "-Out=" + folder])
    paths = [line.split(" wrote ", 1)[1].split(" (", 1)[0] for line in lines if " wrote " in line and ".mrn" in line]
    if not written or len(paths) != 1:
        raise CaptureError(f"the document door wrote no document ({end_word}): {' | '.join(lines)}")
    with open(paths[0], encoding="utf-8") as handle:
        return json.load(handle)


def components_of(document, type_name):
    return [c for c in document.get("components", []) if c["type"] == type_name]


def point_members(component):
    """The per-point members of a detail spline in the document, one dict a point (made where the writer left them out)."""
    count = len(component["spline"]["points"])
    metadata = component.setdefault("magneticMetadata", {})
    points = metadata.setdefault("points", [])
    while len(points) < count:
        points.append({})
    return points


def lane_id(document, road_id, side, index):
    """The id of a road's lane in its first section: `side` "left" / "right", `index` from the reference line out."""
    road = next(rd for rd in document["roads"] if rd["id"] == road_id)
    lanes = [lane for group in road["layout"]["sections"][0][side] for lane in group["lanes"]]
    return lanes[index]["id"]


def read_back(scene_ref, document, out_dir, name):
    """The document written to `<out_dir>/<name>.mrn` and read into a new level, as Import > MRN reads it; the scene's
    roads keep their names."""
    names = {name_: scenes._road_id(spline) for name_, spline in scene_ref["scene"].roads.items()}
    path = os.path.join(out_dir, name + ".mrn")
    with open(path, "w", encoding="utf-8") as handle:
        json.dump(document, handle, indent=1)
    scenes.new_stage()
    scene_ref["scene"] = scenes.read_document(path, names)
    return scene_ref["scene"]
