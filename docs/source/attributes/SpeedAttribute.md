# Speed Attribute

The speed limit along a lane. Each key sets the limit from its place to the next key. It is data only: the road mesh
does not change.

![A two-lane road in Attribute mode with Speed keys on the right lane, the selected key's Max Speed shown in the Selection panel](/img/attributes/speed-attribute-keys.png)

## Properties

| Property | Default | What it does |
|---|---|---|
| **Max Speed** | 15 (54 km/h) | The limit from this key on, in **metres per second** |

| km/h | 30 | 50 | 60 | 90 | 120 |
|---|---|---|---|---|---|
| **Max Speed** | 8.33 | 13.89 | 16.67 | 25 | 33.33 |

## Where you read it

- **PCG** {{pro}}: [Get Road Lane Data](/integrations/PCG.md#get-road-lane-data) gives every point a `MaxSpeed`;
  **Get Road Attribute Keys** gives the keys.
- **C++**: your code reads the lane's keys ([C++ API](/reference/CPP_API.md)).
- The [OpenStreetMap import](/integrations/OpenStreetMap.md) {{pro}} sets Speed from each road's speed limit.

Any lane can take it, the center lane too.

```{important}
**Max Speed** is in m/s, not km/h. A value typed as 50 means 180 km/h.
```

## See also

- [Attribute Mode](/editing/AttributeMode.md): add the attribute and its keys.
- [Attributes](/concepts/Attributes.md): how keys work.
