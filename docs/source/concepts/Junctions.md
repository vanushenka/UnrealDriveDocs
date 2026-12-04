# Junctions

Any place where roads meet is a junction: two road ends joined, a slip road, a T-junction, a crossing, a whole
interchange. You never choose the kind: MetaRoad reads it from how the roads meet.

![Five junctions from above, side by side: a joint, a slip road, a one-sided T, a T-junction and a crossing](/img/concepts/junctions-shapes.svg)

| Shape | How the roads meet |
|---|---|
| Joint | Two road ends joined: one road carries on as the other. |
| Slip road | A one-way road joins another road's side at a shallow angle. |
| One-sided T | A road joins one side of another; only that side's lanes are cut. |
| T-junction | A road ends on another road's side, with turns both ways. |
| Crossing | Two roads cross; both are cut and joined by one junction. |
| Interchange | Several places joined by ramps, kept as one junction. |

The **Junction List** of Junction mode names each one **Joint**, **Slip Road** or **Junction · N arms** (an arm is a road that leads into the junction).

## What a junction holds

![One crossing from above, with its seam, inside, a movement, a junction's lane arrow, a corner and its traffic control labelled](/img/concepts/junctions-parts.svg)

| Part | What it is | Where you edit it |
|---|---|---|
| Seam | The line across the lanes where the junction meets one of its roads: a road end, or a cut across a road. | [Find Junctions and Assemble](/junctions/FindAndAssemble.md) |
| Inside | The roads that make up the junction: its turns, stubs and ramps. A joint has none. | [Junction tool](/create-tools/JunctionTool.md); **Shape Options** in [Junction mode](/editing/JunctionMode.md) |
| Movement | One way traffic can go through the junction, from one lane into another. | [Junction mode](/editing/JunctionMode.md) |
| Junction's lane arrow | The arrow on each lane entering the junction: it shows and sets where the lane may go. White: MetaRoad's own. Yellow: set by you or an import. | [Junction mode](/editing/JunctionMode.md), menu **Traffic Direction** |
| Corner | How round the curb turns between two neighboring roads: **At the Kerb**, **Round the Pavement** or **Own**. | [Junction tool](/create-tools/JunctionTool.md), **Corners** |
| Traffic control | Who has priority: **None**, **Uncontrolled**, **Stop**, **Yield** or **Signal**. Traffic and exports read it; the mesh does not. | [Junction mode](/editing/JunctionMode.md), **Traffic Control**; signal phases: [Traffic Controller](/traffic/TrafficController.md) |

## Built, assembled, not built

![The same crossing three times from above: built with a green outline, assembled with a violet outline, not built with a grey outline](/img/concepts/junctions-states.svg)

Junction mode draws each junction's outline in the color of its state, and the junction's card shows it as a badge.

| | **Built** (green) | **Assembled** (violet) | **Not built** (gray) |
|---|---|---|---|
| What it is | MetaRoad laid the inside itself. | You, or an import, chose the roads of the inside. The card says **Kept as It Stands**. | Nothing is inside yet. A joint, which never has an inside, is gray too. |
| Made by | The Junction tool, a drag, **Rebuild** | **Make Junction**, **Create Junction**, **Take into Inside**, an import | -- |
| You move a road | The inside follows. | Joined ends follow; the roads inside stay as you made them. | The seams follow. |
| A lane arrow | Lays the inside again at once. | Lays again only the roads of the movements it changes. | Sets where the lane may go. |
| A shape option | Lays the inside again at once. | Waits for **Rebuild**. | -- |
| To change state | **Take into Inside**, or draw a road inside for a turn it lacks. | **Rebuild** lays the inside MetaRoad's way; **Hand Over to MetaRoad** also drops the authored movement table. | **Build...** lays the inside. |

A road inside a built junction that you reshape becomes a
[kept road](/junctions/FindAndAssemble.md#kept-as-it-stands-and-kept-roads): it keeps its shape when the inside is laid
again, until **Full Rebuild**. A built junction with lane pairs set on its inside roads is violet too, and kept as it
stands like an assembled one.

## The movement table

Each junction has a **Movement Table**: which lane may drive into which. Traffic, ZoneGraph and the exports read the
movements from it.

| Movement Table | Which movements are driven |
|---|---|
| **Default** | MetaRoad's own: straight on, a turn to the curb from the outermost lane, the far turn from the innermost. Plus any lane pair added on top. |
| **Authored** | Only those the table lists. A [junction's lane arrow](/editing/JunctionMode.md#lane-arrows) or an import makes it; **Reset to Default** gives it back. |

A lane pair sends one lane into another by hand, for example a U-turn: right-click a lane end in
[Junction mode](/editing/JunctionMode.md) and choose **Set a pair...**.

## Making a junction

| You want | Do this | Page |
|---|---|---|
| Join two roads, or a road to another road's side | Drag a road end onto another road; hold {kbd}`Space` to land on its side as a slip road, a T-junction or a crossing. | [Connect Roads by Dragging](/junctions/ConnectByDragging.md) |
| Build a junction from road ends you pick, with a preview | Use the **Junction** tool. | [Junction Tool](/create-tools/JunctionTool.md) |
| Make one of roads that already lie there: ramps, an interchange | Use **Find Junctions**, or **Assemble** in Junction mode. | [Find Junctions and Assemble](/junctions/FindAndAssemble.md) |
| Bring junctions from a file | Import an OpenStreetMap area {{pro}} {{experimental}}, an OpenDRIVE file {{pro}} or an MR Network file. | [OpenStreetMap Import](/integrations/OpenStreetMap.md), [OpenDRIVE Import and Export](/integrations/OpenDrive.md), [MR Network (MRN)](/io/MRN.md) |
| Make one while the game runs | Call the Blueprint nodes of the Network library. | [The Network Blueprint Library](/runtime/NetworkBlueprint.md) |

```{important}
**A road changed behind MetaRoad's back is not followed.** A Blueprint or script that sets a road's points or moves
its actor without the Network library leaves its junctions behind: their seams come apart. Move the points with
**Move Road Points**, or call **Sync Joints Of** after the move. To check a level, type `meta.road.ValidateNetwork` in
the console: `seamGaps` above zero in the Output Log counts the seams whose lanes no longer meet, each named on a line
of its own.
```

## See also

- [Edit a Junction](/editing/JunctionMode.md) -- select a junction and edit its arrows, control and shape.
- [Junction Tool](/create-tools/JunctionTool.md) -- build a junction from road ends.
- [Find Junctions and Assemble](/junctions/FindAndAssemble.md) -- interchanges, assembled junctions, kept roads.
- [The Data Model](/concepts/DataModel.md) -- where junctions sit among roads and actors.
