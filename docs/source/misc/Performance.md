# Performance

```{note}
**Edit → Project Settings → Plugins → MetaRoad Editor → Performance**. Project settings, shared by everyone on the project.
```

The **Schematic** view draws lane fills, lane and section lines, crosswalk outlines and detail spline outlines every frame,
in every open viewport. On a large network seen from far away that is thousands of lines for a picture a few pixels tall.
So the schematic draws less as the camera moves away, and nothing past a second distance.

This changes only what the editor draws. Road data, [baked meshes](/baking/BakeStaticMesh.md), the **Preview** mesh and
[Landscape](/integrations/Landscape.md) are not affected.

![The same network from far away: at full detail with every lane line, and simplified to fills only](/img/bake/performance-levels.png)

## The three levels

| Level | What is drawn |
|---|---|
| **Full** | Everything: lane fills, lane and section lines, the selected road's direction arrow, crosswalk outlines and center lines, detail spline outlines |
| **Simplified** | The fills only. Roads and detail splines can still be clicked |
| **Culled** | Nothing. The road cannot be clicked in the viewport; pick it in the Outliner |

Each road, crosswalk and detail spline is measured on its own bounds, from its nearest point, in each viewport. A far road
drops out while the junction under the camera keeps full detail. The level switches exactly at the threshold, with no fade.

## Settings

| Setting | Default | What it does |
|---|---|---|
| `Enable View LOD` | on | Off draws everything at full detail at any distance. The four settings below grey out |
| `Visualization Cull Distance` | 150000 cm (1.5 km) | Perspective viewports: beyond this camera distance nothing is drawn |
| `Visualization Simplify Distance` | 40000 cm (400 m) | Perspective viewports: beyond this distance only fills are drawn |
| `Visualization Cull World Per Pixel` | 120 | Top, Front and Side viewports: above this many cm of world per screen pixel nothing is drawn |
| `Visualization Simplify World Per Pixel` | 30 | Top, Front and Side viewports: above this, only fills are drawn |

![The Performance category of the MetaRoad Editor project settings](/img/bake/performance-settings.png)

Perspective viewports use the two distances; orthographic viewports use the two per-pixel values, since zooming them
does not move the camera. A larger viewport therefore keeps full detail over more of the world: at 30 cm per pixel, a
1920-pixel-wide Top view stays at full detail up to about 580 m across.

Set them by eye: zoom out to where you work, and raise the matching value until the schematic comes back. Keep each
*simplify* value below its *cull* value.

## Where it applies

- **Road splines**: fills, lane and section lines, the direction arrow.
- **Crosswalks** {{pro}}: the outline and center line go at **Simplified**; the stripe fill stays until **Culled**.
- **Mark** and **Sidewalk** detail splines {{pro}}: the outline goes at **Simplified** only where a fill is drawn in its
  place, so an open mark line keeps its line until **Culled**.

Only the level viewports are affected. Asset and Blueprint editors, the [Road Profile](/profiles/RoadProfile.md) preview,
Play In Editor and packaged games always draw in full.

## My roads disappear when I zoom out

That is the cull threshold. Zoom back in, raise `Visualization Cull Distance` (perspective) or
`Visualization Cull World Per Pixel` (Top, Front, Side), or turn `Enable View LOD` off.

```{important}
**Road Always Visible** in the [Visibility](/misc/Visibility.md) panel does not override this: distance culling applies
inside the **Meta Road** mode and outside it.
```

## See also

- [Visibility](/misc/Visibility.md)
- [The Meta Road Editor Mode](/editor-mode/MetaRoadEditorMode.md#schematic-and-preview)
- [Baking (Mesh Generation)](/baking/BakeStaticMesh.md)
