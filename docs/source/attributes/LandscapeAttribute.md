# Landscape Attribute {{pro}}

Changes how the road shapes the Unreal landscape from place to place along it: a wider flattened band at a junction, a
softer slope into a hillside, less paint where the road runs onto a bridge.

![The flattened band and its slope widening around one key and narrowing again after it](/img/attributes/landscape-band.png)

It goes on the center lane only and shapes the landscape around the whole road, never the road mesh. Its keys replace
the road's own landscape settings at each place; between keys the values blend smoothly. On a section without it, the
road's settings hold. See [Landscape](/integrations/Landscape.md) for those settings and for how the road shapes the
landscape.

## Properties

| Property | Default | What it does |
|---|---|---|
| **Layer Factor** | 1 | Width of the painted layer's fade, as a fraction (0 to 1) of **Side Falloff**. 0 ends the paint at the flattened band's edge. |
| **Side Falloff** | 1000 | Distance in cm over which the landscape eases sideways back to its own shape. |
| **Side Offset** | 0 | Widens (positive) or narrows (negative) the flattened band beyond the outer lane edges, in cm. |
| **Height Offset** | 50 | How far below the road surface the landscape is placed, in cm. |

```{tip}
In the **Generated Mesh** fit mode a negative **Side Offset** counts as 0: the band cannot be narrowed there.
```

## See also

- [Landscape](/integrations/Landscape.md): the road's landscape settings and fit modes.
- [Attribute mode](/editing/AttributeMode.md): add and edit keys along a lane.
- [Attributes](/concepts/Attributes.md): how attributes work.
