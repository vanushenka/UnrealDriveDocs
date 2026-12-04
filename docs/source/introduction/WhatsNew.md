# What's New in 4.0

In 3.x, roads were linked end to end and a junction was a group of roads. In 4.0, every place where roads meet is one
[junction](/concepts/Junctions.md): an object with its own settings, stored on a MetaRoad actor.

![Left, 3.x: roads linked end to end, the junction's roads loose among them. Right, 4.0: the same roads, and one junction with its seams and its inside](/img/intro/whats-new-roads-and-junctions.svg)

Opening a 3.x project changes its levels. Read [Upgrading from 3.x](/introduction/Upgrading.md) first.

## What you will meet

| Change | Read |
|---|---|
| **Junctions are objects of their own**, of every kind, from two road ends joined to an interchange. MetaRoad finds the kind from the roads. Free has them too. | [Junctions](/concepts/Junctions.md) |
| **Join roads by dragging** a road end onto another; hold {kbd}`Space` to land on a road's side. | [Connect Roads by Dragging](/junctions/ConnectByDragging.md) |
| **Junction mode** (**Edit → Junction**): set where each lane may go, who has priority and the shape; **Dissolve** removes a junction. | [Edit a Junction](/editing/JunctionMode.md) |
| **Find Junctions** suggests junctions among roads already in the level; **Assemble** makes one of the seams you pick. | [Find Junctions and Assemble](/junctions/FindAndAssemble.md) |
| **MR Network (`.mrn`):** the whole network, roads with their lanes, junctions, zones and attributes, as one plain JSON file. Take it out of one level and into another, keep it under version control, read it in your own tool. Free has it too. | [MR Network](/io/MRN.md), [the specification](/spec/mrn/index.md) |
| **Draw a road inside a built junction**, such as a U-turn. | [Draw Spline Tool](/create-tools/DrawSplineTool.md#drawing-inside-a-junction) |
| **The width follows at a joint:** the other road's lane follows your width edit. | [Width Mode](/editing/WidthMode.md) |
| **Roads only on MetaRoad actors:** a road on another actor is ignored until **Convert to MetaRoad Actor**. | [Actors and Grouping](/concepts/ActorsAndGrouping.md) |
| **Palettes Create, Edit, I/O, Misc:** **I/O** holds every format. | [The Meta Road Editor Mode](/editor-mode/MetaRoadEditorMode.md) |
| **OpenStreetMap import** {{pro}} {{experimental}}; **OpenDRIVE import and export** {{pro}}. | [OpenStreetMap](/integrations/OpenStreetMap.md), [OpenDRIVE](/integrations/OpenDrive.md) |
| **The Network library:** Blueprint nodes that build roads and junctions, in the editor or a running game. | [The Network Blueprint Library](/runtime/NetworkBlueprint.md) |
| **AI agents** {{pro}} {{experimental}} build and check the network; **Eyes** gives them top-view pictures. | [AI Agents](/integrations/AiAgents.md), [Eyes](/integrations/Eyes.md) |
| **`meta.road.ValidateNetwork`** prints what is wrong with the network to the Output Log. | [Console Commands](/runtime/ConsoleCommands.md) |

## What is gone or renamed

| 3.x | 4.0 |
|---|---|
| **Intersection** tile (**Create**) | **Junction** tile (**Create**) |
| **Solver** tile (**Create**) | Gone; use the **Junction** tool, or **Find Junctions** in Junction mode |
| **Bake** palette: **Bake** | **Bake**, the last tile of **Create** |
| **Bake** palette: **Export** (FBX) | **I/O → Export → FBX** |
| **Disconnect** (Spline mode, right-click) | **Disconnect this end**, **Disconnect All** (Junction mode, right-click a [seam](/concepts/Glossary.md)) |
| Lane property **Traffic Priority** | **Decal Priority** |
| **Up Vector Mode** (Draw Spline) | Gone |
| Road layout's **Dont Create Lane Connections** | Gone |

Blueprint and C++ changes, and the few that no longer work:
[Upgrading from 3.x](/introduction/Upgrading.md#blueprint-and-c).

## See also

- [Upgrading from 3.x](/introduction/Upgrading.md)
- [Release Notes](/reference/ReleaseNotes.md) -- every change.
