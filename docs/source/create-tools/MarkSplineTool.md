# Mark Spline Tool {{pro}}

```{note}
**Meta Road** mode → **Create** → **Mark**. Pro only. The tile is grey until one MetaRoad actor with a road is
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
| A stripe along the spline | **Mark Profile** | A profile | **Override Mark Profile** |
| Chevron islands where lanes split or merge | **Chevron Profile** | **Draw Chevron Marking** on a point | **Override Chevron Profile** |
| A shape stamped at a spacing, such as an arrow | **Polygon Profile** | A profile | **Override Polygon Profile** |
| A zone filling the inside | **Looped Road Zone** | A closed spline | -- |
| Lines painted across the inside | **Fill Pattern** | A closed spline and a **Mark** | -- |

Each group is in the tool's options and, after Accept, in the spline's Details. A per-point override (**Selected
Points** > **Point Settings**) replaces the group for the segment leaving that point, or for its chevron island.

## Options

| Option | Default | What it does |
|---|---|---|
| **Tangent Type** | **Broken** | How each placed point bends the curve: **Broken**, **Linear** or **Auto** |
| **Closed Loop** | off | Closes the spline. The fill and the pattern need it |
| **World Objects**, **Ground Plane**, **Click Offset** | on, on, 5 | Clicks land on objects, else on the plane through the origin, raised by the offset (cm) |

**Mark Profile**

| Option | Default | What it does |
|---|---|---|
| **Profile Source** | **Use Preset** | The **Profile** asset, or (**Use Custom**) a **Custom Profile** set here |
| **Profile** | `solid_150` in the tool | A [Mark Profile](/profiles/MarkProfile.md) asset: width, dashes, material |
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
| **Default Size**, **Default Offset**, **Default Reverse Direction** | 1000, 0, off | Tool only: each new point's island length, start from the point (cm), and chevrons pointing to the wide end |

**Polygon Profile**

| Option | Default | What it does |
|---|---|---|
| **Profile** | none | A [Road Polygon Profile](/profiles/PolygonProfile.md) asset, stamped along the spline and turned with it |
| **Interval** | 500 | Distance between stamps, cm, measured along the whole spline |

**Looped Road Zone** (the tool's labels; in Details **Draw Looped Zone** and **Looped Road Zone**)

| Option | Default | What it does |
|---|---|---|
| **Draw** | off | Fills the inside of a closed spline |
| **Road Zone** | Driving | The zone that fills it |
| **Texture** | -- | UV angle, scale and shift of the fill |
| **Surface Mode** | `Surface` | Details only. A painted island wants `Inlay` |

**Fill Pattern**

| Option | Default | What it does |
|---|---|---|
| **Pattern** | **None** | **Waffle (Box Junction)**: two sets of lines crossing; **Diagonal Hatch (Guide Island)**: one set |
| **Mark** | none | The **Mark Profile** group drawn along every line |
| **Cell Size (cm)** | 200 | Distance between lines |
| **Orientation**, **Angle (deg)** | **World Axes**, 0 | The lines' angle, from the world axes or the loop's long axis (**Loop Axis**). A guide island: **Loop Axis**, 45 |
| **Shift (cm)**, **Inset (cm)** | 0 | Slide the grid; keep line ends off the outline |

## Traps

- No chevrons: **Draw** was off when you drew. Tick **Draw Chevron Marking** per point.
- No pattern: **Mark** in **Fill Pattern** is empty until you set it.

## See also

- [Detail Splines](/concepts/DetailSplines.md)
- [Mark Profile](/profiles/MarkProfile.md)
- [Polygon Profile](/profiles/PolygonProfile.md)
