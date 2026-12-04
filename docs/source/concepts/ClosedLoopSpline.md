# Closed-Loop Splines

A road closed into a ring can fill its middle with a road zone. Use it for refuge islands, pedestrian platforms, and markings
painted on the road such as arrows or a crossing's fill.

![Three closed loops on a road: a raised refuge island, a painted crossing fill and a painted arrow](/img/roads/closed-loop-uses.png)

## Draw one

In the [Draw Spline Tool](/create-tools/DrawSplineTool.md), tick **Loop** and pick a **Looped Road Zone** of
[kind](/concepts/RoadZones.md#road-zones-per-surface) **RoadZoneDriving** or **RoadZoneSidewalk**. Clear **Draw Profile** for a fill without lanes, such as an island: a
profile lays its lanes round the ring. Click the outline point by point and accept. The [Roundabout Tool](/create-tools/RoundaboutTool.md) {{pro}}
draws a ring the same way.

```{video} /img/roads/closed-loop-draw.mp4
:autoplay:
:loop:
:muted:
:playsinline:
```

To close a road you already have, select it and tick **Spline** → **Closed Loop** in the **Details** panel. A road whose
points cannot make a ring, such as points all on one line, is refused with the reason.

## Set the fill

In **Section** mode, click inside the loop: the mode panel shows **Looped Fill**. The same values are in the road's
**Details**, under **Road** → **Road Layout**.

| Setting | Default | What it does |
|---|---|---|
| **Road Zone** (called **Looped Road Zone** in **Details**) | none | The road zone that fills the loop, and its settings below it |
| **Texture**: **Angle**, **Scale**, **Shift** | 0, 1, 0 | The fill's texture: its turn in degrees; a multiplier on the road's [texture density](/baking/Texturing.md#uv-density), 1 matches the road; a slide in world cm |
| **Surface Mode** (**Details** only) | **Surface** | **Surface** for real ground, such as an island; **Inlay** for a painted arrow. **Overlay** is built as **Inlay**. See [Surface Mode](/concepts/RoadZones.md#surface-mode) |

More on the fill's texture: [Per-shape Texture group](/baking/Texturing.md#per-shape-texture-group).

```{tip}
Keep a loop in the same actor and **Sub Group** as the road it lies on. They are then built and baked as one surface
without seams ([Actors and Grouping](/concepts/ActorsAndGrouping.md#how-to-split)).
```

## See also

- [Road Zones and Zone Types](/concepts/RoadZones.md)
- [Draw Spline Tool](/create-tools/DrawSplineTool.md)
- [Actors and Grouping](/concepts/ActorsAndGrouping.md)
