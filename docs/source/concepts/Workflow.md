# The MetaRoad Workflow

You build a road network in five steps, all inside the **Meta Road** mode. Each step has its own tiles, and you can go
back to any step at any time.

![Five steps in a row: draw or import, connect, shape the lanes, add details, then build, bake and export, each with its tiles](/img/concepts/workflow-five-steps.svg)

## The steps

The mode panel holds four palettes: **Create**, **Edit**, **I/O** and **Misc**. The table names the tiles of each step.

| Step | What you do | Tiles | Page |
|---|---|---|---|
| 1. Draw or import | Draw roads point by point, or a ring road. Or bring a whole network in from a file. | **Create → Spline**, **Create → Roundabout** {{pro}}; **I/O → Import**: **OSM** {{pro}}, **XODR** {{pro}}, **MRN** | [Draw Spline](/create-tools/DrawSplineTool.md), [OpenStreetMap](/integrations/OpenStreetMap.md), [OpenDRIVE](/integrations/OpenDrive.md), [MR Network](/io/MRN.md) |
| 2. Connect | Drag a road end onto another road's end. Hold {kbd}`Space` to drop it onto a road's side: a slip road, a T-junction or a crossing. Or click the road ends of a junction. | **Edit → Spline**; **Create → Junction**; **Edit → Junction** to edit it | [Connect Roads by Dragging](/junctions/ConnectByDragging.md), [Junction tool](/create-tools/JunctionTool.md), [Junction mode](/editing/JunctionMode.md) |
| 3. Shape the lanes | Add lanes and sections, shift the lanes sideways, set each lane's width. | **Edit → Section**, **Offset**, **Width** | [Section](/editing/SectionMode.md), [Offset](/editing/OffsetMode.md), [Width](/editing/WidthMode.md) |
| 4. Add details | Draw marks, sidewalk islands and crosswalks on the road. Put attributes on lanes: marks, props, speed limits. | **Create → Mark**, **Sidewalk**, **Crosswalk**, all {{pro}}; **Edit → Attribute** | [Detail splines](/concepts/DetailSplines.md), [Attributes](/concepts/Attributes.md) |
| 5. Build, bake, export | Check the road in **Preview**. Try build settings, then save the meshes as assets or write a file. | **Edit → Preset**; **Create → Bake**; **I/O → Export**: **FBX**, **MRN**, **XODR** {{pro}} | [Bake](/baking/BakeStaticMesh.md), [FBX Export](/baking/FbxExport.md), [Preset mode](/editing/PresetMode.md) |

Importing is another way to do step 1: an import brings roads and junctions, so steps 1 and 2 are done at once.

The **Misc** palette holds **Visibility**: what the editor draws, such as map tiles and hidden roads.

## Schematic and Preview

Two buttons at the top of the mode panel switch the view. **Schematic** draws each road as lines: the reference line,
the lane edges, the junctions. You edit there. **Preview** shows the road mesh as the build makes it, and rebuilds it
as you edit. Preview writes no assets; **Bake** does.

![A T-junction in the Schematic view, seen from above: lanes drawn as lines](/img/concepts/workflow-schematic.png)

![The same T-junction in the Preview view: the built road surface with its markings](/img/concepts/workflow-preview.png)

Every build, the Preview included, also stores the built road as data on its actor: the
[Road Snapshot](/concepts/RoadSnapshot.md). PCG, ZoneGraph and a game read it, so they need no bake.

## In a game

A packaged game gets the baked meshes and each road's snapshot. You can also make and build roads while the game runs:
see [Building Roads at Runtime](/baking/RuntimeBuild.md).

## Where to start

- [Create a Road](/getting-started/QuickStart.md): draw a road, give it lanes, preview it.
- [Connect Roads](/getting-started/QuickStartConnect.md): drag a road end onto another road to make a junction.
- [Edit a Junction](/getting-started/QuickStartJunction.md): change a junction's arrows, shape and corners.

## See also

- [The Data Model](/concepts/DataModel.md): what a road, a junction and an actor hold.
- [Actors and Grouping](/concepts/ActorsAndGrouping.md): which roads bake into one mesh.
- [The Meta Road Editor Mode](/editor-mode/MetaRoadEditorMode.md): the mode panel, its palettes and keys.
