"""The map scenes of io/TileWindow, io/OpenStreetMap and integrations/EyesMap: a Tile Map Window at a real place, and
roads laid along the streets its tiles show.

The tiles come from the first source of the plugin's built-in list, "OSM" (the OpenStreetMap street map); the editor
fetches them as it does for a user, and keeps them on the host's disk.
"""

import unreal

# The first source of the plugin's built-in tile source list: the OpenStreetMap street map.
OSM_SOURCE = "OSM"
TILE_WINDOW_Z_CM = -1.0          # Between the stage's ground (-2 cm) and the roads (0): the roads' schematic draws over it.

# The street scene: a Tile Map Window over Unter den Linden, Berlin. The roads lie along the streets as the window's
# tiles at zoom 18 draw them (measured on the tiles, metres east and north of the window's anchor): the northern
# carriageway's middle 10.2 m north of the anchor, rising 0.114 m north a metre east; the southern one 43.1 m south,
# rising 0.111; Glinkastrasse south of the boulevard and Neustaedtische Kirchstrasse north of it.
PLACE_LAT, PLACE_LON = 52.5170, 13.3850
PLACE_ZOOM = 18
CARRIAGEWAY_NORTH_M = -10.2
CARRIAGEWAY_SLOPE = 0.114
SOUTH_CARRIAGEWAY_NORTH_M = -43.1
SOUTH_CARRIAGEWAY_SLOPE = 0.111
ROAD_EAST_M = (-340.0, 215.0)    # The boulevard's roads from the 6 x 6 window's west edge to its east edge.
GLINKA = [(58.2, -42.0), (67.0, -170.0)]
KIRCH = [(45.1, 0.0), (35.2, 167.0)]
ONE_WAY_HALF_M = 3.5             # Half of a two-lane one-way road: its lanes lie on the right of its line.


def place_tile_window(lat, lon, zoom, size, world_space=False, at=(0.0, 0.0)):
    """A Tile Map Window as Place Actors places one, its source the list's first (OSM), showing (lat, lon) at its
    anchor; nothing selected after."""
    actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    actor = actors.spawn_actor_from_class(unreal.TileMapWindow, unreal.Vector(at[0], at[1], TILE_WINDOW_Z_CM))
    component = actor.get_component_by_class(unreal.TileMapWindowComponent)
    component.set_editor_property("source", OSM_SOURCE)
    component.set_editor_property("latitude", lat)
    component.set_editor_property("longitude", lon)
    # Window Size is an FUintVector2, whose X and Y Python does not expose: its value is written as text.
    window_size = component.get_editor_property("window_size")
    window_size.import_text(f"(X={size},Y={size})")
    component.set_editor_property("window_size", window_size)
    component.set_editor_property("zoom", zoom)
    # Each set_editor_property is an edit of the Details panel's: the window lays its tile grid again on its next tick.
    component.set_editor_property("use_world_coordinate_space", world_space)
    actors.set_selected_level_actors([])
    unreal.log(f"[docs_capture] tile window: source {component.get_editor_property('source')}, ({lat}, {lon}), "
               f"zoom {zoom}, {window_size.export_text()}, world space {world_space}")
    return actor


def window_bounds(actor):
    """(origin, extent) in cm of the window's tiles: their middle lies a fraction of a tile off the window's anchor."""
    return actor.get_actor_bounds(False)


def _north_way():
    west, east = ROAD_EAST_M
    return [(e, CARRIAGEWAY_NORTH_M - ONE_WAY_HALF_M + CARRIAGEWAY_SLOPE * e) for e in (east, west)]


def lay_street_road():
    """One road along the boulevard's northern carriageway: two lanes one way, westward as the carriageway runs."""
    from docs_capture import scenes
    scene = scenes.lay_roads([("linden_north", _north_way(), scenes.one_way_street(2, False))])
    unreal.get_editor_subsystem(unreal.EditorActorSubsystem).set_selected_level_actors([])
    return scene


def lay_area_roads():
    """A small area of the same place: both carriageways as one-way roads and the two side streets, each along its
    street on the tiles; the side streets stop at the carriageways' edges (no junction is built)."""
    from docs_capture import scenes
    west, east = ROAD_EAST_M
    south_way = [(e, SOUTH_CARRIAGEWAY_NORTH_M + ONE_WAY_HALF_M + SOUTH_CARRIAGEWAY_SLOPE * e) for e in (west, east)]
    scene = scenes.lay_roads([
        ("linden_north", _north_way(), scenes.one_way_street(2, False)),
        ("linden_south", south_way, scenes.one_way_street(2, False)),
        ("glinka", GLINKA, scenes.street(lanes_each_way=1, sidewalk=False)),
        ("kirch", KIRCH, scenes.street(lanes_each_way=1, sidewalk=False)),
    ])
    unreal.get_editor_subsystem(unreal.EditorActorSubsystem).set_selected_level_actors([])
    return scene
