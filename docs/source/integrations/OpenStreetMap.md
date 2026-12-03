# OpenStreetMap Import {{pro}}

```{note}
**Experimental.** The import works on most areas, but it can leave junctions unbuilt or imperfect. Check the result and
fix what is listed under *Known limits*.
```

Brings the roads and junctions of a real area into the level from [OpenStreetMap](https://www.openstreetmap.org) (OSM):
every street becomes a road with a profile chosen by its class, every crossing a junction whose inside the
[Junction](/create-tools/JunctionTool.md) solver builds.

## Import

| Where | What it imports |
|---|---|
| **Meta Road mode → I/O → Import → OSM** | the area or the file you set in the window |
| **Tile Window → Import roads here** | the area the [Tile Window](/integrations/TileWindow.md) shows, laid exactly on its tiles |
| console: `meta.road.osm.Import File=<path> Bbox=<south,west,north,east> [Save]` | the same, without a window (also with `-ExecCmds`) |

In the window:

<!-- ![The import window: the source and the map on the left, the options on the right](/img/osm-import-window.png) -->
<!-- TODO: re-shoot after the 4.0 window rework: three tabs, the map's hints, the status line -->

- **Source tabs** — **Area from a Server**: the roads of the area you set on the map are asked of an Overpass server
  (up to 25 km² by default: **Max Overpass Area** in Project Settings, see *Large areas*). **Whole File**: all of an
  `.osm` or `.osm.pbf` file; the map only shows where the file lies, nothing is drawn. **Part of a File**: only the
  roads of the file inside the area you set. Only a click on a tab changes the source.
- **The map** — left drag moves the map; inside the area it moves the area, on an edge it resizes it. **Shift + left
  drag** (or **Draw Area**, then a drag) draws a new area. Right drag also moves the map; wheel zooms. **Use the Visible
  Map** sets the area to what the map shows. The map's hints and the area's size (metres, km, km²) are on the map itself.
  The dashed yellow box is the Tile Window the roads will lie on; the dashed blue box is the file's (for a file that
  declares none, where its roads lie).
- **Server** (folded under the map; its title says the server and how it answered **Ping**) — the Overpass server asked
  first: one of **Overpass Servers** in Project Settings, or **Other server...** and its address. When it does not give
  the data, the import asks the others in turn.
- **Go to** — coordinates (`52.5163, 13.3777`, as copied from a web map) move the map there; a place's name is looked up
  by OpenStreetMap's Nominatim (its server: **Nominatim Url** in Project Settings).
- **The Area in Degrees** — the area as four numbers, to type or paste. **Cut roads at the area's edges** (server and
  part of a file) — off, roads are kept whole past the edges; a part of a file is always cut at its edges.
- **Where the Roads Go** — see below.
- **Roads to Import** — a checkbox for each road class. **Default Lanes and Road Profiles** (folded) holds the lanes of
  each class and the [road profiles](/profiles/RoadProfile.md) by use case; the defaults come from **Project Settings →
  Plugins → MetaRoad OSM Import**.
- **Driving Side** — *Auto* picks left-hand traffic in the countries that drive on the left.
- **Lay on Landscape** — the roads follow the level's landscape; off, they lie flat.
- **Build Junctions** — off, the junctions are only recorded (fast for a big area); build them later.
- **Roundabouts as Rings** — a roundabout becomes one ring road with an island; off, its ways become ordinary one-way roads.
- **One Undo Step** (under **Import**) — turn it off for a very large area.

Each group's **Advanced** holds the rest: **Grouping** (every road and junction in an actor of its own, the default; or
everything in one actor, for a small area), **Speed Limits**, **Signals and Signs**, **Turn Restrictions** and **Junction
Stubs**.

The line above the buttons says what **Import** will do, or why it cannot; **Import** stays grey until it can. A refused
import leaves the window open with the reason. The window remembers the source, the file, the server, the area and the
map for the next time.

**Where the roads land.** A Tile Window ties latitude/longitude to the world. **Where the Roads Go**, the first setting on the right:
- **On the tile window …** — the roads lie where that window shows the area, on its tiles; the next import joins them.
- **The area's middle at the world's origin** — the area's middle goes to the world origin, and a Tile Window showing it is placed
  there. A level without a Tile Window always gets this.

The line under it says how far from the world origin the roads will lie, in red past 20 km. When every Tile Window of the
level would lay them that far — a window that shows another place —, the window picks **The area's middle at the world's origin**.

## What comes from OSM

| OSM | MetaRoad |
|---|---|
| `highway=*` | the class row: its two-way or one-way profile |
| `lanes`, `lanes:forward`, `lanes:backward` | the number of driving lanes (copies of the profile's driving lane) |
| `oneway` | the one-way profile |
| `width`, `width:lanes`, `width:lanes:forward` / `:backward` | the width of each direction's driving lanes: metres (`3.5`, `3.5 m`) or feet and inches (`12'6"`); a plain `width` is the whole carriageway, shared by its driving lanes |
| `sidewalk`, `sidewalk:left` / `:right` / `:both` | a pavement kept, or none, on that side; `separate` means none: the footway is a way of its own |
| `sidewalk:width`, `sidewalk:both:width`, `sidewalk:left:width` / `:right:width` | the pavement's width on that side |
| `maxspeed`, `maxspeed:forward` / `:backward` | the **Speed** attribute of each direction's driving lanes |
| `highway=traffic_signals`, `stop`, `give_way` | the junction's **Control** |
| turn restrictions (`no_left_turn`, `only_straight_on`, ...) | the allowed movements of the lanes |

Kerbs and markings come from the profile, and so do widths and pavements where the way has no tag for them. A tag only
resizes what the profile lays: a width tag gives no pavement to a profile without one. A lane tagged narrower than 2.5 m
is laid 2.5 m wide; a lane tagged wider than 6 m, a pavement wider than 10 m or an unreadable width is ignored. The
report counts both.

## The result

The **Output Log** has the report (lines starting with `MROSM`): what was imported, how many junctions got an inside and
how many were recorded without one (select those in the **Junction** sub-mode of the Edit palette and press **Rebuild**
after adjusting them), and the check of the network — no gaps, and the only free road ends are OSM's dead ends and the
cuts at the area's edge.

## Large areas

The public Overpass servers serve everyone on donated machines, so the import asks them for areas up to **Max Overpass
Area** only (25 km² by default). For a city,
download a region extract (`.osm.pbf`, for example from [Geofabrik](https://download.geofabrik.de)) and import it with
**Whole File** or **Part of a File** — a 10 × 10 km part of a city reads straight from the extract.

## Known limits

The import is Experimental. What to expect, and what to do:

- **Some junctions are left unbuilt.** Where the solver cannot fit a junction (a fork beside a cross street, two crossings
  a few metres apart, an arm at a sharp angle), the junction is only recorded at its node, with nothing inside. Select it
  in the **Junction** sub-mode and press **Rebuild**, or build it with the [Junction](/create-tools/JunctionTool.md)
  tool.
- **A slip road or a link at a shallow angle** (a few degrees off the road it leaves) can come out as a junction instead of
  a slip road, or be left unbuilt. Redraw it with the Junction tool.
- **Multi-level interchanges and big plazas need a look.** Bridges can sit on the road's level, and a square where six or
  more ways meet can come out as a heap of unbuilt junctions: delete it and draw it by hand.
- **A pavement can remain between two roads that run side by side**, such as the two carriageways of a dual road or a
  ramp beside its road, mostly in the first ~50 m after they part. Delete it there, or tag the way `sidewalk=no` or
  `separate` before the import.
- **Footways, cycleways, paths and areas are not imported**; tracks only when ticked in **Classes**.
- **Roads are cut at the area's edge.** A short stub at the edge is dropped, and a junction close to the edge loses that
  arm. Set the **Area** a little wider than the part you need.
- **Some seams stay torn**, mostly at roundabout arms. The report ends with *NOT CLEAN* and counts them; join them by hand.
- **Turn restrictions** only reach built junctions, and time-dependent ones are not imported.
- **Complex junction groups ("islands") may stay separate.** Some places made of several OSM junction nodes cannot be
  merged into one junction. They are kept as separate junctions (parts), and the import report lists the refusal.
  A node of such a group that reads as a fork is laid as a fork from its OSM ways. If a group comes out worse than you
  need, enter `meta.road.osm.IslandZonesLaidFromTheirWays 0` in the console before the import: every part is then built
  as a junction of its own. This switch may be removed in a later version.
- **Close carriageways overlap.** Where OSM draws two carriageways closer together than their lane widths, the built roads
  can overlap. It happens at some interchanges, where a bridge meets a road at the same level. Move them apart by hand.
- **Some left turns are missing** at junctions where an approach curves sharply in its last metres before the
  junction. Draw them with the arrows in the **Junction** sub-mode.
- **`turn:lanes` arrows are read only for the extra lane a junction adds** to a road's end. Other lanes get the arrows
  the junction's movements give; check them in the **Junction** sub-mode.
- **A lane can end without a way out** where OSM has a dead end, or where its only exits are ways the import does not
  lay (service roads, footways, cycleways, bus ways, `access=no`, roads under construction). Delete the lane or draw
  its arrow by hand.
- **OSM ways that overlap each other** (two roads drawn over the same stretch) are refused at those nodes; the report
  lists them. Delete one of the ways in OSM or draw the junction by hand.
- **A ring in a large plaza can lose an arm.** Where an arm leaves a ring through a very wide opening, that arm can be
  refused; the report lists it. Draw it by hand.
- **The result is a starting point, not a survey-grade map.** Check it and edit it.

## License (ODbL)

OpenStreetMap data is © OpenStreetMap contributors, available under the
[Open Database License](https://www.openstreetmap.org/copyright). A game or a video made with imported roads credits
it, for example on the credits screen:

> Map data © OpenStreetMap contributors, available under the Open Database License (ODbL): openstreetmap.org/copyright

The import window has **Copy the Credit Line** for it. See the OSMF
[attribution guidelines](https://osmfoundation.org/wiki/Licence/Attribution_Guidelines).
