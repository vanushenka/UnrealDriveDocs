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
| `py/docs_capture/blueprints.py` | Blueprint graphs laid by script for a picture of the Blueprint editor (examples: `storyboards/runtime/`) | the tooling's owner only |
| `py/capture.py` | The launcher: `run` plays boards in the host's editor, `encode` makes the pictures | the tooling's owner only |
| `py/run_boards.py` | Plays the boards one after another inside the editor, then quits it | the tooling's owner only |
| `py/encode.py` | Crops, scales, draws the pointer, encodes mp4 / PNG (called by `capture.py encode`) | the tooling's owner only |
| `ue/DocsCapture/` | The editor plugin: Slate-level input, captures, tab and text lookup | the tooling's owner only |
| `model/*.mrn` | MR Network documents of the model figures; any can be read as a scene (`scenes.import_model`) | their figure's author |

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
- **A host keeps its editor state to itself.** The editor keeps its window layouts (the main window's and each asset
  editor's) and its editor settings (recent projects, Content Browser settings) per user, not per project:
  `%LOCALAPPDATA%/UnrealEngine/<version>/Saved/Config/WindowsEditor/EditorLayout.ini` and `EditorSettings.ini`, the
  layouts once more in `%LOCALAPPDATA%/UnrealEngine/Editor/EditorLayout.json`. `capture.py run` points the editor at
  files of the host's own under `<host>/Saved/DocsCaptureEditorState/`, named for the host's folder
  (`-EditorLayoutINI=`, `-EditorSettingsINI=`, and the record of opened projects by `r.Editor.ProjectEditorRecordsFile`);
  the layouts' JSON follows the layout file's name, `%LOCALAPPDATA%/UnrealEngine/Editor/EditorLayout_<host folder>.json`.
  A host without these files starts from a copy of the user's as they are; delete them to take the user's again. The
  editor has no switch for the folder of its other per-user JSON settings (`ContentBrowser.json`, `FilterBar.json`,
  `DetailsView.json`, tool presets in `%LOCALAPPDATA%/UnrealEngine/Editor/`): a run may still write those.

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
`<out>/_publish/<file>`, prints each file's size, and fails a PNG of a panel or a dialog over 400 KB, a PNG that shows
the viewport (`viewport`, `panel+viewport`, `window`) over 1.6 MB, or a video over 1.5 MB. A picture over its limit is
not written (the message gives its size and limit); the others are, and the command exits non-zero.

**Look at every picture** in `_publish` (open each PNG; for a video look at its poster and a few frames of
the recording). Then publish into the docs at the final paths:

```
<python> <docs>/capture/py/capture.py encode --out <out> --publish <docs>/source
```

**A part of a run:** `--only <name> [<name> ...]` encodes (and publishes) only the boards named by their folder name and
the pictures named by their `file`, such as `--only PCG img/attributes/lofting-samples.png`; a name the run does not
hold fails the command. Copying stills into another folder is not needed.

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
    S["scene"] = scenes.t_junction()


r.run([
    r.window(),                                         # 1600 x 900, the docs' window
    r.call(build),
    *mr.enter(),                                        # the Meta Road mode, other panels and windows closed
    r.camera(cameras.top_of(S, margin=1.2), settle=10),
    *mr.view(mr.VIEW_SCHEMATIC),                        # nothing selected: every lane in its zone's colour
    r.still("schematic"),                               # a window still; the crop is chosen on delivery
    *mr.result_view(S),                                 # selected (the Preview builds their meshes), no outline
    r.still("preview"),
    r.selection_outline(True),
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
  records the rectangles of the viewport and of every visible tab, and the crop is cut from them. A still waits until
  the editor compiles nothing (a material still compiling draws grey) and hides the viewport's transform gizmo unless
  `r.still(name, gizmo=True)`. Other targets (`"viewport"`, `r.Tab(label)`, `r.WidgetAt(at, "SType")`) exist but a
  named crop of them is not supported; `r.Window(title)` takes the `dialog` crop.
- **A click that opens a dialog** (a modal window: New Level, an import window, Pick Parent Class) is
  `r.click(at, opens_window=True)`: the dialog's own loop then runs between the steps, and the next steps capture it and
  click its buttons (`r.click(r.Text("Cancel"))` finds the text in the dialog first). While it is open Slate draws
  nothing but the dialog, so only `r.still(name, r.Window(title))` works (a window still fails naming the dialog), and
  the editor's own tick stands still (no compilation, no viewport redraw): the still does not wait for compilation.
  Close it before the board ends: a board that ends with a dialog open goes RED and the dialog is closed, so the next
  board starts clean. A plain `click` that opens one holds the editor in the dialog's loop and logs the step.
- **Deliver every picture** in `deliver=[...]`: `r.picture(still, file, crop)` for a still or a screenshot,
  `r.video(recording, file, crop)` for a video, `r.side_by_side([still_a, still_b], file, crop)` for stills cut the
  same way and set left to right in one picture of the standard width with a thin gap (a setting off, then on: take
  both with the same camera and layout). `file` is the shot list's `file`, relative to `docs/source/`. A still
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
| `dialog` | all of a still taken as `r.still(name, r.Window(title))` | a dialog, an asset editor, an import window |
| `frame` | the box `co.frame(still, place)` recorded: a group of rows with a margin, at its own pixels (section 11) | a few settings rows of a large window |

A window still is the main window with whatever stands over it: an open menu (drop-down, right-click) and a floating
window are pasted in at their place, as a person sees them. A window of its own (a dialog, an asset editor, the Pick
Parent Class window) is taken alone by its exact title with `r.Window(title)` and delivered with the `dialog` crop.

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
dithering, the sun and the exposure volume far off the scene so they take no click. `scenes.dress_stage(world,
ground_centre)` lays the same ground (centred at `ground_centre`, cm), sun and exposure in the level now open, such as
a loaded level whose own ground, lights and sky are hidden; `new_stage()` calls it. A scene function returns a `Scene`:
`actors` (the MetaRoad actors), `roads` (name -> road spline), `road(name)`, `bounds(names)`,
`end_location(name, high_s)`.

The scenes lay their roads through the plugin's network library (`MetaRoadNetworkLibrary`), as the editor's tools lay
them: lanes with their road zones, a 2 m sidewalk at each edge of a street, junctions MetaRoad builds. Coordinates are
metres, x east, y north; the main road runs along x and a side road comes from the south (the bottom of the `top` view).

| Scene | Is |
|---|---|
| `t_junction(sidewalk=True)` | a built T: a main street of 80 m and a side street landed on it. Roads `main`, `side` |
| `crossing(sidewalk=True)` | a built crossing: four streets of 40 m, one junction over their ends. Roads `west`, `east`, `south`, `north` |
| `two_roads(sidewalk=True)` | streets A and B in line along x, 10 m apart (A's high end faces B's low end) |
| `t_junction_open(sidewalk=True)` · `crossing_open(...)` | a main street and a side street from the south, its high end 10 m short of the main street's edge. Roads `main`, `side` |
| `t_junction_and_feeder(sidewalk=True)` | the open T, the main street in two sections, and a one-way road `C` west of it |
| `slip_road_open(sidewalk=False)` | a main street and a one-way road `slip` at 15 degrees, its end 10 m off the main street |
| `import_model(name)` | a model document `model/<name>.mrn` read as it stands (roads named by their document ids) |

Every scene function still takes an `out_dir` first argument, unused, for the boards that pass one.

**A road laid by `replace_layout` draws nothing in the Schematic until its render state is made again.** The network
library writes the lanes without it, so the road's schematic stays the one made when the road was added, with no lanes:
a scene without a junction showed an empty viewport, while a junction's build (an edit of the roads) made it again.
`scenes.lay_road` hides and shows each road after its lanes, which makes it again; a board that calls
`replace_layout` itself does the same (`road.set_visibility(False)`, `road.set_visibility(True)`).

**A new scene** goes in a file of its own next to your storyboard (`storyboards/<section>/<page>_scenes.py`):

```python
from docs_capture import scenes

def roundabout_approach(sidewalk=True):
    return scenes.lay_roads([
        ("main", [(-40.0, 0.0), (40.0, 0.0)], scenes.street(lanes_each_way=2, sidewalk=sidewalk)),
        ("ramp", [(-30.0, -20.0), (-5.0, -6.0)], scenes.one_way_street()),
    ], join=lambda roads, world: scenes.land_end(roads, world, "ramp", True, "main"))
```

`lay_roads([(name, points, (left, right))], join=None)` lays straight roads (a point is `(east, north)` or
`(east, north, height)` in metres) on one new actor `Roads`, runs `join`, builds,
selects nothing. A side is a list of lanes from the reference line outwards in the plugin's lane grammar
(`scenes.DRIVING_LANE` = `"Driving:350"`, `scenes.SIDEWALK` = `"Sidewalk:200"`); `street(lanes_each_way, sidewalk)` and
`one_way_street(lanes, sidewalk)` make the usual ones; `lay_road(owner, points, sides, sections=[(start m, left, right)])`
gives a road sections. `land_end(roads, world, road, high_s, on)` lands an end on a road (the end drag's slip road / T /
crossing); `make_junction(roads, world, [(road, high_s), ...])` builds one junction over ends. A library call that
refuses fails the board with its verdict. A scene several pages need is moved into `scenes.py` by the tooling's owner.

**Build settings and copies** (`storyboards/bake/bake_scenes.py`): `lay_copy(label, roads, at, join, point_type)` lays
roads on an actor of their own (`point_type=unreal.RoadSplinePointType.CURVE` for a bend through the points),
`set_build(copy, section, **fields)` and `realize(copies, out_dir, name)` give actors their build settings through an MR
Network document, `preview_still(...)` takes a Preview still, `look_at(center_m, width_m, pitch, yaw)` is a camera at
any pitch and yaw. A board of another section puts that folder on `sys.path` (`storyboards/concepts/ActorsAndGrouping.py`).

**A scene's road carries the markings a drawn road carries.** The Draw tool gives a new road the lanes of its Draw
Profile (by default the shipped `2_Lanes+Borders`), markings included; a lane grammar text has no markings. So
`lay_road` takes the shipped road profile with the road's number of driving lanes each side (the one with the most
markings: one lane each way `2_Lanes+Borders`, two each way `4_Lanes+Borders`) and writes its markings onto the road's
driving lanes and its centre line through the library's `set_attribute_key` (`scenes.mark_as_profile`); the road keeps
its own zones and widths. A cross section no shipped profile has (and `one_way_street()`'s single lane, whose profile
`1_Lane` has none) stays unmarked; the log names one that matched nothing.
The document-based helpers of the first scenes (`import_roads`, `two_way`, `one_way`) still work; their lanes carry no
sidewalk.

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
| `*mr.enter()` | the mode on as a user first meets it (Draw Boundaries off, its default), other tabs and windows closed (section 4) |
| `mr.draw_boundaries(shown)` | the Visibility panel's Draw Boundaries: the thin blue contours over the Preview's meshes; the host's own setting comes back when the storyboard ends |
| `mr.tiles_visibility(shown)` | the Visibility panel's Tiles Visibility: the map tiles a level's tile window draws under its roads; restored as `draw_boundaries` |
| `*mr.open_tile(palette, tile)` | a palette (`Create`, `Edit`, `I/O`, `Misc`), then a tile by its label (`Spline`, `Section`, `Offset`, `Width`, `Junction`, `Attribute`, `Preset` under Edit; `Spline`, `Junction`, `Sidewalk`, `Bake` ... under Create): its sub-panel opens |
| `*mr.open_spline_mode()` | Edit > Spline |
| `*mr.view(mr.VIEW_SCHEMATIC)` · `*mr.view(mr.VIEW_PREVIEW)` | the View row |
| `*mr.select_road(S, name)` | a click on the road's middle, checked: that road alone is selected |
| `*mr.click_end(S, name, high_s)` | a click on a road's end point (Spline sub-mode on, the road selected), checked |
| `*mr.select_end(S, name, high_s)` | the two above with Edit > Spline between |
| `*mr.select_actors(S)` | every actor of the scene selected, as the Outliner selects them |
| `*mr.result_view(S)` | a picture of a RESULT: the scene's actors selected (the Preview builds their meshes), the Preview view, the selection outline off; `r.selection_outline(True)` after the still |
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

A window of its own (an asset editor) is recorded as `r.record(name, r.Window(title))` and delivered with the `dialog`
crop: its frames are the main window's with the windows and menus over it, cut to that window, so a menu opened in it
shows. The window must lie inside the main window when the recording starts (the step fails otherwise):
`rn.ed.reshape_titled_window(title, w, h)` puts it at the main window's corner (`profile_windows.place_window`).

### All steps (`runner.py`)

| Step | Does |
|---|---|
| `window(w=1600, h=900)` | the main window's outer size; fails when the screen cannot hold it |
| `camera(location, rotation, settle)` | the level viewport camera; or `camera(fn)` with `fn()` returning `(location, rotation)` |
| `mode(mode_id)` · `leave_mode(mode_id)` · `close_tabs(*labels)` · `only_main_window()` | an editor mode on / off; close docked tabs; fail if another normal window is open |
| `open_tab(tab_id)` | open a tab by its id as the Window menu does: `LevelEditorSceneOutliner`, `LevelEditorSelectionDetails`, `ProjectSettings`, `OutputLog` |
| `compiled()` · `gizmo(visible)` | wait until no asset compiles (`still` and `record` do); show or hide the transform gizmo from here on |
| `selection_outline(on)` | off: the orange lane borders MetaRoad draws round a selected road go. Only the viewport's Game View (the editor's G key) leaves them out, so off is Game View: only what a game draws, no gizmo and no schematic either; on leaves it. On again when the storyboard ends |
| `call(fn, *args)` · `wait(frames)` · `log(text)` | |
| `check(predicate, message)` · `when(predicate, step)` · `text_visible(text, tab)` | |
| `jump(at)` · `move(to, frames, ease, arc)` | put the pointer / glide it (`ease` `in_out`, `linear`, `in`, `out`; `arc` in pixels) |
| `press(button, at)` · `release(button, at)` · `click(at, button, hold, opens_window=False)` · `drag(frm, to, frames)` | buttons `left`, `right`, `middle`; `opens_window` for a click that opens a dialog (section 4) |
| `wheel(delta, at)` | wheel notches, positive up |
| `key_down(name)` · `key_up(name)` · `tap(name)` | Unreal key names: `SpaceBar`, `LeftShift`, `LeftControl`, `LeftAlt`, `Escape`, `Enter`, `W` ... Keys go to the focused widget |
| `focus_viewport()` · `type_text(text)` | keyboard focus to the viewport; characters into the focused text box |
| `still(name, target="window", gizmo=False)` · `record(name, target)` · `stop()` | captures; `target` also `r.Window(title)` (a recording: section 8) |
| `describe(at)` · `describe_hit(at)` | log the widgets under a position with their Slate types · the viewport's hit proxy there (a gizmo arrow names its axis) |
| `picture(still, file, crop, pointer=False, callouts=True)` · `side_by_side(stills, file, crop="viewport", pointer=False, callouts=True)` · `video(recording, file, crop)` | deliverables |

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
- **A Project Settings tab an earlier board left open is closed** when the next board starts, so it cannot stand in
  front of the level.
- **A Blueprint graph is laid by script** (`blueprints.py`): a Blueprint made in `/Temp`, never saved, its nodes added
  and wired by pin names (the engine's PinName: "then", "execute", "ReturnValue", a parameter's name). A by-reference
  input (`const FTransform&`) takes no typed value: wire it. A const parent function is overridden as a function graph
  (`Graph.override`), not as an event. **Readable at the page width:** the picture is the graph panel alone
  (`co.frame(still, r.Tab("EventGraph"))`, crop `frame`) at zoom 1:1, the panel 812 px wide
  (`bp.fit_panel(editor.window, tab, 812, height)` resizes the editor's window to it), so the pin text keeps 10 px or
  more at 750 px. Lay the nodes out by their real sizes (a call node is 150-360 px wide at 1:1) in the page's order, left
  to right in rows, so no wire passes behind a node: a wire that must go back left runs through reroute nodes
  (`Graph.connect_through(from, pin, [(x, y), ...], to, pin)`; a wire leaving a right-hand pin bulges ~40 px to the
  right first, so leave room). A graph too long for one panel goes into two pictures of one Blueprint, its parts side by
  side and the wires between them crossing the gap (`co.mark(..., first=5)` numbers the second picture on;
  `storyboards/runtime/RuntimeBuild.py`). `bp.centre_on(graph, (x, y))` centres the view on a graph position at 1:1;
  Zoom to Fit (`Home`) is no use for this, as it never tries the level next to 1:1 (a graph that fits at -1 is shown at
  1:1 with its edges cut). `ed.focus_in_blueprint_editor(graph or node)` brings a function or override graph to the
  front, as a double-click in My Blueprint does. Close Compiler Results first (`bp.close_compiler_results`). A Make
  Array's pins take values only once wired; a node with exec pins (Make Instanced Struct) must be in the exec chain, or
  the compiler prunes it.
- **One look for every viewport capture.** Every storyboard starts with the viewport's ground grid and its axis triad
  (lower left) hidden, in Schematic, Preview and Game View alike, switches them off again right before every still and
  every recording, and puts them back when it ends; do not show them.
- **A click selects what is under it**: keep the scene clear of other actors at the point you click (the stage keeps its
  own props far away).
- **Timing.** One step a frame or less; a still taken in the same frame as the click that changed the panel may show the
  old panel: wait 5-10 frames (the `mr.` helpers do). The Preview view gets 30 frames to build its meshes.
- **Schematic draws every road, coloured unless selected.** The Schematic view draws all roads in their zones' colours
  (driving lanes blue, sidewalks green, the reference line pink). The roads of a SELECTED actor draw grey with an
  orange outline: the selection's look, not a fault. For "lanes drawn, nothing selected" take the still right after the
  scene (the scenes select nothing) or after a click on empty ground. The Preview view builds meshes for the selected
  actors only, and over them come the orange selection drawings: the thick lane borders of a selected road (the plugin's
  component visualizer; the engine's `ShowFlag.SelectionOutline` does not remove them, only Game View does) and the
  selection outline. The thin blue contours are Draw Boundaries (a Visibility setting, off by default; `mr.enter()`
  turns it off). For a picture of
  a result, `*mr.result_view(S)` selects the actors, shows the Preview and turns the outline off
  (`r.selection_outline`).
- **Tooltips** appear when the pointer rests on a control, as for a person: move the pointer away before a still if a
  tooltip would cover what the picture shows.
- **Dragging with the move gizmo** works under any camera, `top` included: `mr.GizmoDrag` grabs an arrow and carries
  the end. The viewport picks the dragged axis from what lies under the pointer when the button goes down, and it
  learns that from the cursor query Windows sends on every real mouse move; the helper makes the same query after each
  pointer move, so the axis under the faux pointer is the one dragged. A drag needs the gizmo shown: after
  `r.selection_outline(False)` it is hidden until `r.selection_outline(True)` (Game View), and `GizmoDrag` fails loudly
  when it is hidden.
- **Not ready -- do not try yet:**
  - native OS dialogs (file pickers, the Windows save box): not Slate windows, never capturable; script the path
    instead;
  - callouts on a video, or on a still of a tab or a widget: not drawn; callouts on a window or viewport still are
    ready (section 11);
  - typing into a text field: `type_text` exists, no picture has used it yet;
- **PNG size.** A PNG that shows the viewport may be up to 1.6 MB, a PNG of a panel or a dialog up to 400 KB; the
  colour stays true (no palette, no dithering, no JPEG). A `viewport` still of the demo stage comes out at about 330 KB
  (the lit ground is a soft gradient; the stage turns off the vignette and the output dithering that made it 470 KB);
  the Preview of textured surfaces at 420-1000 KB. A picture over its limit is not published: report it rather than
  shrinking the picture by hand.

## 10. The plugin and the host

The host's `.uproject` points at `ue/` (`"AdditionalPluginDirectories"`) and enables `DocsCapture`; its build is the
tooling owner's. The plugin's session (`BeginSession`, run by the runner) gives Slate's cursor user a faux cursor, so
the hardware pointer never moves; tells Slate the application is active, because a viewport takes mouse capture only
then; swallows real mouse events that reach the editor window (an injected event is let through one at a time, so a
dialog's loop opened by a click still takes the next injected steps); switches off "Use Less CPU when in Background"; and holds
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
  its left. `co.mark(still, ..., first=5)` starts at 5: a second picture of one list of steps goes on from the first.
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
- **Every picture of that still** carries its callouts, unless `r.picture(..., callouts=False)`.
- **A callout outside the crop fails the picture** with the callout's number, control and place: give it another
  `side=` or an `offset=`, or a wider crop. A disc left of a control at the panel's left edge (the first tile) falls
  outside a `panel` crop.
- **Choose the side by the picture**: a disc never covers the label it marks, but `left` of a button with an icon sits
  on the icon, and next to a close neighbour it crowds it. Look at the picture.
- `mark()` fails on a still not taken yet, on a tab or widget still, on a second `mark()` of one still, on text not on
  screen, and on a box round a point; `encode` fails a still taken again after its `mark()`.

### A frame round a group of rows

A whole window for a few settings rows leaves their labels too small to read. `co.frame()` names the place a picture is
cut to; `crop="frame"` cuts it:

```python
T = "Project Settings"
r.still("zonegraph"),                                # the main window, or r.still(name, r.Window(title))
co.frame("zonegraph", co.Around(r.Text("Zone Graph", tab=T), r.Text("Zone Graph Link Source", tab=T)), pad=24),
...
r.picture("zonegraph", "img/integrations/zonegraph-settings.png", crop="frame"),
```

- **The box** is the place (a control, or `co.Around(...)` the first and the last row of the group) with `pad` pixels on
  every side (24 by default), grown to `min_size=(width, height)` about its middle when smaller (to keep a group's
  title or a column's header in, say), and moved inside the still where it would leave it. It is resolved in the step,
  right after the still, and written into the still's sidecar (`"frame"`).
- **At its own pixels:** a frame narrower than 1280 px is never scaled up; the picture is held to the panel's 400 KB.
- **On the main window or a window of its own:** a place another window holds fails the step with where it is and
  where the still is; text not on screen fails as in `mark()`. One frame a still: another frame needs another still.
- **Callouts** on a framed still are placed after the cut: a disc on the left of a row needs `pad` of 32 or more, or
  `side="above"` / `"right"`; `encode` says which disc falls outside.
