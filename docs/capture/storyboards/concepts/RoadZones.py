"""The pictures of concepts/RoadZones.md (shot list: docs/capture/shots/concepts/RoadZones.json).

Each scene is a straight road laid by script through the plugin's Blueprint library (scenes.lay_roads; the raised deck
through model/build/editor_scene.py, whose roads take a height), its lanes in the plugin's lane grammar with the project's
default zone types, then seen from the three-quarter camera in Preview with its actor selected (Preview builds the mesh
of the selected actors).

  img/concepts/road-zones-overview.png   a street whose driving, bike, parking and sidewalk lanes each wear their zone
                                         type's material
  img/concepts/road-zones-curb.png       a road on a raised deck: a sidewalk with its default curbs on the far side, a
                                         driving lane with Outside Curb ticked on the near side, the same DefaultCurb

  img/concepts/road-zones-project-settings.png   Edit > Project Settings at Plugins > MetaRoad, Road Zone Types and its
                                         Driving entry expanded, three callouts. Project Settings opens as a tab of the
                                         main window, not a window of its own: the picture is a frame round those rows.

Run through capture.py (docs/capture/README.md); output: DOCS_CAPTURE_OUT, else docs/capture/out/<name>.
"""

import importlib
import os
import sys

import unreal

CAPTURE_ROOT = os.environ.get("DOCS_CAPTURE_ROOT") or os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(CAPTURE_ROOT, "py"))
sys.path.insert(0, os.path.join(CAPTURE_ROOT, "model", "build"))

import docs_capture.ue
import docs_capture.runner
import docs_capture.scenes
import docs_capture.cameras
import docs_capture.metaroad
import docs_capture.callouts
import editor_scene
for module in (docs_capture.ue, docs_capture.runner, docs_capture.scenes, docs_capture.cameras, docs_capture.metaroad,
               docs_capture.callouts, editor_scene):
    importlib.reload(module)   # Several boards run in one editor: each reloads the library.
from docs_capture import callouts as co
from docs_capture import cameras, scenes
from docs_capture import metaroad as mr
from docs_capture import runner as r
from docs_capture.ue import CaptureError
import editor_scene as ed

NAME = "RoadZones"
OUT_DIR = r.default_out_dir(os.path.join(CAPTURE_ROOT, "out", NAME))
CM = 100.0

# The street: from the reference line outwards, left (north) and right (south).
STREET_LEFT = ["Driving:350", "Sidewalk:250"]
STREET_RIGHT = ["Driving:350", "Biking:150", "Parking:250", "Sidewalk:250"]
STREET_HALF_M = 40.0
STREET_CENTRE = unreal.Vector(0.0, 0.0, 0.0)
STREET_VIEW_WIDTH_CM = 26.0 * CM

# The deck: 3 m over the ground, a sidewalk beyond a driving lane on the left, one driving lane on the right whose outer
# edge carries a curb.
DECK_HEIGHT_M = 3.0
DECK_HALF_M = 30.0
DECK_LEFT = ["Driving:350", "Sidewalk:250"]
DECK_RIGHT = ["Driving:350"]
# Seen at its west end, whose cut face shows the slab: the sidewalk's curb stepping down to the carriageway, the near
# driving lane's curb hanging below the slab's edge, the deck's height over the ground.
DECK_END_INSIDE_M = 1.0
DECK_CENTRE = unreal.Vector((-DECK_HALF_M + DECK_END_INSIDE_M) * CM, 0.0, DECK_HEIGHT_M * CM)
DECK_VIEW_WIDTH_CM = 7.0 * CM
DRIVING_WITH_OUTSIDE_CURB = '/Script/MetaRoad.RoadZoneDriving(ZoneType=(TypeName="Driving"),bOutsideCurb=True)'

PREVIEW_BUILD_FRAMES = 120

# Project Settings: its section list scrolled with the wheel until the MetaRoad section shows, then the zone map and its
# Driving entry expanded by their arrows.
SETTINGS_TAB_ID = "ProjectSettings"
PS = "Project Settings"
SETTINGS_SECTION = "MetaRoad"
ZONE_TYPES = "Road Zone Types"
FIRST_ZONE = "Driving"
MESH_MATERIAL = "Mesh Material"
MATERIAL_PRIORITY = "Material Priority"
# What a closed entry of the zone map reads beside its name: shown only while the map is open.
ENTRY_SUMMARY = "7 members"
# A point on the section list (window pixels), where the wheel scrolls it; notches a wheel step, steps at most.
SECTION_LIST_AT = (180, 500)
WHEEL_NOTCHES = 3
WHEEL_STEPS = 80
WHEEL_FRAMES = 3
# From a property row's name (window pixels at scale 1): its expansion arrow left of the name; the map's first entry's
# arrow one row below the map's name, indented one step.
ARROW_FROM_NAME = (-12, 0)
FIRST_ENTRY_ARROW_FROM_NAME = (4, 34)
SETTINGS_FRAMES = 30
# The picture takes the rows from Road Zone Types down to Material Priority, and the value column as far as this from
# the map's name (window pixels): the material pickers and the map's add / clear buttons.
VALUES_RIGHT_FROM_NAME = (760, 0)

S = {"scene": None}


def finish(actors, roads):
    S["scene"] = scenes.Scene(list(actors), roads)


def build_street():
    scenes.new_stage()
    scene = scenes.lay_roads([("road", [(-STREET_HALF_M, 0.0), (STREET_HALF_M, 0.0)], (STREET_LEFT, STREET_RIGHT))])
    finish(scene.actors, scene.roads)


def with_outside_curb(road):
    """The road's first right lane (the driving lane) with Outside Curb ticked: the layout read, that lane's zone
    replaced, the layout written back through the library."""
    layout = road.get_editor_property("road_layout")
    sections = list(layout.get_editor_property("sections"))
    section = sections[0]
    side = section.get_editor_property("right_side")
    subs = list(side.get_editor_property("sub_sections"))
    lanes = list(subs[0].get_editor_property("lanes"))
    zone = lanes[0].get_editor_property("road_zone").copy()
    if not zone.import_text(DRIVING_WITH_OUTSIDE_CURB) or "bOutsideCurb=True" not in zone.export_text():
        raise CaptureError(f"the zone {DRIVING_WITH_OUTSIDE_CURB} was not taken: {zone.export_text()}")
    lanes[0].set_editor_property("road_zone", zone)
    subs[0].set_editor_property("lanes", lanes)
    side.set_editor_property("sub_sections", subs)
    section.set_editor_property("right_side", side)
    sections[0] = section
    ed.done(ed.LIB.replace_layout(road, sections), "Outside Curb on the deck's driving lane")


def build_deck():
    scenes.new_stage()
    actor = ed.actor("Deck")
    road = ed.road(actor, [(-DECK_HALF_M, 0.0, DECK_HEIGHT_M), (DECK_HALF_M, 0.0, DECK_HEIGHT_M)],
                   left=DECK_LEFT, right=DECK_RIGHT)
    with_outside_curb(road)
    finish([actor], {"road": road})
    height = road.get_location_at_spline_point(0, unreal.SplineCoordinateSpace.WORLD).z
    unreal.log(f"[docs_capture] RoadZones: the deck's west end stands {height:.0f} cm over the ground")


def preview_still(name, centre, width):
    return [
        r.camera(*cameras.three_quarter(centre, width), settle=10),
        *mr.result_view(S),
        r.wait(PREVIEW_BUILD_FRAMES),
        r.still(name),
        r.selection_outline(True),
        *mr.view(mr.VIEW_SCHEMATIC),
    ]


def scroll_to_section(rn):
    """The section list to its top, then down until the MetaRoad section shows."""
    x, y = SECTION_LIST_AT
    for _ in range(WHEEL_STEPS):
        rn.ed.wheel(x, y, WHEEL_NOTCHES)
    for _ in range(WHEEL_FRAMES):
        yield
    for _ in range(WHEEL_STEPS):
        if rn.ed.find_text(SETTINGS_SECTION, PS) is not None:
            return
        rn.ed.wheel(x, y, -WHEEL_NOTCHES)
        for _ in range(WHEEL_FRAMES):
            yield
    raise CaptureError(f"the Project Settings list shows no {SETTINGS_SECTION!r} section")


def from_name(text, offset):
    def at(rn):
        found = rn.ed.find_text(text, PS)
        if found is None:
            raise CaptureError(f"no {text!r} in {PS}")
        x, y, width, height = found
        return (x + offset[0], y + height / 2.0 + offset[1])
    return at


r.run([
    r.window(),
    r.call(build_street),
    *mr.enter(),
    *preview_still("overview", STREET_CENTRE, STREET_VIEW_WIDTH_CM),
    r.call(build_deck),
    *mr.enter(),
    *preview_still("curb", DECK_CENTRE, DECK_VIEW_WIDTH_CM),
    r.open_tab(SETTINGS_TAB_ID),
    r.wait(SETTINGS_FRAMES),
    scroll_to_section,
    r.click(r.Text(SETTINGS_SECTION, tab=PS)),
    r.wait(SETTINGS_FRAMES),
    # The editor keeps the rows' expansion from one opening of the settings to the next: each arrow is clicked only
    # when its row is closed.
    r.when(lambda: not r.text_visible(ENTRY_SUMMARY, PS)(), r.click(from_name(ZONE_TYPES, ARROW_FROM_NAME))),
    r.wait(SETTINGS_FRAMES),
    r.when(lambda: not r.text_visible(MESH_MATERIAL, PS)(),
           r.click(from_name(ZONE_TYPES, FIRST_ENTRY_ARROW_FROM_NAME))),
    r.wait(SETTINGS_FRAMES),
    r.jump((SECTION_LIST_AT[0], SECTION_LIST_AT[1])),   # the pointer off the rows: no hover, no tooltip
    r.wait(SETTINGS_FRAMES),
    r.check(r.text_visible(MESH_MATERIAL, PS), "the Driving zone type is not expanded"),
    r.still("project_settings"),
    co.mark("project_settings",
            co.Callout(r.Text(ZONE_TYPES, tab=PS), side="right"),
            co.Callout(r.Text(MESH_MATERIAL, tab=PS), side="right"),
            co.Callout(r.Text(MATERIAL_PRIORITY, tab=PS), side="right")),
    co.frame("project_settings", co.Around(r.Text(ZONE_TYPES, tab=PS), r.Text(MATERIAL_PRIORITY, tab=PS),
                                           from_name(ZONE_TYPES, VALUES_RIGHT_FROM_NAME))),
    r.close_tabs(PS),
], out_dir=OUT_DIR, name=NAME, deliver=[
    r.picture("overview", "img/concepts/road-zones-overview.png", crop="viewport"),
    r.picture("curb", "img/concepts/road-zones-curb.png", crop="viewport"),
    r.picture("project_settings", "img/concepts/road-zones-project-settings.png", crop="frame"),
])
