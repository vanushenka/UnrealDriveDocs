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
4. The outline: green built by MetaRoad, violet kept as it stands, gray not built, orange selected.
5. The seams, where the junction meets its roads.
6. The lane arrows: white the junction's own, yellow set by you or an import, gray nothing to set.

Click an outline, a seam, a lane or a list row to select a junction. One stored on another actor is gray; its card
offers **Select Owner Actor**.

## You want / you do

| You want | You do |
|---|---|
| Set where a lane may go | Click its lane arrow: [Lane arrows](#lane-arrows) |
| Lead a lane into another by hand, as for a U-turn | Right-click the lane's end on the seam → **Set a pair...**; **Clear a pair...** removes one |
| Set who has priority | **Traffic Control**; for lights that change, add a [Traffic Controller](/traffic/TrafficController.md) |
| Add or take off arms | **Change Arms...** opens the [Junction tool](/create-tools/JunctionTool.md) on it: click nodes, then **Accept** |
| Round the corners | **Change Arms...** → **Corners** in the tool's options → **Accept**. The card has no corners field |
| Let traffic turn off a road that runs through | **Cut Through Roads**: [below](#cut-through-roads) |
| Lay the junction again MetaRoad's way | **Rebuild** on a junction kept as it stands; **Full Rebuild** on a built one with kept roads ([states](/concepts/Junctions.md#built-assembled-not-built)) |
| Drop a movement table an import wrote | **Hand Over to MetaRoad**; it appears where **Reset to Default** cannot restore the default table |
| Take one road end off the junction | Right-click its seam → **Disconnect this end** |
| Remove the junction | **Dissolve**: the junction and its inside go; the roads around it stay, their ends free |
| Name the junction in a chat, or for `meta.road.Focus` in the console | Right-click → **Copy Address** |

## The card

Each edit on the card applies at once and is one {kbd}`Ctrl+Z` step.

| Field | What it shows or sets |
|---|---|
| Note line | What an edit does to this junction, in one line |
| **Kept as It Stands** | The inside is [kept as it stands](#kept-as-it-stands) |
| **Locked** | The junction cannot be rebuilt; the reason is in red |
| **Kept Roads** | How many roads inside keep their shape |
| **Traffic Control** | **None**, **Uncontrolled**, **Stop**, **Yield** or **Signal**. Traffic and exports read it; the mesh does not change |
| Buttons | **Change Arms...** (**Build...** when not built), **Rebuild**, **Full Rebuild**, **Hand Over to MetaRoad**, **Cut Through Roads** where they apply; **Dissolve** |
| **Through Roads** | How many roads run through the junction |
| **Movement Table** | **Default** or **Authored · N lane pairs** |
| **Without a Road** | Movements in the table with no road inside, so no traffic can use them. Untick them on the lane arrows, or use **Hand Over to MetaRoad** |
| **Lane Directions** | How many lanes differ from **Default**; **Reset to Default** |
| **Shape Options**: **Straight Roads**, **Turn Roads**, **Arm Stubs**, **Stub Length (cm)**, **Stub in Mouth** | How the inside is laid, as the [Junction tool's options](/create-tools/JunctionTool.md#options) say. "-- wait for Rebuild" or "-- locked" when they cannot act |
| **Technical Details** | For support: the last action's message, the owner actor, the seams, the roads inside, the lane pairs |

## Lane arrows

```{video} /img/junctions/junction-mode-lane-arrow.mp4
:autoplay:
:loop:
:muted:
:playsinline:
```

Click a junction's lane arrow for its **Traffic Direction** menu. Tick where the lane may go: **Forward**, **Left**,
**Right**. **Default** gives the lane its own directions; no box ticked closes the lane. Each tick rebuilds a built
junction at once. A grayed box says why in its tooltip.

An arrow makes the junction's **Movement Table** **Authored**: [The movement table](/concepts/Junctions.md#the-movement-table).

## Kept as it stands

A junction you assembled, imported or set lane pairs on is violet: an arrow changes only the roads of its movements, and
the **Shape Options** wait for **Rebuild**. More: [Built, assembled, not built](/concepts/Junctions.md#built-assembled-not-built).

## Cut Through Roads

A road that runs through a junction always goes straight on; its arrows set only its turns. **Cut Through Roads** cuts
such roads into road ends at the junction and lays it again: straight on becomes an arrow like the others.
{kbd}`Ctrl+Z` joins the roads back.

It is on the card, the right-click menu and a through lane's **Traffic Direction** menu. Grayed, its tooltip says why:

| The tooltip says | You do |
|---|---|
| "... has no inside yet -- build it first" | **Build...**, then cut |
| "... its inside is assembled ... Rebuild it first" | **Rebuild**, then cut |
| "... a road it stands on is not loaded or gone" | Load that road's part of the level |

## Keys

| Key | Does |
|---|---|
| Click | Selects a junction; on a lane arrow, opens **Traffic Direction** |
| Right-click | The menu of what is under the pointer |
| {kbd}`Esc` | Clears the selection |

## See also

- [Junctions](/concepts/Junctions.md)
- [Find Junctions and Assemble](/junctions/FindAndAssemble.md)
- [Junction Tool](/create-tools/JunctionTool.md)
- [Connect Roads by Dragging](/junctions/ConnectByDragging.md)
- [Traffic Controller](/traffic/TrafficController.md)
