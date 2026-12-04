# The Meta Road Editor Mode

```{note}
Open the level editor's mode list and choose **Meta Road**. The mode panel opens on the left with the **Create**
palette. The mode has no keyboard shortcut of its own.
```

Every MetaRoad tool lives in this mode: drawing roads, editing them, building junctions, previewing, baking, import and
export.

## What you see

```{figure} /img/editor/editor-mode-window.png
:alt: The Meta Road mode open on a small T-junction, with the mode panel on the left and the viewport on the right, six numbered callouts

The Meta Road mode on a T-junction, a road end being dragged.
```

1. The mode panel.
2. The palettes: **Create**, **Edit**, **I/O**, **Misc**.
3. The tiles of the open palette.
4. **Schematic** / **Preview**: which view the viewport shows.
5. The **Selection** panel: the numbers of what you selected.
6. The drag hint: what releasing the mouse here will do.

## The palettes

A palette is a row of tiles of one kind. Click a tile to start its tool or edit mode; its options appear below the
palettes.

### Create

| Tile | What it does | Page |
|---|---|---|
| **Spline** | Draws a new road. | [Draw Spline Tool](/create-tools/DrawSplineTool.md) |
| **Roundabout** {{pro}} | Draws a ring road. | [Roundabout Tool](/create-tools/RoundaboutTool.md) |
| **Junction** | Builds a junction over the roads you pick. | [Junction Tool](/create-tools/JunctionTool.md) |
| **Crosswalk** {{pro}} | Draws a striped crossing on the selected road actor. | [Crosswalk Tool](/create-tools/DrawCrosswalkTool.md) |
| **Mark** {{pro}} | Draws a painted line or shape on the selected road actor. | [Mark Spline Tool](/create-tools/MarkSplineTool.md) |
| **Sidewalk** {{pro}} | Draws a closed island of sidewalk on the selected road actor. | [Sidewalk Spline Tool](/create-tools/SidewalkSplineTool.md) |
| **Bake** | Saves the road meshes as assets and actors: **Bake Selected**, **Bake All**, **Clear Selected**, **Clear All**. | [Bake](/baking/BakeStaticMesh.md) |

**Crosswalk**, **Mark** and **Sidewalk** are grey until one MetaRoad actor with a road is selected; hover the tile to
read why.

### Edit

| Tile | What it does | Page |
|---|---|---|
| **Spline** | Edits the road's points and tangents; drag a road end to join it to another road. | [Spline Mode](/editing/SplineMode.md) |
| **Section** | Edits lanes and sections. | [Section Mode](/editing/SectionMode.md) |
| **Offset** | Moves the road's centre line sideways along the road. | [Offset Mode](/editing/OffsetMode.md) |
| **Width** | Edits lane width keys. | [Width Mode](/editing/WidthMode.md) |
| **Junction** | Shows and edits the junctions of the selected road actor. | [Edit a Junction](/editing/JunctionMode.md) |
| **Attribute** | Edits lane attribute keys; pick the attribute in the tree in the panel. | [Attribute Mode](/editing/AttributeMode.md) |
| **Preset** | Tries build settings on the live preview, then **Apply** writes them to the selected road actors. | [Preset Mode](/editing/PresetMode.md) |

### I/O

Two groups, **Import** above **Export**.

| Tile | What it does | Page |
|---|---|---|
| **Import → MRN** | Loads a `.mrn` file into the level, as one undo step. | [MR Network](/io/MRN.md) |
| **Import → OSM** {{pro}} {{experimental}} | Imports roads and junctions from OpenStreetMap. | [OpenStreetMap](/integrations/OpenStreetMap.md) |
| **Import → XODR** {{pro}} | Imports the roads of an OpenDRIVE `.xodr` file. | [OpenDRIVE](/integrations/OpenDrive.md) |
| **Export → MRN** | Writes roads and junctions to a `.mrn` file. | [MR Network](/io/MRN.md) |
| **Export → FBX** | Writes road meshes to `.fbx` files. | [FBX Export](/baking/FbxExport.md) |
| **Export → XODR** {{pro}} | Writes every MetaRoad road of the level to an `.xodr` file. | [OpenDRIVE](/integrations/OpenDrive.md) |

### Misc

| Tile | What it does | Page |
|---|---|---|
| **Visibility** | What the editor draws: map tiles, roads outside the mode, debug lines. | [Visibility](/misc/Visibility.md) |

## Tools and edit modes

A tool (the **Create** palette) is started, worked with, then finished with **Accept**, which writes what it shows, or
**Cancel**, which writes nothing. Both are on a bar at the bottom of the viewport while the tool runs.

![The Accept and Cancel bar at the bottom of the viewport while the Junction tool runs](/img/editor/editor-mode-accept-cancel.png)

An edit mode (the **Edit** palette) stays on: the viewport shows one side of the
selected roads, such as lanes or width keys, and you edit it in place.

## Schematic and Preview

| View | Shows |
|---|---|
| **Schematic** | The roads as lanes drawn in lines: the view you edit in. |
| **Preview** | The road mesh of the selected road actors, built live; no mesh asset is saved. |

![The T-junction in the Schematic view, lanes drawn as lines](/img/editor/editor-mode-schematic.png)

![The same T-junction in the Preview view, the road mesh built](/img/editor/editor-mode-preview.png)

The preview rebuilds when the selection changes, when a road of a previewed actor is edited, and when its build settings
change. **Preset** switches the view to **Preview** by itself.

In **Preview**, two icons stand right of the switch:

- The build status: a spinner while the preview builds, then success, warning or error. Click it to open the
  **Output Log**.
- The rebuild button, tooltip "Rebuild the road-mesh preview from the current spline data and settings". While a build
  runs it turns into a stop button that cancels it.

While the mode is on, the actors made by **Bake** are hidden; they show again when you leave the mode.

## The Selection panel

The **Selection** panel, below the palettes, shows the numbers of what the edit mode has selected: a point, a section,
a lane, a key. With nothing selected it reads "Select a road spline to edit."; with an actor that is not a MetaRoad
actor it offers **Convert to MetaRoad Actor**.

## The viewport

- **Context menu:** right-click a road in an edit mode for the commands of what is under the pointer.
- **Drag hint:** a line at the bottom of the viewport while you drag a road end, such as "Hold to join into another
  road: slip road, T-junction or crossing".
- **Viewport notice:** a message at the top right about the whole level, with the button that fixes it.
  "N roads not on MetaRoad actors -- not joined, not built" comes with **Convert**; "N road actors are out of date and
  need to be rebuilt" comes with **Rebuild**.

The mode needs a realtime viewport. If it is off, the panel says so: turn it on in the viewport's options or with
{kbd}`Ctrl+R`.

## Keys

The tiles have no shortcuts. These keys work in more than one place of the mode:

| Key | Where | What it does |
|---|---|---|
| {kbd}`Esc` | **Spline** and **Junction** edit modes; **Junction** tool | Clears the selection; in the tool, the nodes you clicked. It does not cancel a tool: **Cancel** does. |
| {kbd}`Space`, held | Dragging a road end in the **Spline** edit mode; drawing with **Spline** | Lands the end on another road's side: a slip road, a T or a crossing. |
| {kbd}`Space`, held | **Spline** edit mode, a road selected | Shows the lanes you can draw a new road from. |
| {kbd}`Space`, held | **Width** edit mode, dragging a width key | Keeps the edit on that lane: the lanes that would follow it do not. |
| Mouse wheel | Dragging a road end with {kbd}`Space` held | Changes the corner radius of the junction it makes. |

{kbd}`Space` is the default of **Link Body Target Key** in **Project Settings → Plugins → MetaRoad Editor**.

## See also

- [The MetaRoad Workflow](/concepts/Workflow.md)
- [Connect Roads by Dragging](/junctions/ConnectByDragging.md)
- [The Road Snapshot](/concepts/RoadSnapshot.md)
- [Visibility](/misc/Visibility.md)
- [Performance](/misc/Performance.md)
