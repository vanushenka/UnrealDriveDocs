# The MetaRoad Workflow

You build a road network in five steps, all inside the **Meta Road** mode. Each step has its own tiles. You can go back to
any step.

![Five steps in a row: draw or import, connect, shape the lanes, add details, then build, bake and export, each with its tiles](/img/concepts/workflow-five-steps.svg)

## The steps

The mode panel holds four palettes: **Create**, **Edit**, **I/O** and **Misc**. The table names the tiles of each step.

| Step | What you do | Tiles | Page |
|---|---|---|---|
| 1. Draw or import | Draw roads point by point, or a ring road; move their points later. Or bring a whole network in from a file. | **Create → Spline**, **Create → Roundabout** {{pro}}; **Edit → Spline** (move points); **I/O → Import**: **OSM** {{pro}}, **XODR** {{pro}}, **MRN** | [Draw Spline Tool](/create-tools/DrawSplineTool.md), [Spline Mode](/editing/SplineMode.md), [OpenStreetMap Import](/integrations/OpenStreetMap.md), [OpenDRIVE Import and Export](/integrations/OpenDrive.md), [MR Network (MRN)](/io/MRN.md) |
| 2. Connect | Drag a road end onto another road's end. Hold {kbd}`Space` to drop it onto a road's side: a slip road, a T-junction or a crossing. Or click the road ends of a junction. | **Edit → Spline** (drag a road end); **Create → Junction** (build one); **Edit → Junction** (edit one) | [Connect Roads by Dragging](/junctions/ConnectByDragging.md), [Junction Tool](/create-tools/JunctionTool.md), [Edit a Junction](/editing/JunctionMode.md) |
| 3. Shape the lanes | Add lanes and sections, shift the lanes sideways, set each lane's width. | **Edit → Section**, **Offset**, **Width** | [Section Mode](/editing/SectionMode.md), [Offset Mode](/editing/OffsetMode.md), [Width Mode](/editing/WidthMode.md) |
| 4. Add details | Draw marks, sidewalk islands and crosswalks on the road. Put attributes on lanes: marks, props, speed limits. | **Create → Mark**, **Sidewalk**, **Crosswalk**, all {{pro}}; **Edit → Attribute** | [Detail Splines](/concepts/DetailSplines.md), [Attributes](/concepts/Attributes.md) |
| 5. Build, bake, export | Check the road in **Preview**. Try build settings, then save the meshes as assets or write a file. | **Edit → Preset**; **Create → Bake**; **I/O → Export**: **FBX**, **MRN**, **XODR** {{pro}} | [Bake](/baking/BakeStaticMesh.md), [FBX Export](/baking/FbxExport.md), [Preset Mode](/editing/PresetMode.md) |

An import brings roads and junctions, so it covers steps 1 and 2.

Roads count only on a MetaRoad actor; the tools make one for you. A road on any other actor is not joined and not
built. Which roads share an actor and a mesh: [Actors and Grouping](/concepts/ActorsAndGrouping.md).

The **Misc** palette holds **Visibility**: what the editor draws, such as map tiles and hidden roads.

## Schematic and Preview

**Schematic** draws each lane as a colored band with its direction arrows; you edit there. **Preview** shows the built mesh and writes no assets; **Bake**
does. More: [Schematic and Preview](/editor-mode/MetaRoadEditorMode.md#schematic-and-preview).

![A T-junction in the Schematic view, seen from above: its lanes drawn as colored bands](/img/concepts/workflow-schematic.png)

![The same T-junction in the Preview view: the built road surface with its markings](/img/concepts/workflow-preview.png)

Every build also stores the built road as data, the [Road Snapshot](/concepts/RoadSnapshot.md), for PCG, ZoneGraph and
games.

## In a game

A packaged game gets the baked meshes and each road's snapshot. You can also make and build roads while the game runs:
see [Runtime Build](/baking/RuntimeBuild.md).

## Where to start

- [Create a Road](/getting-started/QuickStart.md): draw a road, give it lanes, preview it.
- [Connect Roads](/getting-started/QuickStartConnect.md): drag a road end onto another road to make a junction.
- [Edit a Junction](/getting-started/QuickStartJunction.md): change a junction's arrows, shape and corners.

## See also

- [The Data Model](/concepts/DataModel.md): what a road, a junction and an actor hold.
- [Actors and Grouping](/concepts/ActorsAndGrouping.md): which roads bake into one mesh.
- [The Meta Road Editor Mode](/editor-mode/MetaRoadEditorMode.md): the mode panel, its palettes and keys.
