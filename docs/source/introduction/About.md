# About MetaRoad

**MetaRoad** is an Unreal Engine plugin for building road networks in the editor: roads with lanes, the junctions
between them, and the meshes they make. It also keeps the network as data -- lanes, junctions and the movements
through them -- for traffic, navigation, export and games.

![A built interchange in the Preview view, seen at three-quarter angle](/img/intro/about-interchange.png)

## What you can make

- **Roads** with any lanes, sections and widths: [draw](/create-tools/DrawSplineTool.md) them point by point, then
  [edit](/editing/SplineMode.md) them in the **Meta Road** mode with a live preview.
- **Junctions**: [connect roads by dragging](/junctions/ConnectByDragging.md) one onto another, or build one with the
  [Junction tool](/create-tools/JunctionTool.md). Where roads already meet, as at an interchange,
  [Find Junctions and Assemble](/junctions/FindAndAssemble.md) make junctions of them.
- **Roundabouts** {{pro}} with the [Roundabout tool](/create-tools/RoundaboutTool.md).
- **Surface details** {{pro}}: [marks, sidewalk islands and crosswalks](/concepts/DetailSplines.md) on top of the roads.
- **Props and data along lanes**: [attributes](/editing/AttributeMode.md) place meshes, signals and data, and
  [Traffic Controller](/traffic/TrafficController.md) runs traffic lights.
- **Meshes**: [bake](/baking/BakeStaticMesh.md) the network into static meshes, or
  [export it to FBX](/baking/FbxExport.md).
- **Files**: [MR Network (.mrn)](/io/MRN.md) in and out; [OpenStreetMap](/integrations/OpenStreetMap.md) {{pro}}
  {{experimental}} and [OpenDRIVE](/integrations/OpenDrive.md) {{pro}} import, OpenDRIVE export.
- **Engine links** {{pro}}: [Landscape](/integrations/Landscape.md), [PCG](/integrations/PCG.md),
  [Zone Graph](/integrations/ZoneGraph.md), [AI agents over MCP](/integrations/AiAgents.md),
  [Eyes](/integrations/Eyes.md).
- **Roads in a running game**: [Blueprint nodes](/runtime/NetworkBlueprint.md) add roads and build junctions;
  [runtime build](/baking/RuntimeBuild.md) makes their meshes.

What is in Free and what needs Pro: [Pro vs Free](/introduction/ProVsFree.md).

## Who it is for

Level designers and technical artists who build cities and road scenes, for games, cinematics, digital twins and
driving simulation.

## Good to know

Baked roads are plain static meshes in a plain actor: they work without the plugin. A game needs the plugin only to
read road data or build roads while it runs.

## See also

- [Installation](/introduction/Installation.md)
- [Quick Start: Your First Road](/getting-started/QuickStart.md)
- [The MetaRoad Workflow](/concepts/Workflow.md)
