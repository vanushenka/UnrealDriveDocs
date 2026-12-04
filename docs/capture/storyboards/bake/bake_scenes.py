"""Scenes of the Baking pages: copies of a street or a junction side by side, each its own MetaRoad actor, laid through
the plugin's network library as the editor's tools lay them, and the build settings each copy's Details would set.

Coordinates are metres, x east, y north, z up; `at` moves a copy by (east, north) metres. Streets have one driving lane
each way and a 2 m sidewalk at each edge (scenes.street()). Nothing is saved.
"""

import math

import unreal

from docs_capture import cameras, scenes
from docs_capture.ue import CaptureError

CM = 100.0
ROAD_LENGTH_M = 40.0
# A side street landed on the main street ends just past its reference line, heading into it (scenes.t_junction).
SIDE_PAST_LINE_M = 2.0
# The search radius (cm) Make Junction gathers the places of a junction within.
MAKE_JUNCTION_RADIUS_CM = 600.0

ZONE_DRIVING = "Driving"
PRESETS = "/MetaRoad/MetaRoad/Profiles/BuildPresets/"
DEBUG_MATERIALS = "/MetaRoad/MetaRoad/Materials/Debug/"


def _lib():
    return unreal.MetaRoadNetworkLibrary


def _actors():
    return unreal.get_editor_subsystem(unreal.EditorActorSubsystem)


def _world():
    return unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()


def done(result, what):
    """The operation's result when it did what was asked; else the board fails with the library's verdict."""
    if not result.get_editor_property("done"):
        raise CaptureError(f"{what}: {result.get_editor_property('verdict')}")
    return result


def metaroads():
    return [a for a in _actors().get_all_level_actors() if isinstance(a, unreal.MetaRoad)]


def world_point(point, at=(0.0, 0.0)):
    """A scene point (east, north[, up]) in metres, moved by `at`, as a world location: Unreal's y runs south."""
    up = point[2] if len(point) > 2 else 0.0
    return unreal.Vector((point[0] + at[0]) * CM, -(point[1] + at[1]) * CM, up * CM)


def beside(index, count, spacing_m):
    """Where copy `index` of `count` stands so the three-quarter camera sees them side by side, left to right at one
    depth: spaced along the camera's right, centred on the origin (east, north in metres)."""
    yaw = math.radians(cameras.THREE_QUARTER_YAW)
    # The camera's right in Unreal's x, y is (-sin yaw, cos yaw); north is Unreal's -y.
    right_east, right_north = -math.sin(yaw), -math.cos(yaw)
    along = spacing_m * (index - (count - 1) / 2.0)
    return (along * right_east, along * right_north)


def lay_road(owner, points, sides, at=(0.0, 0.0), point_type=None):
    """A road on `owner` through scene points, straight between them (or as `point_type`, a RoadSplinePointType, puts
    them: CURVE for a smooth bend through the points), its lanes (left, right) in the plugin's lane grammar. Returns the
    road spline."""
    from metaroad_mcp import convert   # the plugin's lane grammar
    result, made = _lib().add_road_spline(owner, [world_point(p, at) for p in points],
                                          point_type or unreal.RoadSplinePointType.LINEAR)
    done(result, f"a road on {owner.get_actor_label()}")
    left, right = sides
    layout = [convert.section({"s_cm": 0.0, "left": list(left), "right": list(right)}, made, 0)]
    done(_lib().replace_layout(made, layout), f"the lanes of a road on {owner.get_actor_label()}")
    return made


class Copy:
    """One copy of a scene: its roads by name, every MetaRoad actor it made (a junction's inside goes into an actor of
    its own) and the build settings its actors take ({section class path: {field: value}}, set_build)."""
    def __init__(self, label, roads, actors):
        self.label, self.roads, self.actors = label, roads, actors
        self.build = {}


def lay_copy(label, roads, at=(0.0, 0.0), join=None, point_type=None):
    """The roads [(name, points, sides)] on a new MetaRoad actor `label` standing at `at` (their points put as
    lay_road's `point_type`); then `join(roads, world)` builds the copy's junctions. Returns the Copy."""
    before = {a.get_path_name() for a in metaroads()}
    owner = _actors().spawn_actor_from_class(unreal.MetaRoad, world_point((0.0, 0.0), at))
    owner.set_actor_label(label)
    made = {name: lay_road(owner, points, sides, at, point_type) for name, points, sides in roads}
    if join is not None:
        join(made, _world())
    return Copy(label, made, [a for a in metaroads() if a.get_path_name() not in before])


def make_junction(roads, world, ends):
    """One junction MetaRoad builds over the road ends [(road, high_s)] (Make Junction: ends set back, inside laid)."""
    lib = _lib()
    places = [lib.road_end(roads[road], high_s) for road, high_s in ends]
    done(lib.make_junction(world, places, False, True, True, MAKE_JUNCTION_RADIUS_CM), "make junction")


def crossing(label, at=(0.0, 0.0), arm_m=ROAD_LENGTH_M, sidewalk=True):
    """A built crossing: four streets ending at the copy's centre from the west, east, south and north, one junction
    MetaRoad builds over their ends."""
    arms = {"west": (-1, 0), "east": (1, 0), "south": (0, -1), "north": (0, 1)}
    roads = []
    for name, (x, y) in arms.items():
        roads.append((name, [(x * arm_m, y * arm_m), (0.0, 0.0)], scenes.street(sidewalk=sidewalk)))
    return lay_copy(label, roads, at,
                    join=lambda made, world: make_junction(made, world, [(name, True) for name in arms]))


def t_junction(label, at=(0.0, 0.0), half_m=ROAD_LENGTH_M, side_m=ROAD_LENGTH_M):
    """A built T-junction: a main street along x, 2 * half_m long, and a side street from the south landed on it, the
    whole width cut (as scenes.t_junction builds it)."""
    def join(made, world):
        lib = _lib()
        done(lib.land_end(lib.road_end(made["side"], True), made["main"], unreal.BodyCut.FULL_WIDTH), "side landed")
    return lay_copy(label, [
        ("main", [(-half_m, 0.0), (half_m, 0.0)], scenes.street()),
        ("side", [(0.0, -side_m), (0.0, SIDE_PAST_LINE_M)], scenes.street()),
    ], at, join=join)


def street(label, start, end, at=(0.0, 0.0), sidewalk=True):
    """One straight street from start to end ((east, north[, up]) metres) on an actor of its own."""
    return lay_copy(label, [("road", [start, end], scenes.street(sidewalk=sidewalk))], at)


def crosswalk(actor, start, end, surface_mode):
    """A crosswalk on the actor from start to end ((east, north) metres), as the Crosswalk tool adds it: a component
    attached to the actor's root, its frame upright at the start, its end in that frame; then its Surface Mode."""
    subsystem = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
    handles = subsystem.k2_gather_subobject_data_for_instance(actor)
    if not handles:
        raise CaptureError(f"{actor.get_actor_label()} has no subobject data")
    params = unreal.AddNewSubobjectParams(parent_handle=handles[0], new_class=unreal.CrosswalkComponent,
                                          blueprint_context=None)
    handle, failure = subsystem.add_new_subobject(params)
    data = unreal.SubobjectDataBlueprintFunctionLibrary.get_data(handle)
    component = unreal.SubobjectDataBlueprintFunctionLibrary.get_object(data)
    if component is None:
        raise CaptureError(f"no crosswalk added to {actor.get_actor_label()}: {failure}")
    first, last = world_point(start), world_point(end)
    component.set_world_location_and_rotation(first, unreal.Rotator(0.0, 0.0, 0.0), False, False)
    component.set_editor_property("end_pos", last - first)
    component.set_editor_property("surface_mode", surface_mode)
    return component


def rebuild(actors=None):
    """Builds the actors as the level's Rebuild does (no "out of date" warning in the viewport), all by default."""
    result = unreal.MetaRoadBlueprintLibrary.rebuild_road_actors(list(actors or metaroads()), False)
    up_to_date, asked, refusal, cancelled, left = result
    if up_to_date != asked or refusal or cancelled:
        raise CaptureError(f"rebuild: {up_to_date} of {asked} up to date; {refusal} {list(left)}")


# -- build settings, written as an MR Network document holds them ------------------------------------------------------
# The sections of an actor's build settings are not reachable from Python (their classes are not Blueprint types). A
# document carries them: an actor's `extensions.METAROAD.buildSettings`, each section by its class with the fields that
# differ from its defaults (lowerCamelCase, a bool's `b` dropped, an enum by its word, a reference by its path, a map
# with struct keys as [key, value] pairs). So the scene is laid, written as a document, given its settings there and read
# back into a new level, as Import > MRN reads it.

SETTINGS_CLASS = "/Script/MetaRoadMeshBuild.MetaRoadBuildSettings"
TRIANGULATION = "/Script/MetaRoadMeshBuild.TriangulateRoadToolProperties"
DRIVE_SURFACE = "/Script/MetaRoadMeshBuild.RoadSurfaceToolProperties"
DECALS = "/Script/MetaRoadMeshBuild.RoadDecalToolProperties"
# The zone types the shipped UV debug presets give their material (the presets' Override Materials).
UV_PRESET_ZONES = ("Biking", "Border", "Driving", "Marking", "Median", "Parking", "Restricted", "Shoulder", "Sidewalk",
                   "Undirected")


def set_build(copy, section, **fields):
    """Fields of one build-settings section (a class path above) for every actor of the copy, by the document's names."""
    copy.build.setdefault(section, {}).update(fields)


# Lane attribute types a document must describe in its `types` before a lane may carry one: the document's name ->
# (value struct, descriptor class, interpolation), as the plugin's writer describes them.
ATTRIBUTE_TYPES = {
    "CrossSection": ("RoadLaneAttributeCrossSectionValue", "/Script/MetaRoad.RoadLaneAttributeCrossSectionDescriptor",
                     "interpolated"),
}


def road_attribute(document, road_ids, name, attribute):
    """The lane attribute `name` (as the document holds it: {"keys": [...]}) on the centre line of every section of the
    roads whose ids are given, as the Attribute sub-mode adds it there; its type described in the document. Returns the
    words a refused field would be named by in the import's warnings."""
    if name not in ATTRIBUTE_TYPES:
        raise CaptureError(f"no attribute type {name!r} known here: {sorted(ATTRIBUTE_TYPES)}")
    struct, descriptor, interpolation = ATTRIBUTE_TYPES[name]
    document.setdefault("types", {})[name] = {"struct": struct, "interpolation": interpolation, "fields": {},
                                              "extensions": {"METAROAD": {"class": descriptor}}}
    wanted = set(road_ids)
    found = 0
    for road in document.get("roads", []):
        if road["id"] in wanted:
            for section in road["layout"]["sections"]:
                section.setdefault("attributes", {})[name] = attribute
            found += 1
    if found != len(wanted):
        raise CaptureError(f"the document holds {found} of the roads {sorted(wanted)} given the attribute {name}")
    return (name,) + tuple(field for key in attribute["keys"] for field in key.get("value", {}))


def material(path):
    """A material reference as the document writes it: the object path."""
    name = path.rsplit("/", 1)[1]
    return f"{path}.{name}"


def zone_materials(zones, mesh=None, decal=None):
    """Override Materials of the Triangulation section: these zone types' mesh and decal material. A reference to an
    asset inside a value goes under the value's extensions.METAROAD, as the writer puts it."""
    references = {}
    if mesh is not None:
        references["meshMaterial"] = material(mesh)
    if decal is not None:
        references["decalMaterial"] = material(decal)
    return [[zone, {"extensions": {"METAROAD": dict(references)}}] for zone in zones]


def apply_preset(copy, preset_name):
    """Apply Preset as the Preset panel applies it: the preset's settings over the copy's (its actors are new, so their
    own are the defaults). The shipped UV presets give every zone type their debug material and switch some layers
    off: the switches are read from the preset, the material is the preset's own."""
    preset = load(PRESETS + preset_name)
    sources = [s for s in preset.get_editor_property("settings").get_editor_property("property_sets") if s is not None]
    if not sources:
        raise CaptureError(f"the preset {preset_name} holds no settings")
    for source in sources:
        section = source.get_class().get_path_name()
        try:
            build = source.get_editor_property("build")
        except Exception as error:
            if "Failed to find property" not in str(error):
                raise
            continue   # The triangulation section has no Build switch.
        if not build:
            set_build(copy, section, build=False)
    set_build(copy, TRIANGULATION, forceAssignMaterial=True,
              overrideMaterials=zone_materials(UV_PRESET_ZONES, mesh=DEBUG_MATERIALS + "M_" + preset_name))
    unreal.log(f"[docs_capture] preset {preset_name} on {copy.label}: {copy.build}")


def load(path):
    asset = unreal.load_asset(path)
    if asset is None:
        raise CaptureError(f"no asset {path}")
    return asset


def realize(copies, out_dir, name, edit=None):
    """The level written as `<out_dir>/<name>.mrn`, each copy's build settings set on its actors there, `edit(document,
    road ids by <copy label>/<road>)` given the document to change what else the editor's panels would set (a lane
    attribute, say), read back into a new stage (scenes.new_stage) and built. Returns the scenes.Scene: every actor
    read, the roads named <copy label>/<road>."""
    import json
    import os
    path = os.path.join(out_dir, name + ".mrn").replace("\\", "/")
    os.makedirs(out_dir, exist_ok=True)
    written, size, summary = unreal.MetaRoadBlueprintLibrary.export_mrn_file(_world(), path, "")
    if not written:
        raise CaptureError(f"the level was not written: {summary}")
    with open(path, encoding="utf-8") as handle:
        document = json.load(handle)
    settings = {actor.get_name(): copy.build for copy in copies for actor in copy.actors if copy.build}
    given = set()
    for actor in document.get("actors", []):
        build = settings.get(actor["id"])
        if not build:
            continue
        holder = actor.setdefault("extensions", {}).setdefault("METAROAD", {})
        held = holder.setdefault("buildSettings", {"class": SETTINGS_CLASS, "propertySets": []})
        for section, fields in build.items():
            found = [s for s in held["propertySets"] if s.get("class") == section]
            if not found:
                found = [{"class": section}]
                held["propertySets"].append(found[0])
            found[0].update(fields)
        given.add(actor["id"])
    missing = sorted(set(settings) - given)
    if missing:
        raise CaptureError(f"the document has no actor {missing}; it has {[a['id'] for a in document.get('actors', [])]}")
    ids = {f"{c.label}/{road}": scenes._road_id(spline) for c in copies for road, spline in c.roads.items()}
    edited_words = ()
    if edit is not None:
        edited_words = tuple(edit(document, ids) or ())
    with open(path, "w", encoding="utf-8") as handle:
        json.dump(document, handle, indent=1)
    scenes.new_stage()
    world = _world()
    read, summary, warnings, actors = unreal.MetaRoadBlueprintLibrary.import_mrn_file(world, path)
    if not read:
        raise CaptureError(f"the document was not read back: {summary}")
    unreal.log(f"[docs_capture] {name}: {summary}")
    for warning in warnings:
        unreal.log_warning(f"[docs_capture] {name}: {warning}")
    words = (("buildSettings", "propertySets") + tuple(f for b in settings.values() for s in b.values() for f in s)
             + edited_words)
    refused = [w for w in warnings if any(word in w for word in words)]
    if refused:
        raise CaptureError(f"build settings not read as written: {refused}")
    rebuild(actors)
    by_id = {scenes._road_id(s): s for a in actors for s in a.get_components_by_class(unreal.RoadSplineComponent)}
    lost = [n for n, rid in ids.items() if rid not in by_id]
    if lost:
        raise CaptureError(f"roads not read back: {lost}")
    _actors().set_selected_level_actors([])
    return scenes.Scene(list(actors), {n: by_id[rid] for n, rid in ids.items()})


# -- a still of the Preview -------------------------------------------------------------------------------------------

# Frames the Preview gets to build the selected actors' meshes before a still (dense triangulations take longer than
# the view switch's own wait).
PREVIEW_FRAMES = 90


def preview_still(scene_ref, name, build, camera, wireframe=False, before=()):
    """The steps of one Preview still in a scene of its own: `build()` fills scene_ref["scene"] in a new level, the
    mode on, the Visibility switches (the wireframe as asked, no contours over the surfaces), the camera, every actor of
    the scene selected with no selection outline (the Preview builds the selection), the pointer off the roads, then `before` and the still (the
    gizmo hidden)."""
    from docs_capture import metaroad as mr
    from docs_capture import runner as r
    return [
        r.call(build),
        r.call(visibility, bShowWireframe=wireframe, bDrawBoundaries=False),
        *mr.enter(),
        r.camera(camera, settle=10),
        *mr.result_view(scene_ref),
        r.jump(r.ViewportFrac(0.99, 0.99)),
        r.wait(PREVIEW_FRAMES),
        *before,
        r.still(name),
    ]


def look_at(center_m, width_m, pitch, yaw):
    """A function for runner.camera(): the camera `pitch` degrees down, turned `yaw`, at the scene point `center_m`
    (east, north, up metres), far enough back that `width_m` fills cameras.SUBJECT_FILL of the view."""
    def framing():
        rotation = unreal.Rotator(roll=0.0, pitch=pitch, yaw=yaw)
        forward = rotation.get_forward_vector()
        distance = width_m * CM / (cameras.SUBJECT_FILL * 2.0 * math.tan(math.radians(cameras.FOV_DEG) / 2.0))
        c = world_point(center_m)
        return (unreal.Vector(c.x - forward.x * distance, c.y - forward.y * distance, c.z - forward.z * distance),
                rotation)
    return framing


# What a street spans beyond its reference line: a lane and a sidewalk each side (m).
STREET_WIDTH_M = 11.0


# -- a window of its own (not modal), opened by a click, taken alone, closed ---------------------------------------------

# Frames a window of its own gets to open and draw, and to go once its close button is clicked.
WINDOW_FRAMES = 30
# The close button in the window's title bar: window pixels in from its top-right corner.
CLOSE_IN_X, CLOSE_IN_Y = 18.0, 12.0


def _window_titled(rn, title):
    return [line for line in rn.ed.other_windows() if line.startswith(f"'{title}'")]


def window_still(name, title, open_at, before=()):
    """Steps: a click that opens the window `title`, then `before` (steps inside the open window), a still of it alone
    (the `dialog` crop), a click on its close button (found from the still's rectangle), each checked."""
    from docs_capture import runner as r
    import json
    import os

    def close_button(rn):
        with open(os.path.join(rn.out_dir, f"{name}.json"), encoding="utf-8") as handle:
            x, y, width, _ = json.load(handle)["window_rect"]
        return (x + width - CLOSE_IN_X, y + CLOSE_IN_Y)

    def window_is(open_wanted, why):
        def step(rn):
            if bool(_window_titled(rn, title)) != open_wanted:
                raise CaptureError(f"the window '{title}' {why}; the windows: {rn.ed.other_windows()}")
            return
            yield
        return step

    return [
        r.click(open_at),
        r.wait(WINDOW_FRAMES),
        window_is(True, "did not open"),
        *before,
        r.still(name, r.Window(title)),
        r.click(close_button),
        r.wait(WINDOW_FRAMES),
        window_is(False, "is still open after a click on its close button"),
    ]


# -- editor settings a board switches, kept off the host's config ---------------------------------------------------------
# The panels save these into the editor's config; a board sets them without saving and puts back what they were when it
# ends (restore_settings in its on_finish), so the next board starts as this one found them. The settings classes are no
# Blueprint types, so Python knows no snake_case names for their fields: a property is found by its own name.

VISIBILITY_SETTINGS = "/Script/MetaRoadEditor.MetaRoadVisibilitySettings"
BAKE_SETTINGS = "/Script/MetaRoadEditor.MetaRoadBakeSettings"
_settings_before = {}   # (class path, property) -> the value before the board


def _settings(class_path):
    settings_class = unreal.load_class(None, class_path)
    if settings_class is None:
        raise CaptureError(f"no class {class_path}")
    return unreal.get_default_object(settings_class)


def editor_settings(class_path, **switches):
    """Sets fields of an editor settings object (its class default, which the panel edits) by their property names."""
    settings = _settings(class_path)
    for name, value in switches.items():
        _settings_before.setdefault((class_path, name), settings.get_editor_property(name))
        settings.set_editor_property(name, value, unreal.PropertyAccessChangeNotifyMode.NEVER)


def visibility(**switches):
    """The Visibility panel's switches: bShowWireframe (Wireframe), bDrawBoundaries (the contours of the previewed
    surfaces)."""
    editor_settings(VISIBILITY_SETTINGS, **switches)


def restore_settings():
    for (class_path, name), value in _settings_before.items():
        _settings(class_path).set_editor_property(name, value, unreal.PropertyAccessChangeNotifyMode.NEVER)
    _settings_before.clear()
