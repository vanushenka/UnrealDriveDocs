# About MetaRoad

**MetaRoad** turns Unreal Engine into a procedural road-network and **HD-map** editor. You author roads
interactively — draw, edit, preview, bake — and get real, game-ready meshes plus a logical road graph.

**Built for:** digital twins of cities · ADAS / autonomous-driving validation · games & cinematics.

## What it does

- **Author roads interactively** — draw splines, roundabouts *(Pro)*, intersections, exits/entrances, and interchanges; edit
  lanes, sections, offsets, and widths in a dedicated editor mode with a live mesh preview.
- **Rich lane model** — any number of lanes with asymmetric sections and per-lane types: driving, sidewalk, bicycle,
  bus, parking, tram, and more.
- **Road markings** — configurable lane markings, stop lines *(Pro)*, arrows, chevron guide-islands *(Pro)* and pedestrian crossings *(Pro)*.
- **Attributes** — data and geometry sampled along lanes: speed limits and metadata, guardrails/barriers/fences, lamp
  posts, landscape deformation *(Pro)*, sidewalk ramps *(Pro)* and fully custom types. Attributes are the plugin's main extension
  point — no core changes needed.
- **Bake to meshes** — generate static/spline meshes (drive surface, sidewalks, curbs, marks, decals) with materials,
  multi-channel UVs, and vertex colors. Export to **FBX** for any pipeline.
- **Logical road graph** — connections and junctions for traffic, pathfinding, and **ZoneGraph** *(Pro)* AI navigation.
- **Landscape integration** — deform the Unreal landscape to follow the roads *(Pro)*.
- **Road data** — every build stores the [built road as data](/concepts/RoadSnapshot.md) for ZoneGraph *(Pro)*, PCG *(Pro)*
  and Blueprint queries; roads can also be [spawned and built at runtime](/baking/RuntimeBuild.md).
- **Extensible** — C++ and Blueprint APIs to add lane types, custom attributes, generators, and importers/exporters.

## Free vs Pro

Core authoring, junctions (the Junction tool too) and baking are in the Free version; the Roundabout, Crosswalk,
Mark and Sidewalk tools, ZoneGraph, PCG, Landscape support, the OpenStreetMap and OpenDRIVE imports, the eyes, the MCP server for AI agents and several
attributes are Pro — see [Pro vs Free](/introduction/ProVsFree.md).

## Good to know

Baked content is plain `StaticMesh` assets and works **without** the plugin. The plugin is only required at runtime if
you use the road **data** in-game — the road graph for traffic, the PCG nodes, Blueprint road queries — or build
roads at runtime.

## See also

- [Installation](/introduction/Installation.md) → [Quick Start](/getting-started/QuickStart.md) →
  [The MetaRoad Workflow](/concepts/Workflow.md).
