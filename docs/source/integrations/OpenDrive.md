# OpenDRIVE Import and Export {{pro}}

```{note}
**Meta Road** mode → **I/O** → **Import → XODR** or **Export → XODR**. Pro.
```

Reads the road network of an [OpenDRIVE](https://www.asam.net/standards/detail/opendrive/) file (`.xodr`, versions 1.1
to 1.9) into the level, and writes the level's MetaRoad roads back as OpenDRIVE. Junctions come in as the file builds
them.

```{figure} /img/io/opendrive-import-result.png
:alt: CARLA's Town03 imported from OpenDRIVE, in the Schematic view: lanes colored by road zone, a roundabout and a crossroads with their insides
```

## Before the first import

The import runs a converter in Python that needs two libraries. Once per project, online, type in the editor's **Cmd** box:

```
meta.road.odr install
```

Until then an import stops with a message that names this command.

## Import

1. Click **I/O → Import → XODR** and pick the `.xodr` file.
2. Set the options in the **Import OpenDRIVE** window. The line under them says if the level already holds this file.
3. Click **Import**.

| Option | Default | What it does |
|---|---|---|
| **As Copy** | off | Imports a file the level already holds again, with its own identifiers and actor names. Without it, the same file twice is refused. |
| **Recenter** | Auto | **Auto**: a network that reaches over 10 km from the file's origin (a map in UTM coordinates) is moved to the world's origin. **Off**: keeps the file's coordinates. |
| **Tolerance Cm** | 3 | How far a road's spline may stray from the file's curve. Wider: fewer spline points to edit. Road ends and joints stay exact. |
| **Build Snapshots** | off | Builds the roads' [snapshots](/concepts/RoadSnapshot.md) during the import. Off: a notice offers **Rebuild** afterwards. Leave it off for a large city. |
| **Place Tile Map Window** | on | Where the file says where on Earth it lies, a level without a [Tile Map Window](/integrations/TileWindow.md) gets one there. |

Defaults: **Project Settings → Plugins → MetaRoad OpenDRIVE → Import**.

## What comes across

| OpenDRIVE | MetaRoad |
|---|---|
| plan view, elevation | the road spline and its heights, within **Tolerance Cm** |
| lane sections, widths, borders, lane offset | sections, lane widths, the road's offset |
| lane `type` | the lane's road zone, by the **Lane Types** table |
| `roadMark`, `speed` | the [Mark](/attributes/RoadMarkAttribute.md) and [Speed](/attributes/SpeedAttribute.md) attributes |
| junctions, connecting roads, lane links | junctions: the connecting roads become the inside, the lane links the allowed movements |
| signals, controllers | [Signal](/attributes/SignalAttribute.md) keys, the junction's **Traffic Control**, a [Traffic Controller](/traffic/TrafficController.md) |

**Left out**, each named in the report: superelevation and lane shape (the road stays flat across), lane heights,
objects, elevation grids and OpenCRG, crossing junctions, lanes narrower than 2 cm, `.xodrz` files.

## The result

- One undo step: one {kbd}`Ctrl+Z` removes the whole import.
- The **Message Log** page **MetaRoad OpenDRIVE** says what was imported and what was left out.
- Every road, and every junction with its inside, is an actor of its own (`ODR_<file>_R<id>`, `ODR_<file>_J<id>`), in an
  Outliner folder named after the file.
- Each junction is **Assembled**: MetaRoad does not lay it again by itself. The file's movements are its **Movement
  Table**, and its connecting roads are kept roads. **Hand Over to MetaRoad** on its card lets MetaRoad lay it
  ([Junctions](/concepts/Junctions.md#built-assembled-not-built)).

```{important}
A very large file (about 20 000 roads) can outgrow the editor's undo memory (`[Undo] UndoBufferSize`): the Message Log
then warns that the import cannot be undone after your next edit. Save the level before importing.
```

A file MetaRoad exported comes back as the level it was written from. Import it into an empty level, or with **As Copy**.

## Export

1. Click **I/O → Export → XODR**. The **Export OpenDRIVE** window opens.
2. Set **Version**.
3. Click **Export All** and choose the file. **Export Selected** stays gray: OpenDRIVE always writes the whole level.

It writes roads, lanes, markings, speeds, junctions, signals, traffic controllers, and where on Earth they lie when the
level has a Tile Map Window.

| Version | Writes |
|---|---|
| **1.4** (default) | Read by CARLA, esmini, SUMO. Left-hand traffic is reported, not written. |
| **1.5**, **1.6** | Also left-hand traffic; 1.6 also the `curb` lane type. |
| **1.7** | Also a slip road (a junction on a road's side, with no inside) as a direct junction. CARLA does not read it. |

Not written: roads without lanes (closed fills), superelevation (written flat), a lane that runs against its side's
direction. The report names each.

## Mapping tables

**Project Settings → Plugins → MetaRoad OpenDRIVE → Mapping**, used by import and export alike:

| Table | A row says |
|---|---|
| **Road Marks** | An OpenDRIVE mark (type; color, width, dash and gap where they matter) ↔ a [Mark Profile](/profiles/MarkProfile.md). The most specific matching row wins. A row without a profile means no marking. |
| **Lane Types** | An OpenDRIVE lane type ↔ a road zone. |
| **Signals** | A country's signal code (type, subtype) ↔ a Signal key's kind, the junction's control, or both. |

**Default Import Mark** is given to a mark no row fits; **Default Export Mark** is written for a profile no row names.

## Without the editor window

```
meta.road.odr import File=<x.xodr> [AsCopy] [Recenter=Auto|Off] [Snapshots] [Save]
meta.road.odr export [File=<x.xodr>] [Version=1.4]
UnrealEditor-Cmd.exe <project>.uproject -run=MetaRoadOpenDrive import -File=<x.xodr> -NewMap=/Game/Maps/Town -Save
UnrealEditor-Cmd.exe <project>.uproject -run=MetaRoadOpenDrive export -Map=/Game/Maps/Town -File=<x.xodr> -Version=1.4
```

`-NewMap` makes a new level, `-Map` uses an existing one; `-Save` and `Save` save the level after the import;
`Snapshots` is **Build Snapshots**. The exit code is 0 when the file was imported (and saved) or written.

## See also

- [MR Network (MRN)](/io/MRN.md)
- [OpenStreetMap Import](/integrations/OpenStreetMap.md)
