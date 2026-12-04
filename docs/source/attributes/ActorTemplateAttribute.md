# Spline Actor Attribute

Spawns an actor along a lane, one a segment, attached to the road's generated actor: lamp posts, traffic lights,
interactive props, anything with its own logic.

![Street lamps spawned at an even spacing along the edge of a road](/img/attributes/spline-actor-lamps.png)

**Spline Actor** is a parent: you place a profile made from it. In the Content Browser choose **Meta Road → Attribute
Profile**, pick **RoadLaneAttributeActorTemplateDescriptor** in **Pick Parent Class**, open the profile and set
**Actor**. The profile appears in the [attribute tree](/editing/AttributeMode.md) under its own name.

## Properties

| Property | Default | What it does |
|---|---|---|
| **Actor** | none | The actor class spawned once a segment. |
| **Actor to Segment Align** | 0 | Where in its segment the actor stands: 0 the start, 0.5 the middle, 1 the end. |

**Length Of Segment** sets the spacing; **Sampler** set to **Between Keys** spawns one actor between each two keys.
**Align World Up Vector** keeps poles upright on a sloped road. These and the key fields are shared by the whole family:
see [Generate Attributes](/attributes/GenerateAttributes.md).

```{tip}
Every segment spawns a whole actor. For hundreds of plain props, such as cones or posts, use
[Spline Component](/attributes/ComponentTemplateAttribute.md): it places components and is much lighter.
```

Samples: `/MetaRoad/MetaRoad/Profiles/Actors`.

## See also

- [Generate Attributes](/attributes/GenerateAttributes.md): the shared settings and key fields.
- [Spline Component](/attributes/ComponentTemplateAttribute.md): components instead of actors.
- [Attribute Profile](/profiles/AttributeProfile.md): make a profile.
- [Attribute mode](/editing/AttributeMode.md): add it to a lane and place keys.
