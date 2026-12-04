# Generate Attributes

Generate attributes place geometry along a lane, following every curve and slope: guardrails, fences, lamp posts. The
lane is cut into segments, and each segment gets one piece. An unbroken row of pieces is a run.

![A lane cut into equal segments between two keys, one guardrail piece in each, the run drifting sideways from one key to the next](/img/attributes/generate-segments.svg)

## Where it goes

Any lane, the center lane too.

(types)=
## The kinds

Each is a parent you make an [Attribute Profile](/profiles/AttributeProfile.md) from. Each segment gets:

- [Spline Mesh](/attributes/SplineMeshAttribute.md): a static mesh bent into it;
- [Spline Component](/attributes/ComponentTemplateAttribute.md): a rigid component;
- [Spline Actor](/attributes/ActorTemplateAttribute.md): a spawned actor;
- **Generate**: what your Blueprint builds ([Generate Attributes: Blueprint API](/attributes/GenerateBlueprintAPI.md)).

[Lofting](/attributes/LoftingAttribute.md) {{pro}} sweeps one continuous mesh instead of pieces; it shares the key
fields below.

## Profile settings

| Setting | Default | What it does |
|---|---|---|
| **Length Of Segment** | 1500 cm | The spacing. All segments come out equal, close to this |
| **Sampler** | **By Length of Segment** | **By Length of Segment**: segments of about **Length Of Segment**. **Between Keys**: one segment between each two keys, so N keys give N−1 pieces |
| **Align World Up Vector** | off | Keeps pieces upright on a slope, for poles and signs |
| **Revers Spline Direction** | off | Turns the pieces to face the other way |
| **Attribute Value Template** | -- | The key fields a new attribute's first key starts with |

## Key fields

Each key says where across the lane the run stands and how it is shaped there.

![A lane from above with three anchors: Alpha 0 at the inner edge, 0.5 in the middle, 1 at the outer edge, and Left Width and Right Width measured from the middle one](/img/attributes/generate-alignment.svg)

| Field | Default | From key to key | What it does |
|---|---|---|---|
| **Alignment** | **Fixed (Use Alpha)** | held | **Auto (Geometric Center)** puts the run in the lane's middle and ignores **Alpha** |
| **Alpha** | 0.5 | blended | Where across the lane: 0 the inner edge, 1 the outer edge. On the center lane: 0 the road's left edge, 0.5 the reference line, 1 the right edge |
| **Scale** | 1, 1 | blended | X across the road, Y up |
| **Offset** | 0, 0 | blended | A shift in cm: X across the road, Y up |
| **Roll** | 0 | blended | A tilt around the road's direction, in degrees |
| **Is Reverse** | off | held | Mirrors the piece left to right |
| **Skip Segment** | off | held | Leaves a gap from this key to the next, such as at a junction mouth |
| **Override Left Width**, **Override Right Width** | off; **Left Width**, **Right Width** 500 cm | held | Use **Left Width** / **Right Width** instead of the lane's width on that side, measured from the run |

Samples of **Generate**: `/MetaRoad/MetaRoad/Profiles/Custom`.

## See also

- [Generate Attributes: Blueprint API](/attributes/GenerateBlueprintAPI.md): build your own.
- [Attribute Profile](/profiles/AttributeProfile.md): make a profile.
- [Attribute Mode](/editing/AttributeMode.md): add it to a lane and place keys.
- [Attributes](/concepts/Attributes.md): how attributes work.
