# Quick Start: Your First Road

Draw a road, see its mesh, add a lane and bake it. You need an empty level and MetaRoad, Free or Pro.

To look around first, open the sample level `Komenda`, in both editions: [Sample levels](/introduction/Installation.md#sample-levels).

## Steps

1. **Turn the mode on.** Open the level editor's mode list and choose **Meta Road**. The mode panel opens on the left
   with the **Create** palette.

   ![The level editor's mode list open, Meta Road picked, and the mode panel on the left with the Create palette](/img/start/quick-start-mode-list.png)

2. **Start drawing.** In the **Create** palette, click **Spline**.

3. **Draw.** Click four points in the viewport, one after another. {kbd}`Ctrl+Z` takes the last point back.

   ```{video} /img/start/quick-start-draw.mp4
   :autoplay:
   :loop:
   :muted:
   :playsinline:
   ```

4. **Accept.** Click **Create New Actor** in the bar at the bottom of the viewport. The road goes into a new MetaRoad
   actor and stays selected.

   ![A drawn road with its lanes in the Schematic view, selected, and the Create New Actor button in the bar at the bottom of the viewport](/img/start/quick-start-accept.png)

5. **See the mesh.** Click **Preview** at the top of the mode panel. The viewport shows the road's mesh, built live; no
   mesh asset is saved. **Schematic** shows the lanes again.

   ![The same road in the Preview view, its road mesh built](/img/start/quick-start-preview.png)

6. **Add a lane.** Click **Edit → Section** and click a driving lane. Right-click it and choose **Add Lane to Right**. A
   copy of the lane appears beside it, and the preview follows.

   ```{video} /img/start/quick-start-add-lane.mp4
   :autoplay:
   :loop:
   :muted:
   :playsinline:
   ```

7. **Bake, when you need it.** While you shape roads, **Preview** is enough. Bake when you want the road in Play or in
   a packaged game: until then it has no mesh outside the mode. Click **Create → Bake**, then **Bake Selected**.
   [Bake](/baking/BakeStaticMesh.md) has the settings.

   ![The Bake panel in the Create palette with its Bake Selected, Bake All, Clear Selected and Clear All buttons](/img/start/quick-start-bake.png)

## Result

A new actor holds the meshes, named after your MetaRoad actor plus `_Gen`. It is hidden while the **Meta Road** mode is on:
leave the mode to see it. Save with **File → Save All**: the new mesh assets are not saved by themselves.

![The baked road in the level from three-quarter view, the Meta Road mode off](/img/start/quick-start-result.png)

Next: [Quick Start: Connect Roads](/getting-started/QuickStartConnect.md).

## See also

- [Draw Spline Tool](/create-tools/DrawSplineTool.md)
- [Section Mode](/editing/SectionMode.md)
- [Width Mode](/editing/WidthMode.md)
- [Actors and Grouping](/concepts/ActorsAndGrouping.md#how-to-split)
- [The Meta Road Editor Mode](/editor-mode/MetaRoadEditorMode.md)
