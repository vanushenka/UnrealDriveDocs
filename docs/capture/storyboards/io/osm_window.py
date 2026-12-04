"""The OSM import window as the boards of io/OpenStreetMap drive it: opened from the mode's I/O palette, set to one size,
a place found with Go to, an area drawn with Draw Area and a drag.

The level holds one Tile Map Window (source OSM, the first of the plugin's list); the window's map shows the same
source. The window is one of its own (not modal), set to WINDOW_W x WINDOW_H at the main window's corner (a recording
needs it inside the main window; at its own height its map's tiles make the PNG larger than a dialog's 400 KB). Go to
takes coordinates, so no place is searched.
"""

from docs_capture import scenes
from docs_capture import metaroad as mr
from docs_capture import runner as r
from docs_capture.ue import CaptureError

import tile_window_scenes as tw

P = mr.PANEL_TAB
TITLE = "Import OpenStreetMap (Experimental)"
IO_PALETTE = "I/O"
OSM_TILE = "OSM"
WINDOW_W, WINDOW_H = 1216, 820
OPEN_FRAMES = 30

# The place the page's Go to example names: the Brandenburg Gate, Berlin.
GATE_LAT, GATE_LON = 52.5163, 13.3777
GO_TO = "52.5163, 13.3777"
WINDOW_ZOOM, WINDOW_SIZE = 18, 6
# Go to shows the map at zoom 16: 1.45 m a pixel at this latitude, so about 500 m is this many pixels each way.
HALF_BOX_PX = 172
# The import window's left column (its map's width) and the gaps round the map, in window pixels at scale 1.
MAP_COLUMN_PX = 620
MAP_MARGIN_PX = 10
GO_TO_LEFT_OF_FIND_PX = 140
FIND_FRAMES = 240


def build(lat, lon):
    scenes.new_stage()
    return tw.place_tile_window(lat, lon, WINDOW_ZOOM, WINDOW_SIZE)


def find(rn, text):
    rect = rn.ed.find_text(text, "", 0)
    if rect is None:
        raise CaptureError(f"no text {text!r} on screen")
    return rect


def go_to_field(rn):
    x, y, w, h = find(rn, "Find")
    return (x - GO_TO_LEFT_OF_FIND_PX, y + h / 2.0)


def map_rect(rn):
    """The window's map: under the Go to row, over the Draw Area row, the left column's width."""
    fx, fy, fw, fh = find(rn, "Find")
    dx, dy, dw, dh = find(rn, "Draw Area")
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


def is_open(rn):
    return any(TITLE in line for line in rn.ed.other_windows())


def expect_window(present):
    def step(rn):
        if is_open(rn) != present:
            raise CaptureError(f"the {TITLE} window {'did not open' if present else 'is still open'}: "
                               f"{rn.ed.other_windows()}")
        return
        yield
    return step


def reshape(rn):
    rn.ed.reshape_titled_window(TITLE, WINDOW_W, WINDOW_H)
    return
    yield


def open_window():
    """I/O > OSM in the mode panel, the window set to its size, the Area from a Server tab."""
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


def draw_gate_area():
    """Go to the Gate's coordinates, Find, then Draw Area and a drag of about 500 x 500 m round the map's middle."""
    return [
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
    ]
