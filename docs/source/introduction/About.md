# About MetaRoad

**MetaRoad** is an Unreal Engine plugin for building road networks in the editor: roads with lanes, the junctions
between them, and the meshes they make. It also keeps the network as data (lanes, junctions, where traffic may go)
for traffic, navigation, export and games.

![A small road network in the Preview view: a crossing of an avenue and a street with crosswalks and turn arrows, a T-junction further along the avenue and a roundabout with a lawn island](/img/intro/about-interchange.png)

## What you can make

- **Roads** with any lanes and widths, changing along the road: [draw](/create-tools/DrawSplineTool.md) them point by point, then
  [edit](/editing/SplineMode.md) them in the **Meta Road** mode with a live preview.
- **Junctions**: [connect roads by dragging](/junctions/ConnectByDragging.md) one onto another, or build one with the
  [Junction tool](/create-tools/JunctionTool.md). Where roads already meet in a level,
  [Find Junctions and Assemble](/junctions/FindAndAssemble.md) make junctions of them.
- **Roundabouts** {{pro}} with the [Roundabout tool](/create-tools/RoundaboutTool.md).
- **Surface details** {{pro}}: [marks, sidewalk islands and crosswalks](/concepts/DetailSplines.md) on top of the roads.
- **Props and data along lanes**: [attributes](/editing/AttributeMode.md) put meshes, signals and data on lanes, and
  [Traffic Controller](/traffic/TrafficController.md) runs traffic lights.
- **Meshes**: [bake](/baking/BakeStaticMesh.md) the network into static meshes, or
  [export it to FBX](/baking/FbxExport.md).
- **Files**: [MR Network (.mrn)](/io/MRN.md) in and out; [OpenStreetMap](/integrations/OpenStreetMap.md) {{pro}}
  {{experimental}} and [OpenDRIVE](/integrations/OpenDrive.md) {{pro}} import, OpenDRIVE export.
- **Engine links** {{pro}}: [Landscape](/integrations/Landscape.md), [PCG](/integrations/PCG.md),
  [Zone Graph](/integrations/ZoneGraph.md), [AI agents over MCP](/integrations/AiAgents.md) {{experimental}},
  [Eyes](/integrations/Eyes.md).
- **Roads in a running game**: [Blueprint nodes](/runtime/NetworkBlueprint.md) add roads and build junctions;
  [runtime build](/baking/RuntimeBuild.md) makes their meshes.

What is in Free and what needs Pro: [Pro vs Free](/introduction/ProVsFree.md).

## Who it is for

Level designers and technical artists who build cities and road scenes, for games, cinematics, digital twins and
driving simulation.

## Good to know

Baked roads work without the plugin: [What it runs on](/introduction/Installation.md#what-it-runs-on).

## See also

- [Installation](/introduction/Installation.md)
- [Quick Start: Your First Road](/getting-started/QuickStart.md)
- [The MetaRoad Workflow](/concepts/Workflow.md)
