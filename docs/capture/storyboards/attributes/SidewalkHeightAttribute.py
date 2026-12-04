"""The pictures of attributes/SidewalkHeightAttribute.md (shot list: docs/capture/shots/attributes/SidewalkHeightAttribute.json).

A straight road of one driving lane and one sidewalk each side; the right sidewalk carries Sidewalk Height keys at
18 m (15 cm) and 20 m (0 cm): a short ramp down to road level; the right driving lane carries width keys of its own
width at 0, 18 and 20 m, which give the sidewalk's mesh points at the two keys. Preview, a low camera on the road
before the ramp, looking along the kerb across it.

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

NAME = "SidewalkHeightAttribute"
OUT_DIR = r.default_out_dir(os.path.join(CAPTURE_ROOT, "out", NAME))
S = {"scene": None}

CM = 100.0
# Sidewalk Height adds no vertices to the mesh: it is read at the vertices the sidewalk's edges already have, and an
# edge breaks where a lane inside it has a width key. Width keys of the same width on the right driving lane at the two
# height keys give the kerb line vertices there, so the ramp runs between the keys.
# The keys 2 m apart: a ramp of 15 cm over 10 m is a few pixels of kerb face in any frame that holds it, one over 2 m
# bends the sidewalk visibly.
HEIGHT_KEYS_M = (18, 20)
ROAD_START_M = -attribute_scenes.ROAD_LENGTH_M / 2.0


def kerb_cm(station_m):
    """The kerb line (the right driving lane's outer edge) at a station along the road, at road level."""
    return ((ROAD_START_M + station_m) * CM, attribute_scenes.LANE_WIDTH_M * CM, 0.0)


# The camera stands on the road before the ramp and looks along the kerb across it, as low as the stage allows (the
# viewport sees 32 degrees above its axis and the stage has no sky): the full kerb near, the sidewalk bending down and
# the kerb's face closing at the ramp, the sidewalk flush with the road beyond it.
RAMP_PITCH = -36.0
RAMP_YAW = 60.0
RAMP_FOCUS_M = sum(HEIGHT_KEYS_M) / 2.0
RAMP_WIDTH_CM = 700.0


def build():
    scenes.new_stage()
    height = attribute(key(HEIGHT_KEYS_M[0], height=15), key(HEIGHT_KEYS_M[1], height=0))
    width = {"keys": [{"s": s, "value": attribute_scenes.LANE_WIDTH_M} for s in (0,) + HEIGHT_KEYS_M]}
    S["scene"] = attribute_scenes.straight_road(OUT_DIR, "sidewalk-height.mrn", [
        section([driving(), sidewalk()], [driving(width), sidewalk(SidewalkHeight=height)])])


r.run([
    r.window(),
    r.call(build),
    *attribute_scenes.preview_still(S, "ramp", attribute_scenes.low_view(kerb_cm(RAMP_FOCUS_M), RAMP_WIDTH_CM,
                                                                         pitch=RAMP_PITCH, yaw=RAMP_YAW)),
], out_dir=OUT_DIR, name=NAME, deliver=[
    r.picture("ramp", "img/attributes/sidewalk-height-attribute-ramp.png", crop="viewport"),
])
