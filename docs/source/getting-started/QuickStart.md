# Quick Start: Your First Road

Draw a road, see its mesh, add a lane and bake it. You need an empty level and MetaRoad, Free or Pro.

To look around first, open the sample level `Komenda` (Free and Pro): [Sample levels](/introduction/Installation.md#sample-levels).

## Steps

1. **Turn the mode on.** Open the level editor's mode list and choose **Meta Road**. The mode panel opens on the left.
   Its tiles sit in four palettes: **Create**, **Edit**, **I/O** and **Misc**.

   ![The level editor's mode list open, Meta Road picked, and the mode panel on the left with the Create palette](/img/start/quick-start-mode-list.png)

2. **Start drawing.** In the **Create** palette, click **Spline**.

3. **Draw.** Click four points in the viewport, one after another. {kbd}`Ctrl+Z` takes the last point back.

   ```{video} /img/start/quick-start-draw.mp4
   :autoplay:
   :loop:
   :muted:
   :playsinline:
   ```

4. **Keep the road.** Click **Create New Actor** in the bar at the bottom of the viewport. The road goes into a new
   [MetaRoad actor](/concepts/ActorsAndGrouping.md), the actor that holds roads, and stays selected. The viewport draws
   its lanes as colored bands: the **Schematic** view. A warning sign with a number at the viewport's top right says, when you
   click it, that the road's [stored data](/concepts/RoadSnapshot.md) is out of date: **Preview** or its **Rebuild** updates it.

   ![A drawn road with its lanes in the Schematic view, selected, and the Create New Actor button in the bar at the bottom of the viewport](/img/start/quick-start-accept.png)

5. **See the mesh.** Click **Preview** at the top of the mode panel. The viewport shows the road's mesh, built live; no
   mesh asset is saved. **Schematic** shows the lanes again.

   ![The same road in the Preview view, its road mesh built](/img/start/quick-start-preview.png)

6. **Open Section mode.** In the **Edit** palette, click **Section**.

7. **Add a lane.** Click a driving lane, then right-click it and choose **Add Lane to Right**. A copy of the lane
   appears beside it, and the preview follows.

   ```{video} /img/start/quick-start-add-lane.mp4
   :autoplay:
   :loop:
   :muted:
   :playsinline:
   ```

8. **Bake, when you need it.** **Preview** is enough while you shape roads. Bake to get the road in Play or in a
   packaged game; before that it has no mesh outside the mode. In the **Create** palette, click **Bake**, then
   **Bake Selected**. [Bake](/baking/BakeStaticMesh.md) has the settings.

   ![The Bake panel in the Create palette with its Bake Selected, Bake All, Clear Selected and Clear All buttons](/img/start/quick-start-bake.png)

## Result

A new actor holds the meshes, named after your MetaRoad actor plus `_Gen`. It is hidden while the **Meta Road** mode is on:
leave the mode to see it.

Save with **File → Save All**: the new mesh assets are not saved by themselves.

![The baked road in the level from three-quarter view, the Meta Road mode off](/img/start/quick-start-result.png)

Next: [Quick Start: Connect Roads](/getting-started/QuickStartConnect.md).

## See also

- [Draw Spline Tool](/create-tools/DrawSplineTool.md)
- [Section Mode](/editing/SectionMode.md)
- [Width Mode](/editing/WidthMode.md)
- [Actors and Grouping](/concepts/ActorsAndGrouping.md#how-to-split)
- [The Meta Road Editor Mode](/editor-mode/MetaRoadEditorMode.md)
