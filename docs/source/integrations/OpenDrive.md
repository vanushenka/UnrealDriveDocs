# OpenDRIVE Import and Export {{pro}}

Brings the road network of an [OpenDRIVE](https://www.asam.net/standards/detail/opendrive/) file (`.xodr`, 1.1–1.9 — CARLA,
esmini, SUMO and others) into the level, and writes the level's roads back as OpenDRIVE. Roads, lanes, markings,
speeds, heights, junctions with their insides, signals and traffic controllers come across; nothing needs the
[Junction](/create-tools/JunctionTool.md) solver — the file says how every junction is built.

![CARLA's Town03 imported: lanes by type, markings, a roundabout and a crossroads with their insides](/img/opendrive-import-town03.png)

## Before the first import

The import runs a converter in Python that needs two libraries. Once per project, with an internet connection, type in the
console:

```
meta.road.odr install
```

Until then an import stops with a message naming this command.

## Import

| Where | What |
|---|---|
| **Meta Road mode → I/O → Import → XODR** | pick the file, then the import window |
| console: `meta.road.odr import File=<path> [AsCopy] [Snapshots]` | the same, without a window |

<!-- ![The Import OpenDRIVE window: the file, As Copy, Recenter, Tolerance, Build Snapshots, Place Tile Map Window](/img/opendrive-import-window.png) -->

In the window:

- **As Copy** — import a file the level already holds again (see *Importing again*).
- **Recenter** — *Auto* moves a network that lies more than 10 km from the file's origin (a map in UTM) to the world's origin.
- **Tolerance** — how far a road's spline may stray from the file's curve, 3 cm by default. The import writes the fewest
  spline points that hold it: a straight road gets two, a half circle three or four. A wider tolerance gives fewer points
  to edit. Road ends and the joints between them are exact at any tolerance.
- **Build Snapshots** — off by default: the level then shows the usual notice that the roads are out of date, and you rebuild
  them when you choose. On a large city, leave it off.
- **Place Tile Map Window** — where the file says where on Earth it lies (`geoReference`), a level without a
  [Tile Window](/integrations/TileWindow.md) gets one there, so map tiles lie under the roads.

Every road and every junction (with its inside) becomes an actor of its own, named `ODR_<file>_R<id>` / `ODR_<file>_J<id>`.

## What comes across

| OpenDRIVE | MetaRoad |
|---|---|
| plan view (lines, arcs, spirals, polynomials), elevation | the road spline and its heights, within the **Tolerance** (3 cm) |
| lane sections, widths, borders, lane offset | sections, lane widths, the road's offset |
| lane `type` | the lane's zone type (the **Lane Types** table) |
| `roadMark`, lane and road `speed` | the [Road Mark](/attributes/RoadMarkAttribute.md) (the **Road Marks** table) and [Speed](/attributes/SpeedAttribute.md) attributes |
| junctions: connecting roads, lane links | junctions whose inside is the file's connecting roads, the allowed movements its lane links |
| signals, controllers | [Signal](/attributes/SignalAttribute.md) keys, a junction's control (stop, give way, signal), a [Traffic Controller](/traffic/TrafficController.md) |

**Left out** (each named in the report): superelevation and lane shape (the road stays flat across), objects, elevation grids
and CRG, crossing junctions (1.8), lanes narrower than 2 cm.

## The result

The import is **one undo step**: one Ctrl+Z removes all of it. The camera frames the imported roads, and the **Message Log**
page **MetaRoad OpenDRIVE** says what was imported and what was left out.

![The junctions of the imported Town03: each one a record with the file's connecting roads as its inside](/img/opendrive-import-junctions.png)

An imported junction is **Assembled**: kept as it stands, with the file's movements as its table (see
[Junction Mode](/editing/JunctionMode.md#kept-as-it-stands)). To drop the file's table and have MetaRoad lay it like any junction,
press **Hand Over to MetaRoad** on its card.

The file's connecting roads are marked **kept**: an arrow on a lane never changes them, and **Rebuild** lays a road for every
movement of the file's table. A road you add with an arrow is MetaRoad's own and is grouped with its neighbours.

**A level imported with an older version:** its connecting roads are not marked yet, so an arrow would lay them again. Once, in the
console:

```
meta.road.odr keep
```

It says how many roads in how many junctions it marked, and names the roads it cannot recognise (a road split or copied since the
import); import the file again for those. Running it twice marks nothing more.

A very large file (from about 20 000 roads) makes an undo step bigger than the editor's undo memory: the Message Log warns
that the import cannot be undone once you edit anything else — save the level before importing, so reopening it
takes you back. The budget is the editor's own
`[Undo] UndoBufferSize`.

## Importing again

The same file twice is refused. Tick **As Copy** to import it once more, with identifiers and actor names of its own.

A file that MetaRoad exported comes back as the level it was written from — its roads whole, its junctions as they were.
Import it into an **empty level**, or as a copy: into the level it came from, its roads would collide with themselves.

## Export

**Meta Road mode → I/O → Export → XODR** writes the level's MetaRoad roads, their lanes, markings, speeds, junctions, signals and
controllers, and — when the level has a Tile Window — where on Earth they lie.

- **Version** (Project Settings, *Export Version*): **1.4** reads everywhere (CARLA, esmini, SUMO). **1.7** writes a junction
  on a road's side without an inside (a slip road, a ramp) as a direct junction; CARLA does not read those.
- Not exported: closed fill areas and other splines without lanes, lane roll.
- Console: `meta.road.odr export [File=<path>] [Version=1.4]`.

## Mapping tables

**Project Settings → Plugins → MetaRoad OpenDRIVE → Mapping** — one table each way, used by import and export alike:

| Table | A row says |
|---|---|
| **Road Marks** | an OpenDRIVE mark (type, and where it matters its colour, width, dash and gap) ↔ a [Mark Profile](/profiles/MarkProfile.md); the row that says the most wins. A row with no profile is *no marking* — the shipped `curb`, `grass` and `edge` |
| **Lane Types** | an OpenDRIVE lane type ↔ a MetaRoad zone type |
| **Signals** | a country's signal code (type, subtype) → a Signal key's kind and/or the junction's control (stop, give way, signal) |

*Default Import Mark* is the profile a mark no row fits gets; *Default Export Mark* the type written for a profile no row names.

<!-- ![The Mapping category of the MetaRoad OpenDRIVE settings: the Road Marks table](/img/opendrive-mapping.png) -->

## Without the editor window

```
UnrealEditor-Cmd.exe <project>.uproject -run=MetaRoadOpenDrive import -File=<x.xodr> -NewMap=/Game/Maps/Town -Save
UnrealEditor-Cmd.exe <project>.uproject -run=MetaRoadOpenDrive export -Map=/Game/Maps/Town -File=<x.xodr> -Version=1.4
```

The exit code is 0 when the file was imported (and saved) or written.
