# Spline Component Attribute

Repeats a component along a lane, one rigid copy in each [segment](/attributes/GenerateAttributes.md): cones, posts,
bollards, signs, lights.

![Traffic cones repeated at an even spacing along a lane](/img/attributes/spline-component-cones.png)

## Where it goes

Any lane, the center lane too.

## Properties

| Property | Default | What it does |
|---|---|---|
| **Component Template** | none | The component class placed in each segment. A spline mesh component is also bent along it |
| **Component to Segment Align** | 0 | Where in its segment the copy stands: 0 the start, 0.5 the middle, 1 the end |

**Length Of Segment** sets the spacing. It, **Sampler** and the key fields are shared by the whole family: see
[Generate Attributes](/attributes/GenerateAttributes.md).

The components live on the road's [generated actor](/baking/BakeStaticMesh.md#what-is-written), so they are much lighter than
[Spline Actor](/attributes/ActorTemplateAttribute.md). Use Spline Actor when each object needs its own logic or must be
selectable on its own.

## Make a profile

Make an [Attribute Profile](/profiles/AttributeProfile.md) with the parent
**RoadLaneAttributeComponentTemplateDescriptor** and set its **Component Template**. It appears in the attribute tree
under its own name. Samples: `/MetaRoad/MetaRoad/Profiles/Componets`.

```{tip}
**Component Template** takes a component class, not a mesh. To place a mesh, make a Blueprint class of a **Static Mesh
Component**, set its mesh there, and pick that class.
```

## See also

- [Generate Attributes](/attributes/GenerateAttributes.md): the shared settings and key fields.
- [Spline Mesh Attribute](/attributes/SplineMeshAttribute.md): one mesh bent along the lane.
- [Attribute Profile](/profiles/AttributeProfile.md): make a profile.
- [Attribute Mode](/editing/AttributeMode.md): add it to a lane and place keys.
