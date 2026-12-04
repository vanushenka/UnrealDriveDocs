# Junction Tool

```{note}
**Create → Junction** in the Meta Road mode. It also opens by itself: from **Change Arms...** in a junction's card
(**Build...** on a junction not built yet), and after a drag that builds a junction
([Connect Roads by Dragging](/junctions/ConnectByDragging.md)).
```

The tool builds a [junction](/concepts/Junctions.md) from the road ends and cuts you click. The preview shows exactly
what **Accept** will leave: the turns, the stubs, the surface.

```{video} /img/junctions/junction-tool-accept.mp4
:autoplay:
:loop:
:muted:
:playsinline:
```

## Build a junction

1. Click **Junction** in the **Create** palette. You do not select the roads first.
2. Click the nodes that meet: a road end, or a section boundary on a road. Hold {kbd}`Space` and click a road's middle
   to cut it there. The roads may be on any MetaRoad actors.
3. Click a node again to take it off.
4. Watch the preview and set the options in the panel.
5. Right-click a lane's badge to choose where the lane may go: tick **Forward**, **Left**, **Right**, or pick
   **Default**. With nothing ticked the lane is closed. A lane you set turns yellow.
6. Click **Accept**. **Cancel** builds nothing; after a drag, it takes the drag back too.

A junction of road ends only goes into an actor of its own; one with a node on a road's middle goes into that road's
actor. Tick **Into New Actor** to put it in a new actor anyway. Road ends that meet at one point, or stand too close
for the corners, are set back along their roads; the **Ends Set Back** line says by how much.

Opened on a junction, the tool starts with its seams as the nodes. Take arms off or add more; **Accept** rebuilds the
junction, **Cancel** leaves it as it was.

Lane counts may differ from arm to arm. For ramps and interchanges, see
[Find Junctions and Assemble](/junctions/FindAndAssemble.md); for a ring, the
[Roundabout Tool](/create-tools/RoundaboutTool.md) {{pro}}.

## Options

| Option | Default | What it does |
|---|---|---|
| **Forward Splines** | on | Lays roads straight on between arms that face each other. |
| **Turn Splines** | on | Lays the left and right turns between neighbouring arms. |
| **Arm Stubs** | on | Lays a stub at every road end. Off, the turns start at the seams. |
| **Forward Indent Cm** | 600 | How far each stub reaches into the junction, cm. |
| **Arm Stub in Mouth** | on | Shown where a road end joins another road's side: a stub at that end too. Off, the corners start at the road end. |
| **Corners** | your last choice; at first **Round the Pavement** | How round each corner's curb turns: see [Corners](#corners). |
| **Own Corner Kerb (cm)** | 500 | The curb radius of every corner while **Corners** is **Own**. |
| **Ends Set Back** | -- | Read only. Shown when **Accept** will move road ends back to make room. |
| **Control** | None | On a junction the tool opened on: **None**, **Uncontrolled**, **Stop**, **Yield** or **Signal**. |
| **Pairing Mode** | -- | Read only: **Auto**, the junction's own movements, or **Exhaustive**, only those set. |
| **Into New Actor** | off | Puts the junction in a new MetaRoad actor, even where a node is on a road's middle. |

The buttons below the options: **Rebuild** builds at once and keeps the tool open; **Dissolve** removes the selected
junction; **Cut Through Roads**, where roads run through the junction, cuts them into road ends at it.

The junction's card in [Edit a Junction](/editing/JunctionMode.md) shows the same settings under other labels:
**Forward Splines** is **Straight Roads**, **Turn Splines** is **Turn Roads**, **Forward Indent Cm** is
**Stub Length (cm)**, **Arm Stub in Mouth** is **Stub in Mouth**, **Control** is **Traffic Control**, and
**Pairing Mode** is **Movement Table** (**Default** / **Authored**).

## Corners

![One corner of a junction three times from above: At the Kerb, Round the Pavement, Own](/img/junctions/junction-tool-corners.svg)

| Corners | The curb turns with |
|---|---|
| **At the Kerb** | The width of the side's lanes from the curb in to the outermost driving lane. A wide sidewalk keeps its width round the corner, outside the curb. |
| **Round the Pavement** | Those lanes and the sidewalk: the sidewalk turns at its full width. |
| **Own** | **Own Corner Kerb (cm)** on every corner, never less than the outermost driving lane's width. |

On a T or a crossing on a road's middle, rounder corners move the cuts further out.

While you drag a road end onto another road's side with {kbd}`Space` held, the mouse wheel changes the corners by
50 cm a notch; the hint reads "Wheel: corners 8.5 m". The choice is kept for every junction you make next, in this
tool too. A choice in the tool's panel applies to this junction only.

```{tip}
The junction's card has no corners. To change them on a junction that is built, click **Change Arms...**, set
**Corners**, then **Accept**.
```

## See also

- [Junctions](/concepts/Junctions.md) -- what a junction is, its states.
- [Edit a Junction](/editing/JunctionMode.md) -- lane arrows, Traffic Control, Rebuild later.
- [Connect Roads by Dragging](/junctions/ConnectByDragging.md) -- a T, a slip road or a crossing in one drag.
- [Find Junctions and Assemble](/junctions/FindAndAssemble.md) -- junctions of roads already in the level.
