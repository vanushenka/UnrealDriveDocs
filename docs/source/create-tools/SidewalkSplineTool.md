# Sidewalk Spline Tool {{pro}}

```{note}
**Meta Road** mode → **Create** → **Sidewalk**. Pro only. The tile is grey until one MetaRoad actor with a road is
selected; its tooltip says why after "Not now:". The bar at the bottom of the viewport names the tool
**Draw Sidewalk Spline**.
```

Draw a sidewalk island on the roads of the selected actor: a raised surface inside a closed outline, with a curb round
its edge. It is a [detail spline](/concepts/DetailSplines.md), built into the road's mesh.

```{video} /img/details/sidewalk-spline-draw.mp4
:autoplay:
:loop:
:muted:
:playsinline:
```

## Steps

1. Select the MetaRoad actor and click **Sidewalk**.
2. Click round the island's outline. Press and drag to place a point and slide it before you let go. The outline is
   always closed.
3. Click **Accept** in the bar at the bottom of the viewport; it needs three points. **Cancel** drops the island.

The new spline is selected. To make its edge run along a lane edge, link its points to the road and mark the
segments between them **Magnetic Segment**:
[Linking points to the road](/concepts/DetailSplines.md#linking-points-to-the-road).

## Options

| Option | Default | What it does |
|---|---|---|
| **Sidewalk Zone** | Sidewalk | The [zone](/concepts/RoadZones.md) that fills the island: its material, its **Default Height** (15 cm) and its curb |
| **Texture** | -- | [UV angle, scale and shift](/baking/Texturing.md#per-shape-texture-group) of the surface |
| **Tangent Type** | **Broken** | How each placed point bends the outline: **Broken**, **Linear** or **Auto** |
| **World Objects** | on | Clicks land on objects in the level |
| **Ground Plane** | on | Where nothing is hit, clicks land on the plane through the origin |
| **Click Offset** | 5 | Height of the points above the surface hit, cm |

**Sidewalk Zone** and **Texture** stay on the spline after Accept, in its Details.

## Per point

Select points and open **Selected Points** > **Point Settings** in the Details panel.

| Setting | Default | What it does |
|---|---|---|
| **Override Height**, **Height** | off, 15 | The surface's height at this point, cm. It ramps between points |
| **Override Curb Profile**, **Curb Profile** | off, none | Another [Curb Profile](/profiles/CurbProfile.md) at this point |
| **Curb Cut** | off | Lowers the curb and the surface behind it to road level round this point (below) |
| **Curb Cut Offset** | 0 | Slides the cut along the outline away from the point, cm |

### Curb cut

![A sidewalk island with its curb lowered into a ramp at one point, where a crossing meets it](/img/details/sidewalk-spline-curb-cut.png)

| Setting | Default | What it does |
|---|---|---|
| **Is Cross** | off | A crossing cut: the **Width A** shape all the way in; **Width B** and **Falloff B** are ignored |
| **Width A**, **Falloff A** | 200, 50 | The fully lowered width at the curb, and the ramp on each side of it, cm |
| **Width B**, **Falloff B** | 200, 0 | The same at the cut's far edge, so the cut can narrow, cm |
| **Depth** | 200 | How far the cut reaches in from the outline, cm |
| **Mesh Density** | 4 | How dense the ramp's mesh is, 1 to 10 |
| **Smooth** | off | Rounded ramps instead of straight ones |

The settings are those of the [Curb Cut attribute](/attributes/CurbCutAttribute.md) on a sidewalk lane, and the ramp
is the same.

## Traps

- **Accept** stays grey with fewer than three points.

## See also

- [Detail Splines](/concepts/DetailSplines.md)
- [Curb Cut Attribute](/attributes/CurbCutAttribute.md)
- [Curb Profile](/profiles/CurbProfile.md)
- [Road Zones](/concepts/RoadZones.md)
