# Performance

```{note}
**Edit → Project Settings → Plugins → MetaRoad Editor → Performance**. Project settings, shared by everyone on the project.
```

A large network seen from far away slows the editor down. So the **Schematic** view draws less as the camera moves
away, and nothing past a second distance.

Only the level viewports' drawing changes. Road data, [baked meshes](/baking/BakeStaticMesh.md), the **Preview** mesh
and [Landscape](/integrations/Landscape.md) do not. Asset and Blueprint editors, the
[Road Profile](/profiles/RoadProfile.md) preview, Play In Editor and packaged games draw in full.

![The same network from far away, side by side: on the left at full detail with every lane line, on the right simplified to fills only](/img/bake/performance-levels.png)

## My roads disappear when I zoom out

That is the cull threshold. Zoom back in, raise **Visualization Cull Distance** (perspective) or
**Visualization Cull World Per Pixel** (Top, Front, Side), or turn **Enable View LOD** off.

**Road Always Visible** in the [Visibility](/misc/Visibility.md) panel does not stop this: distance culling applies
inside the **Meta Road** mode and outside it.

## The three levels

| Level | What is drawn |
|---|---|
| **Full** | Everything: lane fills, lane and section lines, the selected road's direction arrow, crosswalk outlines and middle lines, detail spline outlines |
| **Simplified** | The fills only. Roads and detail splines can still be clicked |
| **Culled** | Nothing. The road cannot be clicked in the viewport; pick it in the Outliner |

Each road, crosswalk and detail spline is judged on its own, in each viewport. A far road drops out while the junction
under the camera keeps full detail. There is no fade.

## Settings

| Setting | Default | What it does |
|---|---|---|
| **Enable View LOD** | on | Off draws everything in full at any distance. The four settings below turn gray |
| **Visualization Cull Distance** | 150000 cm (1.5 km) | Perspective viewports: beyond this camera distance nothing is drawn |
| **Visualization Simplify Distance** | 40000 cm (400 m) | Perspective viewports: beyond this distance only fills are drawn |
| **Visualization Cull World Per Pixel** | 120 | Top, Front and Side (orthographic) viewports: when one screen pixel covers more than this many cm, nothing is drawn |
| **Visualization Simplify World Per Pixel** | 30 | Top, Front and Side viewports: above this, only fills are drawn |

![The Performance category of Project Settings at MetaRoad Editor, its five settings at their defaults](/img/bake/performance-settings.png)

Perspective viewports use the two distances. Top, Front and Side viewports use the two per-pixel values, because zooming
does not move their camera.

A larger viewport keeps full detail over more of the world. At 30 cm per pixel, a Top view 1920 pixels wide shows full
detail across about 580 m.

Set them by eye. Zoom out to where you work, then raise the matching value until the schematic comes back. Keep each
simplify value below its cull value.

## Where it applies

- **Road splines**: fills, lane and section lines, the direction arrow.
- **Crosswalks** {{pro}}: the outline and middle line go at **Simplified**; the stripe fill stays until **Culled**.
- **Mark** and **Sidewalk** detail splines: the outline goes at **Simplified** only where a fill is drawn in its place,
  so an open mark line keeps its line until **Culled**.

## See also

- [Visibility](/misc/Visibility.md)
- [The Meta Road Editor Mode](/editor-mode/MetaRoadEditorMode.md#schematic-and-preview)
- [Bake](/baking/BakeStaticMesh.md)
