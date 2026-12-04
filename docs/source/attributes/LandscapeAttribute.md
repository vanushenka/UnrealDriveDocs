# Landscape Attribute {{pro}}

Changes how the road shapes the Unreal landscape from place to place: a wider flattened band at a junction, a softer
slope into a hillside, less layer paint where the road runs onto a bridge.

![The flattened band and its slope widening around one key and narrowing again after it](/img/attributes/landscape-band.png)

## Where it goes

The center lane only. It shapes the landscape around the whole road, never the road mesh.

## Properties

The road flattens a band of landscape under itself and eases the sides back. The keys replace the road's own
[Landscape](/integrations/Landscape.md) settings at their place and blend between keys. A section without the attribute
keeps the road's settings.

| Property | Default | What it does |
|---|---|---|
| **Layer Factor** | 1 | How far the layer paint fades out, as a share (0 to 1) of **Side Falloff**. 0 ends the paint at the band's edge |
| **Side Falloff** | 1000 cm | How far sideways the landscape eases back to its own shape |
| **Side Offset** | 0 cm | Widens (positive) or narrows (negative) the band beyond the outer lane edges. In the **Generated Mesh** fit mode a negative value counts as 0 |
| **Height Offset** | 50 cm | How far below the road surface the landscape is placed |

## See also

- [Landscape](/integrations/Landscape.md): the road's landscape settings and fit modes.
- [Attribute Mode](/editing/AttributeMode.md): add and edit keys along a lane.
- [Attributes](/concepts/Attributes.md): how attributes work.
