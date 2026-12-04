# What's New in 4.0

In 3.x, roads were linked end to end and a junction was a group of roads. In 4.0, every place where roads meet is a
junction of its own, kept on a MetaRoad actor, with its seams, movements and traffic control.

![Left, 3.x: roads linked end to end, the junction's roads loose among them. Right, 4.0: the same roads, and one junction with its seams and its inside](/img/intro/whats-new-roads-and-junctions.svg)

Opening a 3.x project changes its levels. Read [Upgrading from 3.x](/introduction/Upgrading.md) first.

## What you will meet

| Change | Read |
|---|---|
| **Junctions are things of their own:** a joint, a slip road, a T-junction, a crossing, an interchange. MetaRoad reads the shape from the roads. Free has them too. | [Junctions](/concepts/Junctions.md) |
| **Join roads by dragging** a road end onto another; hold {kbd}`Space` to land on a road's side. | [Connect Roads by Dragging](/junctions/ConnectByDragging.md) |
| **Junction mode** (**Edit → Junction**): lane arrows (**Forward**, **Left**, **Right**, **Default**), **Traffic Control**, shape, **Dissolve**. | [Edit a Junction](/editing/JunctionMode.md) |
| **Find Junctions** suggests junctions among roads already in the level; **Assemble** makes one of the seams you pick. | [Find Junctions and Assemble](/junctions/FindAndAssemble.md) |
| **Draw a road inside a built junction**, such as a U-turn. | [Draw Spline Tool](/create-tools/DrawSplineTool.md#drawing-inside-a-junction) |
| **The width follows at a joint:** the other road's lane follows your width edit. | [Width Mode](/editing/WidthMode.md) |
| **Roads only on MetaRoad actors:** a road on another actor is ignored until **Convert to MetaRoad Actor**. | [Actors and Grouping](/concepts/ActorsAndGrouping.md) |
| **Palettes Create, Edit, I/O, Misc:** **I/O** holds every format. | [The Meta Road Editor Mode](/editor-mode/MetaRoadEditorMode.md) |
| **MR Network (`.mrn`):** MetaRoad's own file of roads and junctions. | [MR Network](/io/MRN.md) |
| **OpenStreetMap import** {{pro}} {{experimental}}; **OpenDRIVE import and export** {{pro}}. | [OpenStreetMap](/integrations/OpenStreetMap.md), [OpenDRIVE](/integrations/OpenDrive.md) |
| **The Network library:** Blueprint nodes that build roads and junctions, in the editor or a running game. | [The Network Blueprint Library](/runtime/NetworkBlueprint.md) |
| **AI agents** {{pro}} build and check the network; **Eyes** gives them top-view pictures. | [AI Agents](/integrations/AiAgents.md), [Eyes](/integrations/Eyes.md) |
| **`meta.road.ValidateNetwork`** prints what is wrong with the network to the Output Log. | [Console Commands](/runtime/ConsoleCommands.md) |

MetaRoad 4.0 runs on Unreal Engine 5.6, 5.7 and 5.8 ([Installation](/introduction/Installation.md)).

## What is gone or renamed

| 3.x | 4.0 |
|---|---|
| **Intersection** tile (**Create**) | **Junction** tile (**Create**) |
| **Solver** tile (**Create**) | Gone: the **Junction** tool, or **Find Junctions** in Junction mode |
| **Bake** palette: **Bake** | **Bake**, the last tile of **Create** |
| **Bake** palette: **Export** (FBX) | **I/O → Export → FBX** |
| **Disconnect** (Spline mode, right-click) | **Disconnect this end**, **Disconnect All** (Junction mode, right-click a seam) |
| Lane property **Traffic Priority** | **Decal Priority** |
| **Up Vector Mode** (Draw Spline) | Gone |
| Blueprint types **Road Connection**, **Lane Connection** | The actor's **Junctions** and the Network library's nodes |
| Blueprint node **Update Magic Transform** | **Sync Joints Of** |
| Road layout's **Dont Create Lane Connections** | Gone |

Old Blueprint nodes and C++ calls still work in 4.x and warn:
[Upgrading from 3.x](/introduction/Upgrading.md#blueprint-and-c).

## See also

- [Upgrading from 3.x](/introduction/Upgrading.md)
- [Release Notes](/reference/ReleaseNotes.md) -- every change.
