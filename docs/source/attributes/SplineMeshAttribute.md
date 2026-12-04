# Spline Mesh Attribute

Bends a static mesh along a lane, piece after piece, so it follows every curve and slope: guardrails, barriers, fences,
curbs.

![A guardrail bent along a curved road, its pieces meeting without gaps](/img/attributes/spline-mesh-guardrail.png)

**Spline Mesh** is a parent: you place a profile made from it. In the Content Browser choose **Meta Road → Attribute
Profile**, pick **RoadLaneAttributeSplineMeshDescriptor** in **Pick Parent Class**, open the profile and set
**Static Mesh**. The profile appears in the [attribute tree](/editing/AttributeMode.md) under its own name. It goes on
any lane and on the center lane, where it spans the whole road.

## Properties

| Property | Default | What it does |
|---|---|---|
| **Static Mesh** | none | The piece bent into each segment. |
| **Start Mesh** | none | The first piece of every run, such as a guardrail terminal. It keeps its own length along X. Empty: the run starts with **Static Mesh**. |
| **End Mesh** | none | The same for the last piece. |
| **Body Instance** | `BlockAllDynamic` | The collision of the pieces. The live preview has none; the bake has it. |

**Length Of Segment**, **Sampler** and the key fields (where across the lane, scale, offset, roll) are shared by the
whole family: see [Generate Attributes](/attributes/GenerateAttributes.md).

A key with **Skip Segment** splits the lane into several runs; each run gets its own **Start Mesh** and **End Mesh**.
A closed loop has no ends and takes neither. **Revers Spline Direction** swaps the start and the end.

![A guardrail run with a sloped terminal piece at each end and a gap where a key skips a segment](/img/attributes/spline-mesh-end-pieces.png)

```{tip}
Model the piece along its X axis. A mesh that runs along Y or Z is squeezed into the segment's length.
```

Samples: `/MetaRoad/MetaRoad/Profiles/SplineMeshes`.

## See also

- [Generate Attributes](/attributes/GenerateAttributes.md): the shared settings and key fields.
- [Spline Component](/attributes/ComponentTemplateAttribute.md): rigid copies instead of a bent mesh.
- [Attribute Profile](/profiles/AttributeProfile.md): make a profile.
- [Attribute mode](/editing/AttributeMode.md): add it to a lane and place keys.
