# Pro vs Free

MetaRoad ships in two editions. **Pro** has everything **Free** has, plus the rows marked "--" under Free.
Junctions are in both.

```{important}
Free and Pro are the same plugin, `MetaRoad`: an engine holds one of them at a time. See
[Installation](/introduction/Installation.md).
```

| Feature | Free | Pro |
|---|---|---|
| **Roads** | | |
| [Draw Spline](/create-tools/DrawSplineTool.md); the **Spline**, **Section**, **Offset**, **Width** edit modes | Yes | Yes |
| [Roundabout](/create-tools/RoundaboutTool.md) tool | -- | Yes |
| **Junctions** | | |
| [Connect roads by dragging](/junctions/ConnectByDragging.md), the [Junction tool](/create-tools/JunctionTool.md), the [Junction mode](/editing/JunctionMode.md) | Yes | Yes |
| [Find Junctions and Assemble](/junctions/FindAndAssemble.md) | Yes | Yes |
| [Traffic Controller](/traffic/TrafficController.md) | Yes | Yes |
| **Surface details** | | |
| [Mark](/create-tools/MarkSplineTool.md), [Sidewalk](/create-tools/SidewalkSplineTool.md) and [Crosswalk](/create-tools/DrawCrosswalkTool.md) tools, with their viewport editing and their meshes | -- | Yes |
| **Attributes** | | |
| [Attribute mode](/editing/AttributeMode.md) and every attribute not named below | Yes | Yes |
| [Curb Cut](/attributes/CurbCutAttribute.md), [Polygon](/attributes/PolygonAttribute.md), [Lofting](/attributes/LoftingAttribute.md), [Landscape](/attributes/LandscapeAttribute.md) attributes | -- | Yes |
| **Profiles and presets** | | |
| [Road, Curb, Mark and Attribute profiles](/profiles/Profiles.md); the **Preset** mode | Yes | Yes |
| The [Road Polygon Profile](/profiles/PolygonProfile.md) editor; the sample profiles in `Profiles/Arrows` and `Profiles/Lofting` | -- | Yes |
| **Build and bake** | | |
| Live preview, [Bake](/baking/BakeStaticMesh.md), [Overlays](/baking/Overlays.md), [Decals](/baking/Decals.md), [Triangulation](/baking/Triangulation.md) | Yes | Yes |
| **Import and export** | | |
| [MR Network (.mrn)](/io/MRN.md) import and export; [FBX](/baking/FbxExport.md) export | Yes | Yes |
| [Tile Map Window](/integrations/TileWindow.md) | Yes | Yes |
| [OpenStreetMap](/integrations/OpenStreetMap.md) import {{experimental}} | -- | Yes |
| [OpenDRIVE](/integrations/OpenDrive.md) import and export | -- | Yes |
| **Integrations** | | |
| [Landscape](/integrations/Landscape.md), [PCG](/integrations/PCG.md) and its sample gallery, [Zone Graph](/integrations/ZoneGraph.md) | -- | Yes |
| [AI agents over MCP](/integrations/AiAgents.md), [Eyes](/integrations/Eyes.md) | -- | Yes |
| **Runtime and API** | | |
| [Road Snapshot](/concepts/RoadSnapshot.md) and its Blueprint queries | Yes | Yes |
| [Network Blueprint library](/runtime/NetworkBlueprint.md): roads and junctions in a running game | Yes | Yes |
| [Building roads at runtime](/baking/RuntimeBuild.md); the [C++ API](/reference/CPP_API.md) | Yes | Yes |
| **Sample levels** | | |
| `Komenda` | Yes | Yes |
| `BigRoundabout` (uses marks, sidewalks and arrows) | -- | Yes |

## A Pro level opened in Free

Free has no marks, sidewalk islands, crosswalks, or Curb Cut, Polygon, Lofting and Landscape attributes. A level that
uses them opens in Free without them. If you save it in Free, they are gone from the level. An `.mrn` file read in Free keeps its Pro
attributes and writes them back on the next export.

## See also

- [About MetaRoad](/introduction/About.md)
- [Installation](/introduction/Installation.md)
