# Quick Start: Connect Roads

Join a second road to your first, end to end. Then bring a third road onto the first road's side as a T-junction.
Start from the road of [Quick Start: Your First Road](/getting-started/QuickStart.md), in the **Schematic** view.

## Steps

1. **Draw a second road.** Click **Create → Spline**. Click its first point about 5 m from either end of your road,
   then two more leading away. Click **Create New Actor**.

   ![Two roads in the Schematic view, the second starting a few meters from the first road's end](/img/start/quick-start-connect-second-road.png)

2. **Pick its end.** Click **Edit → Spline**. The second road is still selected: click its point nearest the first
   road. The move gizmo appears on it.

3. **Drag it onto the first road's end.** Drag the gizmo until the bar across the first road's end turns green, then
   let go. The roads are joined: one carries on as the other. This is a [joint](/concepts/Glossary.md).

   ```{video} /img/start/quick-start-connect-ends.mp4
   :autoplay:
   :loop:
   :muted:
   :playsinline:
   ```

4. **Draw a third road.** Click **Create → Spline** and draw it toward the side of the first road, away from its ends
   and the joint. End it about 5 m short of that road. Click **Create New Actor**.

5. **Pick its end.** Click **Edit → Spline** and click the third road's last point.

6. **Drag it onto the first road's side.** Hold {kbd}`Space` and drag the gizmo onto the middle of the first road. The
   hint at the bottom of the viewport names the junction to be built (here "One-sided T: sidewalks"), and the junction
   is outlined in green. Let go of
   the mouse, then of {kbd}`Space`.

   ```{video} /img/start/quick-start-connect-t.mp4
   :autoplay:
   :loop:
   :muted:
   :playsinline:
   ```

7. **Accept the junction.** The [Junction tool](/create-tools/JunctionTool.md) opens by itself over the new
   T-junction. Click **Accept** in the bar at the bottom of the viewport.

   ![The Junction tool over the new T-junction: its turn roads previewed and the Accept and Cancel bar at the bottom of the viewport](/img/start/quick-start-connect-accept.png)

8. **Select every road.** **Preview** shows only the selected actors. In the **Outliner**, {kbd}`Ctrl`+click every
   MetaRoad actor.

9. **Look at it.** Click **Preview**.

## Result

![Three roads in the Preview view from three-quarter view: two joined end to end and a third meeting one of them at a built T-junction](/img/start/quick-start-connect-result.png)

Next: [Quick Start: Edit a Junction](/getting-started/QuickStartJunction.md).

## See also

- [Connect Roads by Dragging](/junctions/ConnectByDragging.md)
- [Junction Tool](/create-tools/JunctionTool.md)
- [Junctions](/concepts/Junctions.md)
- [Actors and Grouping](/concepts/ActorsAndGrouping.md)
