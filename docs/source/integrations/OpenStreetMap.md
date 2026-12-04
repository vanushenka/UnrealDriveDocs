# OpenStreetMap Import {{pro}} {{experimental}}

```{note}
**Meta Road** mode → **I/O** → **Import → OSM**, or **Import roads here** in the Details of a
[Tile Map Window](/integrations/TileWindow.md). Pro. Experimental: check what it builds before you rely on it.
```

Brings a real area's roads and junctions into the level from [OpenStreetMap](https://www.openstreetmap.org) (OSM).

```{video} /img/io/openstreetmap-pick-area.mp4
:autoplay:
:loop:
:muted:
:playsinline:
```

## Import an area

1. Click **I/O → Import → OSM**.
2. Choose a tab: **Area from a Server**, **Whole File** or **Part of a File**.
3. For a file, click **...** and pick an `.osm` or `.osm.pbf` file. A blue box on the map shows where it lies.
4. Type coordinates (`52.5163, 13.3777`) or a place's name into **Go to** and click **Find**.
5. Draw the area: {kbd}`Shift` + drag, or **Draw Area** and drag. **Whole File** needs none.
6. Under **Roads To Import**, tick the kinds of road. Check **Where the Roads Go**.
7. Read the line above the buttons: what **Import** will do, or why it cannot. Click **Import**.
8. Look at the result in the level: the map covers the roads, so turn off **Tiles Visibility** ([Visibility](/misc/Visibility.md)) to see them, then [check it](#check-the-result).

```{figure} /img/io/openstreetmap-window.png
:alt: The Import OpenStreetMap window on the Area from a Server tab: an area of about 500 × 500 m drawn on the map, the Server row unfolded after Ping, the options on the right, five numbered callouts

1 tabs, 2 the map with the area, 3 **Server** and **Ping**, 4 the options, 5 the status line and **Import**.
```

## What the import makes

```{figure} /img/io/openstreetmap-result.png
:alt: The editor after an import at the Brandenburg Gate, in the Preview from above with the map tiles hidden: the imported roads and junctions on plain ground, and the Outliner with the import's folder and its road actors selected, three numbered callouts

1 a road, 2 a junction, 3 the import's folder in the **Outliner**.
```

- Roads and [junctions](/concepts/Junctions.md) on [MetaRoad actors](/concepts/ActorsAndGrouping.md), in an Outliner
  folder named after the file, or `OSM <latitude>, <longitude>`.
- A notice with the counts; the full report in the **Output Log**, lines starting with `MROSM`.

![A built junction of the same import in the Preview: two divided roads meet, their lanes, lane lines and the junction's surface](/img/io/openstreetmap-result-junction.png)

The profile and its lanes follow the tags `highway`, `oneway`, `lanes…`, `width…` and `sidewalk…`. A lane width under
2.5 m is laid 2.5 m; over 6 m, it is ignored. Not imported: footways, cycleways, paths, areas, buildings, timed turn
restrictions.

## Check the result

- **Only the lines of the roads show**: the map covers their surface. Turn **Tiles Visibility** off.
- **Not built junction** (it did not fit, or **Build Junctions** was off): select it in [Junction mode](/editing/JunctionMode.md), click **Build...**.
- **A shallow slip road** can come out as a junction: redraw it with the [Junction Tool](/create-tools/JunctionTool.md).
- **Bridges** can sit at road level; the close sides of a divided road can overlap.
- **A sidewalk on a divided road's median** can remain: delete it.
- **At the area's edge** roads are cut and junctions lose arms: draw the area a little wider.
- **NOT CLEAN** in the notice: gaps, refused places or damage, each named in the report.

## The map

| You want | You do |
|---|---|
| Move the area | Drag inside it |
| Resize the area | Drag its edge |
| Move the map | Drag outside the area, or right-drag |
| Zoom | Wheel, or double-click |
| Take what the map shows | **Use the Visible Map** |

The dashed yellow box is where the roads will lie on the Tile Map Window.

## Source and area

| Control | Default | What it does |
|---|---|---|
| **Server** (under the map) | the first of **Overpass Servers** | The map-data server asked first; the others follow when it fails. **Other server...** takes an address; **Ping** shows how each answers. |
| **The Area in Degrees** | -- | The area as four numbers, to type or paste. |
| **Cut roads at the area's edges** | on | Server only. Off: roads stay whole past the edges. **Part of a File** is always cut. |

## Options

| Option | Default | What it does |
|---|---|---|
| **Where the Roads Go** | **On the tile window "…"** (its name) | On that window's tiles, beside earlier imports. Or **The area's middle at the world's origin**: a new Tile Map Window there; a level without one always gets this. |
| **Driving Side** | Auto | Auto: by the country. |
| **Lay on Landscape** | on | Off: the roads lie flat. |
| **Grouping** (Advanced) | Actor Per Road And Junction | **Single Actor**: everything in one actor, for a small area. |
| **Speed Limits** (Advanced) | on | OSM's `maxspeed` as the [Speed](/attributes/SpeedAttribute.md) attribute on the driving lanes. |
| **Build Junctions** | on | Off: junctions are made but stay **Not built**. Fast for a large area. |
| **Roundabouts as Rings** | on | One ring road with an island. Off: one-way roads. |
| **Signals and Signs** (Advanced) | on | Lights, stop and give-way signs set the junction's **Traffic Control**. |
| **Turn Restrictions** (Advanced) | on | OSM's forbidden and required turns. |
| **Junction Stubs** (Advanced) | off | A short straight piece before the turns at each arm. |
| **Roads To Import** | four of the seven kinds | Off: yards, driveways and parking aisles; roads of no known class; tracks. |
| **Default Lanes and Road Profiles** | Project Settings | Lanes, [road profile](/profiles/RoadProfile.md) and widths per road kind, where OSM gives none. |
| **One Undo Step** | on | Turn off for a very large area. |

The defaults come from **Project Settings → Plugins → MetaRoad OSM Import**.

## Large areas

The public Overpass servers are often busy. A refusal says what to do: try later, another server, or a file.

A server is asked for 25 km² at most (**Max Overpass Area Km 2** in the same Project Settings). For a city, import a region extract (`.osm.pbf`) with **Whole File** or **Part of a File**. To import without the
window: [Console Commands](/runtime/ConsoleCommands.md#commands).

## License (ODbL)

OpenStreetMap data is © OpenStreetMap contributors, under the
[Open Database License](https://www.openstreetmap.org/copyright). A game or video made with it credits it: **Copy the
Credit Line** in the window puts the line on the clipboard.

## See also

- [Tile Map Window](/integrations/TileWindow.md)
- [OpenDRIVE Import and Export](/integrations/OpenDrive.md)
