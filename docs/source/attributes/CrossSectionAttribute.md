# Cross Section Attribute

Lowers the driving surface toward its edges, like a gutter, so water runs off. Keys blend smoothly, so the gutter
deepens and fades along the road.

![A road cut across in Preview, its driving surface curving down into a gutter at both curbs](/img/attributes/cross-section-attribute-gutter.png)

## Where it goes

The center lane only, the line between the left and right lanes: select it, or the section, then add the attribute.
It shapes the whole width of the road.

## Properties

| Property | Default | Slider | What it does |
|---|---|---|---|
| **Depth** | 30 cm | 0 to 50 cm | How far the surface drops at the edge. 0 is flat |
| **Falloff Width** | 150 cm | 1 to 1000 cm | How far in from the edge the drop reaches; beyond it the surface is flat |
| **Exponent** | 2 | 0.05 to 5 | The shape: 1 a straight slope, 2 gentle inside and steep at the edge, 0.5 the reverse |

You can type values past the slider's end.

![Three edge profiles with one Depth and Falloff Width, drawn at Exponent 2, 1 and 0.5](/img/attributes/cross-section-attribute-exponent.svg)

Only the outer edges of the driving surface drop; edges between its lanes stay flat. Sidewalks and everything else
beyond the curb sink by the full **Depth**, so the curb keeps its height. Where roads meet, their gutters blend into
each other.

```{important}
Nothing changes until the road's build settings allow it: tick **Edge Profile** and set **Surface Density Mode** to
anything but **None** ([Triangulation](/baking/Triangulation.md#cross-section)). Both are off by default.
```

```{tip}
Keep **Triangle Size** (or **Edge Triangle Size** with **Edge Density** on) well below **Falloff Width**, for example
50 against 150. Otherwise every **Exponent** looks the same.
```

## See also

- [Triangulation](/baking/Triangulation.md#cross-section): **Edge Profile** and surface density.
- [Attribute Mode](/editing/AttributeMode.md): add the attribute and its keys.
- [Sidewalk Height Attribute](/attributes/SidewalkHeightAttribute.md): a sidewalk's height along the road.
