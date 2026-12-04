"""The demo scenes of the docs' editor captures, built by script in a new unsaved level each run.

A scene is a blank level with the stage of IMAGES.md (flat neutral ground, a fixed sun, no fog, fixed exposure) and
MetaRoad roads read from an MR Network document, imported as Import > MRN does (MetaRoadBlueprintLibrary.import_mrn_file):
either one the scene writes with the plugin's own document verbs (metaroad_eyes.document), or one of the docs' model
documents read as it stands (import_model). Nothing is saved.

Scene coordinates are metres in the document's frame (ENU: x east, y north); the level's centimetres follow from the
import. Each scene function returns a Scene: the imported actors, and the roads by the names the scene gives them.
"""

import json
import os
import re

import unreal

from .ue import CaptureError

# The docs' own model documents (docs/capture/model): scenes read whole, and the zone types a scripted scene's lanes use.
MODEL_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "model")
_TYPES_SOURCE = os.path.join(MODEL_DIR, "t-junction.mrn")

GROUND_SIZE_M = 2000.0
GROUND_COLOR = unreal.LinearColor(0.18, 0.18, 0.18, 1.0)   # A middle grey under the editor's schematic.
GROUND_MESH = "/Engine/BasicShapes/Plane"                    # 100 x 100 cm.
GROUND_MATERIAL = "/Engine/BasicShapes/BasicShapeMaterial"   # Its vector parameter "Color" tints it.
GROUND_BELOW_ROADS_CM = -2.0   # The ground this far under the roads, so their schematic draws over it.
SUN_ROTATION = unreal.Rotator(roll=0.0, pitch=-55.0, yaw=-35.0)
SUN_LUX = 6.0
DITHER_BITS = 16
EXPOSURE_BIAS = 0.0          # Manual exposure, physical camera exposure off: the picture's brightness never adapts.
# Where the sun and the exposure volume stand: far off the scenes, so their icons neither show nor take a click (an
# unbound volume and a directional light act wherever they are).
STAGE_PROPS_AT = unreal.Vector(-150000.0, -150000.0, 1000.0)

LANE_WIDTH_M = 3.5
DRIVING = {"type": "RoadZoneDriving", "zoneType": "Driving"}


class Scene:
    def __init__(self, actors, roads):
        self.actors = actors   # unreal.MetaRoad actors the document made
        self.roads = roads     # name -> unreal.RoadSplineComponent

    def road(self, name):
        return self.roads[name]

    def bounds(self, names=None):
        """(centre, width along x, depth along y) in cm of the spline points of the roads named (all by default)."""
        points = []
        for name in names or self.roads:
            spline = self.roads[name]
            for index in range(spline.get_number_of_spline_points()):
                points.append(spline.get_location_at_spline_point(index, unreal.SplineCoordinateSpace.WORLD))
        lo = [min(p.x for p in points), min(p.y for p in points), min(p.z for p in points)]
        hi = [max(p.x for p in points), max(p.y for p in points), max(p.z for p in points)]
        centre = unreal.Vector((lo[0] + hi[0]) / 2.0, (lo[1] + hi[1]) / 2.0, (lo[2] + hi[2]) / 2.0)
        return centre, hi[0] - lo[0], hi[1] - lo[1]

    def end_location(self, name, high_s=True):
        """The world location (cm) of a road's end point: its last point (high S) or its first."""
        spline = self.roads[name]
        index = spline.get_number_of_spline_points() - 1 if high_s else 0
        return spline.get_location_at_spline_point(index, unreal.SplineCoordinateSpace.WORLD)


# -- the stage ----------------------------------------------------------------------------------------------------------

def new_stage():
    """A new blank level, not saved, the one before it dropped unsaved, with the ground, the sun and the exposure."""
    world = unreal.EditorLoadingAndSavingUtils.new_blank_map(False)
    if world is None:
        raise CaptureError("new_blank_map made no level")
    dress_stage(world, unreal.Vector(0.0, 0.0, GROUND_BELOW_ROADS_CM))
    unreal.get_editor_subsystem(unreal.EditorActorSubsystem).set_selected_level_actors([])
    return world


def dress_stage(world, ground_centre):
    """The stage's ground (centred at `ground_centre`, cm), sun and exposure, in the level now open (not saved): what
    new_stage gives a blank level, and a loaded level whose own ground, lights and sky are hidden."""
    _add_ground(ground_centre)
    sun = unreal.get_editor_subsystem(unreal.EditorActorSubsystem).spawn_actor_from_class(
        unreal.DirectionalLight, STAGE_PROPS_AT, SUN_ROTATION)
    sun.set_actor_label("DocsSun")
    # Movable: no static lighting to build, so the viewport shows no "lighting needs to be rebuilt" warning.
    sun.light_component.set_mobility(unreal.ComponentMobility.MOVABLE)
    sun.light_component.set_intensity(SUN_LUX)
    _add_exposure(world)


def _add_ground(centre):
    """The stage's grey ground plane, GROUND_SIZE_M a side, centred at `centre` (cm), in the level now open (not saved)."""
    ground = unreal.get_editor_subsystem(unreal.EditorActorSubsystem).spawn_actor_from_class(unreal.StaticMeshActor, centre)
    ground.set_actor_label("DocsGround")
    component = ground.static_mesh_component
    component.set_static_mesh(unreal.load_asset(GROUND_MESH))
    scale = GROUND_SIZE_M  # The plane is 1 m a side.
    ground.set_actor_scale3d(unreal.Vector(scale, scale, 1.0))
    material = component.create_dynamic_material_instance(0, unreal.load_asset(GROUND_MATERIAL))
    material.set_vector_parameter_value("Color", GROUND_COLOR)
    return ground


def _add_exposure(world):
    """The stage's fixed exposure (an unbound volume) and its dither override, in the level now open (not saved)."""
    actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    volume = actors.spawn_actor_from_class(unreal.PostProcessVolume, STAGE_PROPS_AT)
    volume.set_actor_label("DocsExposure")
    volume.set_editor_property("unbound", True)
    settings = volume.get_editor_property("settings")
    settings.set_editor_property("override_auto_exposure_method", True)
    settings.set_editor_property("auto_exposure_method", unreal.AutoExposureMethod.AEM_MANUAL)
    settings.set_editor_property("override_auto_exposure_apply_physical_camera_exposure", True)
    settings.set_editor_property("auto_exposure_apply_physical_camera_exposure", False)
    settings.set_editor_property("override_auto_exposure_bias", True)
    settings.set_editor_property("auto_exposure_bias", EXPOSURE_BIAS)
    # No vignette: the ground reads as one flat grey, and a viewport still compresses to a small PNG.
    settings.set_editor_property("override_vignette_intensity", True)
    settings.set_editor_property("vignette_intensity", 0.0)
    volume.set_editor_property("settings", settings)
    # The tonemapper dithers the 8-bit output with noise one quantization step strong; at 16 bits the step is too small
    # to show, so flat ground stays flat and a still compresses well.
    unreal.SystemLibrary.execute_console_command(world, f"r.BackbufferQuantizationDitheringOverride {DITHER_BITS}")


# -- roads from an MR Network document ----------------------------------------------------------------------------------

def _document_module():
    try:
        from metaroad_eyes import document
    except ImportError as error:
        raise CaptureError(f"the MetaRoad plugin's Python (metaroad_eyes) is not importable: {error}")
    return document


def _types():
    with open(_TYPES_SOURCE, encoding="utf-8") as handle:
        return json.load(handle)["types"]


def straight(start, end):
    """The two points of a straight road from start to end ((east, north) metres), tangents along it."""
    tangent = [end[0] - start[0], end[1] - start[1], 0.0]
    return [{"p": [start[0], start[1], 0.0], "in": tangent, "out": tangent},
            {"p": [end[0], end[1], 0.0], "in": tangent, "out": tangent}]


def two_way(lanes_each_way=1, width=LANE_WIDTH_M):
    lanes = [{"zone": DRIVING, "width": width} for _ in range(lanes_each_way)]
    return [{"s": 0, "left": [{"lanes": list(lanes)}], "right": [{"lanes": list(lanes)}]}]


def one_way(lanes=1, width=LANE_WIDTH_M):
    """Lanes on the right of the reference line only: traffic runs in the road's own direction."""
    return [{"s": 0, "left": [], "right": [{"lanes": [{"zone": DRIVING, "width": width} for _ in range(lanes)]}]}]


def import_roads(roads, document_path):
    """Writes the roads [(name, actor, points, sections)] as an MR Network document and reads it into the level.
    Returns a Scene; a road's name is its label in the scene only (the document names it by a minted id)."""
    document = _document_module()
    doc = document.new(_types())
    ids = {}
    for name, actor, points, sections in roads:
        before = {r["id"] for r in doc.tree.get("roads", [])}
        document.add_road(doc, actor, points, sections)
        made = [r["id"] for r in doc.tree["roads"] if r["id"] not in before]
        if len(made) != 1:
            raise CaptureError(f"add_road of {name} made {len(made)} roads")
        ids[name] = made[0]
    os.makedirs(os.path.dirname(document_path), exist_ok=True)
    doc.write(document_path)
    return read_document(document_path, ids)


def import_model(name):
    """The model document docs/capture/model/<name>.mrn read into the level as it stands, its junctions built as the
    document holds them. Its roads are named by their ids in the document."""
    path = os.path.join(MODEL_DIR, name + ".mrn")
    with open(path, encoding="utf-8") as handle:
        ids = {road["id"]: road["id"] for road in json.load(handle)["roads"]}
    return read_document(path, ids)


def read_document(document_path, ids):
    """Imports an MR Network document as Import > MRN does, rebuilds what it made, and returns the Scene with the
    roads {scene name: document id}."""
    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    read, summary, warnings, actors = unreal.MetaRoadBlueprintLibrary.import_mrn_file(world, document_path)
    if not read:
        raise CaptureError(f"import of {document_path} refused: {summary}")
    for warning in warnings:
        unreal.log_warning(f"[docs_capture] scene import: {warning}")

    by_id = {}
    for actor in actors:
        for spline in actor.get_components_by_class(unreal.RoadSplineComponent):
            by_id[_road_id(spline)] = spline
    _rebuild(actors)
    missing = [name for name, rid in ids.items() if rid not in by_id]
    if missing:
        raise CaptureError(f"the import made no road for {missing}; it made {sorted(by_id)}")
    unreal.get_editor_subsystem(unreal.EditorActorSubsystem).set_selected_level_actors([])
    return Scene(list(actors), {name: by_id[rid] for name, rid in ids.items()})


def _road_id(spline):
    """A road's id as the MR Network document writes it: its RoadId, 32 hex digits in lower case."""
    guid = spline.get_editor_property("road_id")
    return unreal.GuidLibrary.conv_guid_to_string(guid).lower().replace("-", "")


def _rebuild(actors):
    """Builds the actors as the level's Rebuild does: no "out of date" warning in the viewport, a mesh for the Preview."""
    result = unreal.MetaRoadBlueprintLibrary.rebuild_road_actors(list(actors), False)
    up_to_date, asked, refusal, cancelled, left = result
    if up_to_date != asked or refusal or cancelled:
        raise CaptureError(f"rebuild of the scene's actors: {up_to_date} of {asked} up to date; {refusal} {list(left)}")


# -- roads laid through the network library -------------------------------------------------------------------------------
# As the editor's tools lay them (MetaRoadNetworkLibrary): lanes with their road zones, sidewalks, junctions MetaRoad
# builds. A side of a road is a list of lanes from the reference line outwards in the plugin's lane grammar
# ("Driving:350" is a driving lane 3.5 m wide, "Sidewalk:200" a sidewalk 2 m wide).

CM = 100.0
DRIVING_LANE = "Driving:350"
SIDEWALK = "Sidewalk:200"
ROADS_ACTOR = "Roads"
# The search radius (cm) Make Junction gathers the places of a junction within.
MAKE_JUNCTION_RADIUS_CM = 600.0


def _library():
    return unreal.MetaRoadNetworkLibrary


def _done(result, what):
    """The operation's result when it did what was asked; else the board fails with the library's verdict."""
    verdict = result.get_editor_property("verdict")
    if not result.get_editor_property("done"):
        raise CaptureError(f"{what}: {verdict}")
    return result


def street(lanes_each_way=1, sidewalk=True):
    """(left, right) of a two-way street: driving lanes each way, a sidewalk at each edge."""
    side = [DRIVING_LANE] * lanes_each_way + ([SIDEWALK] if sidewalk else [])
    return list(side), list(side)


def one_way_street(lanes=1, sidewalk=False):
    """(left, right) of a one-way road: its lanes on the right, running in the road's own direction."""
    return ([SIDEWALK] if sidewalk else []), [DRIVING_LANE] * lanes + ([SIDEWALK] if sidewalk else [])


def world_point(point):
    """A scene point (east, north[, height]) in metres as a world location: Unreal's y runs south."""
    height = point[2] if len(point) > 2 else 0.0
    return unreal.Vector(point[0] * CM, -point[1] * CM, height * CM)


# The road profiles MetaRoad ships, the Draw tool's default (2_Lanes+Borders) among them: a road a person draws carries
# its profile's markings, and so does a scene's road (mark_as_profile).
ROAD_PROFILES_DIR = "/MetaRoad/MetaRoad/Profiles/RoadProfiles"
DRIVING_ZONE = "Driving"
_ZONE_TYPE = re.compile(r'ZoneType=\(TypeName="(?P<name>[^"]*)"\)')
_ATTRIBUTE_KIND = re.compile(r"^RoadLaneAttribute(?P<kind>\w+)Descriptor$")


def _zone_name(lane_profile):
    found = _ZONE_TYPE.search(lane_profile.get_editor_property("road_zone").export_text())
    return found.group("name") if found else ""


def _profile_marks(profile):
    """{signed index: [(kind, fields)]} of a road profile's driving lanes, counted among its driving lanes alone (+1 the
    first driving lane to the right, -1 the first to the left), and of its centre line (0), each attribute as the network
    library's SetAttributeKey takes it."""
    def attributes(held):
        made = []
        for attribute in held:
            descriptor = attribute.get_editor_property("attribute_desctiptor")
            kind = _ATTRIBUTE_KIND.match(descriptor.get_name() if descriptor else "")
            if kind is None:
                raise CaptureError(f"{profile.get_name()}: an attribute of descriptor {descriptor} has no kind name")
            text = attribute.get_editor_property("attribute_value_template").export_text()
            made.append((kind.group("kind"), text[text.index("("):]))
        return made
    marks = {0: attributes(profile.get_editor_property("center_attributes"))}
    for side, sign in (("left", -1), ("right", 1)):
        driving = [lane for lane in profile.get_editor_property(side) if _zone_name(lane) == DRIVING_ZONE]
        for number, lane in enumerate(driving):
            marks[sign * (number + 1)] = attributes(lane.get_editor_property("attributes"))
    return marks


def _driving_lanes(lanes):
    """The signed indices (1 the lane at the reference line) of the driving lanes among a side's lane texts."""
    return [number + 1 for number, lane in enumerate(lanes) if lane.split(":", 1)[0] == DRIVING_ZONE]


def _driving_count(lanes):
    return len(_driving_lanes(lanes))


def _profile_for(left, right):
    """The shipped road profile with as many driving lanes each side as the lanes (left, right), the one with the most
    markings where several have; None where none has."""
    wanted = (_driving_count(left), _driving_count(right))
    best = None
    for path in unreal.EditorAssetLibrary.list_assets(ROAD_PROFILES_DIR, recursive=False):
        profile = unreal.load_asset(path)
        if not isinstance(profile, unreal.RoadProfile):
            continue
        counts = tuple(sum(1 for lane in profile.get_editor_property(side) if _zone_name(lane) == DRIVING_ZONE)
                       for side in ("left", "right"))
        if counts != wanted:
            continue
        marks = _profile_marks(profile)
        weight = sum(len(each) for each in marks.values())
        if best is None or weight > best[0]:
            best = (weight, profile, marks)
    return best


def mark_as_profile(road, specs):
    """The markings of the shipped road profile a person would pick for the road's driving lanes, keyed at the start of
    every span through the network library (SetAttributeKey): the driving lanes, counted from the reference line out,
    take that profile's driving lanes' attributes, the centre line its centre's. The road keeps its own zones and widths.
    A cross section no shipped profile has keeps its lanes unmarked, and the log says so."""
    for span, (start, left, right) in enumerate(specs):
        found = _profile_for(left, right)
        if found is None:
            unreal.log_warning(f"[docs_capture] no shipped road profile has the driving lanes of {left} | {right}: "
                               "the road is laid without markings")
            continue
        _, profile, marks = found
        # The profile's k-th driving lane of a side marks the road's k-th driving lane of that side.
        lane_of = {0: 0}
        lane_of.update({-(k + 1): -index for k, index in enumerate(_driving_lanes(left))})
        lane_of.update({k + 1: index for k, index in enumerate(_driving_lanes(right))})
        for key, attributes in marks.items():
            lane_index = lane_of[key]
            for kind, fields in attributes:
                _done(_library().set_attribute_key(road, span, lane_index, kind, start * CM, fields),
                      f"the {kind} of {profile.get_name()}'s lane {lane_index} on span {span}")


def lay_road(owner, points, sides=None, sections=None):
    """A road on `owner` through scene points, straight between them; its lanes `sides` = (left, right), or `sections`
    = [(start m, left, right)]. Returns the road spline."""
    try:
        from metaroad_mcp import convert   # the plugin's lane grammar
    except ImportError as error:
        raise CaptureError(f"the MetaRoad plugin's Python (metaroad_mcp) is not importable: {error}")
    result, made = _library().add_road_spline(owner, [world_point(p) for p in points],
                                              unreal.RoadSplinePointType.LINEAR)
    _done(result, f"a road on {owner.get_actor_label()}")
    left, right = sides or street()
    specs = sections or [(0.0, left, right)]
    layout = [convert.section({"s_cm": start * CM, "left": list(lt), "right": list(rt)}, made, index)
              for index, (start, lt, rt) in enumerate(specs)]
    _done(_library().replace_layout(made, layout), f"the lanes of a road on {owner.get_actor_label()}")
    mark_as_profile(made, specs)
    # The library's ReplaceLayout writes the lanes without making the road's render state again, so its Schematic keeps
    # drawing the scene proxy made when the road was added, with no lanes: nothing shows until some other edit of the
    # road. Hiding and showing the road makes the proxy again from the lanes it holds now.
    made.set_visibility(False)
    made.set_visibility(True)
    return made


def lay_roads(roads, label=ROADS_ACTOR, join=None):
    """The roads [(name, points, sides)] on one new MetaRoad actor; then `join(roads by name, world)`, if given, builds
    the scene's junctions. Returns the Scene, built and nothing selected."""
    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    owner = actors.spawn_actor_from_class(unreal.MetaRoad, unreal.Vector(0.0, 0.0, 0.0))
    owner.set_actor_label(label)
    made = {name: lay_road(owner, points, sides) for name, points, sides in roads}
    if join is not None:
        join(made, world)
    owners = [a for a in actors.get_all_level_actors() if isinstance(a, unreal.MetaRoad)]
    _rebuild(owners)
    by_id = {_road_id(spline): spline for a in owners for spline in a.get_components_by_class(unreal.RoadSplineComponent)}
    # A junction's build may cut a road and move a part into another actor: the names follow the road ids.
    named = {name: by_id.get(_road_id(spline), spline) for name, spline in made.items()}
    actors.set_selected_level_actors([])
    return Scene(owners, named)


def land_end(roads, world, road, high_s, on):
    """Lands a road's end on another road, the whole width cut (the end-drag's slip road / T / crossing)."""
    lib = _library()
    return _done(lib.land_end(lib.road_end(roads[road], high_s), roads[on], unreal.BodyCut.FULL_WIDTH),
                 f"{road}'s end landed on {on}").get_editor_property("junction_id")


def make_junction(roads, world, ends):
    """One junction MetaRoad builds over the road ends [(road, high_s)] (Make Junction: ends set back, inside laid)."""
    lib = _library()
    places = [lib.road_end(roads[road], high_s) for road, high_s in ends]
    return _done(lib.make_junction(world, places, False, True, True, MAKE_JUNCTION_RADIUS_CM),
                 "make junction").get_editor_property("junction_id")


# -- the scenes ---------------------------------------------------------------------------------------------------------
# Each scene lays its main road along x (east), so the `top` camera shows it horizontal; a side road comes from the south
# (the bottom of the top camera's view). Streets have one driving lane each way and a 2 m sidewalk at each edge unless a
# scene says otherwise. `out_dir` is kept for the boards that pass it; the library writes no file.

GAP_M = 10.0          # How far apart the ends a gesture joins stand.
ROAD_LENGTH_M = 40.0
LANE_M = 3.5
SIDEWALK_M = 2.0


def two_roads(out_dir=None, sidewalk=True):
    """Two straight streets of 40 m on one actor, in line along x, 10 m apart: road A's high end faces road B's low
    end."""
    half_gap = GAP_M / 2.0
    return lay_roads([
        ("A", [(-half_gap - ROAD_LENGTH_M, 0.0), (-half_gap, 0.0)], street(sidewalk=sidewalk)),
        ("B", [(half_gap, 0.0), (half_gap + ROAD_LENGTH_M, 0.0)], street(sidewalk=sidewalk)),
    ])


def _near_edge(sidewalk):
    """The main street's near (south) edge, north metres: one lane and its sidewalk south of the reference line."""
    return -(LANE_M + (SIDEWALK_M if sidewalk else 0.0))


def side_road_short_of_main(out_dir=None, name=None, sidewalk=True):
    """A main street along x and a side street from the south on the same actor, its end 10 m short of the main
    street's near edge: a T or a crossing before it is joined. Roads "main" and "side"; the side road's high end is
    the free one."""
    edge = _near_edge(sidewalk)
    return lay_roads([
        ("main", [(-ROAD_LENGTH_M, 0.0), (ROAD_LENGTH_M, 0.0)], street(sidewalk=sidewalk)),
        ("side", [(0.0, edge - GAP_M - ROAD_LENGTH_M), (0.0, edge - GAP_M)], street(sidewalk=sidewalk)),
    ])


def t_junction_open(out_dir=None, sidewalk=True):
    return side_road_short_of_main(out_dir, sidewalk=sidewalk)


def crossing_open(out_dir=None, sidewalk=True):
    return side_road_short_of_main(out_dir, sidewalk=sidewalk)


SECTION_BOUNDARY_M = 20.0
FEEDER_GAP_M = 15.0


def t_junction_and_feeder(out_dir=None, sidewalk=True):
    """The open T, the main street cut into two sections 20 m in from its west end, and road C: a one-way road of one
    lane in line with the main street, west of it, its east end free 15 m short of the main street's west end. The T
    is joined by the storyboard, as a person joins it."""
    edge = _near_edge(sidewalk)
    main_west = -ROAD_LENGTH_M
    c_end = main_west - FEEDER_GAP_M
    left, right = street(sidewalk=sidewalk)
    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    owner = actors.spawn_actor_from_class(unreal.MetaRoad, unreal.Vector(0.0, 0.0, 0.0))
    owner.set_actor_label(ROADS_ACTOR)
    made = {
        "main": lay_road(owner, [(main_west, 0.0), (ROAD_LENGTH_M, 0.0)],
                         sections=[(0.0, left, right), (SECTION_BOUNDARY_M, left, right)]),
        "side": lay_road(owner, [(0.0, edge - GAP_M - ROAD_LENGTH_M), (0.0, edge - GAP_M)], street(sidewalk=sidewalk)),
        "C": lay_road(owner, [(c_end - 30.0, 0.0), (c_end, 0.0)], one_way_street()),
    }
    _rebuild([owner])
    actors.set_selected_level_actors([])
    return Scene([owner], made)


SLIP_ANGLE_DEG = 15.0
SLIP_LENGTH_M = 30.0


def slip_road_open(out_dir=None, sidewalk=False):
    """A main street along x, no sidewalks, and a one-way road of one lane south of it, running east as the near side's
    traffic does, at 15 degrees towards the main street; its end 10 m off the main street's near edge."""
    import math
    end = (-5.0, _near_edge(sidewalk) - GAP_M)
    angle = math.radians(SLIP_ANGLE_DEG)
    start = (end[0] - SLIP_LENGTH_M * math.cos(angle), end[1] - SLIP_LENGTH_M * math.sin(angle))
    return lay_roads([
        ("main", [(-ROAD_LENGTH_M - 10.0, 0.0), (ROAD_LENGTH_M, 0.0)], street(sidewalk=sidewalk)),
        ("slip", [start, end], one_way_street()),
    ])


SIDE_PAST_LINE_M = 2.0   # A side road landed on the main street ends just past its reference line, heading into it.


def t_junction(out_dir=None, sidewalk=True):
    """A built T-junction: a main street along x, 80 m, and a side street from the south landed on it (the end-drag's
    T, the whole width cut). Roads "main" and "side" (the parts a build cuts keep their actors)."""
    return lay_roads([
        ("main", [(-ROAD_LENGTH_M, 0.0), (ROAD_LENGTH_M, 0.0)], street(sidewalk=sidewalk)),
        ("side", [(0.0, -ROAD_LENGTH_M), (0.0, SIDE_PAST_LINE_M)], street(sidewalk=sidewalk)),
    ], join=lambda roads, world: land_end(roads, world, "side", True, "main"))


def crossing(out_dir=None, sidewalk=True):
    """A built crossing: four streets of 40 m ending at the origin from the west, east, south and north, one junction
    MetaRoad builds over their ends (Make Junction). Roads "west", "east", "south", "north"."""
    arms = {"west": (-1, 0), "east": (1, 0), "south": (0, -1), "north": (0, 1)}
    return lay_roads([(name, [(x * ROAD_LENGTH_M, y * ROAD_LENGTH_M), (0.0, 0.0)], street(sidewalk=sidewalk))
                      for name, (x, y) in arms.items()],
                     join=lambda roads, world: make_junction(roads, world, [(name, True) for name in arms]))
