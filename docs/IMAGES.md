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

## Files

- `docs/source/img/<section>/<page>-<what-it-shows>.<ext>`, kebab-case: `img/junctions/connect-drag-t.mp4`.
  Sections: `intro`, `start`, `concepts`, `editor`, `roads`, `junctions`, `details`, `attributes`, `profiles`, `bake`,
  `io`, `integrations`, `runtime`, `glossary`.
- The name says what the picture shows. No version numbers, no `new`, no `2`.
- A PNG stays under 400 KB, a video under 1.5 MB.
- The old flat `img/*` files are removed as their pages are redone.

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
- **One demo scene,** built by script each run (nothing is saved): flat neutral ground, a fixed sun, no fog, fixed exposure.
  Scenes are small and named: `straight-road`, `two-roads`, `t-junction`, `crossing`, `interchange`.
- **Two cameras:** `top` (straight down, the main road horizontal) for the schematic and for anything about data;
  `three-quarter` (pitch -35°, the road running away to the right) for a built result. The subject fills 60 % of the frame.
- **Views:** Schematic for editing and the model; Preview for a result.
- **Crops:** `panel` (the mode panel alone), `panel+viewport` (the default for tools and gestures), `viewport`,
  `window` (the whole editor, only where the page is about the editor's layout), `dialog` (one window).
- **Callouts:** a numbered disc in the accent colour, a 2 px accent rectangle round a control. No hand-drawn arrows, no
  text baked into a screenshot other than these.

## Action videos

- The `panel+viewport` crop at 1280 px wide, 30 frames a second, eight seconds at most, one action a video.
- The pointer is drawn into the frames, a little larger than life, with a ripple at each click.
- A key held during the gesture shows as a key cap in the lower left corner for as long as it is held.
- The first and the last second stand still, so the loop reads.
- H.264, `yuv420p`, no audio, fast start. A PNG poster of the last frame beside it.
- A gif of the same storyboard is made on request, for places that take no video.

## Placeholders

`docs/tools/placeholder.py` makes a grey card at the picture's final path and size: the file name, the kind, and a
Russian description of what must be in the frame and how to take it. The page links the final path, so taking the real
picture later changes no text. Every card has a row in `docs/IMAGES-TODO.md` (Russian): the page, the path, the
description, why a script could not take it.

## Alt text and captions

- Alt text: one sentence saying what the picture shows -- "A side road dragged onto a main road, landing as a T".
- A caption only when the picture needs a sentence to be read right; otherwise none.

## Before pictures are handed in

1. Each one has its source at the place the table names, and the source reproduces it.
2. Each one was looked at: the subject is in the frame, nothing of another session's work or a stray window shows.
3. Names, sizes and the palette follow this file.
