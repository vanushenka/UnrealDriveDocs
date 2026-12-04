"""Scenes of the Attributes section: straight roads whose lanes carry attributes, written as an MR Network document and
read into the level as Import > MRN reads it (docs_capture.scenes.read_document).

A lane's attributes are written in the document's own form (MR Network section 8): `{ "<Type>": { "keys": [ { "s",
"value"? } ] } }`, each type described in `types` by its value struct and its descriptor class; a reference to an
asset (a profile, a material) goes in the value's `extensions.METAROAD`, by path. Only the plugin's shipped content is
named. Coordinates are metres, x east, y north; keys are metres from the start of the lane's sub-section.
"""

import json
import os
import uuid

from docs_capture import scenes

# The plugin's shipped content.
MARKS = "/MetaRoad/MetaRoad/Profiles/Marks/"
MATERIALS = "/MetaRoad/MetaRoad/Materials/"
PROFILES = "/MetaRoad/MetaRoad/Profiles/"


def asset(folder, name):
    """An asset's object path: <folder><name>.<name>."""
    return f"{folder}{name}.{name}"


def blueprint_class(folder, name):
    """A Blueprint's generated class path: <folder><name>.<name>_C."""
    return f"{folder}{name}.{name}_C"


# Attribute types: the document's name -> (value struct, descriptor class, interpolation).
NATIVE = "/Script/MetaRoad."
ATTRIBUTE_TYPES = {
    "Speed": ("RoadLaneAttributeValueSpeed", NATIVE + "RoadLaneAttributeSpeedDescriptor", "step"),
    "Mark": ("RoadLaneMark", NATIVE + "RoadLaneAttributeMarkDescriptor", "step"),
    "Zone": ("RoadLaneAttributeValueZone", NATIVE + "RoadLaneAttributeZoneDescriptor", "step"),
    "SidewalkHeight": ("RoadLaneAttributeSidewalkHeightValue", NATIVE + "RoadLaneAttributeSidewalkHeightDescriptor",
                       "interpolated"),
    "CurbCut": ("RoadLaneAttributeCurbCutValue", NATIVE + "RoadLaneAttributeCurbCutDescriptor", "step"),
    "CrossSection": ("RoadLaneAttributeCrossSectionValue", NATIVE + "RoadLaneAttributeCrossSectionDescriptor",
                     "interpolated"),
    "Polygon": ("RoadLaneAttributePolygonValue", NATIVE + "RoadLaneAttributePolygonDescriptor", "step"),
}


def blueprint_type(folder, name):
    """The type of an Attribute Profile asset: its Blueprint class, the Generate value."""
    return name, ("RoadLaneAttributeGenerateValue", blueprint_class(folder, name), "step")


# -- Spline Component / Spline Actor profiles of the engine's basic shapes ----------------------------------------------
#
# The plugin's sample profiles draw their meshes with its UV debug material. A picture of "an object repeated along a
# lane" uses the engine's own basic shapes instead, with their own material, which every project has: a profile made
# here, in memory, as a user makes one as a Blueprint (a subclass of Spline Component or Spline Actor whose template
# is set). Nothing is saved.
ENGINE_SHAPES = "/Engine/BasicShapes/"
CONE_MESH = asset(ENGINE_SHAPES, "Cone")
CYLINDER_MESH = asset(ENGINE_SHAPES, "Cylinder")
# A post: the engine's cylinder (1 m across, 1 m high) made 12 cm across and 2.5 m high.
POST_SCALE = (0.12, 0.12, 2.5)
# A cone: the engine's cone (1 m across, 1 m high) made 40 cm across and 60 cm high.
CONE_SCALE = (0.4, 0.4, 0.6)
# Their spacing along the lane (the profile's Length Of Segment): cones every 3 m, posts every 10 m.
CONE_SPACING_CM = 300.0
POST_SPACING_CM = 1000.0
GENERATE_VALUE = "RoadLaneAttributeGenerateValue"
_SHAPE_CLASSES = "_docs_capture_shape_profiles"   # kept on the unreal module: a board's reload must not define twice


def _shape_profiles():
    """The in-memory profiles {name: descriptor class}, made once per editor session."""
    import unreal
    made = getattr(unreal, _SHAPE_CLASSES, None)
    if made is not None:
        return made

    cone = unreal.load_asset(CONE_MESH)
    cylinder = unreal.load_asset(CYLINDER_MESH)
    if cone is None or cylinder is None:
        raise RuntimeError(f"no engine basic shape {CONE_MESH} / {CYLINDER_MESH}")

    def shaped(template, mesh, scale):
        template.set_editor_property("static_mesh", mesh)
        template.set_editor_property("relative_scale3d", unreal.Vector(*scale))

    # Every object of a class made here sets its fields as it is made (_post_init): the class default object and the
    # objects the build makes alike.
    @unreal.uclass()
    class DocsCaptureConeComponent(unreal.StaticMeshComponent):
        def _post_init(self):
            shaped(self, cone, CONE_SCALE)

    @unreal.uclass()
    class DocsCaptureConeRow(unreal.RoadLaneAttributeComponentTemplateDescriptor):
        def _post_init(self):
            self.set_editor_property("component_template", DocsCaptureConeComponent)
            self.set_editor_property("length_of_segment", CONE_SPACING_CM)

    @unreal.uclass()
    class DocsCapturePost(unreal.StaticMeshActor):
        def _post_init(self):
            shaped(self.static_mesh_component, cylinder, POST_SCALE)

    @unreal.uclass()
    class DocsCapturePostRow(unreal.RoadLaneAttributeActorTemplateDescriptor):
        def _post_init(self):
            self.set_editor_property("actor", DocsCapturePost)
            self.set_editor_property("length_of_segment", POST_SPACING_CM)

    for cls in (DocsCaptureConeComponent, DocsCaptureConeRow, DocsCapturePost, DocsCapturePostRow):
        unreal.get_default_object(cls)._post_init()
    made = {"Cones": DocsCaptureConeRow, "Posts": DocsCapturePostRow}
    setattr(unreal, _SHAPE_CLASSES, made)
    return made


def shape_profile_type(name):
    """The document type of an engine-shape profile, "Cones" or "Posts": (name, (value struct, class path, interp.))."""
    return name, (GENERATE_VALUE, _shape_profiles()[name].static_class().get_path_name(), "step")


def check_shapes_placed(name, mesh_path):
    """Fails, saying what it found, unless the Preview placed meshes of `mesh_path` for the profile `name`."""
    import unreal
    cls = _shape_profiles()[name]
    path = cls.static_class().get_path_name()
    loaded = unreal.load_class(None, path)
    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    placed, shapes = 0, 0
    for component in unreal.ObjectIterator(unreal.StaticMeshComponent):
        if component.get_world() != world:
            continue
        if "DocsCapture" in component.get_class().get_name() or "DocsCapture" in component.get_owner().get_class().get_name():
            shapes += 1
        mesh = component.get_editor_property("static_mesh")
        if mesh is not None and mesh.get_path_name() == mesh_path:
            placed += 1
    said = (f"{name}: {placed} mesh(es) of {mesh_path}, {shapes} component(s) of the profile's classes; the profile "
            f"{path} loads: {loaded is not None}")
    unreal.log(f"[docs_capture] {said}")
    if placed == 0:
        raise RuntimeError(said)


def _types(extra=()):
    with open(os.path.join(scenes.MODEL_DIR, "crossing.mrn"), encoding="utf-8") as handle:
        types = dict(json.load(handle)["types"])   # RoadZoneDriving, RoadZoneSidewalk
    for name, (struct, cls, interpolation) in list(ATTRIBUTE_TYPES.items()) + list(extra):
        types[name] = {"struct": struct, "interpolation": interpolation, "fields": {},
                       "extensions": {"METAROAD": {"class": cls}}}
    return types


# -- lanes and keys ------------------------------------------------------------------------------------------------------

LANE_WIDTH_M = scenes.LANE_WIDTH_M
SIDEWALK_WIDTH_M = 2.5
SIDEWALK = {"type": "RoadZoneSidewalk", "zoneType": "Sidewalk"}


def key(s, refs=None, **fields):
    """A key at s metres: its fields that differ from the defaults, and its asset references by path."""
    value = dict(fields)
    if refs:
        value["extensions"] = {"METAROAD": dict(refs)}
    out = {"s": s}
    if value:
        out["value"] = value
    return out


def attribute(*keys):
    return {"keys": list(keys)}


def driving(width=LANE_WIDTH_M, **attributes):
    lane = {"zone": dict(scenes.DRIVING), "width": width}
    if attributes:
        lane["attributes"] = attributes
    return lane


def sidewalk(width=SIDEWALK_WIDTH_M, **attributes):
    lane = {"zone": dict(SIDEWALK), "width": width}
    if attributes:
        lane["attributes"] = attributes
    return lane


def section(left, right, centre=None, s=0):
    """One section: lanes listed from the spline outwards on each side; `centre` the centre line's attributes."""
    out = {"s": s, "left": [{"lanes": list(left)}], "right": [{"lanes": list(right)}]}
    if centre:
        out["attributes"] = centre
    return out


def stable_id(*parts):
    """A 32-digit id the same every run, for a road or a section a storyboard addresses."""
    return uuid.uuid5(uuid.NAMESPACE_URL, "docs-capture/attributes/" + "/".join(parts)).hex


# -- the scenes ----------------------------------------------------------------------------------------------------------

ROADS_ACTOR = scenes.ROADS_ACTOR
ROAD_LENGTH_M = scenes.ROAD_LENGTH_M


def import_roads(roads, document_path, extra_types=(), actor_fields=None):
    """roads: [(name, actor, points, sections)]. Writes and reads the document; returns the Scene. Every road and
    section gets a stable id: stable_id(name) and stable_id(name, str(index)). actor_fields: {actor: fields of the
    MetaRoad actor} (its extensions.METAROAD, such as its build settings)."""
    document = scenes._document_module()
    doc = document.new(_types(extra_types))
    ids = {}
    for name, actor, points, sections in roads:
        given = []
        for index, item in enumerate(sections):
            item = dict(item)
            item["id"] = stable_id(name, str(index))
            given.append(item)
        rid = stable_id(name)
        document.add_road(doc, actor, points, given, road_id=rid)
        ids[name] = rid
    for actor in doc.tree.get("actors", []):
        if actor_fields and actor["id"] in actor_fields:
            actor["extensions"] = {"METAROAD": actor_fields[actor["id"]]}
    os.makedirs(os.path.dirname(document_path), exist_ok=True)
    doc.write(document_path)
    return scenes.read_document(document_path, ids)


def straight_road(out_dir, file_name, sections, length=ROAD_LENGTH_M, extra_types=(), actor_fields=None, height=0.0):
    """One straight road `road` of `length` metres along x, centred on the origin, `height` metres above the ground,
    on the actor ROADS_ACTOR."""
    half = length / 2.0
    points = scenes.straight((-half, 0.0), (half, 0.0))
    for point in points:
        point["p"][2] = height
    return import_roads([("road", ROADS_ACTOR, points, sections)],
                        os.path.join(out_dir, file_name), extra_types,
                        {ROADS_ACTOR: actor_fields} if actor_fields else None)


def build_settings(**triangulation):
    """An actor's build settings with the triangulation set's fields given (the format's names: surfaceDensityMode,
    triangleSize, edgeProfile ...)."""
    return {"buildSettings": {"class": "/Script/MetaRoadMeshBuild.MetaRoadBuildSettings", "propertySets": [
        dict({"class": "/Script/MetaRoadMeshBuild.TriangulateRoadToolProperties"}, **triangulation)]}}


def speed_road(out_dir):
    """A straight two-way road of 40 m, two lanes each side; the right outer lane carries Speed with keys at 0 m
    (13.89 m/s, 50 km/h) and 20 m (8.33 m/s, 30 km/h)."""
    speed = attribute(key(0, maxSpeed=13.89), key(20, maxSpeed=8.33))
    return straight_road(out_dir, "speed-road.mrn",
                         [section([driving(), driving()], [driving(), driving(Speed=speed)])])


# -- steps shared by the section's storyboards ----------------------------------------------------------------------------

# Where the pointer rests while a still is taken: low in the viewport, off the road and off the panel, so no tooltip
# and no hover highlight shows.
POINTER_REST = (0.5, 0.95)
PREVIEW_SETTLE_FRAMES = 40


# A low look at the road's right edge from the road: the kerb's face, a sidewalk's slope or a gutter seen from the lane.
# As low as the stage allows: the viewport sees 32 degrees above its axis, and above the horizon the stage has no sky.
LOW_PITCH = -38.0
FROM_ROAD_YAW = 40.0


def low_view(center, subject_width, pitch=LOW_PITCH, yaw=FROM_ROAD_YAW):
    """A function for runner.camera(): a camera `pitch` degrees down, turned by `yaw` from the road's direction (+x),
    far enough back that `subject_width` fills the viewport as cameras.three_quarter() does."""
    def framing():
        import unreal
        from docs_capture import cameras
        c = unreal.Vector(*center)
        rotation = unreal.Rotator(roll=0.0, pitch=pitch, yaw=yaw)
        forward = rotation.get_forward_vector()
        d = cameras._distance(subject_width)
        return (unreal.Vector(c.x - forward.x * d, c.y - forward.y * d, c.z - forward.z * d), rotation)
    return framing


def preview_still(scene_ref, still_name, camera, checks=()):
    """The scene in Preview at `camera` (a function for runner.camera()): a still of the window. The Preview builds
    the meshes of the selected actors, so the scene's actors stay selected; the still hides the gizmo and the selection
    outline."""
    from docs_capture import metaroad as mr
    from docs_capture import runner as r
    return [
        *mr.enter(),
        *mr.result_view(scene_ref),
        r.camera(camera, settle=10),
        r.move(r.ViewportFrac(*POINTER_REST), frames=6),
        r.wait(PREVIEW_SETTLE_FRAMES),
        *checks,
        r.still(still_name),
        r.selection_outline(True),
    ]


def focus(address):
    """Selects what an address names as the editor's Focus does (the key, its lane, the attribute's kind in the tree)."""
    import unreal
    focused, reason = unreal.MetaRoadBlueprintLibrary.focus_address(address)
    if not focused:
        raise RuntimeError(f"focus on {address} refused: {reason}")


ATTRIBUTE_TILE = "Attribute"
SPEED = "Speed"
TOP_MARGIN = 0.8


def selected_speed_key(scene_ref, out_dir, still_name, margin=TOP_MARGIN):
    """speed_road in Attribute mode: the road clicked, Edit > Attribute, Speed clicked in the tree, then the Speed key
    at 20 m on the right outer lane selected. Top camera, Schematic."""
    from docs_capture import cameras
    from docs_capture import metaroad as mr
    from docs_capture import runner as r
    from docs_capture import scenes as stage

    def build():
        stage.new_stage()
        scene_ref["scene"] = speed_road(out_dir)

    def key_selected():
        addresses = mr.selection()
        ok = len(addresses) == 1 and addresses[0].endswith("/" + SPEED + "@20")
        if not ok:
            import unreal
            unreal.log_warning(f"[docs_capture] selection is {addresses}")
        return ok

    return [
        r.call(build),
        *mr.enter(),
        r.camera(cameras.top_of(scene_ref, margin=margin), settle=10),
        *mr.select_road(scene_ref, "road"),
        *mr.open_tile(mr.EDIT_PALETTE, ATTRIBUTE_TILE),
        *mr.view(mr.VIEW_SCHEMATIC),
        r.click(r.Text(SPEED, tab=mr.PANEL_TAB)),
        r.wait(mr.SELECT_FRAMES),
        r.call(focus, key_address("road", 0, "R2", SPEED, 20)),
        r.wait(mr.SELECT_FRAMES),
        r.check(key_selected, "the Speed key at 20 m is not the selection"),
        r.camera(cameras.top_of(scene_ref, margin=margin), settle=10),   # Focus framed the key: back to the road.
        r.move(r.ViewportFrac(*POINTER_REST), frames=6),
        r.wait(20),
        r.still(still_name),
    ]


def key_address(road, section_index, lane, name, station_m):
    """The address of an attribute key: road `road`'s section by its id, lane `R<k>` / `L<k>` / `C`, the key's station
    on the road in metres."""
    return f"r:{stable_id(road)}/#{stable_id(road, str(section_index))}/{lane}/{name}@{station_m:g}"
