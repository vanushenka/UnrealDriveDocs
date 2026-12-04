# Scripted captures of the editor -- the manual

Every picture of these docs that shows the editor is made by a script, so a release can retake all of them in one
style: panel and window screenshots, viewport stills, and short videos of pointer actions. The standard the pictures
keep (sizes, crops, cameras, scenes, file names) is `docs/IMAGES.md`; this file says how to make them.

Whoever captures a page writes its **storyboard** and nothing else. The rest is shared:

| Part | What it is | Who changes it |
|---|---|---|
| `storyboards/<section>/<Page>.py` | One storyboard a page: its scenes, steps and the pictures it delivers | whoever captures the page |
| `storyboards/examples/` | Working examples (`TJunctionStills.py`: two viewport stills and a panel screenshot) | the tooling's owner |
| `py/docs_capture/runner.py` | The storyboard runner and its steps (input, stills, recordings, deliverables) | the tooling's owner only |
| `py/docs_capture/ue.py` | The Python face of the DocsCapture plugin | the tooling's owner only |
| `py/docs_capture/scenes.py` | The stage and the demo scenes | the tooling's owner; a new scene goes in a file of its own (below) |
| `py/docs_capture/cameras.py` | The cameras `top` and `three-quarter` | the tooling's owner only |
| `py/docs_capture/metaroad.py` | Steps of the Meta Road mode: enter it, palettes, tiles, the view, selections | the tooling's owner only |
| `py/capture.py` | The launcher: `run` plays boards in the host's editor, `encode` makes the pictures | the tooling's owner only |
| `py/run_boards.py` | Plays the boards one after another inside the editor, then quits it | the tooling's owner only |
| `py/encode.py` | Crops, scales, draws the pointer, encodes mp4 / PNG (called by `capture.py encode`) | the tooling's owner only |
| `ue/DocsCapture/` | The editor plugin: Slate-level input, captures, tab and text lookup | the tooling's owner only |
| `model/*.mrn` | MR Network documents of the model figures; some are scenes (`t-junction`, `crossing`) | their figure's author |

The functions this manual names stay backward compatible. When one is missing or wrong for a picture, ask the
tooling's owner instead of copying or patching it in a storyboard.

## 1. Run boards

The host is an Unreal 5.8 project with the DocsCapture plugin wired in and its editor built (section 10). The
editor and the project come from `--editor` / `--project` or the environment:

```
export DOCS_CAPTURE_EDITOR=<engine>/Engine/Binaries/Win64/UnrealEditor.exe
export DOCS_CAPTURE_PROJECT=<host>/<Host>.uproject
<python> <docs>/capture/py/capture.py run --out <out> --timeout 900 <docs>/capture/storyboards/<section>/<Page>.py [<more boards> ...]
```

A machine that queues editor runs (several people or jobs on one host) wraps this command in its lock; its exact form is in
the machine's own notes, not here. Never start the editor any other way there.

- `<out>` is a new folder each run, outside the repository: never reuse one.
- **Batch:** give several boards to one run. They play one after another in one editor; each writes
  `<out>/<board file name>/`. The editor's start costs about 45 s (start-up and a 25 s warm-up); a board of a few stills
  takes 3-5 s, a board with recordings about 10-30 s. One board may take 600 s at most; `--timeout` is for the whole run.
  Runs of up to three boards were tried; there is no limit but `--timeout`, and a red board does not stop the next.
- The run waits its turn at the lock: other runs use the same host. A wait of a few minutes is normal.
- `capture.py run` prints `green` or `RED` with the error for each board and exits 0 only when all are green.

## 2. Read a run

| File | Says |
|---|---|
| `<out>/_results.json` | One entry a board: `board`, `ok`, `error` (the exception's text), `seconds` |
| `<out>/editor.log` | The editor's log. Grep `[docs_capture]` (the runner: each storyboard's start, its `done` / `FAILED at step N` with the traceback, warnings such as the selection a check saw) and `LogDocsCapture` (the plugin's reasons, such as a tab or text not found) |
| `<out>/<board>/_failure.png` | The window when a board failed: look at it first |
| `<out>/<board>/<still>.png` + `.json` | A still and its sidecar (window size, the viewport's and the visible tabs' rectangles, the pointer) |
| `<out>/<board>/<recording>/` | A recording's frames and `frames.json` |
| `<out>/<board>/_deliver.json` | What a green board hands to `encode` |
| `<out>/_done` | Written when every board ran; missing means the editor died or was killed (see `editor.log`'s end) |

`FAILED at step N` counts the steps of the board's list with the warm-up as step 0.

## 3. Make the pictures

```
<python> <docs>/capture/py/capture.py encode --out <out>
```

`<python>` here is any Python with `pip install -r docs/capture/requirements.txt` (Pillow, imageio-ffmpeg).
`encode` needs no editor and no lock. It reads every `_deliver.json` of the run and writes each picture under
`<out>/_publish/<file>`, prints each file's size, and fails a PNG over 400 KB or a video over 1.5 MB.

**Look at every picture** in `_publish` (open each PNG; for a video look at its poster and a few frames of
the recording). Then publish into the docs at the final paths:

```
<python> <docs>/capture/py/capture.py encode --out <out> --publish <docs>/source
```

The standard `encode` applies, from `IMAGES.md`: a still at most 1280 px wide (a narrower crop such as `panel` keeps its
pixels), no pointer unless the picture asks for one; a video at 1280 px, 30 fps, the first and the last second still,
at most 8 s, the pointer drawn with a ripple at each click and a key cap for a held key, H.264 `yuv420p`, a PNG poster
of the last frame beside it. Nothing else is drawn into a picture.

## 4. Write a storyboard

One file a page: `storyboards/<section>/<Page>.py`, the page's file name. Its pictures are the rows of
`shots/<section>/<Page>.json` (written by the page's writer: read it, do not edit it). A complete example,
`storyboards/examples/TJunctionStills.py`:

```python
import importlib, os, sys

CAPTURE_ROOT = os.environ.get("DOCS_CAPTURE_ROOT") or os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(CAPTURE_ROOT, "py"))
import docs_capture.ue, docs_capture.runner, docs_capture.scenes, docs_capture.cameras, docs_capture.metaroad
for module in (docs_capture.ue, docs_capture.runner, docs_capture.scenes, docs_capture.cameras, docs_capture.metaroad):
    importlib.reload(module)   # Several boards run in one editor: each reloads the library.
from docs_capture import cameras, scenes
from docs_capture import metaroad as mr
from docs_capture import runner as r

NAME = "TJunctionStills"
OUT_DIR = r.default_out_dir(os.path.join(CAPTURE_ROOT, "out", NAME))
S = {"scene": None}            # Filled by the build step; later steps read it when they start.


def build():
    scenes.new_stage()
    S["scene"] = scene = scenes.t_junction()
    scene.roads["main"] = max(scene.roads.values(), key=lambda spline: spline.get_spline_length())


r.run([
    r.window(),                                         # 1600 x 900, the docs' window
    r.call(build),
    *mr.enter(),                                        # the Meta Road mode, other panels and windows closed
    r.camera(cameras.top_of(S, margin=1.2), settle=10),
    *mr.select_actors(S),
    *mr.view(mr.VIEW_SCHEMATIC),
    r.still("schematic"),                               # a window still; the crop is chosen on delivery
    *mr.view(mr.VIEW_PREVIEW),
    r.still("preview"),
    *mr.view(mr.VIEW_SCHEMATIC),
    *mr.select_road(S, "main"),                         # a click on the road's middle, checked
    *mr.open_tile(mr.EDIT_PALETTE, mr.JUNCTION_TILE),   # Edit > Junction
    r.still("junction_list"),
], out_dir=OUT_DIR, name=NAME, deliver=[
    r.picture("schematic", "img/editor/editor-mode-schematic.png", crop="viewport"),
    r.picture("preview", "img/editor/editor-mode-preview.png", crop="viewport"),
    r.picture("junction_list", "img/start/quick-start-junction-list.png", crop="panel"),
])
```

Rules that make a board work:

- **Start with `r.window()` and `r.call(build)`**, where `build` calls `scenes.new_stage()` and a scene. Every board
  builds its scene in a new unsaved level: boards share one editor and must not depend on each other.
- **`*mr.enter()` before any capture** of the Meta Road mode: it turns the mode on, closes the docked tabs (Content
  Browser, Outliner, Details, Output Log, World Partition) and the floating Message Log, and fails if another window is
  still open. The viewport then takes the window beside the mode panel.
- **Take every still as `r.still(name)`** (the whole window) and choose the crop in `r.picture()`: the window still
  records the rectangles of the viewport and of every visible tab, and the crop is cut from them. Other targets
  (`"viewport"`, `r.Tab(label)`, `r.WidgetAt(at, "SType")`) exist but a named crop of them is not supported.
- **Deliver every picture** in `deliver=[...]`: `r.picture(still, file, crop)` for a still or a screenshot,
  `r.video(recording, file, crop)` for a video. `file` is the shot list's `file`, relative to `docs/source/`. A still
  shows no pointer unless `pointer=True` (a gesture caught under way). The run writes `_deliver.json` only when the
  board is green.
- **Wait after an action** that changes what is drawn: `r.wait(frames)`. The helpers of `metaroad.py` wait for you.
- **Check what a step must have done** with `r.check(predicate, message)`: a selection, a junction count, a text on
  screen (`r.text_visible(text, tab)`). A failed check stops the board with your message and a `_failure.png`; a
  picture of the wrong state is worse than no picture.
- A storyboard writes nothing but its output folder. Nothing is saved: no level, no asset.

### Crops (`IMAGES.md`, "Captures from the editor")

| Crop | Cut from a window still | For |
|---|---|---|
| `panel+viewport` | the Meta Road tab and the viewport together (the default) | tools and gestures |
| `viewport` | the level viewport | what the viewport shows |
| `panel` | the Meta Road tab | the mode panel alone |
| `window` | the whole window | the editor's layout |

`dialog` (one window of its own) is not ready (section 9).

### Positions

A step's `at` / `to` is resolved when the step starts, in window pixels (physical pixels from the main window's
top-left corner, the pixels of a window still):

| Position | Is |
|---|---|
| `(x, y)` | window pixels |
| `r.Viewport(x, y)` · `r.ViewportFrac(fx, fy)` | pixels from the viewport's corner · a fraction of its size |
| `r.World(location)` | a world location (cm) projected through the viewport camera |
| `r.Text(text, tab="", index=0)` | the centre of the `index`-th visible text block that reads exactly `text`, inside the docked tab `tab` (or anywhere in the window) |
| a function of the runner | returns any of the above: for positions known only once the scene exists |

## 5. Scenes (`scenes.py`)

`new_stage()` makes a new blank level: a flat grey ground, a fixed sun, manual exposure, no vignette, no output
dithering, the sun and the
exposure volume far off the scene so they take no click. A scene function returns a `Scene`: `actors` (the MetaRoad
actors), `roads` (name -> road spline), `road(name)`, `bounds(names)`, `end_location(name, high_s)`.

| Scene | Is |
|---|---|
| `t_junction()` · `crossing()` | a built T-junction / crossing: `model/t-junction.mrn`, `model/crossing.mrn`; roads named by their document ids |
| `import_model(name)` | any `model/<name>.mrn` read as it stands |
| `two_roads(out_dir)` | roads A and B in line along x, 10 m apart (A's high end faces B's low end) |
| `t_junction_open(out_dir)` · `crossing_open(out_dir)` | a main road along x and a side road from the south, its end 10 m short: a T or a crossing before it is joined |
| `t_junction_and_feeder(out_dir)` | the open T, the main road cut into two sections, and a one-way road C west of it |
| `slip_road_open(out_dir)` | a main road and a one-way road at 15 degrees, its end 10 m off the main road |

A scripted scene writes an MR Network document into `out_dir` and imports it as Import > MRN does, then rebuilds the
actors it made. Coordinates are metres, x east, y north; each scene lays its main road along x.

**A new scene** goes in a file of its own next to your storyboard (`storyboards/<section>/<page>_scenes.py`), built
from `scenes.import_roads([(name, actor, points, sections)], document_path)` with `scenes.straight(start, end)`,
`scenes.two_way(lanes_each_way)`, `scenes.one_way(lanes)`; or as an `.mrn` under `model/` read by
`scenes.import_model(name)`. A scene several pages need is moved into `scenes.py` by the tooling's owner.

## 6. Cameras (`cameras.py`)

| Camera | Is |
|---|---|
| `cameras.top_of(S, margin=1.0, roads=None)` | straight down, +x to the right, framing the scene's roads (or the ones named) so they fill 60 % of the width |
| `cameras.three_quarter_of(S, margin=1.0, roads=None)` | pitch -35 degrees, the roads running away to the right |
| `cameras.top(center, width)` · `cameras.three_quarter(center, width)` | the same at a given centre (cm) and subject width (cm) |

Use them as `r.camera(cameras.top_of(S), settle=10)`: the camera is computed when the step starts, after the build.

## 7. The Meta Road mode (`metaroad.py`)

| Steps | Do |
|---|---|
| `*mr.enter()` | the mode on, other tabs and windows closed (section 4) |
| `*mr.open_tile(palette, tile)` | a palette (`Create`, `Edit`, `I/O`, `Misc`), then a tile by its label (`Spline`, `Section`, `Offset`, `Width`, `Junction`, `Attribute`, `Preset` under Edit; `Spline`, `Junction`, `Sidewalk`, `Bake` ... under Create): its sub-panel opens |
| `*mr.open_spline_mode()` | Edit > Spline |
| `*mr.view(mr.VIEW_SCHEMATIC)` · `*mr.view(mr.VIEW_PREVIEW)` | the View row |
| `*mr.select_road(S, name)` | a click on the road's middle, checked: that road alone is selected |
| `*mr.click_end(S, name, high_s)` | a click on a road's end point (Spline sub-mode on, the road selected), checked |
| `*mr.select_end(S, name, high_s)` | the two above with Edit > Spline between |
| `*mr.select_actors(S)` | every actor of the scene selected, as the Outliner selects them |
| `mr.selection()` · `mr.junction_count(S)` | for checks: the selection's addresses (`r:<road>`, `r:<road>/P#<point>`), the junction records of the scene |

Any other control of the panel is reached by its label: `r.click(r.Text("Find Junctions", tab=mr.PANEL_TAB))`.

## 8. Videos

```python
r.record("connect-drag-t", "window"),
r.move(position_a, frames=20), r.press(), r.move(position_b, frames=40), r.release(),
r.wait(15),
r.stop(),
...
deliver=[r.video("connect-drag-t", "img/junctions/connect-drag-t.mp4", crop="panel+viewport")]
```

A recording captures one frame each editor tick; frame N shows the editor after the input of tick N-1. Record the
`"window"` so the named crops work. `encode` holds the first and last second still and fails a video over 8 s at 30
fps: a gesture's steps add up to at most about 180 frames. Keys held with `r.key_down("SpaceBar")` ... `r.key_up(...)`
show as a key cap. The pointer never moves the real mouse: the plugin gives Slate a faux cursor.

### All steps (`runner.py`)

| Step | Does |
|---|---|
| `window(w=1600, h=900)` | the main window's outer size; fails when the screen cannot hold it |
| `camera(location, rotation, settle)` | the level viewport camera; or `camera(fn)` with `fn()` returning `(location, rotation)` |
| `mode(mode_id)` · `close_tabs(*labels)` · `only_main_window()` | an editor mode; close docked tabs; fail if another normal window is open |
| `call(fn, *args)` · `wait(frames)` · `log(text)` | |
| `check(predicate, message)` · `when(predicate, step)` · `text_visible(text, tab)` | |
| `jump(at)` · `move(to, frames, ease, arc)` | put the pointer / glide it (`ease` `in_out`, `linear`, `in`, `out`; `arc` in pixels) |
| `press(button, at)` · `release(button, at)` · `click(at, button, hold)` · `drag(frm, to, frames)` | buttons `left`, `right`, `middle` |
| `wheel(delta, at)` | wheel notches, positive up |
| `key_down(name)` · `key_up(name)` · `tap(name)` | Unreal key names: `SpaceBar`, `LeftShift`, `LeftControl`, `LeftAlt`, `Escape`, `Enter`, `W` ... Keys go to the focused widget |
| `focus_viewport()` · `type_text(text)` | keyboard focus to the viewport; characters into the focused text box |
| `still(name, target="window")` · `record(name, target)` · `stop()` | captures |
| `describe(at)` | logs the widgets under a position with their Slate types |
| `picture(still, file, crop, pointer=False)` · `video(recording, file, crop)` | deliverables |

`run(steps, out_dir, name, on_finish=None, deliver=None)` starts a storyboard; the editor's tick plays it.

## 9. Traps met, and what is not ready

- **Window size and DPI.** At a display scale above 100 % the editor's minimum window height times the scale is more
  than 900 px, and the UI is larger in pixels. `capture.py` starts the editor with `-nohighdpi`: application scale 1.0
  and the 1600 x 900 window on any display. Do not start the editor without it.
- **Realtime.** The plugin keeps the level viewport realtime for a session, under its own override (an editor that is
  not in front stops drawing otherwise). Do not switch realtime in a storyboard.
- **Focus.** Keys go to the focused widget: click the viewport (any `mr.select_*` does) or `r.focus_viewport()` before
  `key_down`. A real hand at the keyboard or the mouse over the editor window during a run leaks into it: leave the
  machine's input alone.
- **Floating windows take clicks.** Injected input goes to the topmost window under the pointer. The host opens a
  floating Message Log at start (its load errors); `mr.enter()` closes it and `only_main_window()` fails a board where
  some other window still stands.
- **The host's layout persists**: tabs closed by one board stay closed in the next run. Do not rely on a tab being
  open; open it by its menu in the board.
- **A click selects what is under it**: keep the scene clear of other actors at the point you click (the stage keeps its
  own props far away).
- **Timing.** One step a frame or less; a still taken in the same frame as the click that changed the panel may show the
  old panel: wait 5-10 frames (the `mr.` helpers do). The Preview view gets 30 frames to build its meshes.
- **Tooltips** appear when the pointer rests on a control, as for a person: move the pointer away before a still if a
  tooltip would cover what the picture shows.
- **Not ready -- do not try yet:**
  - dragging a road end (or any actor) with the move gizmo under the `top` camera: the drag moves nothing when the camera
    looks straight down (it works at a camera pitch of -80 degrees or less steep); the gesture videos of
    `junctions/ConnectByDragging` wait for this fix;
  - right-click menus and drop-down menus: they open in a menu window of their own, which a window still does not
    capture;
  - dialogs and other windows of their own (the `dialog` crop); native OS dialogs (file pickers) are never capturable;
  - callouts on a video, or on a still of a tab or a widget: not drawn; callouts on a window or viewport still are
    ready (section 11);
  - typing into a text field: `type_text` exists, no picture has used it yet;
- **PNG size.** A `viewport` still of the demo stage comes out at about 330 KB of the 400 allowed (the lit ground is a
  soft gradient; the stage turns off the vignette and the output dithering that made it 470 KB). A `window` crop of a
  busy viewport may pass 400 KB: `encode` fails it; report it rather than shrinking the picture by hand.

## 10. The plugin and the host

The host's `.uproject` points at `ue/` (`"AdditionalPluginDirectories"`) and enables `DocsCapture`; its build is the
tooling owner's. The plugin's session (`BeginSession`, run by the runner) gives Slate's cursor user a faux cursor, so
the hardware pointer never moves; tells Slate the application is active, because a viewport takes mouse capture only
then; swallows real mouse events that reach the editor window; switches off "Use Less CPU when in Background"; and holds
the viewport realtime. Pointer events carry the position and its delta from the last injected one, so a viewport that
holds mouse capture turns them into the same mouse axis input a hand gives. `DocsCapture.EndSession` in the editor's
console gives the real mouse back if a run is stopped by hand.

## 11. Callouts

A shot list's `callouts` (`IMAGES.md`) become numbered discs in the accent colour, and boxes round controls, drawn by
`encode` into the picture. The board marks the still right after taking it (`py/docs_capture/callouts.py`; the example
`storyboards/examples/PanelCallouts.py`):

```python
import docs_capture.callouts                         # beside the other imports, and add it to the reload loop
from docs_capture import callouts as co
...
r.still("panel"),
co.mark("panel",
        co.Callout(co.Around(r.Text("Create", tab=mr.PANEL_TAB), r.Text("Misc", tab=mr.PANEL_TAB)), box=True),
        r.Text("Bake Selected", tab=mr.PANEL_TAB),
        co.Callout(r.Text("Find Junctions", tab=mr.PANEL_TAB), side="above")),
```

- **Numbers** follow the order given: 1, 2, 3 ... as the shot list's `callouts` lists them. A bare control is a disc on
  its left.
- **A control** is any position of section 4: `r.Text`, `r.Viewport`, `r.ViewportFrac`, `r.World`, `(x, y)`, a function.
  `r.Text`, `r.Tab(label)` (a docked tab's content), `co.Rect(x, y, w, h)` (window pixels) and `co.Around(a, b, ...)` (the
  rectangle round several, such as a row of buttons) give a rectangle, which a box can be drawn round; the others give a
  point.
- **`co.Callout(at, side, offset, box, disc, pad)`**: the disc sits `left` (default), `right`, `above` or `below` the
  control (or its box), or at `offset=(dx, dy)` window pixels from the control's centre; `box=True` draws the 2 px box
  `pad` (6) window pixels round the rectangle; `disc=False` with `box=True` marks a control without a number.
- **Where it is recorded:** `mark()` takes no frame, so it runs in the same frame as the still: each control is resolved
  then, in window pixels, into `<still>.callouts.json` beside the still. `encode` moves the discs and boxes through the
  picture's crop and scale and draws them; the disc is 22 px across in a 1280 px picture of the window and keeps its size
  against the UI in a narrower crop.
- **Every picture of that still** carries its callouts: for a picture without them take another still.
- **A callout outside the crop fails the picture** with the callout's number, control and place: give it another
  `side=` or an `offset=`, or a wider crop. A disc left of a control at the panel's left edge (the first tile) falls
  outside a `panel` crop.
- **Choose the side by the picture**: a disc never covers the label it marks, but `left` of a button with an icon sits
  on the icon, and next to a close neighbour it crowds it. Look at the picture.
- `mark()` fails on a still not taken yet, on a tab or widget still, on a second `mark()` of one still, on text not on
  screen, and on a box round a point; `encode` fails a still taken again after its `mark()`.
