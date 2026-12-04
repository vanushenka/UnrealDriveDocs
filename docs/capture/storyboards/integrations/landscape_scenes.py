"""The scene of the Landscape pictures: a gently hilly Landscape made at run time, the RoadSplines edit layer, and a
street over it whose MetaRoad actor names the Landscape. Nothing is saved: the Landscape lives in the unsaved level of
the board, its material in a folder of the project that is never saved.

The Landscape is made as a person makes one: Landscape Mode > Manage > New > Create, with the panel's settings as they
come (8 x 8 components of 63 quads of 1 m: 504 m a side, centred on the origin). Its hills are raised on the Landscape's first edit layer by the engine's Apply Spline
(Landscape > Editor): each a ridge, a curve rising from the base and falling back to it, with a wide falloff to its
sides, so the ground rolls gently. The
RoadSplines layer is added from the Edit Layers list (its + button, then the class picker), as the page tells.

Coordinates are metres, x east, y north, as in the demo scenes; heights in metres above the Landscape's base.
"""

import re

import unreal

from docs_capture import runner as r
from docs_capture import scenes
from docs_capture.ue import CaptureError

LANDSCAPE_MODE = "EM_Landscape"
STAGE_GROUND = "DocsGround"
# The stage's flat ground, under the Landscape's base and tinted as the terrain: past the Landscape's edge the meadow
# goes on to the horizon of a three-quarter view.
GROUND_BELOW_CM = -20.0
STAGE_SUN = "DocsSun"
# A terrain's shape reads only by its shading: the stage's high sun from behind the three-quarter camera leaves rolling
# ground flat grey-green. For the Landscape scenes the sun is lower and lights the view from its right.
SUN_ROTATION = unreal.Rotator(roll=0.0, pitch=-40.0, yaw=-100.0)
ROAD_SPLINES_CLASS = "/Script/MetaRoadEditor.LandscapeEditLayerRoadSplines"
ROAD_SPLINES_CLASS_LABEL = "Landscape Edit Layer Road Splines"
ROAD_SPLINES_LAYER = "RoadSplines"
PICK_CLASS_TITLE = "Pick Landscape Edit Layer Class"
SELECT_BUTTON = "Select"
CREATE_BUTTON = "Create"
SETTLE_FRAMES = 30
LANDSCAPE_UPDATE_FRAMES = 90
TERRAIN_FOLDER = "/Game/DocsCaptureTemp"
TERRAIN_MATERIAL = "MI_DocsCaptureTerrain"
TERRAIN_PARENT = "/Engine/BasicShapes/BasicShapeMaterial"
TERRAIN_COLOR = unreal.LinearColor(0.16, 0.20, 0.09, 1.0)   # A dry meadow green under the grey road.

# The ridges: points (east m, north m, height m), each rising from the base (0) and falling back to it. Raised only,
# never lowered. A long ridge runs beside the street to its north, so the street runs along a gentle hillside and its
# flattened band is a terrace; a lower one stands behind it to the south, and a hill crosses the street's far end.
RIDGES = [
    [(-160.0, 22.0, 0.0), (-90.0, 22.0, 9.0), (0.0, 22.0, 9.0), (90.0, 22.0, 9.0), (160.0, 22.0, 0.0)],
    [(-150.0, -70.0, 0.0), (-60.0, -65.0, 6.0), (40.0, -75.0, 5.0), (140.0, -70.0, 0.0)],
    [(75.0, -60.0, 0.0), (80.0, -15.0, 5.0), (85.0, 25.0, 8.0), (95.0, 80.0, 0.0)],
]
RIDGE_WIDTH_CM = 200.0           # The crest of a ridge, before its falloff.
RIDGE_FALLOFF_CM = 4000.0        # How far each side a ridge eases back to the ground.
RIDGE_SUBDIVISIONS = 16

# The street: one driving lane each way and a sidewalk at each edge, straight along x at one height.
ROAD_HALF_LENGTH_M = 55.0
ROAD_HEIGHT_M = 2.5
ROADS_ACTOR = "Roads"
ROAD = "main"


def log(text):
    unreal.log(f"[docs_capture] landscape: {text}")


# -- what the host has ------------------------------------------------------------------------------------------------

def report_host():
    """Logs what a Landscape picture needs of the host: the Landscape classes and the road-splines layer class."""
    log(f"unreal.Landscape {hasattr(unreal, 'Landscape')}, LandscapeEditorObject "
        f"{hasattr(unreal, 'LandscapeEditorObject')}, road splines layer class {_road_splines_class() is not None}")


def _road_splines_class():
    return unreal.load_class(None, ROAD_SPLINES_CLASS)


# -- the Landscape ----------------------------------------------------------------------------------------------------

def prepare_stage():
    """The stage's flat ground moved under where the Landscape will lie and tinted as the terrain; the sun lowered."""
    actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    for actor in actors.get_all_level_actors():
        if actor.get_actor_label() == STAGE_GROUND:
            location = actor.get_actor_location()
            actor.set_actor_location(unreal.Vector(location.x, location.y, GROUND_BELOW_CM), False, False)
            actor.static_mesh_component.get_material(0).set_vector_parameter_value("Color", TERRAIN_COLOR)
        if actor.get_actor_label() == STAGE_SUN:
            actor.set_actor_rotation(SUN_ROTATION, False)
    terrain_material()


def terrain_material():
    """The engine's basic shape material tinted meadow green, made in memory in a folder of the project that is never
    saved (the one there when a board made it before)."""
    material = unreal.find_object(None, f"{TERRAIN_FOLDER}/{TERRAIN_MATERIAL}.{TERRAIN_MATERIAL}")
    if material is None:
        material = unreal.AssetToolsHelpers.get_asset_tools().create_asset(
            TERRAIN_MATERIAL, TERRAIN_FOLDER, unreal.MaterialInstanceConstant,
            unreal.MaterialInstanceConstantFactoryNew())
        if material is None:
            raise CaptureError(f"no material instance {TERRAIN_MATERIAL} made in {TERRAIN_FOLDER}")
        edit = unreal.MaterialEditingLibrary
        edit.set_material_instance_parent(material, unreal.load_asset(TERRAIN_PARENT))
        edit.set_material_instance_vector_parameter_value(material, "Color", TERRAIN_COLOR)
        edit.update_material_instance(material)
    return material


def landscape():
    """The level's one Landscape, or None."""
    actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    found = [a for a in actors.get_all_level_actors() if isinstance(a, unreal.Landscape)]
    return found[0] if found else None


def edit_layer_names(land):
    getter = getattr(land, "get_edit_layers_bp", None) or getattr(land, "get_edit_layers")
    names = []
    for layer in getter():
        name_of = getattr(layer, "get_name_bp", None) or getattr(layer, "get_name")
        names.append(str(name_of()))
    return names


def check_landscape():
    land = landscape()
    if land is None:
        raise CaptureError("Create made no Landscape")
    origin, extent = land.get_actor_bounds(False)
    log(f"made {land.get_actor_label()} at {origin} extent {extent}, edit layers {edit_layer_names(land)}")
    return land


def finish_landscape():
    """The terrain material on the Landscape and its hills raised on its first edit layer."""
    land = check_landscape()
    land.set_editor_property("landscape_material", terrain_material())
    # Shaded by the sun but casting no shadow: the long soft shadows of the ridges hid the ground they fell on.
    land.set_editor_property("cast_shadow", False)
    base_layer = edit_layer_names(land)[0]
    holder = unreal.get_editor_subsystem(unreal.EditorActorSubsystem).spawn_actor_from_class(
        unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
    spline = unreal.new_object(unreal.SplineComponent, holder)
    for ridge in RIDGES:
        spline.set_spline_points([scenes.world_point(point) for point in ridge], unreal.SplineCoordinateSpace.LOCAL,
                                 True)
        land.editor_apply_spline(spline, RIDGE_WIDTH_CM, RIDGE_WIDTH_CM, RIDGE_FALLOFF_CM, RIDGE_FALLOFF_CM,
                                 0.0, 0.0, RIDGE_SUBDIVISIONS, True, False, None, base_layer)
    unreal.get_editor_subsystem(unreal.EditorActorSubsystem).destroy_actor(holder)
    log(f"{len(RIDGES)} ridges raised on {base_layer}")


def make_landscape_steps():
    """Landscape Mode > New > Create with the settings above, then the material and the hills."""
    return [
        r.mode(LANDSCAPE_MODE, settle=SETTLE_FRAMES),
        r.call(report_host),
        r.click(r.Text(CREATE_BUTTON)),
        r.wait(SETTLE_FRAMES),
        r.call(finish_landscape),
        r.wait(LANDSCAPE_UPDATE_FRAMES),
    ]


# -- the RoadSplines edit layer ----------------------------------------------------------------------------------------

_RECT = re.compile(r"rect=\((?P<x>-?[\d.]+), (?P<y>-?[\d.]+), (?P<w>[\d.]+) x (?P<h>[\d.]+)\)")


def _widgets(rn, x, y):
    return [line for line in rn.ed.describe_widgets_at(x, y).split("\n") if line]


def _widget_type(line):
    return line.split(" ", 2)[1]


def _parse_rect(line):
    """(x, y, w, h) of a describe line '... rect=(x, y, w x h)'."""
    found = _RECT.search(line)
    if found is None:
        raise CaptureError(f"no rectangle in the widget line {line!r}")
    return tuple(float(found.group(k)) for k in ("x", "y", "w", "h"))


def _button_right_of(rn, rect, step=4):
    """The centre of the first button right of a text's rectangle on its row."""
    x, y, w, h = rect
    row = y + h / 2.0
    for px in range(int(x + w), int(x + w) + 400, step):
        for line in _widgets(rn, px, row):
            if _widget_type(line) == "SButton":
                bx, by, bw, bh = _parse_rect(line)
                if bx >= x + w - 1:
                    return bx + bw / 2.0, by + bh / 2.0
    raise CaptureError(f"no button right of the text at {rect}")


def add_layer_button(rn):
    """The + of the Edit Layers list: the button right of its 'N Edit Layer(s)' count."""
    for count in ("1 Edit Layer", "2 Edit Layers"):
        rect = rn.ed.find_text(count)
        if rect is not None:
            at = _button_right_of(rn, rect)
            log(f"the + of the Edit Layers list at {at}")
            return at
    raise CaptureError("the Edit Layers list's count is not on screen")


LANDSCAPE_TAB = "Landscape"
EDIT_LAYERS_ROW = "Layers"          # the Edit Layers group's list row (the first of two rows of that name)
BASE_LAYER = "Layer"                # the name of a new Landscape's edit layer, shown when the list is open
EXPANDER_LEFT_OF_TEXT_PX = 12


def open_edit_layers_list(rn):
    """Opens the Edit Layers list by the arrow of its row, when it is folded (the panel remembers it)."""
    if rn.ed.find_text(BASE_LAYER, LANDSCAPE_TAB) is not None:
        return
    rect = rn.ed.find_text(EDIT_LAYERS_ROW, LANDSCAPE_TAB)
    if rect is None:
        raise CaptureError("the Edit Layers group has no Layers row on screen")
    x, y, w, h = rect
    yield from r.click((x - EXPANDER_LEFT_OF_TEXT_PX, y + h / 2.0))(rn)
    for _ in range(SETTLE_FRAMES // 3):
        yield
    if rn.ed.find_text(BASE_LAYER, LANDSCAPE_TAB) is None:
        raise CaptureError("the Edit Layers list did not open")


def road_splines_layer_steps():
    """The RoadSplines layer added as the page says: Edit Layers' +, the class picker, Landscape Edit Layer Road
    Splines, Select."""
    return [
        open_edit_layers_list,
        r.click(add_layer_button, opens_window=True),
        r.wait(SETTLE_FRAMES),
        r.still("_class_picker", r.Window(PICK_CLASS_TITLE)),
        r.click(r.Text(ROAD_SPLINES_CLASS_LABEL)),
        r.wait(SETTLE_FRAMES // 3),
        r.click(r.Text(SELECT_BUTTON)),
        r.wait(SETTLE_FRAMES),
        r.check(lambda: ROAD_SPLINES_LAYER in edit_layer_names(landscape()),
                "the Edit Layers list has no RoadSplines layer"),
    ]


# -- the street ---------------------------------------------------------------------------------------------------------

def street():
    """A street straight along x over the hills, at one height, on a new actor; nothing selected."""
    ends = [(-ROAD_HALF_LENGTH_M, 0.0, ROAD_HEIGHT_M), (ROAD_HALF_LENGTH_M, 0.0, ROAD_HEIGHT_M)]
    return scenes.lay_roads([(ROAD, ends, scenes.street())], label=ROADS_ACTOR)


def curved_street():
    """The same street through three points of a curve (its middle point the one a person drags), so a moved middle
    point bends it smoothly. Laid as scenes.lay_road lays a road, but with curve points."""
    try:
        from metaroad_mcp import convert   # the plugin's lane grammar
    except ImportError as error:
        raise CaptureError(f"the MetaRoad plugin's Python (metaroad_mcp) is not importable: {error}")
    actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    owner = actors.spawn_actor_from_class(unreal.MetaRoad, unreal.Vector(0.0, 0.0, 0.0))
    owner.set_actor_label(ROADS_ACTOR)
    points = [(-ROAD_HALF_LENGTH_M, 0.0, ROAD_HEIGHT_M), (0.0, 0.0, ROAD_HEIGHT_M),
              (ROAD_HALF_LENGTH_M, 0.0, ROAD_HEIGHT_M)]
    library = unreal.MetaRoadNetworkLibrary
    result, made = library.add_road_spline(owner, [scenes.world_point(p) for p in points],
                                           unreal.RoadSplinePointType.CURVE)
    scenes._done(result, "the curved street")
    left, right = scenes.street()
    specs = [(0.0, left, right)]
    layout = [convert.section({"s_cm": 0.0, "left": list(left), "right": list(right)}, made, 0)]
    scenes._done(library.replace_layout(made, layout), "the curved street's lanes")
    scenes.mark_as_profile(made, specs)
    made.set_visibility(False)    # its Schematic made again from the lanes (scenes.lay_road says why)
    made.set_visibility(True)
    scenes._rebuild([owner])
    actors.set_selected_level_actors([])
    return scenes.Scene([owner], {ROAD: made})


def middle_point(scene):
    road = scene.road(ROAD)
    return road.get_location_at_spline_point(1, unreal.SplineCoordinateSpace.WORLD)


def assign_landscape(scene):
    """Details > Landscape > Landscape set to the level's Landscape on the street's actor(s): the terrain is drawn."""
    land = landscape()
    for actor in scene.actors:
        actor.set_editor_property("landscape", land)
    # The edit marks the actor out of date (the viewport's warning): built again, as after any edit.
    scenes._rebuild(scene.actors)
    log(f"Landscape set on {[a.get_actor_label() for a in scene.actors]}")


def landscape_scene_steps(scene_ref, lay):
    """The whole scene from a blank stage: the Landscape with its hills and its RoadSplines layer, the Landscape mode
    left, then `lay()` (returning the Scene) and the Landscape set on its actors."""
    def build_stage():
        scenes.new_stage()
        prepare_stage()

    def build_roads():
        scene_ref["scene"] = lay()
        assign_landscape(scene_ref["scene"])

    return [
        r.call(build_stage),
        r.close_tabs("Content Browser", "Output Log", "Outliner", "Details", "World Partition", "Message Log"),
        r.only_main_window(),
        *make_landscape_steps(),
        *road_splines_layer_steps(),
        r.leave_mode(LANDSCAPE_MODE),
        r.call(build_roads),
        r.wait(LANDSCAPE_UPDATE_FRAMES),
    ]


# -- the paint layers ----------------------------------------------------------------------------------------------------
# A Landscape material with two paint layers, Grass and Gravel: the ground is the meadow of the other pictures where
# neither is painted, a fresher green where Grass is, a sandy gravel where Gravel is. Its layers get their target layers
# and Landscape Layer Info objects as a person gives them, in Landscape Mode > Paint > Target Layers: the button that
# creates the layers from the material, then Auto-Fill with "Create new assets in the default folder". The street's
# actor names Gravel in Landscape Layer Name: its verge is painted with gravel, fading into the meadow over the side
# falloff. Nothing is saved: the material lives in memory, the layer infos in unsaved packages of the project.

PAINT_MATERIAL = "M_DocsCaptureLandscapePaint"
GRASS_LAYER = "Grass"
GRAVEL_LAYER = "Gravel"
PAINT_LAYERS = (GRASS_LAYER, GRAVEL_LAYER)
TRANSIENT_PACKAGE = "/Engine/Transient"
GRASS_COLOR = unreal.LinearColor(0.10, 0.22, 0.06, 1.0)
GRAVEL_COLOR = unreal.LinearColor(0.33, 0.25, 0.15, 1.0)     # sandy gravel, apart from the grey road and green meadow
PAINT_ROUGHNESS = 0.9
NODE_STEP_X, NODE_STEP_Y = 250, 150        # the material graph's layout, only for a person who opens it
ROAD_LAYER_NAME = "landscape_layer_name"
LAYER_INFO_CLASS = ("/Script/Landscape", "LandscapeLayerInfoObject")
PAINT_PALETTE = "Paint"
MANAGE_PALETTE = "Manage"
# The Layers row's count, as the panel words it for 0, 1 and 2 layers.
TARGET_LAYERS_COUNTS = ("0 Target Layers", "1 Target Layer", "2 Target Layers")
# The buttons right of that count, in order: create a layer, create the layers from the material, Auto-Fill. A disabled
# button is not found there: the second is the material's while the layers are not made yet (Auto-Fill disabled), the
# last is Auto-Fill once they are (the material's disabled).
FROM_MATERIAL_BUTTON, AUTO_FILL_BUTTON = 1, -1
AUTO_FILL_TITLE = "Auto-Fill Target Layer Assets"
CREATE_NEW_ASSETS = "Create new assets in the default folder if none are found."
CHECKBOX_LEFT_OF_TEXT_PX = 10
ALL_LAYERS_BUTTON = "All Layers"
# Where the verge's paint is read (metres north of the street's centre line, at its middle): under the street, 1 m past
# the sidewalk, further out into the side falloff, and well beyond it.
VERGE_PROBE_NORTH_M = (0.0, 6.5, 9.0, 12.0, 30.0)
VERGE_PROBE_M = 6.5
MIN_VERGE_WEIGHT = 0.5


def paint_material():
    """The two-layer Landscape material, made once in memory."""
    material = unreal.find_object(None, f"{TRANSIENT_PACKAGE}.{PAINT_MATERIAL}")
    if material is not None:
        return material
    material = unreal.new_object(unreal.Material, name=PAINT_MATERIAL)
    edit = unreal.MaterialEditingLibrary

    def node(cls, column, row):
        return edit.create_material_expression(material, cls, -NODE_STEP_X * column, NODE_STEP_Y * row)

    def color(value, column, row):
        made = node(unreal.MaterialExpressionConstant3Vector, column, row)
        made.set_editor_property("constant", value)
        return made

    def layer(name, column, row):
        made = node(unreal.MaterialExpressionLandscapeLayerSample, column, row)
        made.set_editor_property("parameter_name", name)
        return made

    def lerp(a, b, alpha, column, row):
        made = node(unreal.MaterialExpressionLinearInterpolate, column, row)
        edit.connect_material_expressions(a, "", made, "A")
        edit.connect_material_expressions(b, "", made, "B")
        edit.connect_material_expressions(alpha, "", made, "Alpha")
        return made

    grass = lerp(color(TERRAIN_COLOR, 3, 0), color(GRASS_COLOR, 3, 1), layer(GRASS_LAYER, 3, 2), 2, 0)
    ground = lerp(grass, color(GRAVEL_COLOR, 2, 2), layer(GRAVEL_LAYER, 2, 3), 1, 0)
    edit.connect_material_property(ground, "", unreal.MaterialProperty.MP_BASE_COLOR)
    roughness = node(unreal.MaterialExpressionConstant, 1, 2)
    roughness.set_editor_property("r", PAINT_ROUGHNESS)
    edit.connect_material_property(roughness, "", unreal.MaterialProperty.MP_ROUGHNESS)
    edit.recompile_material(material)
    log(f"paint material {material.get_path_name()} with layers {list(PAINT_LAYERS)}")
    return material


def layer_info(layer_name):
    """The Landscape Layer Info object of a paint layer, as the Auto-Fill made it."""
    registry = unreal.AssetRegistryHelpers.get_asset_registry()
    found = [data.get_asset() for data in registry.get_assets_by_class(unreal.TopLevelAssetPath(*LAYER_INFO_CLASS))]
    found = [info for info in found if info is not None and str(info.get_editor_property("layer_name")) == layer_name]
    if not found:
        raise CaptureError(f"no Landscape Layer Info object of the layer {layer_name}")
    return found[-1]


def _buttons_right_of(rn, rect, step=4):
    """The centres of the buttons right of a text's rectangle on its row, left to right."""
    x, y, w, h = rect
    row = y + h / 2.0
    centres = []
    for px in range(int(x + w), int(x + w) + 400, step):
        for line in _widgets(rn, px, row):
            if _widget_type(line) == "SButton":
                bx, by, bw, bh = _parse_rect(line)
                centre = (bx + bw / 2.0, by + bh / 2.0)
                if bx >= x + w - 1 and centre not in centres:
                    centres.append(centre)
    return centres


def target_layers_button(index):
    """A button of the Paint panel's Layers row, by its place right of the target layers' count."""
    def at(rn):
        for count in TARGET_LAYERS_COUNTS:
            rect = rn.ed.find_text(count, LANDSCAPE_TAB)
            if rect is not None:
                buttons = _buttons_right_of(rn, rect)
                if len(buttons) <= max(index, 0):
                    raise CaptureError(f"the Target Layers row has {len(buttons)} buttons, wanted the {index}th")
                log(f"Target Layers button {index} at {buttons[index]} ({count})")
                return buttons[index]
        raise CaptureError("the Target Layers count is not on screen")
    return at


def create_new_assets_checkbox(rn):
    rect = rn.ed.find_text(CREATE_NEW_ASSETS)
    if rect is None:
        raise CaptureError("the Auto-Fill dialog shows no 'Create new assets' option")
    x, y, w, h = rect
    return x - CHECKBOX_LEFT_OF_TEXT_PX, y + h / 2.0


def report_paint_layers():
    for name in PAINT_LAYERS:
        info = layer_info(name)
        log(f"layer info {info.get_path_name()} (layer {info.get_editor_property('layer_name')})")


def paint_layer_steps():
    """The paint material on the Landscape; in Landscape Mode > Paint its target layers made from the material and their
    layer infos by Auto-Fill; the mode left on its Manage palette, as the other pictures find it."""
    return [
        r.call(lambda: landscape().set_editor_property("landscape_material", paint_material())),
        r.wait(SETTLE_FRAMES),
        r.mode(LANDSCAPE_MODE, settle=SETTLE_FRAMES),
        r.click(r.Text(PAINT_PALETTE, tab=LANDSCAPE_TAB)),
        r.wait(SETTLE_FRAMES),
        r.click(target_layers_button(FROM_MATERIAL_BUTTON)),
        r.wait(SETTLE_FRAMES),
        r.click(target_layers_button(AUTO_FILL_BUTTON), opens_window=True),
        r.wait(SETTLE_FRAMES),
        r.still("_auto_fill", r.Window(AUTO_FILL_TITLE)),
        r.click(create_new_assets_checkbox),
        r.wait(SETTLE_FRAMES // 3),
        r.click(r.Text(ALL_LAYERS_BUTTON)),
        r.wait(SETTLE_FRAMES),
        r.call(report_paint_layers),
        r.click(r.Text(MANAGE_PALETTE, tab=LANDSCAPE_TAB)),
        r.wait(SETTLE_FRAMES // 3),
        r.leave_mode(LANDSCAPE_MODE),
    ]


def verge_weight(scene, north_m=VERGE_PROBE_M):
    """The Gravel weight of the ground north of the street's middle point, at north_m metres from its centre line."""
    land = landscape()
    info = layer_info(GRAVEL_LAYER)
    middle = middle_point(scene)
    at = unreal.Vector(middle.x, middle.y - north_m * scenes.CM, middle.z)
    return max(component.editor_get_paint_layer_weight_at_location(at, info)
               for component in land.get_components_by_class(unreal.LandscapeComponent))


def log_verge_weights(scene):
    log("Gravel weight north of the street's middle: " + ", ".join(
        f"{north:g} m {verge_weight(scene, north):.2f}" for north in VERGE_PROBE_NORTH_M))


def _update_landscape(scene):
    for road in scene.roads.values():
        road.update_landscape()


def paint_on(scene):
    """Gravel named on the street's actor (the paint layers made before), the terrain redrawn."""
    for actor in scene.actors:
        actor.set_editor_property(ROAD_LAYER_NAME, GRAVEL_LAYER)
    scenes._rebuild(scene.actors)     # the edit marks the actor out of date: built again, as after any edit
    _update_landscape(scene)
    log(f"{ROAD_LAYER_NAME} {GRAVEL_LAYER} on {[a.get_actor_label() for a in scene.actors]}")


def paint_off(scene):
    """Back to the meadow of the other pictures: no layer named on the street's actor, the terrain material."""
    for actor in scene.actors:
        actor.set_editor_property(ROAD_LAYER_NAME, "None")
    scenes._rebuild(scene.actors)
    _update_landscape(scene)
    landscape().set_editor_property("landscape_material", terrain_material())


# -- the Details panel held on the MetaRoad actor ------------------------------------------------------------------------
# The Landscape mode lets only Landscape actors be selected, and selects its Landscape when it starts. The Details panel
# is therefore locked on the MetaRoad actor (its padlock) before the mode starts, as a person keeps both in view.

DETAILS_TAB = "Details"
NAME_AREA = "SDetailNameArea"
LOCK_SCAN_ROWS_PX = 90
LOCK_SCAN_STEP_PX = 4


def details_lock_button(rn):
    """The padlock of the Details panel: the rightmost button of its name area."""
    x, y, w, h = rn.ed.tab_rect(DETAILS_TAB)
    for py in range(int(y) + 2, int(y) + LOCK_SCAN_ROWS_PX, LOCK_SCAN_STEP_PX):
        for px in range(int(x + w) - 2, int(x), -LOCK_SCAN_STEP_PX):
            lines = _widgets(rn, px, py)
            types = [_widget_type(line) for line in lines]
            if NAME_AREA in types and "SButton" in types[types.index(NAME_AREA):]:
                button = lines[len(types) - 1 - types[::-1].index("SButton")]
                bx, by, bw, bh = _parse_rect(button)
                log(f"the Details padlock at {(bx, by, bw, bh)}")
                return bx + bw / 2.0, by + bh / 2.0
    raise CaptureError("no button in the Details panel's name area")
