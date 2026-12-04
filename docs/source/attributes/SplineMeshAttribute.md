# Spline Mesh Attribute

Bends a static mesh along a lane, piece after piece, so it follows every curve and slope: guardrails, barriers, fences,
curbs.

![A plain low rail bent along the edge of a curved road, its pieces meeting without gaps](/img/attributes/spline-mesh-guardrail.png)

## Where it goes

Any lane. On the center lane it spans the whole road.

## Properties

| Property | Default | What it does |
|---|---|---|
| **Static Mesh** | none | The piece bent into each segment |
| **Start Mesh** | none | The first piece of each run (an unbroken row of pieces), such as a guardrail terminal. It keeps its own length along X. Empty: the run starts with **Static Mesh** |
| **End Mesh** | none | The same for the last piece |
| **Body Instance** | `BlockAllDynamic` | Collision of the pieces. Only a bake has it, not the preview |

**Length Of Segment**, **Sampler** and the key fields are shared by the whole family: see
[Generate Attributes](/attributes/GenerateAttributes.md).

- A key with **Skip Segment** splits the lane into several runs, each with its own **Start Mesh** and **End Mesh**.
- A closed loop has no ends and takes neither.
- **Revers Spline Direction** swaps the start and the end.

![A rail in two runs with a gap where a key skips a segment, a yellow end piece closing each run at the gap](/img/attributes/spline-mesh-end-pieces.png)

## Make a profile

Make an [Attribute Profile](/profiles/AttributeProfile.md) with the parent **RoadLaneAttributeSplineMeshDescriptor**
and set its **Static Mesh**. It appears in the attribute tree under its own name. Samples:
`/MetaRoad/MetaRoad/Profiles/SplineMeshes`.

```{tip}
Model the piece along its X axis. A mesh that runs along Y or Z is squeezed into the segment's length.
```

## See also

- [Generate Attributes](/attributes/GenerateAttributes.md): the shared settings and key fields.
- [Spline Component Attribute](/attributes/ComponentTemplateAttribute.md): rigid copies instead of a bent mesh.
- [Attribute Profile](/profiles/AttributeProfile.md): make a profile.
- [Attribute Mode](/editing/AttributeMode.md): add it to a lane and place keys.
