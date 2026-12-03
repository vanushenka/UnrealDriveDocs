# Generate Attributes — Blueprint API

Reference for building your **own** Generate attribute in Blueprint. `URoadLaneAttributeGenerateDescriptor`
(display name **Generate**) is the base class of every [Generate attribute](/attributes/GenerateAttributes.md); it
generates nothing by itself. The mesh pipeline reads the lane's keys, walks the anchor path, splits it into
segments, and calls your Blueprint events so you can emit whatever geometry you want — no C++ required.

![The Generate Attribute Blueprint, overriding the GenerateAsset event](/img/generate-attribute-api.png)

## The generation lifecycle

Three events fire, in this order:

| Event | Fires | Use it to |
|-------|-------|-----------|
| **`BeginGenerateAsset`** | once per output actor | Prepare the actor — typically create the one component that all segments will share. |
| **`GenerateAsset`** | once per segment | Emit the geometry for that segment. |
| **`EndGenerateAsset`** | once per output actor | Finalize what `BeginGenerateAsset` created (rebuild an instanced-mesh tree, bounds, …). |

```{image} /img/generate-lifecycle.svg
:align: center
:width: 620px
:alt: BeginGenerateAsset fires once per output actor, GenerateAsset once per segment, EndGenerateAsset once at the end; all three reach the same generated component through the Get Or Add Generated Component node.
```

"Once per output actor" is exact: a road split into several [sub-groups](/concepts/Workflow.md) bakes into several
meshes but still into a **single** `_Gen` actor, and the Begin/End pair fires once for it — not once per sub-group. In
the live preview each build target is its own actor, so the pair fires once per preview rebuild.

```{important}
The descriptor is a **shared default object** — one instance for the whole editor, used by every road at once. A
Blueprint variable set on it would be overwritten by the next road, so **never store the component you created in a
variable**. Hand it from `BeginGenerateAsset` to `GenerateAsset` with
[Get Or Add Generated Component](#creating-components-that-persist) instead: it identifies the component by a tag on
the actor, which is per-actor state and therefore safe.
```

## What `GenerateAsset` receives

The event fires once for every segment the pipeline produced along the lane:

| Parameter | Type | Meaning |
|-----------|------|---------|
| `SplineMeshParams` | `FReferenceSplineMeshParams` | The road-aware geometry of **this one segment** (detailed below). |
| `TargetActor` | `AActor` | The **output** actor to build on — the generated `_Gen` actor when baking, a temporary actor in the live preview. Not the road actor itself. |
| `bIsPreview` | `bool` | `true` during a live in-editor preview build, `false` for the final bake. Keep preview work cheap — skip collision and expensive setup. |

`BeginGenerateAsset` and `EndGenerateAsset` receive the same `TargetActor` and `bIsPreview`, just without the segment.

`GenerateAsset()` is a `const` Blueprint event: it doesn't return anything and shouldn't mutate the descriptor — it
**builds** geometry onto `TargetActor` each time it is called, either by
[creating a component](#creating-components-that-persist) or by spawning an actor and attaching it.

## `FReferenceSplineMeshParams` — one segment

`FReferenceSplineMeshParams` is everything you need to place geometry for a single segment. The pipeline has already
resolved the anchor (Alignment / Alpha), the lane width, and the per-key transform channels into a plain **Hermite
spline segment** plus the lane widths at each end:

| Field | Meaning |
|-------|---------|
| `StartPos` / `EndPos` | Segment endpoints, in the road actor's local space. |
| `StartTangent` / `EndTangent` | Hermite tangents — the segment curves smoothly between them. |
| `StartScale` / `EndScale` · `StartRoll` / `EndRoll` · `StartOffset` / `EndOffset` | The per-key `Scale` / `Roll` / `Offset` transform, resolved for this segment. |
| `StartLeftWidth` / `StartRightWidth` · `EndLeftWidth` / `EndRightWidth` | Distance [cm] from the anchor to the left / right lane boundary at each end — use these to size geometry to the lane. |
| `bIsRunStart` / `bIsRunEnd` | This segment fills the terminal window at the first / last segment of a run. **Always false in a Blueprint descriptor** — reserving that window is a C++ step, so [Start / End Mesh](/attributes/SplineMeshAttribute.md) is available to the built-in Spline Mesh type and to C++ subclasses only. |

It **extends** `FSplineMeshParams`, so it drops straight into a `USplineMeshComponent` (its `SplineParams`) — that is
exactly how the built-in [Spline Mesh](/attributes/SplineMeshAttribute.md) type works.

```{image} /img/generate-segment.svg
:align: center
:width: 620px
:alt: One segment is a Hermite spline (StartPos/EndPos plus tangents) carrying the lane widths at each end; the two helper functions sample a transform and the widths at any point along it.
```

## Placing geometry along a segment

Because a segment is a curved span, you rarely want the raw endpoints — you want a point *along* it. Two static
Blueprint-callable helpers on the base class do the math for you (both take `Alpha` in `[MinT, MaxT]`, default `0..1`):

- **`CalcSliceTransformAtSplineOffset(SplineMeshParams, Alpha)`** → `FTransform` — the world transform at fractional
  position `Alpha` along the segment (`0` = start, `0.5` = middle, `1` = end). It applies the same offset / roll / scale
  blending as a spline mesh, so a mesh or actor placed there sits flush with the road. This is how the
  [Component](/attributes/ComponentTemplateAttribute.md) and [Actor](/attributes/ActorTemplateAttribute.md) types place
  their object (via `ComponentToSegmentAlign` / `ActorToSegmentAlign`).
- **`CalcWidthsAtSplineOffset(SplineMeshParams, Alpha)`** → `FVector2D(LeftWidth, RightWidth)` — the interpolated lane
  half-widths at that same point. Use it to stretch geometry across the lane or to place objects at the lane edges.

## Creating components that persist

```{warning}
**Do not use Unreal's built-in "Add Component" node here.** A component added that way is marked as
*construction-script created*. The generated actor has no construction script to recreate it, so Unreal deletes it
again at the first opportunity — moving the actor, editing any property, reloading the level, undoing, or pressing
Play. The symptom is confusing: the component renders, never appears in the actor's Details panel, and then silently
disappears.
```

Use these nodes instead. They set the component up the same way the built-in attribute types do, so it shows up in the
Details panel, survives every rebuild, is saved with the level, and exists in Play:

| Node | Behavior | Use in |
|------|-----------|--------|
| **`Get Or Add Generated Component`** | Creates the component on the first call, finds it on every later one. The `Was Created` output tells you which happened. | One component shared by the whole run: created in `BeginGenerateAsset`, fetched back in `GenerateAsset`. |
| **`Add Generated Component`** | Always creates another component. | One component **per segment**, from `GenerateAsset` — what the built-in [Spline Mesh](/attributes/SplineMeshAttribute.md) type does. |
| **`Get Default Component`** | Finds only, never creates — returns nothing if it does not exist yet. | Branching on "did I already prepare this actor?" |
| **`Spawn Generated Actor`** | Spawns an actor of the given class, attaches it to the target and **returns it**, typed to the class you passed — so the next node can configure it. Returns nothing if the target or the class is empty. The transform is relative to the target actor — exactly what `CalcSliceTransformAtSplineOffset` returns. | One **actor** per segment, from `GenerateAsset` — what the built-in [Actor Template](/attributes/ActorTemplateAttribute.md) type does. |

All of them take the **Target Actor** and the **Component Class** (or **Actor Class**) you want. The two that create
components also take the event's **Is Preview** pin — preview components are made without collision, so previews
stay cheap.

```{warning}
Unreal's own **SpawnActor** nodes cannot be placed in a descriptor Blueprint (it has no world of its own), and the
editor-only **Spawn Actor From Class** the older samples used no longer compiles there. Replace it with
`Spawn Generated Actor`: **Target Actor** from the event, the same **Actor Class**, and the transform straight from
`Calc Slice Transform At Spline Offset` — the attach step is built in.
```

They identify the component by a **tag** they put on it. The two creating nodes expose that tag on a `Tag` pin in
their advanced (collapsed) section, and you normally leave it alone: when empty it defaults to your descriptor's own
class, which is unique per attribute. Set it explicitly only when **one** descriptor creates **several** components
and has to tell them apart — for example posts and rails. `Get Default Component` always looks up that default tag.

```{note}
`Add Generated Component` exists because `Get Or Add Generated Component` cannot make one component per segment: the
tag is the component's identity, and `GenerateAsset` has no segment number to build a unique tag from, so it would
keep handing you the first segment's component.

If a single descriptor uses **both** patterns — a shared component plus per-segment ones — give at least one of them
an explicit `Tag`, otherwise they share the default tag and a lookup may return the wrong one.
```

```{note}
**In a game**, `Build Road` (the runtime build host) can build a road into an actor again, and several roads into one
actor. There every node works **per road**: what it creates or spawns belongs to the road being built, and
`Get Or Add Generated Component` / `Get Default Component` find that road's shared component only. Rebuilding a road
replaces all of it — the shared component too, so `Was Created` is true again — and leaves the other roads' alone.
```

## Build your own generate type

1. **Create the asset** — an [Attribute Profile](/profiles/AttributeProfile.md) with **RoadLaneAttributeGenerateDescriptor**
   (**Generate**) as the parent class, as shown in [Create new Attribute](/attributes/GenerateAttributes.md#create-new-attribute) above.
2. **Set the descriptor defaults**: `LengthOfSegment` (segment density), `Sampler` — **By Length of Segment** for a
   continuous run, **Between Keys** for exactly one object per key interval (point objects) — `bAlignWorldUpVector`
   (vertical props like poles and signs), `bReversSplineDirection`, and the `AttributeValueTemplate` (default Alignment
   / Alpha).
3. **Override the events** in the Blueprint graph, picking the pattern that fits:

   - *One component per segment* — override `GenerateAsset` only. Per call: place it with
     `CalcSliceTransformAtSplineOffset`, size it to the lane with `CalcWidthsAtSplineOffset`, and create it with
     **`Add Generated Component`**.
   - *One shared component* (instanced meshes, a single procedural mesh) — create it in `BeginGenerateAsset` with
     **`Get Or Add Generated Component`**, feed it from `GenerateAsset` with the same node, and finalize it in
     `EndGenerateAsset`.
   - *One actor per segment* — override `GenerateAsset` only and call **`Spawn Generated Actor`** with the
     transform from `CalcSliceTransformAtSplineOffset`.

   Branch on `bIsPreview` to keep the preview lightweight, and do one-time setup (assigning the mesh, materials) under
   the `Was Created` output so it does not run for every segment.
4. **Use it** — add the profile to a lane and place keys in the [Attribute sub-mode](/editing/AttributeMode.md).

For example, an attribute that scatters an instanced mesh along the lane is three nodes: `Get Or Add Generated
Component` (class = `InstancedStaticMeshComponent`) in `BeginGenerateAsset`, with the mesh assigned under
`Was Created`; the same node in `GenerateAsset` followed by **Add Instance** fed from
`CalcSliceTransformAtSplineOffset`; and, for a hierarchical instanced mesh, **Build Tree If Outdated** in
`EndGenerateAsset`.

## See also

- [Generate Attributes](/attributes/GenerateAttributes.md) — the attribute family and how it follows the lane.
- [Attribute Profile](/profiles/AttributeProfile.md) — creating the asset this Blueprint lives in.
- [Attribute Mode](/editing/AttributeMode.md) — placing keys once your type exists.
