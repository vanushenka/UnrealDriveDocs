# Road Zone Attribute

Changes what a lane is paved with over a stretch, without a new section: a patch of other asphalt, a painted stretch, a
length with its own texture density. Each key sets the surface from its place to the next key; nothing blends.

![A driving lane in Preview whose surface turns to another material after a Road Zone key part-way along it](/img/attributes/road-zone-attribute-stretch.png)

## Properties

Each override has a tick box; only ticked ones apply.

| Property | Default | What it does |
|---|---|---|
| **Zone Type** | none | The [zone type](/concepts/RoadZones.md) of the stretch. **None** keeps the lane's own and applies only the overrides |
| **Override Material** | off | Another mesh material for the stretch |
| **Override Decal** | off | Has no effect |
| **Override Priority** | off | Where surfaces overlap, the higher priority wins the material |
| **Override UVDensity** | off | Texture density of the stretch, in UV units per cm |

To end the stretch, add a key with **Zone Type** at **None** and every override off.

A lane takes it; the center lane does not.

```{important}
The kind of surface and its curb stay the lane's: a driving lane stays a driving lane, a sidewalk keeps its height and
curbs. To change them along the road, add a [section](/editing/SectionMode.md) instead.
```

In **Schematic** the stretch takes the color of its **Zone Type**. A key that changes only an override looks the same
there: check it in **Preview**.

## See also

- [Road Zones](/concepts/RoadZones.md): zone types, and how the material is chosen.
- [Zone Graph](/integrations/ZoneGraph.md#which-lanes-with-which-tags) {{pro}}: each stretch becomes a lane
  of its own.
- [Attribute Mode](/editing/AttributeMode.md): add the attribute and its keys.
