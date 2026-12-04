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
2. Click each road end that meets, or a section boundary on a road. Each one you click is a node. The roads may be on
   any MetaRoad actors.
3. To cut a road in its middle, hold {kbd}`Space` and click there. Click a node again to take it off.
4. Watch the preview and set the options in the panel.
5. Right-click a lane's arrow and tick **Forward**, **Left** or **Right**, or pick **Default**. With nothing ticked,
   the lane is closed; a lane you set turns yellow.
6. Click **Accept**. **Cancel** builds nothing; after a drag, it takes the drag back too.

Which actor the junction goes into: [Actors and Grouping](/concepts/ActorsAndGrouping.md#how-to-split). Road ends that
meet at one point, or stand too close for the corners, are set back along their roads; **Ends Set Back** says by how much.

Opened on a junction, the tool starts with the junction's seams as its nodes. Take arms off or add more; **Accept**
rebuilds the junction, **Cancel** leaves it as it was.

Lane counts may differ from arm to arm. For ramps and interchanges, see
[Find Junctions and Assemble](/junctions/FindAndAssemble.md); for a ring, the
[Roundabout Tool](/create-tools/RoundaboutTool.md) {{pro}}.

## Options

The last column names the same setting on the junction's card in [Edit a Junction](/editing/JunctionMode.md).

| Option | Default | What it does | On the card |
|---|---|---|---|
| **Forward Splines** | on | Lays roads straight on between arms that face each other. | **Straight Roads** |
| **Turn Splines** | on | Lays the left and right turns between neighboring arms. | **Turn Roads** |
| **Arm Stubs** | on | Lays a stub at every road end. Off, the turns start at the seams. | **Arm Stubs** |
| **Forward Indent Cm** | 600 | How far each stub reaches into the junction, cm. | **Stub Length (cm)** |
| **Arm Stub in Mouth** | on | Shown where a road end joins another road's side. On: a stub at that end too. Off: the corners start at the road end. | **Stub in Mouth** |
| **Corners** | your last choice; at first **Round the Pavement** | How round each corner's curb turns: see [Corners](#corners). | -- |
| **Own Corner Kerb (cm)** | 500 | The curb radius of every corner while **Corners** is **Own**. | -- |
| **Ends Set Back** | -- | Read only. Shown when **Accept** will move road ends back to make room. | -- |
| **Control** | None | On a junction the tool opened on: **None**, **Uncontrolled**, **Stop**, **Yield** or **Signal**. | **Traffic Control** |
| **Pairing Mode** | -- | Read only. **Auto**: MetaRoad's own movements. **Exhaustive**: only the movements set by hand or by an import. | **Movement Table** (**Default** / **Authored**) |
| **Into New Actor** | off | Puts the junction in a new MetaRoad actor, even where a node is on a road's middle. | -- |

| Button | What it does |
|---|---|
| **Rebuild** | Builds at once and keeps the tool open. |
| **Dissolve** | Removes the selected junction. |
| **Cut Through Roads** | Where roads run through the junction, cuts them into road ends at it. |

## Corners

![One corner of a junction three times from above: At the Kerb, Round the Pavement, Own](/img/junctions/junction-tool-corners.svg)

| Corners | The curb turns with |
|---|---|
| **At the Kerb** | The side's lanes from the curb in to the outermost driving lane. A wide sidewalk keeps its width outside the curb. |
| **Round the Pavement** | Those lanes and the sidewalk: the sidewalk turns at its full width. |
| **Own** | **Own Corner Kerb (cm)** on every corner, never less than the outermost driving lane's width. |

On a T or a crossing in the middle of a road, rounder corners move the cuts further from the junction.

While you drag a road end, the mouse wheel sets the corners for every junction you make next, this tool's too:
[Corners by the mouse wheel](/junctions/ConnectByDragging.md#corners-by-the-mouse-wheel).

```{tip}
The junction's card has no corners. To change them on a junction that is built, click **Change Arms...**, set
**Corners**, then **Accept**.
```

## See also

- [Junctions](/concepts/Junctions.md) -- what a junction is, its states.
- [Edit a Junction](/editing/JunctionMode.md) -- lane arrows, Traffic Control, Rebuild later.
- [Connect Roads by Dragging](/junctions/ConnectByDragging.md) -- a T, a slip road or a crossing in one drag.
- [Find Junctions and Assemble](/junctions/FindAndAssemble.md) -- junctions of roads already in the level.
