# Speed Attribute

The speed limit along a lane, from each key to the next. It is data only: the road mesh does not change.

![A two-lane road in Attribute mode with Speed keys on the right lane, the selected key's Max Speed shown in the Selection panel](/img/attributes/speed-attribute-keys.png)

## Where it goes

Any lane, the center lane too.

## Properties

| Property | Default | What it does |
|---|---|---|
| **Max Speed** | 15 (54 km/h) | The limit from this key on, in m/s |

Common limits in m/s:

| km/h | 30 | 50 | 60 | 90 | 120 |
|---|---|---|---|---|---|
| **Max Speed** | 8.33 | 13.89 | 16.67 | 25 | 33.33 |

## Where you read it

- **PCG** {{pro}}: [Get Road Lane Data](/integrations/PCG.md#get-road-lane-data) gives every point a `MaxSpeed`;
  **Get Road Attribute Keys** gives the keys.
- **C++**: read the lane's keys with the [C++ API](/reference/CPP_API.md).
- [OpenStreetMap Import](/integrations/OpenStreetMap.md) {{pro}} sets Speed from each road's speed limit.

```{important}
**Max Speed** is in m/s, not km/h. A value typed as 50 means 180 km/h.
```

## See also

- [Attribute Mode](/editing/AttributeMode.md): add the attribute and its keys.
- [Attributes](/concepts/Attributes.md): how keys work.
