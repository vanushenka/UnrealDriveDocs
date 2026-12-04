# Sidewalk Height Attribute

Raises or lowers a sidewalk along its length, for ramps and slopes. Between keys the height blends smoothly, so two
keys make a ramp.

![A sidewalk in Preview stepping down from 15 cm to road level between two Sidewalk Height keys](/img/attributes/sidewalk-height-attribute-ramp.png)

## Where it goes

| On | Select |
|---|---|
| A sidewalk lane: its **Road Zone** is a sidewalk | The lane |
| A sidewalk ring: a closed road filled with sidewalk ([Closed-Loop Splines](/concepts/ClosedLoopSpline.md)) | Its center lane |

## Properties

| Property | Default | Range | What it does |
|---|---|---|---|
| **Height** | 15 cm | −100 to 100 cm | The sidewalk's height above the road at this key, in place of the lane's [Default Height](/concepts/RoadZones.md#road-zones-per-surface) |

```{important}
Keys closer together than the sidewalk mesh's own points give a hard step, not a slope. Space the keys out, or use a
[Curb Cut](/attributes/CurbCutAttribute.md) {{pro}}, which stays sharp however short it is.
```

## See also

- [Attribute Mode](/editing/AttributeMode.md): add the attribute and its keys.
- [Road Zones and Zone Types](/concepts/RoadZones.md): the sidewalk's **Default Height**.
- [Curb Cut Attribute](/attributes/CurbCutAttribute.md) {{pro}}: a dropped curb at a crossing.
