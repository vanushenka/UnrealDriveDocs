# OpenStreetMap Import {{pro}} {{experimental}}

```{note}
**Meta Road** mode → **I/O** → **Import → OSM**, or **Import roads here** in the Details of a
[Tile Map Window](/integrations/TileWindow.md). Pro. Experimental: check what it builds before you rely on it.
```

Brings the roads and junctions of a real area into the level from [OpenStreetMap](https://www.openstreetmap.org) (OSM):
every street a road with a profile chosen by its kind, every crossing a junction MetaRoad builds.

```{video} /img/io/openstreetmap-pick-area.mp4
:autoplay:
:loop:
:muted:
:playsinline:
```

## Import an area

1. Click **I/O → Import → OSM**.
2. Choose a tab: **Area from a Server**, **Whole File** or **Part of a File**. For a file, click **...** and pick an
   `.osm` or `.osm.pbf` file; a blue box on the map shows where it lies.
3. Type coordinates (`52.5163, 13.3777`) or a place's name into **Go to** and click **Find**.
4. Draw the area: {kbd}`Shift` + drag, or **Draw Area** and drag. **Whole File** needs none.
5. Tick the kinds of road under **Roads to Import** and check **Where the Roads Go**.
6. Read the line above the buttons: what **Import** will do, or why it cannot. Click **Import**.

```{figure} /img/io/openstreetmap-window.png
:alt: The Import OpenStreetMap window on the Area from a Server tab, an area drawn on the map, five numbered callouts

1 tabs, 2 the map with the area, 3 **Server** and **Ping**, 4 the options, 5 the status line and **Import**.
```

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
| **Server** (under the map) | the first of **Overpass Servers** | The server asked first; the others follow when it fails. **Other server...** takes an address. |
| **Ping** | -- | Shows how each server answers. |
| **The Area in Degrees** | -- | The area as four numbers, to type or paste. |
| **Cut roads at the area's edges** | on | Server only. Off: roads stay whole past the edges. **Part of a File** is always cut. |

## Options

| Option | Default | What it does |
|---|---|---|
| **Where the Roads Go** | **On the tile window "…"** | On that window's tiles, beside earlier imports. **The area's middle at the world's origin** places a new Tile Map Window there; a level without one always gets this. |
| **Driving Side** | Auto | Auto: left in the countries that drive on the left. |
| **Lay on Landscape** | on | Off: the roads lie flat. |
| **Grouping** (Advanced) | Actor Per Road And Junction | **Single Actor**: everything in one actor, for a small area. |
| **Speed Limits** (Advanced) | on | OSM's speed limits on the driving lanes. |
| **Build Junctions** | on | Off: junctions are recorded, not built. Fast for a large area. |
| **Roundabouts As Rings** | on | One ring road with an island. Off: one-way roads. |
| **Signals and Signs** (Advanced) | on | Lights, stop and give-way signs set the junction's **Traffic Control**. |
| **Turn Restrictions** (Advanced) | on | OSM's forbidden and required turns. |
| **Junction Stubs** (Advanced) | off | A short straight piece before the turns at each arm. |
| **Roads to Import** | four of seven | Off: yards, driveways and parking aisles; roads of no known class; tracks. |
| **Default Lanes and Road Profiles** | Project Settings | Lanes per kind where OSM gives none; the [road profile](/profiles/RoadProfile.md) and widths per use case. |
| **One Undo Step** | on | Turn off for a very large area. |

The defaults come from **Project Settings → Plugins → MetaRoad OSM Import**.

## What the import makes

- Roads and [junctions](/concepts/Junctions.md) on [MetaRoad actors](/concepts/ActorsAndGrouping.md), in an Outliner
  folder named after the file, or `OSM <latitude>, <longitude>`. A junction that cannot be fitted stays **Not built**.
- A notice with the counts. The full report is in the **Output Log**, lines starting with `MROSM`.

| OSM tag | MetaRoad |
|---|---|
| `highway`, `oneway`, `lanes…` | the profile, the driving lanes |
| `width…` | lane widths: under 2.5 m laid 2.5 m, over 6 m ignored |
| `sidewalk…` | the profile's sidewalk kept or removed; its width |
| `maxspeed…` | the [Speed](/attributes/SpeedAttribute.md) attribute |
| `highway=traffic_signals`, `stop`, `give_way` | **Traffic Control** |

Not imported: footways, cycleways, paths, areas, buildings, timed turn restrictions.

## Check the result

- **Not built junction:** select it in [Junction mode](/editing/JunctionMode.md), click **Build...**.
- **A shallow slip road** can come out as a junction: redraw it with the [Junction Tool](/create-tools/JunctionTool.md).
- **Bridges** can sit at road level; close carriageways can overlap.
- **A sidewalk between parallel carriageways** can remain: delete it.
- **At the area's edge** roads are cut and junctions lose arms: draw the area a little wider.
- **NOT CLEAN** in the notice: gaps, refused places or damage, each named in the report.

## Large areas and busy servers

The public Overpass servers are often busy. The progress window says which server it asks and the attempt; **Cancel**
stops it. A refusal says what to do: try later, another server, or a file.

A server is asked for 25 km² at most (**Max Overpass Area Km 2**, **Project Settings → Plugins → MetaRoad OSM Import**).
For a city, import a region extract (`.osm.pbf`) with **Whole File** or **Part of a File**.

Console: `meta.road.osm.Import File=<path> Bbox=<south/west/north/east> [Save]`.

## Licence (ODbL)

OpenStreetMap data is © OpenStreetMap contributors, under the
[Open Database License](https://www.openstreetmap.org/copyright). A game or video made with it credits it: **Copy the
Credit Line** in the window puts the line on the clipboard.

## See also

- [Tile Map Window](/integrations/TileWindow.md)
- [OpenDRIVE Import and Export](/integrations/OpenDrive.md)
