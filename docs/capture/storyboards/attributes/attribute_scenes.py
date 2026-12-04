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
# lane" uses the engine's own basic shapes instead, with their own material, which every project has: profiles made here
# as a user makes them, as Blueprints (a Blueprint of Spline Component or Spline Actor whose template is set), in a
# folder of the project that is never saved. A class made in Python would not do: the build lists the profiles it
# places among the native classes and the Blueprint assets of the asset registry, and a Python class is neither.
ENGINE_SHAPES = "/Engine/BasicShapes/"
CONE_MESH = asset(ENGINE_SHAPES, "Cone")
CYLINDER_MESH = asset(ENGINE_SHAPES, "Cylinder")
SPHERE_MESH = asset(ENGINE_SHAPES, "Sphere")
TEMP_FOLDER = "/Game/DocsCaptureTemp"
# The engine's shapes are 1 m across and 1 m high, their pivot at their middle.
SHAPE_HALF_HEIGHT_CM = 50.0
# A generated component is placed with the key's Scale across and up and 1 along the lane, whatever its template's
# scale: the cone keeps the engine's size (1 m), lifted by the key's Offset so it stands on the lane.
CONE_LIFT_CM = SHAPE_HALF_HEIGHT_CM
# A lamp: a pole of the engine's cylinder 12 cm across and 4 m high, a sphere of 45 cm on top.
POLE_SCALE = (0.12, 0.12, 4.0)
POLE_HEIGHT_CM = 400.0
LAMP_HEAD_SCALE = (0.45, 0.45, 0.45)
# Their spacing along the lane (the profile's Length Of Segment): cones every 3 m, lamps every 10 m.
CONE_SPACING_CM = 300.0
LAMP_SPACING_CM = 1000.0
GENERATE_VALUE = "RoadLaneAttributeGenerateValue"
CONES = "Cones"
LAMPS = "Lamps"
# The Blueprints, by name: (parent class name in unreal, what they hold).
CONE_COMPONENT = "DocsCaptureCone"
LAMP_ACTOR = "DocsCaptureLamp"
PROFILE_BLUEPRINTS = {CONES: "DocsCaptureConeRow", LAMPS: "DocsCaptureLampRow"}


def _class_path(name):
    return f"{TEMP_FOLDER}/{name}.{name}_C"


def _blueprint(name, parent):
    """A Blueprint of `parent` under TEMP_FOLDER, made in memory and compiled (the one there when a board made it
    before); returns (blueprint, generated class)."""
    import unreal
    blueprint = unreal.find_object(None, f"{TEMP_FOLDER}/{name}.{name}")
    if blueprint is None:
        factory = unreal.BlueprintFactory()
        factory.set_editor_property("parent_class", parent)
        blueprint = unreal.AssetToolsHelpers.get_asset_tools().create_asset(name, TEMP_FOLDER, unreal.Blueprint, factory)
        if blueprint is None:
            raise RuntimeError(f"no Blueprint {name} of {parent.static_class().get_name()} made in {TEMP_FOLDER}")
        _fill(name, blueprint)
        unreal.BlueprintEditorLibrary.compile_blueprint(blueprint)
    generated = unreal.load_class(None, _class_path(name))
    if generated is None:
        raise RuntimeError(f"the Blueprint {name} has no generated class {_class_path(name)}")
    return blueprint, generated


def _mesh(path):
    import unreal
    mesh = unreal.load_asset(path)
    if mesh is None:
        raise RuntimeError(f"no engine basic shape {path}")
    return mesh


def _fill(name, blueprint):
    """The lamp's components, added to its Blueprint as the Components panel adds them (before it compiles)."""
    import unreal
    if name != LAMP_ACTOR:
        return
    subobjects = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
    root = subobjects.k2_gather_subobject_data_for_blueprint(blueprint)[0]
    for mesh, scale, height in ((CYLINDER_MESH, POLE_SCALE, POLE_HEIGHT_CM / 2.0),
                                (SPHERE_MESH, LAMP_HEAD_SCALE, POLE_HEIGHT_CM)):
        handle, failure = subobjects.add_new_subobject(unreal.AddNewSubobjectParams(
            parent_handle=root, new_class=unreal.StaticMeshComponent, blueprint_context=blueprint))
        if not unreal.SubobjectDataBlueprintFunctionLibrary.is_handle_valid(handle):
            raise RuntimeError(f"no component added to {name}: {failure}")
        component = unreal.SubobjectDataBlueprintFunctionLibrary.get_object(
            unreal.SubobjectDataBlueprintFunctionLibrary.get_data(handle))
        component.set_editor_property("static_mesh", _mesh(mesh))
        component.set_editor_property("relative_scale3d", unreal.Vector(*scale))
        component.set_editor_property("relative_location", unreal.Vector(0.0, 0.0, height))


def _shape_profiles():
    """The profiles {name: descriptor class}: Blueprints made in memory, their defaults set on their class objects."""
    import unreal
    cone_blueprint, cone = _blueprint(CONE_COMPONENT, unreal.StaticMeshComponent)
    unreal.get_default_object(cone).set_editor_property("static_mesh", _mesh(CONE_MESH))
    # A Blueprint class gives a new object only the defaults that differed from its parent's when it was compiled: the
    # mesh set on its class object reaches the cones only through a second compile.
    unreal.BlueprintEditorLibrary.compile_blueprint(cone_blueprint)
    _, lamp = _blueprint(LAMP_ACTOR, unreal.Actor)
    _, cones = _blueprint(PROFILE_BLUEPRINTS[CONES], unreal.RoadLaneAttributeComponentTemplateDescriptor)
    row = unreal.get_default_object(cones)
    row.set_editor_property("component_template", cone)
    row.set_editor_property("length_of_segment", CONE_SPACING_CM)
    _, lamps = _blueprint(PROFILE_BLUEPRINTS[LAMPS], unreal.RoadLaneAttributeActorTemplateDescriptor)
    row = unreal.get_default_object(lamps)
    row.set_editor_property("actor", lamp)
    row.set_editor_property("length_of_segment", LAMP_SPACING_CM)
    return {CONES: cones, LAMPS: lamps}


def shape_profile_type(name):
    """The document type of an engine-shape profile, CONES or LAMPS: (name, (value struct, class path, interp.))."""
    _shape_profiles()
    return name, (GENERATE_VALUE, _class_path(PROFILE_BLUEPRINTS[name]), "step")


def check_shapes_placed(name, mesh_path):
    """Fails, saying what it found, unless the Preview placed meshes of `mesh_path` for the profile `name`."""
    import unreal
    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    placed = 0
    for component in unreal.ObjectIterator(unreal.StaticMeshComponent):
        if component.get_world() != world:
            continue
        mesh = component.get_editor_property("static_mesh")
        if mesh is not None and mesh.get_path_name() == mesh_path:
            placed += 1
    said = f"{name}: {placed} mesh(es) of {mesh_path} in the level; the profile {_class_path(PROFILE_BLUEPRINTS[name])}"
    unreal.log(f"[docs_capture] {said}")
    if placed == 0:
        # What the build made of the profile's template, and what the template holds: where the meshes went missing.
        if name == CONES:
            template = unreal.load_class(None, _class_path(CONE_COMPONENT))
            made = [c for c in unreal.ObjectIterator(template) if c.get_world() == world]
            said += (f"; {len(made)} {CONE_COMPONENT} component(s) in the level, meshes "
                     f"{sorted({str(c.get_editor_property('static_mesh')) for c in made})}; the template's own mesh "
                     f"{unreal.get_default_object(template).get_editor_property('static_mesh')}; the profile's template "
                     f"{unreal.get_default_object(unreal.load_class(None, _class_path(PROFILE_BLUEPRINTS[CONES]))).get_editor_property('component_template')}")
        raise RuntimeError(said)


# -- plain meshes, materials and profiles made in memory -----------------------------------------------------------------
#
# The plugin's Spline Mesh and Lofting samples draw with its UV debug material too. Their pictures use profiles made here
# as a user makes them, Blueprints of the descriptor class, holding meshes and material
# instances of the engine's plain shape material: all in TEMP_FOLDER, never saved, the shipped samples only read. A mesh
# is a copy of one of the engine's basic shapes in such a material: a mesh whose geometry was built here (from a mesh
# description) was placed by the build but drew nothing as a spline mesh.
SHAPE_MATERIAL = asset(ENGINE_SHAPES, "BasicShapeMaterial")
SHAPE_COLOR_PARAMETER = "Color"
LOFTING_VALUE = "RoadLaneAttributeLoftingValue"
# A cross-section item's fields, copied from a sample's item to the copy's (its material replaced).
LOFTING_ITEM_FIELDS = ("curve", "coordinate_system", "chord_tolerance", "uv_scale", "flip_normals", "generate_caps")


def _temp(name):
    import unreal
    return unreal.find_object(None, f"{TEMP_FOLDER}/{name}.{name}")


def plain_material(name, color):
    """A material instance of the engine's plain shape material in `color` (linear r, g, b), made in memory."""
    import unreal
    material = _temp(name)
    if material is None:
        material = unreal.AssetToolsHelpers.get_asset_tools().create_asset(
            name, TEMP_FOLDER, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
        if material is None:
            raise RuntimeError(f"no material instance {name} made in {TEMP_FOLDER}")
        unreal.MaterialEditingLibrary.set_material_instance_parent(material, unreal.load_asset(SHAPE_MATERIAL))
        unreal.MaterialEditingLibrary.set_material_instance_vector_parameter_value(
            material, SHAPE_COLOR_PARAMETER, unreal.LinearColor(*color, 1.0))
    return material


def shape_copy(name, shape, material):
    """A copy of the engine's basic shape `shape` ("Cube", "Cone" ...) in `material`, made in memory."""
    import unreal
    mesh = _temp(name)
    if mesh is None:
        mesh = unreal.EditorAssetLibrary.duplicate_asset(ENGINE_SHAPES + shape, f"{TEMP_FOLDER}/{name}")
        if mesh is None:
            raise RuntimeError(f"no copy of {ENGINE_SHAPES + shape} made as {TEMP_FOLDER}/{name}")
        mesh.set_material(0, material)
    return mesh


def spline_mesh_profile(name, piece, length_of_segment_cm, start=None, end=None):
    """A Spline Mesh profile bending `piece` into segments of `length_of_segment_cm`, with its Start Mesh and End Mesh:
    the document type (name, (value struct, class path, interpolation))."""
    import unreal
    _, profile = _blueprint(name, unreal.RoadLaneAttributeSplineMeshDescriptor)
    row = unreal.get_default_object(profile)
    row.set_editor_property("static_mesh", piece)
    row.set_editor_property("start_mesh", start)
    row.set_editor_property("end_mesh", end)
    row.set_editor_property("length_of_segment", length_of_segment_cm)
    return name, (GENERATE_VALUE, _class_path(name), "step")


def lofting_copy(name, sample_class, material):
    """A Lofting profile with the cross-section and key template of the sample `sample_class` (a class path), every
    item in `material`: the document type (name, (value struct, class path, interpolation)). The sample is only read."""
    import unreal
    _, profile = _blueprint(name, unreal.RoadLaneAttributeLoftingDescriptor)
    sample = unreal.get_default_object(unreal.load_class(None, sample_class))
    items = []
    for item in sample.get_editor_property("items"):
        copy = unreal.CrossSectionProfileItem()
        for field in LOFTING_ITEM_FIELDS:
            copy.set_editor_property(field, item.get_editor_property(field))
        copy.set_editor_property("material", material)
        items.append(copy)
    row = unreal.get_default_object(profile)
    row.set_editor_property("items", items)
    row.set_editor_property("attribute_value_template", sample.get_editor_property("attribute_value_template"))
    unreal.log(f"[docs_capture] {name}: {len(items)} cross-section item(s) of {sample_class}")
    return name, (LOFTING_VALUE, _class_path(name), "step")


def count_placed(label, meshes=(), materials=()):
    """Logs, by component class, the mesh components of the level drawing one of `meshes` or `materials` (objects made
    above); fails, listing what the level holds, when there is none."""
    import unreal
    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    mesh_paths = {m.get_path_name(): m.get_name() for m in meshes}
    material_paths = {m.get_path_name(): m.get_name() for m in materials}
    counts, every = {}, {}
    for component in unreal.ObjectIterator(unreal.MeshComponent):
        if component.get_world() != world:
            continue
        kind = component.get_class().get_name()
        every[kind] = every.get(kind, 0) + 1
        hit = None
        if isinstance(component, unreal.StaticMeshComponent):
            mesh = component.get_editor_property("static_mesh")
            hit = mesh_paths.get(mesh.get_path_name()) if mesh is not None else None
        if hit is None:
            for material in component.get_materials():
                if material is not None and material.get_path_name() in material_paths:
                    hit = material_paths[material.get_path_name()]
                    break
        if hit is not None:
            counts[f"{kind}/{hit}"] = counts.get(f"{kind}/{hit}", 0) + 1
    said = f"{label}: placed {counts or 'nothing'}; the level's mesh components {every}"
    unreal.log(f"[docs_capture] {said}")
    if not counts:
        raise RuntimeError(said)
    return counts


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


# The lane lines of a plain street: a solid line on the centre line and at each driving lane's outer edge (a Mark key
# stands at the lane's outer edge).
LANE_LINE = "solid_150"


def lane_line():
    """A Mark attribute drawing a solid lane line from the start of its lane (or centre line) on."""
    return attribute(key(0, refs={"profile": asset(MARKS, LANE_LINE)}))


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


def straight_road(out_dir, file_name, sections, length=ROAD_LENGTH_M, extra_types=(), actor_fields=None, height=0.0,
                  profile_marks=False):
    """One straight road `road` of `length` metres along x, centred on the origin, `height` metres above the ground,
    on the actor ROADS_ACTOR. `profile_marks`: the road then takes the lane markings of the shipped road profile with
    its driving lanes, as a drawn road carries them (scenes.mark_as_profile)."""
    half = length / 2.0
    points = scenes.straight((-half, 0.0), (half, 0.0))
    for point in points:
        point["p"][2] = height
    scene = import_roads([("road", ROADS_ACTOR, points, sections)],
                         os.path.join(out_dir, file_name), extra_types,
                         {ROADS_ACTOR: actor_fields} if actor_fields else None)
    if profile_marks:
        mark_as_profile(scene.road("road"), sections)
    return scene


def _lane_texts(side):
    """A document side's lanes (sections' "left" / "right") in the plugin's lane grammar ("Driving:350")."""
    return [f"{lane['zone']['zoneType']}:{round(lane['width'] * CM_PER_M)}" for part in side for lane in part["lanes"]]


CM_PER_M = 100.0


def mark_as_profile(road, sections):
    """The markings of the shipped road profile with the road's driving lanes written onto a road read from a document,
    section by section (scenes.mark_as_profile); the road's Schematic made again from its lanes, as scenes.lay_road
    does."""
    scenes.mark_as_profile(road, [(section_["s"], _lane_texts(section_["left"]), _lane_texts(section_["right"]))
                                  for section_ in sections])
    road.set_visibility(False)
    road.set_visibility(True)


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


# -- gestures on lanes and keys ----------------------------------------------------------------------------------------

# The pin column's middle stands this far (window pixels) in from the mode panel's left edge.
PIN_COLUMN_PX = 17.0
# Where a key may stand after a drag, against where it was carried (m): the drag snaps to the spline's nearest point.
KEY_STATION_TOLERANCE_M = 0.5


def lane_location(scene_ref, road, station_cm, right_cm, up_cm=0.0):
    """A world location on a road: `station_cm` along its spline, `right_cm` to its right, `up_cm` above it."""
    import unreal
    spline = scene_ref["scene"].road(road)
    space = unreal.SplineCoordinateSpace.WORLD
    at = spline.get_location_at_distance_along_spline(station_cm, space)
    right = spline.get_right_vector_at_distance_along_spline(station_cm, space)
    return at + right * right_cm + unreal.Vector(0.0, 0.0, up_cm)


def on_lane(scene_ref, road, station_cm, right_cm, up_cm=0.0):
    """A runner position: the point lane_location() names, projected through the viewport camera."""
    from docs_capture import runner as r
    return lambda rn: r.World(lane_location(scene_ref, road, station_cm, right_cm, up_cm))


def pin(name):
    """A runner position: the pin of the attribute tree's row `name`."""
    from docs_capture import metaroad as mr
    from docs_capture import runner as r

    def at(rn):
        return (rn.ed.tab_rect(mr.PANEL_TAB)[0] + PIN_COLUMN_PX, r.Text(name, tab=mr.PANEL_TAB).resolve(rn)[1])
    return at


class _KeyAnchor:
    """mr.GizmoDrag's scene for a key: its 'end' is the key's anchor on the lane, where the move gizmo stands."""

    def __init__(self, scene_ref, road, station_cm, right_cm):
        self.scene_ref, self.road, self.station_cm, self.right_cm = scene_ref, road, station_cm, right_cm

    def end_location(self, road, high_s):
        return lane_location(self.scene_ref, self.road, self.station_cm, self.right_cm)


def key_drag(scene_ref, road, from_cm, to_cm, right_cm):
    """The selected key of a lane `right_cm` right of a road running along +x carried by the gizmo's x arrow from the
    station `from_cm` to `to_cm`."""
    from docs_capture import metaroad as mr
    return mr.GizmoDrag({"scene": _KeyAnchor(scene_ref, road, from_cm, right_cm)}, road, True, "x",
                        lambda _: lane_location(scene_ref, road, to_cm, right_cm))


def _selection_logged():
    from docs_capture import metaroad as mr
    import unreal
    addresses = mr.selection()
    unreal.log(f"[docs_capture] selection is {addresses}")
    return addresses


def _hex(guid):
    """An id as the addresses print it: 32 lower-case hex digits."""
    import unreal
    return "".join(c for c in unreal.GuidLibrary.conv_guid_to_string(guid) if c.isalnum()).lower()


def _names_lane(address, road_hex, lane_hex):
    """True when a selection address (printed by ids: r:<road>/#<sub-section>/#<lane>, each id cut to the digits that
    tell it apart) names this road's lane."""
    parts = address.split("/")
    return (len(parts) == 3 and parts[0].startswith("r:") and road_hex.startswith(parts[0][2:])
            and parts[2].startswith("#") and lane_hex.startswith(parts[2][1:]))


def lanes_selected(scene_ref, road, *lanes):
    """A predicate for runner.check(): the selection is exactly these lanes of the road's first section (R1, R2, L1 ...),
    told by their ids."""
    def predicate():
        spline = scene_ref["scene"].road(road)
        sides = spline.get_lane_sections()[0]
        wanted = []
        for lane in lanes:
            side = sides.get_editor_property("right_side" if lane[0] == "R" else "left_side")
            stored = side.get_editor_property("sub_sections")[0].get_editor_property("lanes")[int(lane[1:]) - 1]
            wanted.append(_hex(stored.get_editor_property("lane_id")))
        road_hex = _hex(spline.get_editor_property("road_id"))
        addresses = _selection_logged()
        return len(addresses) == len(wanted) and all(any(_names_lane(a, road_hex, w) for a in addresses) for w in wanted)
    return predicate


def key_selected_near(name, station_m):
    """A predicate for runner.check(): one key of the attribute `name` selected, standing at about `station_m` on the
    road."""
    def predicate():
        addresses = _selection_logged()
        if len(addresses) != 1 or "/" + name + "@" not in addresses[0]:
            return False
        return abs(float(addresses[0].rsplit("@", 1)[1]) - station_m) <= KEY_STATION_TOLERANCE_M
    return predicate


# -- an asset dragged from the Content Browser ---------------------------------------------------------------------------

CONTENT_BROWSER_TAB = "ContentBrowserTab1"
CONTENT_BROWSER_LABEL = "Content Browser"
# Frames the Content Browser gets to open, and to show the folder of an asset it is synced to.
BROWSER_OPEN_FRAMES = 20
BROWSER_SYNC_FRAMES = 30
# The first move of a drag: further than Slate's drag trigger distance (5 px), so the drag begins.
DRAG_START_PX = 24.0
DRAG_START_FRAMES = 4
# The Content Browser's widgets are found by their Slate types down a column of pixels, this far apart.
WIDGET_SCAN_PX = 6.0
# A column through the asset view, as a fraction of the Content Browser's width (the sources panel takes the left).
ASSET_VIEW_FRAC_X = 0.6
SEARCH_BOX_TYPES = ("SAssetSearchBox", "SSearchBox", "SFilterSearchBox")
# The first tile's column: this far right of the search box's left edge.
FIRST_TILE_IN_PX = 40.0
TILE_TYPE_PART = "AssetTileItem"
# Frames between the click into the search box and the typing.
SEARCH_FOCUS_FRAMES = 3


def content_browser_label(rn):
    from docs_capture.ue import CaptureError
    labels = [label for label in rn.ed.visible_tabs() if label.startswith(CONTENT_BROWSER_LABEL)]
    if len(labels) != 1:
        raise CaptureError(f"{len(labels)} Content Browser tabs visible: {rn.ed.visible_tabs()}")
    return labels[0]


def _widget_lines(rn, x, y):
    """(type, (x, y, w, h)) of every widget under a window pixel, outermost first."""
    import re
    pattern = re.compile(r"^\d+ (\S+) tag=\S* rect=\(([-\d.]+), ([-\d.]+), ([-\d.]+) x ([-\d.]+)\)")
    found = (pattern.match(line.strip()) for line in rn.ed.describe_widgets_at(x, y).splitlines())
    return [(m.group(1), tuple(float(v) for v in m.groups()[1:])) for m in found if m]


def _scan_down(rn, x, top, bottom, wanted):
    """The rectangle of the first widget whose type `wanted` accepts, met going down a column of window pixels."""
    from docs_capture.ue import CaptureError
    y = top
    while y < bottom:
        for widget_type, rect in _widget_lines(rn, x, y):
            if wanted(widget_type):
                return rect
        y += WIDGET_SCAN_PX
    raise CaptureError(f"no widget wanted from ({x:.0f}, {top:.0f}) down to {bottom:.0f}; at the middle: "
                       f"{rn.ed.describe_widgets_at(x, (top + bottom) / 2.0)}")


def _browser_rect(rn):
    return rn.ed.tab_rect(content_browser_label(rn))


def _search_box(rn):
    """(x, y, w, h) of the Content Browser's search box over its asset view (the sources panel left of it has its own)."""
    x, y, w, h = _browser_rect(rn)
    return _scan_down(rn, x + w * ASSET_VIEW_FRAC_X, y, y + h, lambda t: t in SEARCH_BOX_TYPES)


def _centre(rect):
    x, y, w, h = rect
    return (x + w / 2.0, y + h / 2.0)


def _in_turn(*steps):
    """Several runner steps as one (runner.when() takes one)."""
    def step(rn):
        for inner in steps:
            yield from inner(rn)
    return step


def show_in_content_browser(path):
    """The Content Browser docked again (mr.enter() closes it), in the asset `path`'s folder, its search box holding the
    asset's name: the asset's tile comes first (a name that others only extend sorts before them)."""
    import unreal
    from docs_capture import runner as r
    name = path.rsplit("/", 1)[-1].split(".")[0]
    folder = path.rsplit("/", 1)[0]

    def count_text():
        """The asset view's count once the search holds the name: the folder's assets whose name holds it, one selected."""
        shown = sum(name.lower() in p.rsplit("/", 1)[-1].split(".")[0].lower()
                    for p in unreal.EditorAssetLibrary.list_assets(folder, recursive=False))
        return f"{shown} item{'' if shown == 1 else 's'} (1 selected)"

    def filtered():
        return r.text_visible(count_text())()

    search = [
        r.click(lambda rn: _centre(_search_box(rn)), frames=1),
        r.wait(SEARCH_FOCUS_FRAMES),
        r.type_text(name),
        r.wait(BROWSER_SYNC_FRAMES),
    ]
    return [
        r.open_tab(CONTENT_BROWSER_TAB),
        r.wait(BROWSER_OPEN_FRAMES),
        r.call(lambda: unreal.EditorAssetLibrary.sync_browser_to_objects([path])),
        r.wait(BROWSER_SYNC_FRAMES),
        *search,
        # The first search a fresh Content Browser gets can go unread (seen once): typed again into the cleared box.
        r.when(lambda: not filtered(), _in_turn(r.log(f"the search for {name} was not taken; typed again"),
                                                r.tap("Escape"), *search)),
        r.check(filtered, f"the Content Browser's search did not narrow it to {name}"),
    ]


def close_content_browser():
    """The Content Browser closed when a board ends, so the next board's layout is the one it expects."""
    from docs_capture.ue import Editor
    editor = Editor()
    for label in editor.visible_tabs():
        if label.startswith(CONTENT_BROWSER_LABEL):
            editor.close_tab(label)


def first_tile(rn):
    """A runner position: the middle of the first tile of the Content Browser's asset view (its tile labels are not
    text blocks a search finds), below the search box."""
    x, y, w, h = _search_box(rn)
    bx, by, bw, bh = _browser_rect(rn)
    tile = _scan_down(rn, x + FIRST_TILE_IN_PX, y + h, by + bh, lambda t: TILE_TYPE_PART in t)
    import unreal
    unreal.log(f"[docs_capture] the first tile of the Content Browser at {tile}")
    return _centre(tile)


def drag_asset(to, frames):
    """The Content Browser's first tile (show_in_content_browser() puts the asset there) pressed, carried to the
    position `to` and released there."""
    from docs_capture import runner as r

    def started(rn):
        x, y = first_tile(rn)
        return (x, y - DRAG_START_PX)
    return [
        r.move(first_tile, frames=12),
        r.press(),
        r.wait(3),
        r.move(started, frames=DRAG_START_FRAMES),
        r.move(to, frames=frames),
        r.wait(6),
        r.release(),
    ]


def key_address(road, section_index, lane, name, station_m):
    """The address of an attribute key: road `road`'s section by its id, lane `R<k>` / `L<k>` / `C`, the key's station
    on the road in metres."""
    return f"r:{stable_id(road)}/#{stable_id(road, str(section_index))}/{lane}/{name}@{station_m:g}"
