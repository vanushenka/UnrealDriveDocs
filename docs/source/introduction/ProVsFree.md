# Pro vs Free

MetaRoad ships in two editions. **Pro** has everything **Free** has, and the features in the right column.
Free and Pro are one plugin: install one, never both ([Installation](/introduction/Installation.md)).

| | Free and Pro | Pro adds |
|---|---|---|
| **Roads** | [Draw Spline](/create-tools/DrawSplineTool.md); the **Spline**, **Section**, **Offset**, **Width** edit modes | The [Roundabout](/create-tools/RoundaboutTool.md) tool |
| **Junctions** | [Connect roads by dragging](/junctions/ConnectByDragging.md), the [Junction tool](/create-tools/JunctionTool.md), the [Junction mode](/editing/JunctionMode.md), [Find Junctions and Assemble](/junctions/FindAndAssemble.md), the [Traffic Controller](/traffic/TrafficController.md) | -- |
| **Surface details** | -- | The [Mark](/create-tools/MarkSplineTool.md), [Sidewalk](/create-tools/SidewalkSplineTool.md) and [Crosswalk](/create-tools/DrawCrosswalkTool.md) tools, with their viewport editing and their meshes |
| **Attributes** | [Attribute mode](/editing/AttributeMode.md) and every attribute not named on the right | The [Curb Cut](/attributes/CurbCutAttribute.md), [Polygon](/attributes/PolygonAttribute.md), [Lofting](/attributes/LoftingAttribute.md) and [Landscape](/attributes/LandscapeAttribute.md) attributes |
| **Profiles and presets** | [Road, Curb, Mark and Attribute profiles](/profiles/Profiles.md); the **Preset** mode | The [Road Polygon Profile](/profiles/PolygonProfile.md) editor; the sample profiles in `Profiles/Arrows` and `Profiles/Lofting` |
| **Build and bake** | Live preview, [Bake](/baking/BakeStaticMesh.md), [Overlays](/baking/Overlays.md), [Decals](/baking/Decals.md), [Triangulation](/baking/Triangulation.md) | -- |
| **Import and export** | [MR Network (.mrn)](/io/MRN.md) import and export; [FBX](/baking/FbxExport.md) export; [Tile Map Window](/integrations/TileWindow.md) | [OpenStreetMap](/integrations/OpenStreetMap.md) import {{experimental}}; [OpenDRIVE](/integrations/OpenDrive.md) import and export |
| **Integrations** | -- | [Landscape](/integrations/Landscape.md), [PCG](/integrations/PCG.md) and its sample gallery, [Zone Graph](/integrations/ZoneGraph.md); [AI agents over MCP](/integrations/AiAgents.md) {{experimental}}, [Eyes](/integrations/Eyes.md) |
| **Runtime and API** | [Road Snapshot](/concepts/RoadSnapshot.md) and its Blueprint queries; the [Network Blueprint library](/runtime/NetworkBlueprint.md): roads and junctions in a running game; [building roads at runtime](/baking/RuntimeBuild.md); the [C++ API](/reference/CPP_API.md) | -- |
| **Sample levels** | `Komenda` | `BigRoundabout` (uses marks, sidewalks and arrows) |

## A Pro level opened in Free

```{important}
A level that uses Pro features (marks, sidewalk islands, crosswalks, the four Pro attributes) opens in Free without
them. If you save it in Free, they are gone from the level.
```

An `.mrn` file read in Free keeps its Pro attributes and writes them back on the next export.

## See also

- [About MetaRoad](/introduction/About.md)
- [Installation](/introduction/Installation.md)
