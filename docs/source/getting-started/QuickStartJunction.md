# Quick Start: Edit a Junction

Change where a lane may go, who has priority, the junction's shape and its corners. Start from the T-junction of
[Quick Start: Connect Roads](/getting-started/QuickStartConnect.md), in the **Schematic** view.

## Steps

1. **Select the first road.** Click the first road, the one with the T.

2. **Open Junction mode.** In the **Edit** palette, click **Junction**. The panel lists the junctions stored on that
   road's actor.

   ![The Junction mode panel: the View row with Select, and the Junction List with two rows: the T-junction's, reading Junction · 5 arms · 3 inside, and the joint's](/img/start/quick-start-junction-list.png)

3. **Select the junction.** Click its outline in the viewport, or its row in the **Junction List**. Its card, the
   panel's settings for this junction, opens, and lane arrows appear on the lanes that come into it. If the row is
   gray, the junction is stored on another actor: click **Select Owner Actor** on its card.

   ![The selected T-junction: its orange outline and white lane arrows in the viewport, its card in the panel](/img/start/quick-start-junction-selected.png)

4. **Change where a lane may go.** Click the arrow on the third road's lane that enters the junction. In the
   **Traffic Direction** menu, untick **Left**. The left turn is removed at once, and the arrow turns yellow.

   ```{video} /img/start/quick-start-junction-arrow.mp4
   :autoplay:
   :loop:
   :muted:
   :playsinline:
   ```

5. **Set who has priority.** On the card, click the **Stop** sign in the **Traffic Control** row. The row now reads
   **Stop**. The mesh does not change: traffic and exports read it.

   ![The junction's card with the Stop sign picked in the Traffic Control row](/img/start/quick-start-junction-control.png)

6. **Change the shape.** Open **Shape Options** on the card and set **Stub Length (cm)** to `300`. A
   [stub](/concepts/Glossary.md) is the short road in front of each road end. The junction is rebuilt at once.

   ![The T-junction rebuilt with shorter stubs, the Shape Options group open on the card](/img/start/quick-start-junction-stubs.png)

7. **Open the Junction tool.** Click **Change Arms...** on the card. The [Junction tool](/create-tools/JunctionTool.md)
   opens on the junction. Its options show the stub length as **Forward Indent Cm**.

8. **Pick own corners.** In the tool's options, set **Corners** to **Own**.

9. **Round the corners.** Set **Own Corner Kerb (cm)** to `1000`. The preview shows the new corners.

   ![The Junction tool on the T-junction: Corners set to Own with Own Corner Kerb 1000 in the panel, wide round corners in the preview](/img/start/quick-start-junction-corners.png)

10. **Accept.** Click **Accept** in the bar at the bottom of the viewport. Your lane arrow and **Stop** are kept.

## Result

To see the mesh, select every MetaRoad actor and click **Preview**.

![The edited T-junction in the Preview view from three-quarter view: wide round corners and no left turn out of the third road](/img/start/quick-start-junction-result.png)

Steps 4, 5, 6 and 10 are one {kbd}`Ctrl+Z` each.

## See also

- [Edit a Junction](/editing/JunctionMode.md)
- [Junction Tool](/create-tools/JunctionTool.md)
- [Junctions](/concepts/Junctions.md)
- [Traffic Controller](/traffic/TrafficController.md)
