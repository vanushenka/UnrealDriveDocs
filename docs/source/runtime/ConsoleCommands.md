# Console Commands

Type a command in the editor's **Cmd** box, or in a game's console. The answer goes to the Output Log. A Shipping build
has no console unless your project turns it on: there, use the Blueprint node **Validate Network** instead of the check
below.

## Check the network

`meta.road.ValidateNetwork` counts what is wrong with the roads and junctions of the open level. It changes nothing.
The Output Log gets one line per count, zeros included. Then it gets one line for each place a damage count found:

```text
LogMetaRoad: Display: MRVALIDATE roads 24
LogMetaRoad: Display: MRVALIDATE freeEndsNotRecorded 6
...
LogMetaRoad: Display: MRVALIDATE seamGaps 1
LogMetaRoad: Display: MRVALIDATE seamGapCm 42.50
...
LogMetaRoad: Display: MRVALIDATE seamGaps at <the seam: its two roads, lanes and gap>
```

How to read it:

- **Damage counts must be 0.** Each one above 0 is named, place by place, after the counts.
- **Other counts describe the level.** To see their places too, type `log LogMetaRoad Verbose` first.
- A name ending in `Cm` is a distance in centimeters: the worst one found.
- The node **Validate Network**'s **Verdict** starts with `damage none`, or names the damage counts above 0.

The damage counts you meet most:

| Count | Above 0 means |
|---|---|
| `seamGaps` | Seams whose lanes no longer meet: a road was moved or changed without MetaRoad's own edits |
| `approachesMissing` | A junction names a road or a cut that is gone from the level, not just unloaded |
| `endsFacingNoWay` | A road end with no direction: its last two points stand on one spot, or its curve has no direction there |
| `mouthsOverlapping` | Two junctions on one stretch of a road's side |
| `crossingsCutOnTheTarmac` | Two roads are cut where they cross, so no road runs through that junction |
| `boundariesWithTwoJunctions` | One seam named by two junctions |
| `duplicateRoadIds`, `duplicateJunctionIds` | Two roads, or two junctions, share one id |
| `roadsNotRegistered` | Roads MetaRoad cannot find by their id |

Counts that are not damage:

| Count | What it counts |
|---|---|
| `freeEndsNotRecorded` | Road ends joined to nothing |
| `approachesUnloaded` | Junction seams on roads not loaded now (World Partition): normal. In a game, also roads destroyed without **Remove Road** |
| `junctionsIncomplete` | Junctions left with fewer than two roads, kept because they hold your edits |
| `pairsStale` | Lane pairs that name a lane or a seam the junction no longer has, kept until you change them |
| `seamWidthSteps` | Seams where lanes meet at different widths: **Level width here** or **Fit Lanes Width** levels them |
| `linksWithoutRecord` | Joints not upgraded yet, almost always on a World Partition cell that was not loaded |
| `laidOnAnotherRecord` | A junction whose inside lies on a road of another junction; also printed as a warning |

## Commands

| Name | What it does | Where it works |
|---|---|---|
| `meta.road.ValidateNetwork` | Counts what is wrong with the network ([above](#check-the-network)) | Editor, game |
| `meta.road.Focus <address>` | Selects what an address names and frames it in the viewport. **Copy Address** gives an address | Editor |
| `meta.road.mr.Write [Out=<file>] [Derived=<blocks>] [Sample=<m>] [Compact]` | Writes the level as an [MR Network](/io/MRN.md) file, by default `Saved/MetaRoad/Format/<Map>.mrn`. `Derived=` names the extra data blocks (**Content** in the export window), `Sample=` is **Sample Tolerance** | Editor, game |
| `meta.road.mr.Read File=<file>` | Adds the network of an MR Network file to the level; refused if an id in it is already there | Editor, game |
| `meta.road.mr.Fragment <address> [Out=<file>]` | Writes one road or junction as MR Network text, to the log or a file | Editor, game |
| `meta.road.mr.Derived` | Lists the extra data blocks `Derived=` takes | Editor, game |
| `meta.road.osm.Import [File=<file>] [Bbox=<south/west/north/east>] [Save]` {{pro}} {{experimental}} | Imports [OpenStreetMap](/integrations/OpenStreetMap.md) roads without the window. `Bbox` is in degrees. A file with a box is cut to it; a box alone is fetched from a server. `Save` saves what the import made | Editor |
| `meta.road.odr install \| import \| export` {{pro}} | [OpenDRIVE](/integrations/OpenDrive.md): install the converter, import or export a file | Editor |
| `meta.road.mcp.Start [Port=<n>]`, `.Stop`, `.Status`, `.Config <client>` {{pro}} {{experimental}} | Runs the MCP server, the door for [AI agents](/integrations/AiAgents.md), and prints a client's settings | Editor |
| `meta.road.Eyes.py install \| <view> ...` {{pro}} | Installs the [Eyes](/integrations/Eyes.md) once, then draws top-view pictures of the level | Editor |

## Variables

| Name | What it does | Where it works |
|---|---|---|
| `meta.road.mcp.CaptureDir` {{pro}} {{experimental}} | The folder the MCP server writes its pictures and long answers into. Default: `Saved/MetaRoad/MCP` | Editor |

## See also

- [Runtime Build](/baking/RuntimeBuild.md)
- [The Network Blueprint Library](/runtime/NetworkBlueprint.md)
- [Junctions](/concepts/Junctions.md)
