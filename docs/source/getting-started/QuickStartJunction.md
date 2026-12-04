# Quick Start: Edit a Junction

Change where a lane may go, who has priority, the junction's shape and its corners. Start from the T-junction of
[Quick Start: Connect Roads](/getting-started/QuickStartConnect.md), in the **Schematic** view.

## Steps

1. **Open Junction mode.** Click the road the third road joins, then **Edit → Junction**. The panel lists the junctions
   kept on that road's actor.

   ![The Junction mode panel: the View row with Select, and the Junction List with the T-junction's row](/img/start/quick-start-junction-list.png)

2. **Select the junction.** Click its outline in the viewport, or its row in the **Junction List**. Its card opens in
   the panel, and lane arrows appear on the lanes that come into it. A grey row is kept on another actor: click
   **Select Owner Actor** on its card.

   ![The selected T-junction: its orange outline and white lane arrows in the viewport, its card in the panel](/img/start/quick-start-junction-selected.png)

3. **Change where a lane may go.** Click the arrow on the third road's lane. In the **Traffic Direction** menu, untick
   **Left**. The left turn is removed at once, and the arrow turns yellow.

   ```{video} /img/start/quick-start-junction-arrow.mp4
   :autoplay:
   :loop:
   :muted:
   :playsinline:
   ```

4. **Set who has priority.** On the card, click the **Stop** sign in the **Traffic Control** row. The row now reads
   **Stop**. The mesh does not change: traffic and exports read it.

   ![The junction's card with the Stop sign picked in the Traffic Control row](/img/start/quick-start-junction-control.png)

5. **Change the shape.** Open **Shape Options** on the card and set **Stub Length (cm)** to `300`. The junction is
   rebuilt at once.

   ![The T-junction rebuilt with shorter stubs, the Shape Options group open on the card](/img/start/quick-start-junction-stubs.png)

6. **Open the Junction tool.** Click **Change Arms...** on the card. The [Junction tool](/create-tools/JunctionTool.md)
   opens on the junction.

7. **Round the corners.** In the tool's options, set **Corners** to **Own** and **Own Corner Kerb (cm)** to `1000`. The
   preview shows the new corners.

   ![The Junction tool on the T-junction: Corners set to Own with Own Corner Kerb 1000 in the panel, wide round corners in the preview](/img/start/quick-start-junction-corners.png)

8. **Accept.** Click **Accept** in the bar at the bottom of the viewport. Your lane arrow and **Stop** are kept.

## Result

To see the mesh, {kbd}`Ctrl`+click every MetaRoad actor in the **Outliner** and click **Preview**.

![The edited T-junction in the Preview view from three-quarter view: wide round corners and no left turn out of the third road](/img/start/quick-start-junction-result.png)

Each of these edits is one {kbd}`Ctrl+Z`.

## See also

- [Edit a Junction](/editing/JunctionMode.md)
- [Junction Tool](/create-tools/JunctionTool.md)
- [Junctions](/concepts/Junctions.md)
- [Traffic Controller](/traffic/TrafficController.md)
