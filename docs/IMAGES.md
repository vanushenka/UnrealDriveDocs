# Pictures of the MetaRoad user docs -- the standard

One look for every picture, and every picture retakable by a script. Not published. Writing: `STYLE.md`.

## Kinds

| Kind | For | Format | Source kept in |
|---|---|---|---|
| Diagram | an idea: the workflow, what holds what | SVG | the SVG itself |
| Model figure | the data model seen from above: lanes, sections, seams, movements | SVG | `docs/capture/model/<name>.mrn` + `<name>.figure.json` |
| Screenshot | a panel, a window, a menu | PNG | `docs/capture/storyboards/<section>/<name>.py` |
| Viewport still | what the viewport shows: the schematic, the preview, a result | PNG | the same |
| Action video | a gesture or a short sequence of clicks | MP4 (+ a PNG poster) | the same |
| Placeholder | a picture a script could not take | PNG or MP4 card | `docs/IMAGES-TODO.md` |

A page never gets a picture made by hand in a paint program: if a script cannot make it, it is a placeholder.

Choose from the reader's side: a picture where it replaces a paragraph, a video only for a gesture or a short sequence
of clicks.

## True pictures

- A picture shows what the product gives after the page's own steps, in a scene a reader can build; a reader who
  repeats the steps gets the same.
- A result is never dressed by hand, and a defect is never hidden by a trick (a camera that looks away, a piece edited
  out or laid by hand). Where the product's result is wrong, the picture stays a placeholder and the defect goes to the
  owner (`STYLE.md`, "The product as shipped").

## Files

- `docs/source/img/<section>/<page>-<what-it-shows>.<ext>`, kebab-case: `img/junctions/connect-drag-t.mp4`.
  Sections: `intro`, `start`, `concepts`, `editor`, `roads`, `junctions`, `details`, `attributes`, `profiles`, `bake`,
  `io`, `integrations`, `runtime`, `glossary`.
- The name says what the picture shows. No version numbers, no `new`, no `2`.
- A PNG of a panel or a dialog stays under 400 KB, a PNG that shows the viewport under 1.6 MB, a video under 1.5 MB.

## Diagrams and model figures

- Always on a light card (white, the site frames it), so one file serves the light and the dark theme.
- Font: the system UI stack (`Segoe UI, system-ui, sans-serif`); a label's title 15 px semibold, its text 12.5 px,
  at a 980 px wide canvas. Sentence case. English.
- Labels stand outside the road with a thin leader line (1.1 px) ending in a dot on the thing.
- Six labels a figure at most. A figure that needs more is two figures.

Palette -- the editor's own colours, so a figure and a screenshot agree:

| Thing | Colour |
|---|---|
| Driving lane | `#7fb2e8` |
| Parking lane | `#b4c3d3` |
| Sidewalk | `#8cc79a` |
| Reference line | `#e8559a` |
| Lane line | white, dashed |
| Seam | `#f08a1c`, 5 px, round ends |
| Junction built by MetaRoad | `#4fae69` |
| Junction assembled by hand | `#8a63c9` |
| Junction not built | `#9aa3ad` |
| Movement, lane arrow | white |
| Ink (labels, leaders) | `#1f2733`; secondary text `#5b6470` |
| Accent (callouts, highlights) | the site's brand colour |

Boxes-and-arrows diagrams use the same ink, 8 px corner radius, 1.4 px lines, and the tints of the three model groups:
roads blue `#e3eefc`, junctions green `#e4f6e8`, details violet `#f3edfb`, derived data amber `#fff6e0`.

## Captures from the editor

- **One editor:** UE 5.8, the default dark theme, application scale 1.0, the window at a fixed size, the mode panel docked
  left at a fixed width, no other panels in a crop unless the picture is about them.
- **Window:** 1600 x 900 pixels at application scale 1.0 (the editor started with `-nohighdpi`), whatever the display.
- **One demo scene,** built by script each run (nothing is saved): flat neutral ground, a fixed sun, no fog, fixed exposure.
  Scenes are small and named: `straight-road`, `two-roads`, `t-junction`, `crossing`, `interchange`.
- **Two cameras:** `top` (straight down, the main road horizontal) for the schematic and for anything about data;
  `three-quarter` (pitch -35°, the road running away to the right) for a built result. The subject fills 60 % of the frame.
- **Plain:** no ground grid, no transform gizmo, no axis triad in any viewport capture (how: `docs/capture/README.md`,
  "Traps met").
- **Views:** Schematic for editing and the model; Preview for a result.
- **Crops:** `panel` (the mode panel alone), `panel+viewport` (the default for tools and gestures), `viewport`,
  `window` (the whole editor, only where the page is about the editor's layout), `dialog` (one window), `frame` (a
  group of rows cut from a large window or panel, for settings whose labels would not read otherwise).
- **Callouts:** only where the reader has things to find on the picture: a numbered disc in the accent colour, a 2 px
  accent rectangle round a control. No hand-drawn arrows, no text baked into a screenshot other than these.

## Action videos

- The `panel+viewport` crop at 1280 px wide, 30 frames a second, eight seconds at most, one action a video.
- The pointer is drawn into the frames, a little larger than life, with a ripple at each click.
- A key held during the gesture shows as a key cap in the lower left corner for as long as it is held.
- The first and the last second stand still, so the loop reads.
- H.264, `yuv420p`, no audio, fast start. A PNG poster of the last frame beside it.
- A page of the site shows motion as a looping video, never a gif. A gif of the same storyboard is made on request,
  for places outside the site that take no video.

## Maps

- The OpenStreetMap street map may appear in a picture. A picture that shows the map but not its credit carries the
  caption line "Map: © OpenStreetMap contributors".
- No satellite imagery in any picture.
- The text of the Tile Map Window page names no map service.

## Placeholders

`docs/tools/placeholder.py` makes a grey card at the picture's final path and size: the file name, the kind, and a
Russian description of what must be in the frame and how to take it. The page links the final path, so taking the real
picture later changes no text. Every card has a row in `docs/IMAGES-TODO.md` (Russian): the page, the path, the
description, why a script could not take it.

A picture of an older version may stand on a page as it is only as a marked debt: `legacy` in its shot entry says, in
Russian, what to redo. It must still be true, and `IMAGES-TODO.md` lists it until it is retaken.

## The shot list

Whoever writes a page lists its pictures in `docs/capture/shots/<section>/<Page>.json` (the page's file name without
`.md`); every picture a page links has its entry. The list is the one source for the placeholder, the storyboard and
`IMAGES-TODO.md`. One object a picture:

```json
[
  {
    "file": "img/junctions/connect-drag-t.mp4",
    "kind": "video",
    "scene": "two-roads",
    "camera": "top",
    "view": "schematic",
    "crop": "panel+viewport",
    "shows": "A side road's end is dragged onto the main road; the road lights up, a T is built on release.",
    "steps": ["Select the side road's end point", "Drag it onto the main road", "Release"],
    "ru": "Конец боковой дороги тянут на главную: главная подсвечивается, при отпускании строится Т-образный перекрёсток. Вид сверху, схема, панель слева."
  }
]
```

| Key | Values |
|---|---|
| `file` | the final path under `docs/source/`, as the page links it |
| `kind` | `diagram`, `model`, `screenshot`, `still`, `video` |
| `scene` | a demo scene's name, or a short description of a scene that is not there yet; none for a diagram |
| `camera`, `view`, `crop` | as "Captures from the editor" names them; none for a diagram or a model figure |
| `shows` | one English sentence: what the reader must see. It is also the picture's alt text. For a diagram or a model figure it says exactly what is drawn and labelled |
| `steps` | for a video or a picture of a state that needs actions: the actions in order, in UI words |
| `callouts` | optional: the numbered controls a screenshot marks, in order |
| `legacy` | optional, Russian: a picture of an older version carried as it is, and what to redo ("Placeholders") |
| `ru` | the same in Russian, for the placeholder card and `IMAGES-TODO.md`: what is in the frame and how to take it |

`python docs/tools/placeholder.py` reads every list, makes a card for each file that is not there yet, and rewrites
`IMAGES-TODO.md`. A picture that was taken replaces its card; the list keeps its row.

## Alt text and captions

- Alt text: one sentence saying what the picture shows -- "A side road dragged onto a main road, landing as a T".
- A caption only when the picture needs a sentence to be read right; otherwise none.

## Before pictures are handed in

1. Each one has its source at the place the table names, and the source reproduces it.
2. Each one was looked at by someone who did not take it, against its shot entry: the subject is in the frame, nothing
   of another session's work or a stray window shows. `docs/tools/make_sheet.py` puts every picture with its state and
   description on one sheet for this.
3. Names, sizes and the palette follow this file.
