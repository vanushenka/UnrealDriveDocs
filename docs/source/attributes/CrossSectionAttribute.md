# Cross Section Attribute

Lowers the driving surface toward its edges, a gutter, so water runs off the road. Keys blend smoothly, so the gutter
deepens and fades along the road.

![A road cut across in Preview, its driving surface curving down into a gutter at both curbs](/img/attributes/cross-section-attribute-gutter.png)

```{important}
Nothing changes until the road's build settings allow it: tick
[Edge Profile](/baking/Triangulation.md#cross-section) and set
[Surface Density Mode](/baking/Triangulation.md#density) to anything but **None**. Both are off by default.
```

## Where it goes

On the center lane only: click the center line, then add the attribute. It shapes the whole width of the road.

## Properties

| Property | Default | Slider | What it does |
|---|---|---|---|
| **Depth** | 30 cm | 0 to 50 | How far the surface drops at the edge. 0 is flat |
| **Falloff Width** | 150 cm | 1 to 1000 | How far in from the edge the drop reaches; beyond it the surface is flat |
| **Exponent** | 2 | 0.05 to 5 | The shape: 1 a straight slope, 2 gentle inside and steep at the edge, 0.5 the reverse |

You can type values past the slider's end.

![Three edge profiles with one Depth and Falloff Width, drawn at Exponent 2, 1 and 0.5](/img/attributes/cross-section-attribute-exponent.svg)

The edges are those of the whole driving surface of the road: a lane line inside it is no edge and stays flat. Where
roads meet, each road's gutter blends into the next.

```{tip}
Keep **Triangle Size**, or **Edge Triangle Size** with **Edge Density** on, well below **Falloff Width**: 50 against
150. With too few vertices across the drop, every **Exponent** looks the same.
```

## See also

- [Triangulation](/baking/Triangulation.md#cross-section): **Edge Profile** and surface density.
- [Attribute Mode](/editing/AttributeMode.md): add the attribute and its keys.
- [Sidewalk Height Attribute](/attributes/SidewalkHeightAttribute.md): a sidewalk's height along the road.
