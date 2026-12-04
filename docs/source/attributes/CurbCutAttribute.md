# Curb Cut Attribute {{pro}}

Drops the curb where a sidewalk meets a crossing or a driveway. The key marks the middle of the cut; the sidewalk ramps
down around it and the curb drops with it. The cut makes its own vertices, so it stays sharp however short it is.

![A sidewalk in Preview with a curb cut: the curb drops to road level over a flat bottom, with a ramp on each side](/img/attributes/curb-cut-attribute-ramp.png)

## Where it goes

| On | Select | How far in the cut reaches |
|---|---|---|
| A sidewalk lane: its **Road Zone** is a sidewalk | The lane | **Alpha**, a share of the lane's width |
| A sidewalk ring: a closed road filled with sidewalk ([Closed-Loop Splines](/concepts/ClosedLoopSpline.md)) | Its center lane | **Depth**, in cm into the ring |

Other lanes do not take it. On a ring, a cut near the road's start point carries on past it.

## Properties

The *A* values shape the cut at the curb, the *B* values at its far side; the cut blends from one to the other. Equal
values give straight sides; a smaller **Width B** gives a wedge, as under a driveway.

![A curb cut seen from above, with Width A and Falloff A at the curb, Width B and Falloff B at the far side, and Alpha across the lane](/img/attributes/curb-cut-attribute-shape.svg)

| Property | Default | Range | What it does |
|---|---|---|---|
| **Is Cross** | off | | A cut right across the sidewalk, as at a crossing: the *A* values all the way in. **Width B**, **Falloff B** and **Alpha** are then unused |
| **Width A** | 200 cm | 10 to 1000 cm | Length of the flat bottom along the curb. The key is in its middle |
| **Falloff A** | 50 cm | 10 to 1000 cm | Length of the ramp on each side of the bottom, at the curb |
| **Width B** | 200 cm | 10 to 1000 cm | Length of the flat bottom at the far side |
| **Falloff B** | 0 cm | 10 to 1000 cm | Length of the ramp on each side, at the far side |
| **Alpha** | 0.5 | 0.1 to 1 | Lane only: how far across the lane the cut reaches. 0.5 is the middle, 1 the outer edge |
| **Depth** | 200 cm | 10 to 10000 cm | Ring only: how far into the ring the cut reaches |
| **Mesh Density** | 4 | 1 to 10 | How finely each slope is divided |
| **Smooth** | off | | Rounded slopes instead of straight ones |

```{important}
**Alpha** works only on a lane, **Depth** only on a ring. Editing the other one changes nothing.
```

## On a sidewalk spline

A point of a [Sidewalk spline](/create-tools/SidewalkSplineTool.md#curb-cut) can carry the same cut, with the
same properties.

## Finding the ramp from PCG

[Project To Road](/integrations/PCG.md#project-to-road) gives each point `bOnRamp` and `DistanceToCurbCut`. Use them to
keep bollards and planters off a ramp; a height read between the lane's samples misses a short ramp.

## See also

- [Sidewalk Height Attribute](/attributes/SidewalkHeightAttribute.md): a longer slope along the sidewalk.
- [Attribute Mode](/editing/AttributeMode.md): add the attribute and its keys.
