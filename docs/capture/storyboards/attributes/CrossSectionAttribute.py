"""The pictures of attributes/CrossSectionAttribute.md (shot list: docs/capture/shots/attributes/CrossSectionAttribute.json).

A straight road of two driving lanes each side, no sidewalks (with Edge Profile on, the Preview builds no sidewalk); the centre line carries Cross Section with one key at
its defaults (Depth 30, Falloff Width 150, Exponent 2); the actor's build settings turn Edge Profile on, Surface Density
Mode Refined (Delaunay), Triangle Size 50. Preview, the three-quarter camera on the road's start, so the cut end
shows the surface curving down into a gutter at the right edge.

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

NAME = "CrossSectionAttribute"
OUT_DIR = r.default_out_dir(os.path.join(CAPTURE_ROOT, "out", NAME))
S = {"scene": None}

TRIANGLE_SIZE_CM = 50
CM = 100.0
# The gutter sinks the surface 30 cm at the edge, below the stage's ground: the road stands this high above it.
ROAD_HEIGHT_M = 1.0
ROAD_LENGTH_M = 40.0
# The right edge at the road's start, the road running on away from the camera: the cut end shows the surface
# dropping into the gutter.
FOCUS_CM = (-ROAD_LENGTH_M / 2.0 * CM, 2.0 * attribute_scenes.LANE_WIDTH_M * CM - 150.0, ROAD_HEIGHT_M * CM)
SUBJECT_WIDTH_CM = 800.0
# Looking nearly along the road, so the gutter's dip shows across the picture.
GUTTER_YAW = 20.0


def build():
    scenes.new_stage()
    settings = attribute_scenes.build_settings(edgeProfile=True, surfaceDensityMode="refined", triangleSize=TRIANGLE_SIZE_CM)
    S["scene"] = attribute_scenes.straight_road(OUT_DIR, "cross-section.mrn", [
        section([driving(), driving()], [driving(), driving()],
                centre={"CrossSection": attribute(key(0))})], length=ROAD_LENGTH_M,
        actor_fields=settings, height=ROAD_HEIGHT_M)


r.run([
    r.window(),
    r.call(build),
    *attribute_scenes.preview_still(S, "gutter", attribute_scenes.low_view(FOCUS_CM, SUBJECT_WIDTH_CM, yaw=GUTTER_YAW)),
], out_dir=OUT_DIR, name=NAME, deliver=[
    r.picture("gutter", "img/attributes/cross-section-attribute-gutter.png", crop="viewport"),
])
