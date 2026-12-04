# The Meta Road Editor Mode

```{note}
Open the level editor's mode list and choose **Meta Road**. The mode panel opens on the left with the **Create**
palette.
```

Every MetaRoad tool lives in this mode. The order to use them in: [The MetaRoad Workflow](/concepts/Workflow.md).

## What you see

```{figure} /img/editor/editor-mode-window.png
:alt: The Meta Road mode open on a small T-junction, with the mode panel on the left and the viewport on the right, six numbered callouts

The Meta Road mode on a T-junction, a road end selected.
```

1. The mode panel.
2. The palettes: **Create**, **Edit**, **I/O**, **Misc**.
3. The tiles of the open palette.
4. **Schematic** / **Preview**: which view the viewport shows.
5. The **Selection** panel: the numbers of what you selected, such as a point, a lane or a key. With an actor that is
   not a MetaRoad actor selected, it offers **Convert to MetaRoad Actor**.
6. The viewport hint: a key you can hold here and what it does.

## The palettes

A palette is a row of tiles of one kind. Click a tile to start its tool or edit mode; its options appear below the
palettes.

### Create

| Tile | What it does |
|---|---|
| [**Spline**](/create-tools/DrawSplineTool.md) | Draws a new road. |
| [**Roundabout**](/create-tools/RoundaboutTool.md) {{pro}} | Draws a ring road. |
| [**Junction**](/create-tools/JunctionTool.md) | Builds a junction over the roads you pick. |
| [**Crosswalk**](/create-tools/DrawCrosswalkTool.md) {{pro}} | Draws a striped crossing. |
| [**Mark**](/create-tools/MarkSplineTool.md) {{pro}} | Draws a painted line or shape. |
| [**Sidewalk**](/create-tools/SidewalkSplineTool.md) {{pro}} | Draws a closed island of sidewalk. |
| [**Bake**](/baking/BakeStaticMesh.md) | Saves the road meshes as assets and actors. |

**Crosswalk**, **Mark** and **Sidewalk** draw on the selected road actor. They are gray until one MetaRoad actor with a
road is selected; hover the tile to read why.

### Edit

| Tile | What it does |
|---|---|
| [**Spline**](/editing/SplineMode.md) | The road's points and tangents; drag a road end to join it to another road. |
| [**Section**](/editing/SectionMode.md) | Lanes and sections. |
| [**Offset**](/editing/OffsetMode.md) | Shifts all lanes sideways off the reference line. |
| [**Width**](/editing/WidthMode.md) | Lane width keys. |
| [**Junction**](/editing/JunctionMode.md) | The junctions of the selected road actor. |
| [**Attribute**](/editing/AttributeMode.md) | Lane attribute keys; pick the attribute in the panel's tree. |
| [**Preset**](/editing/PresetMode.md) | Build settings tried on the live preview; **Apply** writes them to the selected actors. |

### I/O

| Tile | What it does |
|---|---|
| [**Import → MRN**](/io/MRN.md) | Loads a `.mrn` file into the level, as one undo step. |
| [**Import → OSM**](/integrations/OpenStreetMap.md) {{pro}} {{experimental}} | Imports roads and junctions from OpenStreetMap. |
| [**Import → XODR**](/integrations/OpenDrive.md) {{pro}} | Imports the roads of an OpenDRIVE `.xodr` file. |
| [**Export → MRN**](/io/MRN.md) | Writes roads and junctions to a `.mrn` file. |
| [**Export → FBX**](/baking/FbxExport.md) | Writes road meshes to `.fbx` files. |
| [**Export → XODR**](/integrations/OpenDrive.md) {{pro}} | Writes the level's MetaRoad roads to an `.xodr` file. |

### Misc

[**Visibility**](/misc/Visibility.md): what the editor draws, such as map tiles, roads outside the mode and debug lines.

## Tools and edit modes

A tool (the **Create** palette) ends with **Accept**, which writes what it shows, or **Cancel**, which writes nothing:
a bar at the bottom of the viewport holds both.

![The Accept and Cancel bar at the bottom of the viewport while the Junction tool runs](/img/editor/editor-mode-accept-cancel.png)

An edit mode (the **Edit** palette) stays on: the viewport shows one aspect of the selected roads, such as lanes or
width keys, and you edit it there.

## Schematic and Preview

| View | Shows |
|---|---|
| **Schematic** | The roads as colored lane bands with their direction arrows: the view you edit in. |
| **Preview** | The road mesh of the selected road actors, built live; no mesh asset is saved. |

![The T-junction in the Schematic view, its lanes drawn as colored bands](/img/editor/editor-mode-schematic.png)

![The same T-junction in the Preview view, the road mesh built](/img/editor/editor-mode-preview.png)

With one road of an actor selected, its other roads are dimmed to a dark checker until the selection changes: this is
not a missing material.

The preview rebuilds when the selection, a road of a previewed actor or its build settings change. **Preset** switches
the view to **Preview** by itself. The actors made by **Bake** are hidden while the mode is on.

In **Preview**, two icons stand right of the switch:

| Icon | What it does |
|---|---|
| Build status | A spinner while the preview builds, then success, warning or error. Click it to open the **Output Log**. |
| Rebuild | Tooltip "Rebuild the road-mesh preview from the current spline data and settings". While a build runs, it stops it. |

## The viewport

- **Context menu:** right-click a road in an edit mode for the commands of what is under the pointer.
- **Status line:** a colored line at the bottom left of the viewport. It says what your drag or click does, or why
  it is refused.
- **Drag hint:** a line at the bottom of the viewport while you
  [drag a road end](/junctions/ConnectByDragging.md#how-the-screen-answers).
- **Viewport notice:** a message at the top right about the whole level, with the button that fixes it: **Convert** for
  [roads not on MetaRoad actors](/concepts/ActorsAndGrouping.md#roads-on-other-actors), **Rebuild** for
  [out-of-date road actors](/concepts/RoadSnapshot.md#keeping-it-up-to-date).

The mode needs a realtime viewport. If it is off, the panel says so: turn it on in the viewport's options or with
{kbd}`Ctrl+R`.

## Keys

The mode and its tiles have no shortcuts. These keys work in more than one place:

| Key | What it does |
|---|---|
| {kbd}`Esc` | Clears the selection in the **Spline** and **Junction** edit modes; in the **Junction** tool, the nodes you clicked. It does not cancel a tool. |
| {kbd}`Space`, held | Dragging a road end, or drawing with **Spline**: lands the end on another road's side. In **Spline** mode with a road selected: shows the lanes you can draw a new road from. Dragging a width key: changes only that lane. |
| Mouse wheel | Dragging a road end with {kbd}`Space` held: changes the [corners](/junctions/ConnectByDragging.md#corners-by-the-mouse-wheel) of the junction it makes. |

{kbd}`Space` is the default of **Link Body Target Key** in **Project Settings → Plugins → MetaRoad Editor**.

## See also

- [The MetaRoad Workflow](/concepts/Workflow.md)
- [Connect Roads by Dragging](/junctions/ConnectByDragging.md)
- [The Road Snapshot](/concepts/RoadSnapshot.md)
- [Visibility](/misc/Visibility.md)
- [Performance](/misc/Performance.md)
