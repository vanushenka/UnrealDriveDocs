# Spline Actor Attribute

Spawns an actor along a lane, one in each [segment](/attributes/GenerateAttributes.md), attached to the road's
[generated actor](/baking/BakeStaticMesh.md#what-is-written): lamp posts, traffic lights, interactive props, anything
with its own logic.

![Plain lamp posts, a pole with a ball on top, spawned every 10 m along a road's sidewalk](/img/attributes/spline-actor-lamps.png)

## Where it goes

Any lane, the center lane too.

## Properties

| Property | Default | What it does |
|---|---|---|
| **Actor** | none | The actor class spawned in each segment |
| **Actor to Segment Align** | 0 | Where in its segment the actor stands: 0 the start, 0.5 the middle, 1 the end |

**Length Of Segment** sets the spacing. **Align World Up Vector** keeps poles upright on a sloped road. These,
**Sampler** and the key fields are shared by the whole family: see [Generate Attributes](/attributes/GenerateAttributes.md).

## Make a profile

Make an [Attribute Profile](/profiles/AttributeProfile.md) with the parent **RoadLaneAttributeActorTemplateDescriptor**
and set its **Actor**. It appears in the attribute tree under its own name. Samples: `/MetaRoad/MetaRoad/Profiles/Actors`.

```{tip}
Every segment spawns a whole actor. For hundreds of plain props, such as cones or posts, use
[Spline Component](/attributes/ComponentTemplateAttribute.md): it is much lighter.
```

## See also

- [Generate Attributes](/attributes/GenerateAttributes.md): the shared settings and key fields.
- [Spline Component Attribute](/attributes/ComponentTemplateAttribute.md): components instead of actors.
- [Attribute Profile](/profiles/AttributeProfile.md): make a profile.
- [Attribute Mode](/editing/AttributeMode.md): add it to a lane and place keys.
