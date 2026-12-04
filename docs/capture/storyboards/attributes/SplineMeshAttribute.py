"""The pictures of attributes/SplineMeshAttribute.md (shot list: docs/capture/shots/attributes/SplineMeshAttribute.json).

Roads of one lane and a sidewalk each side, each on its own actor; a low rail laid by a Spline Mesh profile along the
outer edge of the right sidewalk (key Alpha 1, drawn in a little). The guardrail: a curved road, the rail's pieces bent
along it. The end pieces: a straight road, the same rail with a terminal of another shape as Start Mesh and End Mesh,
and a key with Skip Segment leaving a gap between two runs. Preview, three-quarter camera. The plugin's sample draws with
a debug material, so the profiles are made in memory by the board (attribute_scenes, never saved) of the engine's basic
shapes in plain material instances: the rail a cube, the terminals a cone.

Run through capture.py (or in the editor: py "<this file>"); output: DOCS_CAPTURE_OUT, else docs/capture/out/<name>.
"""

import importlib
import os
import sys

CAPTURE_ROOT = os.environ.get("DOCS_CAPTURE_ROOT") or os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(CAPTURE_ROOT, "py"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import docs_capture.ue
import docs_capture.runner
import docs_capture.scenes
import docs_capture.cameras
import docs_capture.metaroad
for module in (docs_capture.ue, docs_capture.runner, docs_capture.scenes, docs_capture.cameras, docs_capture.metaroad):
    importlib.reload(module)   # Several boards run in one editor: each reloads the library.
import attribute_scenes
importlib.reload(attribute_scenes)
from attribute_scenes import attribute, driving, key, section, sidewalk
from docs_capture import cameras, scenes
from docs_capture import runner as r

NAME = "SplineMeshAttribute"
OUT_DIR = r.default_out_dir(os.path.join(CAPTURE_ROOT, "out", NAME))
S = {"scene": None, "made": {}}
CM = 100.0

# -- the rail -----------------------------------------------------------------------------------------------------------
# The engine's shapes are 1 m cubes and cones with their pivot in the middle. A key's Scale sizes every piece across and
# up (the cube becomes a rail 20 cm wide and 60 cm high), its Offset lifts it onto the sidewalk; along the lane the
# rail's pieces are the profile's Length Of Segment, a terminal keeps its own 1 m.
RAIL_SCALE = (0.2, 0.6)
RAIL_LIFT_CM = 30.0
# The rail stands this far inside the sidewalk's outer edge.
RAIL_IN_CM = 40.0
PIECE_LENGTH_CM = 400.0
RAIL_COLOR = (0.28, 0.30, 0.32)        # Galvanised steel.
TERMINAL_COLOR = (0.80, 0.55, 0.05)    # A terminal painted to be seen.
RAIL = "DocsCaptureGuardrail"
RAIL_WITH_ENDS = "DocsCaptureGuardrailEnds"

# -- the roads (metres; x east, y north) --------------------------------------------------------------------------------
# The curved road: from the west, turning by about 40 degrees over some 40 m.
CURVE = [{"p": [-20.0, 0.0, 0.0], "in": [40.0, 0.0, 0.0], "out": [40.0, 0.0, 0.0]},
         {"p": [16.0, -14.0, 0.0], "in": [30.0, -24.0, 0.0], "out": [30.0, -24.0, 0.0]}]
# The straight road, far enough from the curve that neither shows in the other's frame; 40 m long, the rail's gap from
# 14 m to 20 m.
ENDS_Y_M = -300.0
ENDS_LENGTH_M = 40.0
GAP_FROM_M = 14.0
GAP_TO_M = 20.0


def rail_key(s, **fields):
    return key(s, alpha=1.0, offset=[-RAIL_IN_CM, RAIL_LIFT_CM], scale=list(RAIL_SCALE), **fields)


def sections(profile, keys):
    return [section([driving(), sidewalk()], [driving(), sidewalk(**{profile: attribute(*keys)})])]


def build():
    scenes.new_stage()
    steel = attribute_scenes.plain_material("DocsCaptureRailSteel", RAIL_COLOR)
    paint = attribute_scenes.plain_material("DocsCaptureTerminalPaint", TERMINAL_COLOR)
    made = {"piece": attribute_scenes.shape_copy("DocsCaptureRailPiece", "Cube", steel),
            "terminal": attribute_scenes.shape_copy("DocsCaptureRailTerminal", "Cone", paint)}
    S["made"] = made
    types = [attribute_scenes.spline_mesh_profile(RAIL, made["piece"], PIECE_LENGTH_CM),
             attribute_scenes.spline_mesh_profile(RAIL_WITH_ENDS, made["piece"], PIECE_LENGTH_CM,
                                                  start=made["terminal"], end=made["terminal"])]
    half = ENDS_LENGTH_M / 2.0
    roads = {"rail": (CURVE, sections(RAIL, [rail_key(0)])),
             "ends": (scenes.straight((-half, ENDS_Y_M), (half, ENDS_Y_M)),
                      sections(RAIL_WITH_ENDS, [rail_key(0), rail_key(GAP_FROM_M, skipSegment=True),
                                                rail_key(GAP_TO_M)]))}
    S["scene"] = attribute_scenes.import_roads(
        [(name, attribute_scenes.ROADS_ACTOR + name, points, given) for name, (points, given) in roads.items()],
        os.path.join(OUT_DIR, "spline-mesh.mrn"), types)
    for name, (_, given) in roads.items():
        attribute_scenes.mark_as_profile(S["scene"].road(name), given)


def placed():
    attribute_scenes.count_placed("rail pieces and terminals", meshes=list(S["made"].values()))


# The guardrail: a low look along the rail from behind it, at a point of the curve, turned toward the road as the
# three-quarter camera is; the rail bends away through the frame.
RAIL_FOCUS_ALONG_M = 12.0
RAIL_FOCUS_RIGHT_M = 5.6
RAIL_SUBJECT_WIDTH_CM = 1500.0
RAIL_YAW_FROM_ROAD = -40.0


def rail_camera():
    import unreal
    road = S["scene"].road("rail")
    along = RAIL_FOCUS_ALONG_M * CM
    world = unreal.SplineCoordinateSpace.WORLD
    at = road.get_location_at_distance_along_spline(along, world)
    right = road.get_right_vector_at_distance_along_spline(along, world)
    heading = road.get_rotation_at_distance_along_spline(along, world).yaw
    focus = (at.x + right.x * RAIL_FOCUS_RIGHT_M * CM, at.y + right.y * RAIL_FOCUS_RIGHT_M * CM, at.z)
    return attribute_scenes.low_view(focus, RAIL_SUBJECT_WIDTH_CM, yaw=heading + RAIL_YAW_FROM_ROAD)()


# The end pieces: the gap between the runs in the middle of the frame, a terminal each side of it; the rail's line.
ENDS_FRAME_WIDTH_CM = 1100.0
ENDS_FOCUS_RIGHT_CM = 520.0


def ends_camera():
    centre, _, _ = S["scene"].bounds(["ends"])
    gap_middle_cm = ((GAP_FROM_M + GAP_TO_M) / 2.0 - ENDS_LENGTH_M / 2.0) * CM
    return cameras.three_quarter((centre.x + gap_middle_cm, centre.y + ENDS_FOCUS_RIGHT_CM, centre.z),
                                 ENDS_FRAME_WIDTH_CM)


r.run([
    r.window(),
    r.call(build),
    *attribute_scenes.preview_still(S, "guardrail", rail_camera, checks=[r.call(placed)]),
    r.camera(ends_camera, settle=10),
    r.selection_outline(False),
    r.wait(attribute_scenes.PREVIEW_SETTLE_FRAMES),
    r.still("end-pieces"),
    r.selection_outline(True),
], out_dir=OUT_DIR, name=NAME, deliver=[
    r.picture("guardrail", "img/attributes/spline-mesh-guardrail.png", crop="viewport"),
    r.picture("end-pieces", "img/attributes/spline-mesh-end-pieces.png", crop="viewport"),
])
