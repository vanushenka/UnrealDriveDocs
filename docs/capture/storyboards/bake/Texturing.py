"""Texturing (baking/Texturing.md): Preview stills from above -- three T-junctions under the shipped build presets
UV0_Debug, UV1_Debug and UV2_Debug (west to east), each still close on its junction's mouth, joined left to right; and a crossing whose driving surface shows the rut mask (the vertex color's red channel) in the plugin's
debug vertex-color material.
Every copy is a MetaRoad actor of its own, so each takes its own preset.
Run through capture.py (docs/capture/README.md); output: DOCS_CAPTURE_OUT, else docs/capture/out/<name>.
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
import bake_scenes
for module in (docs_capture.ue, docs_capture.runner, docs_capture.scenes, docs_capture.cameras, docs_capture.metaroad,
               bake_scenes):
    importlib.reload(module)   # Several boards run in one editor: each reloads the library.
from docs_capture import cameras, scenes
from docs_capture import runner as r
import bake_scenes as bs

NAME = "Texturing"
OUT_DIR = r.default_out_dir(os.path.join(CAPTURE_ROOT, "out", NAME))
S = {"scene": None}

# -- the three UV channels: three T-junctions side by side, west to east UV0_Debug, UV1_Debug, UV2_Debug ---------------
UV_PRESETS = ("UV0_Debug", "UV1_Debug", "UV2_Debug")
UV_HALF_M = 12.0            # the main street's half length
UV_SIDE_M = 25.0            # the side street's length
UV_SPACING_M = 28.0         # between the copies' centres: a 4 m gap between the main streets
# Each still: the junction's mouth, where UV0 bends with the turning lanes, UV1 spans the road and UV2 keeps the world's
# grid -- close enough that the debug texture's grid reads.
UV_STRETCH_M = (0.0, -3.0)    # the view's centre, from the copy's centre: the mouth and the main street over it
UV_VIEW_M = 10.0              # the view's width: close enough that the texture's cell letters read in a pane of three


def uv_camera(index):
    def framing():
        east = UV_SPACING_M * (index - 1) + UV_STRETCH_M[0]
        return cameras.top(bs.world_point((east, UV_STRETCH_M[1])), UV_VIEW_M * bs.CM * cameras.SUBJECT_FILL)
    return framing


def build_uv():
    scenes.new_stage()
    copies = []
    for index, preset in enumerate(UV_PRESETS):
        east = UV_SPACING_M * (index - 1)
        copy = bs.t_junction(preset, at=(east, 0.0), half_m=UV_HALF_M, side_m=UV_SIDE_M)
        bs.apply_preset(copy, preset)
        copies.append(copy)
    S["scene"] = bs.realize(copies, OUT_DIR, "uv")


# -- the rut mask: a crossing, its driving surface in the debug vertex-color material ----------------------------------
VERTEX_COLOR_MATERIAL = bs.DEBUG_MATERIALS + "M_VertexColor"
# The channels no mask writes are filled black instead of white, so the picture shows the red channel alone.
MASK_ONLY = [0.0, 0.0, 0.0, 1.0]
RUT_VIEW_M = 56.0


def rut_camera():
    return cameras.top(bs.world_point((0.0, 0.0)), RUT_VIEW_M * bs.CM * cameras.SUBJECT_FILL)


def build_rut():
    scenes.new_stage()
    copy = bs.crossing("Rut Mask")
    bs.set_build(copy, bs.TRIANGULATION,
                 overrideMaterials=bs.zone_materials([bs.ZONE_DRIVING], mesh=VERTEX_COLOR_MATERIAL))
    bs.set_build(copy, bs.DRIVE_SURFACE, baseVertexColor=MASK_ONLY)
    S["scene"] = bs.realize([copy], OUT_DIR, "rut")


r.run([
    r.window(),
    *bs.preview_still(S, "uv0", build_uv, uv_camera(0)),
    r.camera(uv_camera(1), settle=10),
    r.wait(bs.PREVIEW_FRAMES),
    r.still("uv1"),
    r.camera(uv_camera(2), settle=10),
    r.wait(bs.PREVIEW_FRAMES),
    r.still("uv2"),
    *bs.preview_still(S, "rut", build_rut, rut_camera),
], out_dir=OUT_DIR, name=NAME, on_finish=[bs.restore_settings], deliver=[
    r.side_by_side(["uv0", "uv1", "uv2"], "img/bake/texturing-uv-channels.png", crop="viewport"),
    r.picture("rut", "img/bake/texturing-rut-mask.png", crop="viewport"),
])
