"""The pictures of attributes/SpeedAttribute.md (shot list: docs/capture/shots/attributes/SpeedAttribute.json).

A straight two-lane road whose right outer lane carries Speed keys at 0 m and 20 m; in Attribute mode, Speed clicked in
the tree and the key at 20 m selected, its Max Speed in the Selection panel. Top camera, Schematic, the mode panel and
the viewport.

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
from docs_capture import runner as r

NAME = "SpeedAttribute"
OUT_DIR = r.default_out_dir(os.path.join(CAPTURE_ROOT, "out", NAME))
S = {"scene": None}

r.run([
    r.window(),
    *attribute_scenes.selected_speed_key(S, OUT_DIR, "speed-keys"),
], out_dir=OUT_DIR, name=NAME, deliver=[
    r.picture("speed-keys", "img/attributes/speed-attribute-keys.png", crop="panel+viewport"),
])
