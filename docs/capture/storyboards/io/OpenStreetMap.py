"""The pictures of integrations/OpenStreetMap.md (shot list: docs/capture/shots/io/OpenStreetMap.json), but the
import's result (OpenStreetMapResult.py).

  img/io/openstreetmap-window.png      the Import OpenStreetMap window on Area from a Server: an area of about
                                       500 x 500 m drawn on its map, the Server row unfolded after Ping (five callouts)
  img/io/openstreetmap-pick-area.mp4   in the window, Go to moves the map to a place, Draw Area and a drag draw an area,
                                       the status line changes
  img/io/openstreetmap-pick-area.png   the video's poster: the window with the area drawn

The window as the boards drive it: osm_window.py. Import is never pressed here. Ping asks the project's Overpass servers
a query that costs them nothing; the picture shows how they answered on the day.
Run through capture.py (docs/capture/README.md); output: DOCS_CAPTURE_OUT, else docs/capture/out/<name>.
"""

import importlib, os, sys, json

CAPTURE_ROOT = os.environ.get("DOCS_CAPTURE_ROOT") or os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(CAPTURE_ROOT, "py"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import docs_capture.ue, docs_capture.runner, docs_capture.scenes, docs_capture.cameras, docs_capture.metaroad
import docs_capture.callouts
for module in (docs_capture.ue, docs_capture.runner, docs_capture.scenes, docs_capture.cameras, docs_capture.metaroad,
               docs_capture.callouts):
    importlib.reload(module)   # Several boards run in one editor: each reloads the library.
import tile_window_scenes, osm_window
for module in (tile_window_scenes, osm_window):
    importlib.reload(module)
import unreal
from docs_capture import callouts as co
from docs_capture import metaroad as mr
from docs_capture import runner as r
from docs_capture.ue import CaptureError
import osm_window as ow

NAME = "OpenStreetMap"
OUT_DIR = r.default_out_dir(os.path.join(CAPTURE_ROOT, "out", NAME))
TITLE = ow.TITLE

# The video's level window shows Alexanderplatz, where the map opens; Go to moves it to the Gate.
ALEX_LAT, ALEX_LON = 52.5219, 13.4132
SERVER_URL = "https://overpass-api.de/api/interpreter"
# Ping waits up to 15 s for each server; the other servers' "asking..." stands in the folded list, not on screen, so the
# board waits the time-out out (frames at about 60 a second): then every server has answered and Ping is enabled again.
PING_FRAMES = 1100
# The title bar's close button, from the window's top-right corner (window pixels): the editor's own window chrome.
CLOSE_FROM_RIGHT = 18
CLOSE_FROM_TOP = 14


def server_title(rn):
    """The folded Server row's title before a ping: "Server: <host>" of the server asked first."""
    for host in ("overpass-api.de", "maps.mail.ru", "overpass.kumi.systems", "overpass.private.coffee"):
        rect = rn.ed.find_text(f"Server: {host}", "", 0)
        if rect is not None:
            return (rect[0] + rect[2] / 2.0, rect[1] + rect[3] / 2.0)
    raise CaptureError("no Server row title on screen")


def close_button(still):
    def at(rn):
        with open(os.path.join(OUT_DIR, still + ".json"), encoding="utf-8") as handle:
            x, y, w, h = json.load(handle)["window_rect"]
        return (x + w - CLOSE_FROM_RIGHT, y + CLOSE_FROM_TOP)
    return at


def mark_window(rn):
    """The shot list's five callouts: the tabs, the map, Server and Ping, the options, the status line and Import."""
    result = co.mark(
        "window",
        co.Callout(co.Around(r.Text("Area from a Server"), r.Text("Part of a File")), box=True, side="above"),
        co.Callout(co.Rect(*ow.map_rect(rn)), box=False, side="left", offset=(-250, -150)),
        co.Callout(co.Around(r.Text(SERVER_URL), r.Text("Ping")), box=True, side="right"),
        co.Callout(co.Around(r.Text("Where the Roads Go"), r.Text("Roundabouts as Rings")), box=True, side="above"),
        co.Callout(co.Around(r.Text("Import"), r.Text("Cancel")), box=True, side="left"),
    )(rn)
    if result is not None:
        yield from result


def close_window(still):
    return [r.click(close_button(still)), r.wait(10), ow.expect_window(False)]


r.run([
    r.window(),
    # The window: an area drawn at the Gate, the Server row unfolded, every server pinged.
    r.call(ow.build, ow.GATE_LAT, ow.GATE_LON),
    *mr.enter(),
    r.wait(30),
    *ow.open_window(),
    r.wait(10),
    *ow.draw_gate_area(),
    r.click(server_title),
    r.wait(10),
    r.click(r.Text("Ping")),
    r.wait(PING_FRAMES),
    r.jump((5, 5)),
    r.wait(30),
    r.still("window", r.Window(TITLE)),
    mark_window,
    *close_window("window"),
    # The video: the map opens on the level's window at Alexanderplatz; Go to, Find, Draw Area and a drag. The Gate's
    # tiles are on the host's disk from the picture above.
    r.call(ow.build, ALEX_LAT, ALEX_LON),
    *mr.enter(),
    r.wait(30),
    *ow.open_window(),
    r.wait(ow.FIND_FRAMES),
    r.jump(ow.map_point(0.5, 0.15)),
    r.wait(20),
    # At most about 180 frames: 8 s with the held first and last second.
    r.record("pick_area", r.Window(TITLE)),
    r.wait(3),
    r.click(ow.go_to_field, frames=10),
    r.wait(2),
    r.type_text(ow.GO_TO),
    r.wait(8),
    r.click(r.Text("Find"), frames=8),
    r.wait(18),
    r.click(r.Text("Draw Area"), frames=10),
    r.wait(2),
    r.move(ow.map_offset(-ow.HALF_BOX_PX, -ow.HALF_BOX_PX), frames=8),
    r.press(),
    r.move(ow.map_offset(ow.HALF_BOX_PX, ow.HALF_BOX_PX), frames=30),
    r.release(),
    r.wait(18),
    r.stop(),
    r.still("picked", r.Window(TITLE)),
    *close_window("picked"),
], out_dir=OUT_DIR, name=NAME, deliver=[
    r.picture("window", "img/io/openstreetmap-window.png", crop="dialog"),
    r.video("pick_area", "img/io/openstreetmap-pick-area.mp4", crop="dialog"),
    r.picture("picked", "img/io/openstreetmap-pick-area.png", crop="dialog"),
])
