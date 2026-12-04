# Eyes {{pro}}

```{note}
The console command `meta.road.Eyes.py`, and the tools `view`, `at`, `show` and `strip` of the
[MCP server](/integrations/AiAgents.md). Pro only.
```

The eyes draw a road network from above, without the editor's viewport: from the open level, or from an
[MR Network](/io/MRN.md) file. An AI agent reads them to check its work; you can read them too. Each picture comes with
an index that says what lies under every pixel, so a question about a spot gets an answer in numbers.

## Install

Once per project, online, type in the console:

```
meta.road.Eyes.py install
```

It downloads the Python libraries the eyes need (numpy, Pillow, scipy, at pinned versions) into
`<Project>/Saved/MetaRoad/Eyes/Python/`. The engine's own Python is left as it is.

## Look at the level

Each command reads the open level, writes it as an MR Network file and draws it. The level is left as it was. The files
go to `<Project>/Saved/MetaRoad/Eyes/<Map>/door/`, or to the folder `-Out=` names.

| You want | Type |
|---|---|
| The roads, lanes and road zones | `meta.road.Eyes.py view -Style=base` |
| Lanes nobody can enter or leave | `meta.road.Eyes.py view -Style=graph`, or `-Request=free-ends` for the ones that matter |
| Every junction's movements | `meta.road.Eyes.py view -Style=movements` |
| The roads over a web map | `meta.road.Eyes.py view -Style=contours -Underlay="<source name>;grey;opacity=0.5"` |
| One road straightened, its whole length in one strip | `meta.road.Eyes.py strip -Road=r:<id>` |
| What stands at a point | `meta.road.Eyes.py at <east>,<north>` |
| What the level holds of one road or junction | `meta.road.Eyes.py show <address>` |

Get an address with **Utils → Copy Address** in the right-click menu. Coordinates are metres east and north of the
world origin.

![The base view of a crossing: lanes coloured by road zone, the reference lines, the legend and the scale bar in the band below](/img/integrations/eyes-base.png)

![The graph view of the same crossing: every lane end that leads nowhere marked red](/img/integrations/eyes-graph.png)

![The movements view of the crossing: a curve for each movement through the junction, from the lane it enters to the lane it leaves by](/img/integrations/eyes-movements.png)

![The contours view of a small area drawn over map tiles, the road outlines on the gray map](/img/integrations/eyes-contours-map.png)

| Switch | What it does |
|---|---|
| `-Box=w,s,e,n`, `-Around=e,n,r`, `-At=<address>` | The area: a box, a circle, or the object an address names. Metres |
| `-Scale=` | Centimetres a pixel. Without it the scale is chosen to fit |
| `-Hide=`, `-Only=` | Leave layers out, or draw only these |
| `-Underlay=` | Map tiles under the picture, from a tile source by its name |

A view writes `<frame>.<view>.png`, the picture, `<frame>.index.png` and `<frame>.json`, its record. The views shipped
with the plugin, each with a description of what it draws, are in the plugin's folder under `Docs/mrs/examples/shipped`.

## Map tiles

An underlay needs the level placed on the Earth: the level's first [Tile Map Window](/integrations/TileWindow.md) does it.
The tile sources are in **Project Settings → Plugins → MetaRoad Editor → Tile Map Sources**. If a source's imagery stands
off your roads, set its **Registration (m east, north)**: the eyes move the imagery back by it.

```{important}
Keep to each tile source's terms: many forbid tracing roads off their imagery.
```

## Without the editor

The eyes are Python in the plugin's `Content/Python/metaroad_eyes`. Run them with the engine's Python over a `.mrn` file,
with `<Project>/Saved/MetaRoad/Eyes/Python/site-packages` and the plugin's `Content/Python` on `PYTHONPATH`:

```
python -B -m metaroad_eyes view --network Level.mrn --style <Plugin>/Docs/mrs/examples/shipped/graph.mrs --out out
```

Here `--scale` is in metres a pixel. `python -B -m metaroad_eyes view --help` lists the rest.

In the editor, the Blueprint node **Look** runs the same commands from Blueprint or Python.

## See also

- [AI Agents over MCP](/integrations/AiAgents.md): the server whose tools draw these pictures.
- [MR Network](/io/MRN.md): the file the eyes draw.
- [Tile Map Window](/integrations/TileWindow.md): places the level on the map.
