# MR Network (MRN)

```{note}
**I/O → Import → MRN** and **I/O → Export → MRN** in the [Meta Road mode](/editor-mode/MetaRoadEditorMode.md).
```

MR Network is MetaRoad's own file of roads and junctions, `.mrn`. It is plain JSON text: save a network to it, load it
into another level, keep it under version control, or read it in your own tool.

## Export

1. Click **I/O → Export → MRN**. The **Export MR Network** window opens.
2. Set the options.
3. Click **Export Selected** (the selected MetaRoad actors) or **Export All** (the whole level).
4. Choose the file. The level's name is offered: `<Level>.mrn`, or `<Level>_Selection.mrn` for a selection.

A notification says what was written, or why nothing was.

![The Export MR Network window with its Selection, Content and Output options](/img/io/mrn-export-window.png)

| Option | Default | What it does |
|---|---|---|
| **Junctions on Selected Roads** | on | **Export Selected** also writes the junctions that join the selected roads, when they are kept on another actor. |
| **Content** | **Standard (table of contents)** | How much worked-out data the file carries beside the network (below). |
| **Sample Tolerance** | 0.05 m | How far a sampled line may leave its curve, from 0.0125 to 0.25 m. Used by **Full** and **Custom**. |
| **Meta Road Bindings** | on | Writes what only MetaRoad needs: the actors' and roads' transforms, asset paths, build settings. Turn it off for a file meant for other programs. |
| **Compact** | off | Writes the file without indents and line breaks: smaller, same content. |
| **Open Folder After Export** | on | Shows the written file in the file explorer. |

The network itself is always written whole. **Content** adds only data a reader can work out again:

| Content | Adds |
|---|---|
| **Minimal (network only)** | Nothing: the smallest file. |
| **Standard (table of contents)** | Each road's length and bounding box, the counts of objects. |
| **Topology** | Also lane directions, which lane leads to which, the junctions on each road. For routing, traffic, simulators. |
| **Full (topology and geometry)** | Also the sampled geometry: reference lines, lane edges, centres, widths. For tools without spline math. |
| **Custom** | The blocks you tick in the list that appears. |

## Import

1. Click **I/O → Import → MRN**.
2. Choose a `.mrn` file in the **Import MR Network** dialog.

The file's actors are added to the level. Nothing already there is changed. Each new actor gets its name from the file as
its label and goes into an Outliner folder named after the file. The whole import is one undo step.

```{important}
An import is refused, and nothing is written, if the level already holds a road or an actor of the file. Importing the same
file twice is refused this way. The notification gives the reason.
```

If a label is already taken in the level, the new actor gets the next free one. The Output Log names both.

A file written without **Meta Road Bindings** loads with default assets and build settings.

## What a file holds

| Holds | Does not hold |
|---|---|
| MetaRoad actors | Meshes and baked assets: they are built again from the roads |
| Roads: their curve and their lanes along it | The assets themselves: only their paths, with **Meta Road Bindings** |
| Junctions, with their movement tables | Other actors of the level |
| Zones and attributes, and their types | |
| Detail splines, crosswalks, traffic controllers | |
| The data **Content** adds | |

Distances are in metres.

To read or write the format in your own tool, see the [MR Network specification](/spec/mrn/index.md). To import or
export from an Editor Utility Blueprint or Python, use the nodes **Import Mrn File** and **Export Mrn File**.

## See also

- [The Data Model](/concepts/DataModel.md)
- [OpenDRIVE](/integrations/OpenDrive.md)
- [FBX Export](/baking/FbxExport.md)
