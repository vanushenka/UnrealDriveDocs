"""Scenes of the Offset, Width and Section pages: the roads of roads_scenes.py with the lane markings a person's road
gets from the shipped road profile of its driving lanes (white centre and edge lines), as the library's lay_road gives
them. Not built yet: the caller adds its keys, then roads_scenes.finish().
"""

from docs_capture import scenes

import roads_scenes

# A road's one span starts at its low end (m).
SPAN_START_M = 0.0


def _marked(roads, lanes):
    """Every road of `roads` (a dict name -> road spline, one span of `lanes` each side) marked as its profile."""
    for road in roads.values():
        scenes.mark_as_profile(road, [(SPAN_START_M, list(lanes), list(lanes))])
    return roads


def straight_road(lanes=roads_scenes.TWO_LANES_AND_WALK, length_m=roads_scenes.ROAD_LENGTH_M):
    """roads_scenes.straight_road() with its lane markings. Roads {"road"}."""
    return _marked(roads_scenes.straight_road(lanes, length_m), lanes)


def two_roads_joined(lanes=roads_scenes.TWO_LANES_AND_WALK, length_m=roads_scenes.ROAD_LENGTH_M):
    """roads_scenes.two_roads_joined() with their lane markings. Roads {"A", "B"}."""
    return _marked(roads_scenes.two_roads_joined(lanes, length_m), lanes)
