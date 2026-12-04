# Spline Component Attribute

Repeats a component along a lane, one rigid copy a segment: cones, posts, bollards, signs, lights.

![Traffic cones repeated at an even spacing along a lane](/img/attributes/spline-component-cones.png)

**Spline Component** is a parent: you place a profile made from it. In the Content Browser choose **Meta Road →
Attribute Profile**, pick **RoadLaneAttributeComponentTemplateDescriptor** in **Pick Parent Class**, open the profile
and set **Component Template**. The profile appears in the [attribute tree](/editing/AttributeMode.md) under its own
name.

The components live on the road's generated actor, so they are lighter than [Spline Actor](/attributes/ActorTemplateAttribute.md).
Use Spline Actor when each object needs its own logic or must be selectable on its own.

## Properties

| Property | Default | What it does |
|---|---|---|
| **Component Template** | none | The component class placed once a segment. A spline mesh component is also bent along its segment. |
| **Component to Segment Align** | 0 | Where in its segment the copy stands: 0 the start, 0.5 the middle, 1 the end. |

**Length Of Segment** sets the spacing; **Sampler** set to **Between Keys** places one copy between each two keys. These
and the key fields are shared by the whole family: see [Generate Attributes](/attributes/GenerateAttributes.md).

```{tip}
**Component Template** takes a component class, not a mesh. To place a mesh, make a Blueprint class of a **Static Mesh
Component**, set its mesh there, and pick that class.
```

Samples: `/MetaRoad/MetaRoad/Profiles/Componets`.

## See also

- [Generate Attributes](/attributes/GenerateAttributes.md): the shared settings and key fields.
- [Spline Mesh](/attributes/SplineMeshAttribute.md): one mesh bent along the lane.
- [Attribute Profile](/profiles/AttributeProfile.md): make a profile.
- [Attribute mode](/editing/AttributeMode.md): add it to a lane and place keys.
