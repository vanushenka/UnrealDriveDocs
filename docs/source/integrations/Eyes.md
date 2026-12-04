# Eyes {{pro}}

```{note}
The console command `meta.road.Eyes.py`, and the tools `view`, `at`, `show` and `strip` of the server in
[AI Agents over MCP](/integrations/AiAgents.md).
```

The eyes draw a road network from above, without the editor's viewport: from the open level, or from an
[MR Network](/io/MRN.md) file. An AI agent reads them to check its work; you can read them too. Each picture comes with
an index image that records what lies under every pixel, so a spot can be asked about in numbers.

## Install

Once per project, online, type in the console:

```
meta.road.Eyes.py install
```

It downloads numpy, Pillow and scipy, at fixed versions, into `<Project>/Saved/MetaRoad/Eyes/Python/`. The engine's own
Python is left as it is.

## Look at the level

Each command saves the open level as an MR Network file and draws it. The level does not change. The files go to
`<Project>/Saved/MetaRoad/Eyes/<Map>/door/`, or to the folder `-Out=` names.

| You want | Type |
|---|---|
| The roads, lanes and road zones | `meta.road.Eyes.py view -Style=base` |
| Every lane end that leads nowhere | `meta.road.Eyes.py view -Style=graph` |
| Driving lane ends left free beside linked ones, where a link was likely meant | `meta.road.Eyes.py view -Request=free-ends` |
| Every junction's movements | `meta.road.Eyes.py view -Style=movements` |
| The roads over a web map | `meta.road.Eyes.py view -Style=contours -Underlay="<source name>;grey;opacity=0.5"` |
| One road straightened, its whole length in one strip | `meta.road.Eyes.py strip -Road=r:<id>` |
| What stands at a point | `meta.road.Eyes.py at <east>,<north>` |
| What the level holds of one road or junction | `meta.road.Eyes.py show <address>` |

Get an address with **Utils → Copy Address** in the right-click menu. Coordinates are meters east and north of the
world origin.

![The base view of a crossing: lanes colored by road zone, reference lines, legend and scale bar](/img/integrations/eyes-base.png)

![The graph view of the same crossing: every lane end that leads nowhere marked red](/img/integrations/eyes-graph.png)

![The movements view of the crossing: a curve for each movement through the junction, from the lane it enters to the lane it leaves by](/img/integrations/eyes-movements.png)

![The contours view of a small area drawn over map tiles: four road outlines on the grey map, the source and its credit in the legend](/img/integrations/eyes-contours-map.png)

| Switch | Default | What it does |
|---|---|---|
| `-Box=w,s,e,n`, `-Around=e,n,r`, `-At=<address>` | The whole level | The area: a box, a circle, or the object an address names. Meters |
| `-Scale=` | Chosen to fit | Centimeters per pixel |
| `-Hide=`, `-Only=` | None | Leave layers out, or draw only these |
| `-Underlay=` | None | Map tiles under the picture, from a tile source by its name. `grey` draws them in shades of gray |
| `-Out=` | The `door/` folder (above) | Where the files go |

A view writes three files: `<frame>.<view>.png` (the picture), `<frame>.index.png` (the index) and `<frame>.json` (the
picture's data). `<frame>` names the area and scale drawn, or is what `-Name=` gives. Every shipped view, with a
description of what it draws, is in `<Plugin>/Docs/mrs/examples/shipped`.

## Map tiles

An underlay needs the level placed on the Earth: the level's first [Tile Map Window](/integrations/TileWindow.md) does
it. The tile sources, their **Registration (m east, north)** and their terms of use: [Map sources](/integrations/TileWindow.md#map-sources).

## Without the editor

The eyes are Python in the plugin's `Content/Python/metaroad_eyes`. Run them outside the editor with the engine's Python
over a `.mrn` file. Put `<Project>/Saved/MetaRoad/Eyes/Python/site-packages` and `<Plugin>/Content/Python` on
`PYTHONPATH`, then:

```
python -B -m metaroad_eyes view --network Level.mrn --style <Plugin>/Docs/mrs/examples/shipped/graph.mrs --out out
```

Here `--scale` is in meters per pixel. `python -B -m metaroad_eyes view --help` lists the rest.

In the editor, the Blueprint node **Look** runs the same commands.

## See also

- [AI Agents over MCP](/integrations/AiAgents.md): the server whose tools draw these pictures.
- [MR Network (MRN)](/io/MRN.md): the file the eyes draw.
- [Tile Map Window](/integrations/TileWindow.md): places the level on the map.
