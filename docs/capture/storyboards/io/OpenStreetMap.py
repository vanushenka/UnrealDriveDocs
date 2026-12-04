"""The pictures of integrations/OpenStreetMap.md (shot list: docs/capture/shots/io/OpenStreetMap.json).

  img/io/openstreetmap-window.png      the Import OpenStreetMap window on Area from a Server: an area of about
                                       500 x 500 m drawn on its map, the Server row unfolded after Ping (five callouts)
  img/io/openstreetmap-pick-area.mp4   in the window, Go to moves the map to a place, Draw Area and a drag draw an area,
                                       the status line changes
  img/io/openstreetmap-pick-area.png   the video's poster: the window with the area drawn

The level holds one Tile Map Window (source OSM, the first of the plugin's list); the window's map shows the same
source. The window is one of its own (not modal), set to WINDOW_W x WINDOW_H at the main window's corner (a recording
needs it inside the main window; at its own height its map's tiles make the PNG larger than a dialog's 400 KB). Go to
takes coordinates, so no place is searched; Import is never pressed. Ping asks the project's Overpass servers a query
that costs them nothing; the picture shows how they answered on the day.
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
import tile_window_scenes as tw
importlib.reload(tw)
import unreal
from docs_capture import scenes
from docs_capture import callouts as co
from docs_capture import metaroad as mr
from docs_capture import runner as r
from docs_capture.ue import CaptureError

NAME = "OpenStreetMap"
OUT_DIR = r.default_out_dir(os.path.join(CAPTURE_ROOT, "out", NAME))
P = mr.PANEL_TAB
TITLE = "Import OpenStreetMap (Experimental)"
IO_PALETTE = "I/O"
OSM_TILE = "OSM"
WINDOW_W, WINDOW_H = 1216, 820
OPEN_FRAMES = 30

# The place the page's Go to example names: the Brandenburg Gate, Berlin. The video's level window shows Alexanderplatz,
# where the map opens; Go to moves it to the Gate.
GATE_LAT, GATE_LON = 52.5163, 13.3777
GO_TO = "52.5163, 13.3777"
ALEX_LAT, ALEX_LON = 52.5219, 13.4132
WINDOW_ZOOM, WINDOW_SIZE = 18, 6
# Go to shows the map at zoom 16: 1.45 m a pixel at this latitude, so about 500 m is this many pixels each way.
HALF_BOX_PX = 172
# The import window's left column (its map's width) and the gaps round the map, in window pixels at scale 1.
MAP_COLUMN_PX = 620
MAP_MARGIN_PX = 10
GO_TO_LEFT_OF_FIND_PX = 140
SERVER_URL = "https://overpass-api.de/api/interpreter"
# Ping waits up to 15 s for each server; the other servers' "asking..." stands in the folded list, not on screen, so the
# board waits the time-out out (frames at about 60 a second): then every server has answered and Ping is enabled again.
PING_FRAMES = 1100
FIND_FRAMES = 240
# The title bar's close button, from the window's top-right corner (window pixels): the editor's own window chrome.
CLOSE_FROM_RIGHT = 18
CLOSE_FROM_TOP = 14


def build(lat, lon):
    scenes.new_stage()
    tw.place_tile_window(lat, lon, WINDOW_ZOOM, WINDOW_SIZE)


def _find(rn, text):
    rect = rn.ed.find_text(text, "", 0)
    if rect is None:
        raise CaptureError(f"no text {text!r} on screen")
    return rect


def go_to_field(rn):
    x, y, w, h = _find(rn, "Find")
    return (x - GO_TO_LEFT_OF_FIND_PX, y + h / 2.0)


def map_rect(rn):
    """The window's map: under the Go to row, over the Draw Area row, the left column's width."""
    fx, fy, fw, fh = _find(rn, "Find")
    dx, dy, dw, dh = _find(rn, "Draw Area")
    right = fx + fw + MAP_MARGIN_PX
    left = right - MAP_COLUMN_PX
    top = fy + fh + MAP_MARGIN_PX * 2
    bottom = dy - MAP_MARGIN_PX * 2
    return (left, top, right - left, bottom - top)


def map_point(fx, fy):
    def at(rn):
        x, y, w, h = map_rect(rn)
        return (x + w * fx, y + h * fy)
    return at


def map_offset(dx_px, dy_px):
    def at(rn):
        x, y, w, h = map_rect(rn)
        return (x + w / 2.0 + dx_px, y + h / 2.0 + dy_px)
    return at


def server_title(rn):
    """The folded Server row's title before a ping: "Server: <host>" of the server asked first."""
    for host in ("overpass-api.de", "maps.mail.ru", "overpass.kumi.systems", "overpass.private.coffee"):
        rect = rn.ed.find_text(f"Server: {host}", "", 0)
        if rect is not None:
            return (rect[0] + rect[2] / 2.0, rect[1] + rect[3] / 2.0)
    raise CaptureError("no Server row title on screen")


def expect_window(present):
    def step(rn):
        if any(TITLE in line for line in rn.ed.other_windows()) != present:
            raise CaptureError(f"the {TITLE} window {'did not open' if present else 'is still open'}: "
                               f"{rn.ed.other_windows()}")
        return
        yield
    return step


def reshape(rn):
    rn.ed.reshape_titled_window(TITLE, WINDOW_W, WINDOW_H)
    return
    yield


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
        co.Callout(co.Rect(*map_rect(rn)), box=False, side="left", offset=(-250, -150)),
        co.Callout(co.Around(r.Text(SERVER_URL), r.Text("Ping")), box=True, side="right"),
        co.Callout(co.Around(r.Text("Where the Roads Go"), r.Text("Roundabouts as Rings")), box=True, side="above"),
        co.Callout(co.Around(r.Text("Import"), r.Text("Cancel")), box=True, side="left"),
    )(rn)
    if result is not None:
        yield from result


def open_window():
    return [
        r.click(r.Text(IO_PALETTE, tab=P)),
        r.wait(10),
        r.click(r.Text(OSM_TILE, tab=P)),
        r.wait(OPEN_FRAMES),
        expect_window(True),
        reshape,
        r.wait(10),
        r.click(r.Text("Area from a Server")),
    ]


def close_window(still):
    return [r.click(close_button(still)), r.wait(10), expect_window(False)]


r.run([
    r.window(),
    # The window: an area drawn at the Gate, the Server row unfolded, every server pinged.
    r.call(build, GATE_LAT, GATE_LON),
    *mr.enter(),
    r.wait(30),
    *open_window(),
    r.wait(10),
    r.click(go_to_field),
    r.wait(5),
    r.type_text(GO_TO),
    r.wait(5),
    r.click(r.Text("Find")),
    r.wait(FIND_FRAMES),
    r.click(r.Text("Draw Area")),
    r.wait(5),
    r.move(map_offset(-HALF_BOX_PX, -HALF_BOX_PX), frames=10),
    r.press(),
    r.move(map_offset(HALF_BOX_PX, HALF_BOX_PX), frames=30),
    r.release(),
    r.wait(10),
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
    r.call(build, ALEX_LAT, ALEX_LON),
    *mr.enter(),
    r.wait(30),
    *open_window(),
    r.wait(FIND_FRAMES),
    r.jump(map_point(0.5, 0.15)),
    r.wait(20),
    # At most about 180 frames: 8 s with the held first and last second.
    r.record("pick_area", r.Window(TITLE)),
    r.wait(3),
    r.click(go_to_field, frames=10),
    r.wait(2),
    r.type_text(GO_TO),
    r.wait(8),
    r.click(r.Text("Find"), frames=8),
    r.wait(18),
    r.click(r.Text("Draw Area"), frames=10),
    r.wait(2),
    r.move(map_offset(-HALF_BOX_PX, -HALF_BOX_PX), frames=8),
    r.press(),
    r.move(map_offset(HALF_BOX_PX, HALF_BOX_PX), frames=30),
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
