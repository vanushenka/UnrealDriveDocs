# Generate Attributes

Generate attributes place geometry along a lane, following every curve and slope: guardrails, fences, lamp posts. The
lane is cut into segments, and each segment gets one piece.

![A lane cut into equal segments between two keys, one guardrail piece in each, the run drifting sideways from one key to the next](/img/attributes/generate-segments.svg)

(types)=
## The kinds

Each is a parent: you make an [Attribute Profile](/profiles/AttributeProfile.md) from it, and the profile appears in
the [attribute tree](/editing/AttributeMode.md) under its own name.

| Parent | Each segment gets | For |
|---|---|---|
| [Spline Mesh](/attributes/SplineMeshAttribute.md) | A static mesh bent into the segment | Guardrails, barriers, curbs |
| [Spline Component](/attributes/ComponentTemplateAttribute.md) | A rigid component | Cones, posts, signs |
| [Spline Actor](/attributes/ActorTemplateAttribute.md) | A spawned actor | Lamp posts, props with logic |
| **Generate** | What your Blueprint builds: see the [Blueprint API](/attributes/GenerateBlueprintAPI.md) | Anything else |

[Lofting](/attributes/LoftingAttribute.md) {{pro}} sweeps one continuous mesh instead of pieces; it shares the key
fields below.

## Profile settings

| Setting | Default | What it does |
|---|---|---|
| **Length Of Segment** | 1500 | The spacing in cm. All segments come out equal, close to this. |
| **Sampler** | **By Length of Segment** | **Between Keys**: one segment between each two keys, so N keys give N−1 pieces. |
| **Align World Up Vector** | off | Keeps pieces upright on a slope, for poles and signs. |
| **Revers Spline Direction** | off | Turns the pieces to face the other way. |
| **Attribute Value Template** | -- | The key fields a new attribute's first key starts with. |

## Key fields

Each key says where across the lane the run stands and how it is shaped there.

![A lane from above with three anchors: Alpha 0 at the inner edge, 0.5 in the middle, 1 at the outer edge, and Left Width and Right Width measured from the middle one](/img/attributes/generate-alignment.svg)

| Field | Default | Between keys | What it does |
|---|---|---|---|
| **Alignment** | **Fixed (Use Alpha)** | held | **Auto (Geometric Center)** puts the run in the lane's middle and ignores **Alpha**. |
| **Alpha** | 0.5 | blended | Where across the lane: 0 the inner edge, 1 the outer edge. On the center lane: 0 the road's left edge, 0.5 the reference line, 1 the right edge. |
| **Scale** | 1, 1 | blended | X across the road, Y up. |
| **Offset** | 0, 0 | blended | A shift in cm: X across the road, Y up. |
| **Roll** | 0 | blended | A tilt around the road's direction, in degrees. |
| **Is Reverse** | off | held | Mirrors the piece left to right. |
| **Skip Segment** | off | held | Leaves a gap from this key to the next, such as at a junction mouth. |
| **Override Left Width**, **Override Right Width** | off | held | Replace the lane's width on that side with **Left Width** / **Right Width** (500 cm), measured from the run. |

```{important}
Dragging a profile from the Content Browser onto a lane that already carries it replaces that attribute's keys with
one key at the lane's start.
```

Samples of **Generate**: `/MetaRoad/MetaRoad/Profiles/Custom`.

## See also

- [Generate Attributes: Blueprint API](/attributes/GenerateBlueprintAPI.md): build your own.
- [Attribute Profile](/profiles/AttributeProfile.md): make a profile.
- [Attribute mode](/editing/AttributeMode.md): add it to a lane and place keys.
- [Attributes](/concepts/Attributes.md): how attributes work.
