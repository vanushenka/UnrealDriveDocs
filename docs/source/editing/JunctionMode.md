# Edit a Junction

```{note}
**Edit → Junction** in the Meta Road mode. Select a MetaRoad actor first: the mode edits the junctions stored on it.
```

## What you see

![A selected crossing in Junction mode: the View row, the Junction List with the state badge, the junction's card, and in the viewport the orange outline, the seams and the lane arrows](/img/junctions/junction-mode-card.png)

1. **View**: **Select** edits a junction; **Assemble** and **Find Junctions** make new ones
   ([Find Junctions and Assemble](/junctions/FindAndAssemble.md)).
2. **Junction List**: the actor's junctions; the selected row shows its state badge.
3. The selected junction's [card](#the-card).
4. The outline: green built by MetaRoad, violet kept as it stands, grey not built, orange selected.
5. The seams, where the junction meets its roads.
6. The lane arrows: white the junction's own, yellow set by you or an import, grey nothing to set.

Click an outline, a seam, a lane or a list row to select a junction. One stored on another actor is grey; its card
offers **Select Owner Actor**.

## You want / you do

| You want | You do |
|---|---|
| Set where a lane may go | Click its lane arrow: [Lane arrows](#lane-arrows) |
| Lead a lane into another by hand, as for a U-turn | Right-click the lane's end on the seam → **Set a pair...**; **Clear a pair...** removes one |
| Set who has priority | **Traffic Control**; for lights that change, add a [Traffic Controller](/traffic/TrafficController.md) |
| Add or take off arms | **Change Arms...** opens the [Junction tool](/create-tools/JunctionTool.md) on the junction: click its nodes, then **Accept** |
| Round the corners | **Change Arms...** → **Corners** in the tool's options → **Accept**. The card has no corners field |
| Let traffic turn off a road that runs through | **Cut Through Roads**: [below](#cut-through-roads) |
| Lay the junction again MetaRoad's way | **Rebuild** (kept as it stands) or **Full Rebuild** (built, with kept roads) |
| Drop a movement table an import wrote | **Hand Over to MetaRoad**, shown where **Reset to Default** cannot give the junction back |
| Take one road end off the junction | Right-click its seam → **Disconnect this end** |
| Remove the junction | **Dissolve**: the junction and its inside go; the roads around it stay, their ends free |
| Paste the junction's address into a chat or `meta.road.Focus` | Right-click → **Copy Address** |

While you drag a road end onto a road, the mouse wheel sets the corners: [Connect Roads by Dragging](/junctions/ConnectByDragging.md).

## The card

Each edit on the card applies at once and is one undo step.

| Field | What it shows or sets |
|---|---|
| Note line | How an edit is treated, in one line |
| **Kept as It Stands**, **Locked**, **Kept Roads** | Where it applies: the inside is [kept as it stands](#kept-as-it-stands); cannot be rebuilt (why, in red); how many roads keep their shape |
| **Traffic Control** | **None**, **Uncontrolled**, **Stop**, **Yield** or **Signal**. Traffic and exports read it; the mesh does not change |
| Buttons | **Change Arms...** (**Build...** when not built), **Rebuild**, **Full Rebuild**, **Hand Over to MetaRoad**, **Cut Through Roads** where they apply; **Dissolve** |
| **Through Roads** | How many roads run through the junction |
| **Movement Table** | **Default** or **Authored · N lane pairs** |
| **Without a Road** | Movements the table lists that no road carries, so no traffic drives them. Untick them on their arrows, or **Hand Over to MetaRoad** |
| **Lane Directions** | How many lanes differ from **Default**; **Reset to Default** |
| **Shape Options** | How the inside is laid; "-- wait for Rebuild" or "-- locked" when they cannot act |
| **Straight Roads** | Roads straight through, between arms that face each other |
| **Turn Roads** | The left and right turns between neighbouring arms |
| **Arm Stubs** | A short road in front of each road end. Off: the turns start at the road ends |
| **Stub Length (cm)** | How far the stubs reach into the junction |
| **Stub in Mouth** | A stub where a road comes into another road's side; shown only there |
| **Technical Details** | The last action's message and the junction as stored: id, actor, seams, roads inside, lane pairs |

## Lane arrows

```{video} /img/junctions/junction-mode-lane-arrow.mp4
:autoplay:
:loop:
:muted:
:playsinline:
```

Click a junction's lane arrow for its **Traffic Direction** menu. Tick where the lane may go: **Forward**, **Left**,
**Right**. **Default** gives the lane its own directions; no box ticked closes the lane. Each tick rebuilds a built
junction at once. A greyed box says why in its tooltip.

**Movement Table** on the card says whose movements the junction drives:

- **Default**: what MetaRoad lays, plus the lane pairs you set.
- **Authored**: only what the table lists. An arrow or an import makes it; **Reset to Default** gives it back.

## Kept as it stands

A junction you assembled, imported or set lane pairs on has a violet outline. An arrow changes only the roads of its
movements; the **Shape Options** wait for **Rebuild**. More: [Find Junctions and Assemble](/junctions/FindAndAssemble.md).

## Cut Through Roads

A road that runs through a junction always goes straight on; its arrows set only its turns. **Cut Through Roads** cuts
such roads at the junction and lays it again: straight on becomes a box like the others. {kbd}`Ctrl+Z` joins the roads back.

It is on the card, the right-click menu and a through lane's **Traffic Direction** menu. Greyed, its tooltip says why:

| The tooltip says | You do |
|---|---|
| "... has no inside yet -- build it first" | **Build...**, then cut |
| "... its inside is assembled ... Rebuild it first" | **Rebuild**, then cut |
| "... a road it stands on is not loaded or gone" | Load that road's part of the level |

## Keys

| Key | Does |
|---|---|
| Click | Selects a junction; on a lane arrow, opens **Traffic Direction** |
| Right-click | The menu of what is under the cursor |
| {kbd}`Esc` | Clears the selection |
| {kbd}`Ctrl+Z` | Undoes the last edit |

## See also

- [Junctions](/concepts/Junctions.md)
- [Find Junctions and Assemble](/junctions/FindAndAssemble.md)
- [Junction Tool](/create-tools/JunctionTool.md)
- [Connect Roads by Dragging](/junctions/ConnectByDragging.md)
- [Traffic Controller](/traffic/TrafficController.md)
