# Mark Spline Tool {{pro}}

```{note}
**Meta Road** mode → **Create** → **Mark**. Pro only. The tile is gray until one MetaRoad actor with a road is
selected; its tooltip says why after "Not now:". The bar at the bottom of the viewport names the tool
**Draw Mark Spline**.
```

Draw markings on the roads of the selected actor: lines, chevron islands, stamped arrows, box patterns. The result
is a [detail spline](/concepts/DetailSplines.md), built into the road's mesh.

```{video} /img/details/mark-spline-draw.mp4
:autoplay:
:loop:
:muted:
:playsinline:
```

## Steps

1. Select the MetaRoad actor and click **Mark**.
2. Set what to draw in the options (below). The preview shows the real marking.
3. Click to add a point; press and drag to slide it before you let go.
4. Click **Accept** in the bar at the bottom of the viewport (two points at least), or **Cancel**.

To make the marking follow the road as you edit it,
[link its points to the road](/concepts/DetailSplines.md#linking-points-to-the-road).

## What one spline can draw

![A mark spline's five features on a junction: a stripe, a chevron island, stamped arrows, a filled island and a box pattern](/img/details/mark-spline-features.png)

| Feature | Group | Needs | Per point |
|---|---|---|---|
| A stripe along the spline | **Mark Profile** | A **Profile** set | **Override Mark Profile** |
| Chevron islands where lanes split or merge | **Chevron Profile** | **Draw Chevron Marking** on a point | **Override Chevron Profile** |
| A shape stamped at a spacing, such as an arrow | **Polygon Profile** | A **Profile** set | **Override Polygon Profile** |
| A zone filling the inside | **Looped Road Zone** | A closed spline | -- |
| Lines painted across the inside | **Fill Pattern** | A closed spline and a **Mark** | -- |

Each group is in the tool's options and, after Accept, in the spline's Details. A per-point override replaces the group
for the segment leaving that point, or for its chevron island. Find it in **Selected Points** > **Point Settings**.

## Options

| Option | Default | What it does |
|---|---|---|
| **Tangent Type** | **Broken** | How each placed point bends the curve: **Broken**, **Linear** or **Auto** |
| **Closed Loop** | off | Closes the spline. The fill and the pattern need it |

**World Objects**, **Ground Plane** and **Click Offset** set where clicks land:
[Detail Splines](/concepts/DetailSplines.md#where-clicks-land).

**Mark Profile**

| Option | Default | What it does |
|---|---|---|
| **Profile Source** | **Use Preset** | The **Profile** asset, or (**Use Custom**) a **Custom Profile** set here |
| **Profile** | `solid_150` when the tool starts | A [Mark Profile](/profiles/MarkProfile.md) asset: width, dashes, material |
| **Override Material** | off | Another material for this stripe only |

**Chevron Profile**

| Option | Default | What it does |
|---|---|---|
| **Draw** | off | Tool only: ticks **Draw Chevron Marking** on every point you place |
| **Section Size** | 100 | Depth of one chevron band, cm |
| **Section Interval** | 200 | Gap between bands, cm |
| **Road Zone** | Marking | The bands' [zone](/concepts/RoadZones.md), hence material |
| **Texture** | -- | [UV angle, scale and shift](/baking/Texturing.md#per-shape-texture-group) |
| **Surface Mode** | `Overlay` | [How the bands enter the road mesh](/baking/Overlays.md#surface-mode) |
| **Default Size** | 1000 | Tool only: the island length of each new point, cm |
| **Default Offset** | 0 | Tool only: where that island starts, from the point, cm |
| **Default Reverse Direction** | off | Tool only: the chevrons of each new point point to the island's wide end |

**Polygon Profile**

| Option | Default | What it does |
|---|---|---|
| **Profile** | none | A [Road Polygon Profile](/profiles/PolygonProfile.md) asset, stamped along the spline and turned with it |
| **Interval** | 500 | Distance between stamps, cm, measured along the whole spline |

**Looped Road Zone.** In the tool the options are **Draw** and **Road Zone**; in Details, **Draw Looped Zone** and
**Looped Road Zone**.

| Option | Default | What it does |
|---|---|---|
| **Draw** | off | Fills the inside of a closed spline |
| **Road Zone** | Driving | The zone that fills it |
| **Texture** | -- | UV angle, scale and shift of the fill |
| **Surface Mode** | `Surface` | Details only. A painted island needs `Inlay` ([Surface Mode](/baking/Overlays.md#surface-mode)) |

**Fill Pattern**

| Option | Default | What it does |
|---|---|---|
| **Pattern** | **None** | **Waffle (Box Junction)**: two sets of lines crossing; **Diagonal Hatch (Guide Island)**: one set |
| **Mark** | none | The mark profile of the pattern's lines. Empty: no lines are drawn |
| **Cell Size (cm)** | 200 | Distance between lines |
| **Orientation**, **Angle (deg)** | **World Axes**, 0 | The lines' angle, counted from the world axes or from the loop's long axis (**Loop Axis**). For a guide island: **Loop Axis** and 45 |
| **Shift (cm)**, **Inset (cm)** | 0 | Slide the grid; keep line ends off the outline |

## Traps

- No chevrons: **Draw** was off when you drew. Tick **Draw Chevron Marking** per point.
- No pattern: **Mark** in **Fill Pattern** is empty until you set it.

## See also

- [Detail Splines](/concepts/DetailSplines.md)
- [Mark Profile](/profiles/MarkProfile.md)
- [Road Polygon Profile](/profiles/PolygonProfile.md)
