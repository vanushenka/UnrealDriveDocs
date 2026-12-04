"""The pictures of concepts/RoadZones.md (shot list: docs/capture/shots/concepts/RoadZones.json).

Each scene is a straight road laid by script through the plugin's Blueprint library (scenes.lay_roads; the raised deck
through model/build/editor_scene.py, whose roads take a height), its lanes in the plugin's lane grammar with the project's
default zone types, then seen from the three-quarter camera in Preview with its actor selected (Preview builds the mesh
of the selected actors).

  img/concepts/road-zones-overview.png   a street whose driving, bike, parking and sidewalk lanes each wear their zone
                                         type's material
  img/concepts/road-zones-curb.png       a road on a raised deck: a sidewalk with its default curbs on the far side, a
                                         driving lane with Outside Curb ticked on the near side, the same DefaultCurb

Not taken here: img/concepts/road-zones-project-settings.png -- Project Settings is a window of its own (the `dialog`
crop is not ready).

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
import editor_scene
for module in (docs_capture.ue, docs_capture.runner, docs_capture.scenes, docs_capture.cameras, docs_capture.metaroad,
               editor_scene):
    importlib.reload(module)   # Several boards run in one editor: each reloads the library.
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


r.run([
    r.window(),
    r.call(build_street),
    *mr.enter(),
    *preview_still("overview", STREET_CENTRE, STREET_VIEW_WIDTH_CM),
    r.call(build_deck),
    *mr.enter(),
    *preview_still("curb", DECK_CENTRE, DECK_VIEW_WIDTH_CM),
], out_dir=OUT_DIR, name=NAME, deliver=[
    r.picture("overview", "img/concepts/road-zones-overview.png", crop="viewport"),
    r.picture("curb", "img/concepts/road-zones-curb.png", crop="viewport"),
])
