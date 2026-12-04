---
orphan: true
---

<!-- Fab.com store description for MetaRoad. This is a copy-paste marketing page, not part of the docs site.
     The `orphan: true` front matter above only keeps the Sphinx build warning-free — skip those 3 lines when
     pasting into Fab. "Technical Details" at the end is a separate Fab field, not part of the description. -->

# MetaRoad — Procedural Road Network & HD-Map Editor

**Draw, edit, preview, bake.** Author complete road networks inside Unreal Engine and get game-ready meshes plus a
logical road graph.

MetaRoad turns Unreal Engine into a procedural road-network and HD-map editor. You draw roads as splines in a
dedicated editor mode, preview the result live, and bake real StaticMesh geometry — drive surface, sidewalks, curbs,
markings, guardrails, bridges — together with a lane graph for traffic and AI. The finished network can drive PCG
*(Pro)*: scatter props and foliage along the road, or keep them off it.

**Built for:** city digital twins · ADAS / autonomous-driving validation · games & cinematics · archviz.

## Key Features

**Interactive authoring**
- Draw roads as splines and connect them into networks, in one Meta Road editor mode.
- Live, non-destructive preview: the road stays editable data until you bake.
- Split roads and sections anywhere; add, delete or reverse lanes from the viewport.
- **Junctions, free since 4.0:** the Junction tool, a Junction editing mode, drag-to-connect T-junctions and slip roads, and crossing roads cut into a junction. The interiors are built for you.
- One-click Roundabouts and Crosswalks, plus Mark and Sidewalk splines that snap to the road's own geometry. *(Pro)*

**Rich road model**
- Any number of lanes with asymmetric sections and per-lane types: driving, sidewalk, bicycle, bus, parking, tram, shoulder, custom.
- Per-lane offset and width curves, lane directions, and junctions that say which lane drives into which, with stop, yield and signal controls.
- Closed-loop splines to fill areas: plazas, parking lots, junction interiors.

**Attributes — the extension engine**
- Sample data and geometry along any lane: speed limits and metadata, road markings, guardrails and fences, lamp posts and props, road zones (a lane's surface changes part-way along), cross-section profiles (gutters).
- Sidewalk ramps / curb cuts and surface polygons: stop lines, hatching, any stamped shape. *(Pro)*
- Traffic lights: a Signal attribute and a Traffic Controller component with named phases and a runtime clock that plays in PIE and packaged builds.
- Generate meshes, components or actors along lanes; loft 2D cross-sections into bridges, tunnels and retaining walls *(Pro)*.
- Add your own attribute types in Blueprint or C++; they appear automatically, with no changes to the plugin.

**Baking & export**
- Bake to StaticMesh + SplineMesh + decals with per-lane-type materials, multi-channel UVs (UV0 / UV1 / UV2) and vertex colors for seamless blending at junctions.
- Control the mesh resolution with a target edge length; drape the result onto the landscape.
- Configurable output location, per-user folders, automatic cleanup of previous bakes.
- FBX export.

**Reusable content & API**
- Road, Curb, Mark and Attribute Profiles, Polygon Profiles *(Pro)*, Build Presets, and ready-made samples.
- C++ and Blueprint APIs: add lane types, attributes, generators and importers / exporters; build and edit roads and junctions in a running game.

**Populate the world with PCG** *(Pro)*
- MetaRoad hands PCG the whole network: every lane, the paved outline, the built surface, crosswalks, islands and the markers you placed along the road.
- Every scattered point knows its lane, its surface type, its distance to the curb, the traffic direction and the slope, and sits on the real baked surface. "Street lights every 25 m, half a meter inside the sidewalk, facing traffic" is a graph, not an afternoon of hand placement.
- Use the road outline as a mask and grass, trees and debris stop at the curb, however complex the junction. Edit a road and the scatter regenerates with it.

**Integrations**
- ZoneGraph AI-navigation data generation. *(Pro)*
- Landscape deformation: carve and paint the landscape to follow your roads. *(Pro)*
- OpenStreetMap import *(Experimental)*: a real area's roads and junctions, from an .osm / .osm.pbf file or an Overpass query. *(Pro)*
- **MR Network (.mrn)**: the whole network — roads, lanes, junctions, attributes — as one open, readable JSON file, out of the level and back in, in Free too. The specification and schema ship with the plugin, so your own tools and pipelines can read and write it.
- OpenDRIVE import and export: .xodr road networks (CARLA, esmini, SUMO and others) into the level and back. *(Pro)*
- AI agents over MCP *(Experimental)*: Claude Code, Cursor, VS Code or Codex build and check the network in the open editor through MetaRoad's own operations, each edit one undo step, and read top-view pictures in which every pixel names its road and lane. The server runs inside the editor, on your machine only. *(Pro)*
- Real-world map tiles (OpenStreetMap, or a tile server of your own) for georeferenced building.
- Compatible with the City Sample pack.

## Free vs Pro

Core road authoring, junctions and baking are **FREE**. **Pro** adds the Roundabout, Crosswalk and detail-spline
tools, the advanced attributes, PCG and the integrations. [Full comparison](https://unrealdrive.readthedocs.io/en/latest/introduction/ProVsFree.html).

## Good to know

Baked content is plain StaticMesh assets and works **without the plugin**. MetaRoad is only required at runtime if you
use the road graph in-game (for example, to drive traffic).

The default materials that ship with the plugin are a lightweight pack. The videos and screenshots use the
[CitySample Pack](https://www.fab.com/listings/fac286e8-31ff-4edc-bfc0-ae5a21ad5cd7), a separate free download.

## Links

- 📖 [Documentation](https://unrealdrive.readthedocs.io/en/latest/)
- [Comparison of Free and Pro versions](https://unrealdrive.readthedocs.io/en/latest/introduction/ProVsFree.html)
- [Trailer](https://www.youtube.com/watch?v=qJNjFzKAm98)
- [YouTube channel](https://www.youtube.com/@UnrealDrivePlugin)
- [Discord](https://discord.gg/eMt8rMZTes)
- [MetaRoad Pro](https://www.fab.com/listings/5233a377-842b-4493-aca7-79d3c1d94133)
- [CitySample Pack](https://www.fab.com/listings/fac286e8-31ff-4edc-bfc0-ae5a21ad5cd7)
- [Tutorials by Caio França](https://www.youtube.com/playlist?list=PL-4FTX0F9viQEvwYlbDWE0VJB1n20W4Gc)
- ✉️ Support: [ivzhuk7@gmail.com](mailto:ivzhuk7@gmail.com)

## Quick start

- [Plugin setup](https://unrealdrive.readthedocs.io/en/latest/introduction/Installation.html)
- [Drawing a new road or junction](https://unrealdrive.readthedocs.io/en/latest/create-tools/DrawSplineTool.html)
- [Building the mesh](https://unrealdrive.readthedocs.io/en/latest/baking/BakeStaticMesh.html)

## Dependencies

Default Unreal Engine plugins, enabled with MetaRoad:
- GeometryProcessing
- MeshModelingToolset
- ModelingToolsEditorMode
- ZoneGraph
- EngineAssetDefinitions
- PCG *(Pro)*
- PCGGeometryScriptInterop *(Pro)*
- PythonScriptPlugin *(Pro, editor only)*

---

## Technical Details (Fab fields)

<!-- Fab's limit is 1900 characters COUNTED WITH THE HTML of its editor: every bullet, bold, italic or code span adds
     9-17. Keep this block plain: no bold, italic or backticks, bullets only in Features. -->

Features:
- Spline road-network editor, live preview; junctions built for you: Junction tool, drag-to-connect, crossing roads (free since 4.0)
- Multi-lane model: asymmetric sections, lane types, offset/width curves, lane-to-lane junctions, closed-loop fills
- Lane attributes: speed, markings, zones, cross-section profiles, traffic signals, guardrails/props; extensible in Blueprint/C++
- Roundabouts, crosswalks, Mark/Sidewalk splines, surface polygons, curb cuts, lofted bridges, landscape deformation (Pro)
- Bake to StaticMesh/SplineMesh + decals, multi-channel UVs, vertex colors; FBX export
- PCG: scatter along lanes or the baked surface, mask off the asphalt, road data per point (Pro)
- MR Network (.mrn) JSON import/export; OpenStreetMap import (Experimental), OpenDRIVE, ZoneGraph, MCP server for AI agents (Experimental) (Pro)
- C++/Blueprint API to build roads and junctions in-game

Code Modules:
- Runtime: MetaRoad, MetaRoadMeshBuild, MetaRoadFormat, MetaRoadPCG (Pro)
- Editor: MetaRoadEditor, MetaRoadEyes (Pro), MetaRoadOSM (Pro), MetaRoadOpenDrive (Pro), MetaRoadMCP (Pro)

Number of C++ Classes: 1654 (Pro; 1196 in Free)

Number of Blueprints: 20 (Pro; 17 in Free)

Supported Engine Versions: 5.6, 5.7, 5.8

Network Replicated: No

Supported Development Platforms: Win64, Linux, macOS

Supported Target Build Platforms: All

Documentation: https://unrealdrive.readthedocs.io/en/latest/

Example Project / Important: Baked meshes are plain StaticMesh, no plugin needed at runtime
