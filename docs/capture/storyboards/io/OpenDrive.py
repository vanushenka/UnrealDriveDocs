import importlib, os, sys

CAPTURE_ROOT = os.environ.get("DOCS_CAPTURE_ROOT") or os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(CAPTURE_ROOT, "py"))
import docs_capture.ue, docs_capture.runner, docs_capture.scenes, docs_capture.cameras, docs_capture.metaroad
for module in (docs_capture.ue, docs_capture.runner, docs_capture.scenes, docs_capture.cameras, docs_capture.metaroad):
    importlib.reload(module)   # Several boards run in one editor: each reloads the library.
import subprocess
import unreal
from docs_capture import cameras, scenes
from docs_capture import metaroad as mr
from docs_capture import runner as r
from docs_capture.ue import CaptureError

# An OpenDRIVE town imported with the defaults, in the Preview view (integrations/OpenDrive).
#
# The town is CARLA's Town03 (a roundabout and crossroads), not shipped with the docs: DOCS_CAPTURE_XODR names its
# .xodr file. Import > XODR opens a window of its own and its console command shows a progress window, so the board
# runs the same two halves the import does, with the import's defaults: the plugin's converter (Python, the engine's
# python.exe, the host's Saved/MetaRoad/Eyes/Python/site-packages; recentred, 3 cm tolerance), then the document read
# into the level as Import > MRN reads it, and the roads rebuilt as the out-of-date notice's Rebuild does. No tile map
# window is placed (it would ask a map service for tiles).

NAME = "OpenDrive"
OUT_DIR = r.default_out_dir(os.path.join(CAPTURE_ROOT, "out", NAME))
TOLERANCE_M = "0.03"          # The import's default tolerance, 3 cm.
CONVERTER_TIMEOUT_S = 300
# Town03's roundabout stands at the recentred origin; the crossroads west of it, 90 m off. The frame takes both.
# Scene metres (east, north) of its centre, and its width.
FRAME_CENTRE_M = (-45.0, 3.0)
FRAME_WIDTH_M = 130.0
# The stage's ground lies 2 cm under zero; a few of Town03's roads dip to 5 cm under it. The ground is lowered under
# the town's lowest point for this board, and widened so that its far edge stays above the frame of a town this large.
GROUND_Z_CM = -100.0
GROUND_SCALE = 8000.0         # The ground plane is 1 m a side: 8 km.
S = {"document": None}


def unstepped(fn):
    """A call that may show the editor's progress window (a level load, a large rebuild): that window ticks Slate, and
    Slate's tick steps the runner, which would step into this very call again. The runner's stepping is held while it
    runs (its tick still counts frames; nothing else of it changes)."""
    def step(rn):
        rn._advance = lambda: None
        try:
            fn()
        finally:
            del rn._advance
        return
        yield
    return step


def _xodr():
    path = os.environ.get("DOCS_CAPTURE_XODR")
    if not path or not os.path.isfile(path):
        raise CaptureError("set DOCS_CAPTURE_XODR to an OpenDRIVE town's .xodr (CARLA's Town03.xodr)")
    return path


def _converter():
    """The engine's python.exe, the converter's package root and the host's site-packages, as the import's door finds them."""
    import metaroad_opendrive
    engine = unreal.Paths.convert_relative_path_to_full(unreal.Paths.engine_dir())
    python = os.path.join(engine, "Binaries", "ThirdParty", "Python3", "Win64", "python.exe")
    package_root = os.path.dirname(os.path.dirname(os.path.abspath(metaroad_opendrive.__file__)))
    saved = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_saved_dir())
    site = os.path.join(saved, "MetaRoad", "Eyes", "Python", "site-packages")
    for path in (python, site):
        if not os.path.exists(path):
            raise CaptureError(f"the converter needs {path}")
    return python, package_root, site


def build():
    scenes.new_stage()
    actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    for actor in actors.get_all_level_actors():
        if actor.get_actor_label() == "DocsGround":
            location = actor.get_actor_location()
            actor.set_actor_location(unreal.Vector(location.x, location.y, GROUND_Z_CM), False, False)
            actor.set_actor_scale3d(unreal.Vector(GROUND_SCALE, GROUND_SCALE, 1.0))

    xodr = _xodr()
    stem = os.path.splitext(os.path.basename(xodr))[0]
    work = os.path.join(OUT_DIR, "opendrive")
    os.makedirs(work, exist_ok=True)
    document = os.path.join(work, stem + ".mrn")
    report = os.path.join(work, stem + ".report.json")
    python, package_root, site = _converter()
    env = dict(os.environ)
    env["PYTHONPATH"] = os.pathsep.join([package_root, site])
    command = [python, "-B", "-s", "-m", "metaroad_opendrive", "import", xodr, "--out", document, "--report", report,
               "--recenter", "auto", "--tolerance", TOLERANCE_M, "--compact"]
    result = subprocess.run(command, env=env, capture_output=True, text=True, timeout=CONVERTER_TIMEOUT_S)
    if result.returncode != 0 or not os.path.isfile(document):
        raise CaptureError(f"the converter exited {result.returncode}: {result.stderr[-1500:]}")
    unreal.log(f"[docs_capture] OpenDRIVE converted: {result.stdout.strip().splitlines()[-1] if result.stdout else ''}")
    S["document"] = document
    scene = scenes.read_document(document, {})
    unreal.log(f"[docs_capture] OpenDRIVE import: {len(scene.actors)} actors")


def town():
    return cameras.three_quarter(scenes.world_point(FRAME_CENTRE_M), FRAME_WIDTH_M * scenes.CM)


r.run([
    r.window(),
    unstepped(build),
    *mr.enter(),
    *mr.view(mr.VIEW_PREVIEW),
    r.wait(90),
    r.camera(town, settle=10),
    r.wait(30),
    r.still("import_result"),
], out_dir=OUT_DIR, name=NAME, deliver=[
    r.picture("import_result", "img/io/opendrive-import-result.png", crop="viewport"),
])
