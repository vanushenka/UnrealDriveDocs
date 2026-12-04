# Sidewalk Spline Tool {{pro}}

```{note}
**Meta Road** mode → **Create** → **Sidewalk**. Pro only. The tile is gray until one MetaRoad actor with a road is
selected; its tooltip says why after "Not now:". The bar at the bottom of the viewport names the tool
**Draw Sidewalk Spline**.
```

Draw a sidewalk island on the roads of the selected actor: a raised surface inside a closed outline, with a curb around
its edge. It is a [detail spline](/concepts/DetailSplines.md), built into the road's mesh.

```{video} /img/details/sidewalk-spline-draw.mp4
:autoplay:
:loop:
:muted:
:playsinline:
```

## Steps

1. Select the MetaRoad actor and click **Sidewalk**.
2. Click around the island's outline, one click a point. To slide a point before you let go, press and drag. The
   outline closes by itself.
3. Click **Accept** in the bar at the bottom of the viewport. It stays gray until there are three points. **Cancel**
   drops the island.

The new spline is selected. To make an edge follow a lane edge, link its points to the road. Then set **Magnetic
Segment** on the segments between them: [Linking points to the road](/concepts/DetailSplines.md#linking-points-to-the-road).

## Options

| Option | Default | What it does |
|---|---|---|
| **Sidewalk Zone** | Sidewalk | The [zone](/concepts/RoadZones.md) that fills the island: its material, its curb and its **Default Height** (15 cm) |
| **Texture** | -- | [UV angle, scale and shift](/baking/Texturing.md#per-shape-texture-group) of the surface |
| **Tangent Type** | **Broken** | How each placed point bends the outline: **Broken**, **Linear** or **Auto** |

**World Objects**, **Ground Plane** and **Click Offset** set where clicks land:
[Detail Splines](/concepts/DetailSplines.md#where-clicks-land). **Sidewalk Zone** and **Texture** stay on the spline
after Accept, in its Details.

## Per point

Select points and open **Selected Points** > **Point Settings** in the Details panel.

| Setting | Default | What it does |
|---|---|---|
| **Override Height**, **Height** | off, 15 | The surface's height at this point, cm. It ramps between points |
| **Override Curb Profile**, **Curb Profile** | off, none | Another [Curb Profile](/profiles/CurbProfile.md) at this point |
| **Curb Cut** | off | Lowers the curb and the surface behind it to road level around this point (below) |
| **Curb Cut Offset** | 0 | Slides the cut along the outline away from the point, cm |

### Curb cut

![A sidewalk island with its curb lowered into a ramp at one point, where a crossing meets it](/img/details/sidewalk-spline-curb-cut.png)

With **Curb Cut** on, the point shows the cut's settings. They are those of the
[Curb Cut Attribute](/attributes/CurbCutAttribute.md) on a sidewalk lane, with **Depth** in place of **Alpha**: how
far the cut reaches in from the outline, 200 cm by default.

## See also

- [Detail Splines](/concepts/DetailSplines.md)
- [Curb Cut Attribute](/attributes/CurbCutAttribute.md)
- [Curb Profile](/profiles/CurbProfile.md)
- [Road Zones and Zone Types](/concepts/RoadZones.md)
