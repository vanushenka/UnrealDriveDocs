# Generate Attributes: Blueprint API

Reference for building your own [Generate attribute](/attributes/GenerateAttributes.md) in Blueprint, with no C++.
Make an [Attribute Profile](/profiles/AttributeProfile.md) with **RoadLaneAttributeGenerateDescriptor** (**Generate**)
as its parent. The build cuts the lane into segments and calls your events; you put the geometry on the actor it hands
you.

![A Generate profile's Blueprint graph: the GenerateAsset event feeding Calc Slice Transform At Spline Offset and Add Generated Component](/img/attributes/generate-blueprint-graph.png)

## The events

| Event | Fires | Use it to |
|---|---|---|
| **BeginGenerateAsset** | Once per output actor, before the first segment | Make the one component every segment shares. |
| **GenerateAsset** | Once per segment | Build that segment's geometry. |
| **EndGenerateAsset** | Once per output actor, after the last segment | Finish what Begin made: an instanced mesh's tree, bounds. |

![BeginGenerateAsset once, GenerateAsset once per segment, EndGenerateAsset once; all three reach the same component through Get Or Add Generated Component](/img/attributes/generate-blueprint-lifecycle.svg)

| Pin | Type | Meaning |
|---|---|---|
| **Spline Mesh Params** | `FReferenceSplineMeshParams` | This segment, below. **GenerateAsset** only. |
| **Target Actor** | `AActor` | The actor to build on: the generated actor on **Bake**, a temporary actor in the preview. Not the road's own actor. |
| **Is Preview** | `bool` | True in the live preview. Keep preview work cheap. |

A road split into several [sub groups](/concepts/ActorsAndGrouping.md) bakes into one generated actor, and
Begin and End fire once for it. In the preview each sub group is its own actor and the pair fires for each, at every
rebuild.

```{important}
Your profile's Blueprint runs as one shared object, used by every road at once. Never keep a component or anything
else in a variable of it: the next road overwrites it. Find your component again with
[Get Or Add Generated Component](#nodes-that-make-components).
```

## One segment: `FReferenceSplineMeshParams`

Positions are in the target actor's local space. Each segment's start equals the previous segment's end, so pieces
swept from them meet without a gap.

| Field | Meaning |
|---|---|
| `StartPos`, `EndPos` | The segment's ends. |
| `StartTangent`, `EndTangent` | The tangents at the ends; the segment curves between them. |
| `StartScale`, `EndScale` · `StartOffset`, `EndOffset` | The keys' **Scale** and **Offset** at each end. |
| `StartRoll`, `EndRoll` | The keys' **Roll** at each end, in radians. |
| `StartLeftWidth`, `StartRightWidth` · `EndLeftWidth`, `EndRightWidth` | Distance in cm from the run to the lane's left and right edge at each end. |
| `bAlignWorldUpVector` | The profile's **Align World Up Vector**. |
| `bIsRunStart`, `bIsRunEnd` | True where a run's first or last segment is kept for an end piece. Only the built-in [Spline Mesh](/attributes/SplineMeshAttribute.md) reserves one; in a Generate Blueprint both are always false. |

![One segment as a curve from StartPos to EndPos with its two tangents, the lane's left and right widths at each end, and a point at Alpha 0.5 with its transform](/img/attributes/generate-blueprint-segment.svg)

## Nodes for placing geometry

| Node | Returns |
|---|---|
| **Calc Slice Transform At Spline Offset** (**Spline Mesh Params**, **Alpha**) | The transform at a point along the segment, relative to the target actor: **Alpha** 0 the start, 0.5 the middle, 1 the end. It applies offset, roll and scale as a spline mesh does, so a piece placed there sits flush with the road. |
| **Calc Widths At Spline Offset** (**Spline Mesh Params**, **Alpha**) | The lane's left and right width at that point, as X and Y. |

Both take **Min T** and **Max T** (0 and 1) for the range **Alpha** runs over.

(creating-components-that-persist)=
## Nodes that make components

```{important}
Do not use Unreal's **Add Component** node here. A component made that way is deleted at the next move, property edit,
level load, undo or Play: it renders for a while, never shows in the Details panel, then disappears.
```

| Node | What it does | Use it in |
|---|---|---|
| **Get Or Add Generated Component** | Makes the component on the first call, finds it on every later one. **Out Was Created** says which. | One component for the whole run: made in **BeginGenerateAsset**, fetched in **GenerateAsset**. |
| **Add Generated Component** | Makes another component at every call. | One component per segment, from **GenerateAsset**, as Spline Mesh does. |
| **Get Default Component** | Finds only; returns nothing if there is none yet. | Asking "is this actor prepared?" |
| **Spawn Generated Actor** | Spawns an actor of **Actor Class**, attaches it to the target actor and returns it. The transform is relative to the target actor, as **Calc Slice Transform At Spline Offset** gives it. | One actor per segment, as Spline Actor does. |

Every node takes **Target Actor** and the class to make. The two that make components also take **Is Preview**: preview
components have no collision. Unreal's own **SpawnActor** nodes cannot be placed in this Blueprint; use **Spawn Generated
Actor**.

The nodes find a component by a tag. Leave the **Tag** pin (in the node's advanced section) empty: it then is your
profile's class, unique to it. Set it only when one profile makes several components it must tell apart, such as posts
and rails. **Get Default Component** finds only the component made with an empty tag.

In a game, [Build Road](/baking/RuntimeBuild.md) can build a road into an actor again, and several roads into one actor.
There everything the nodes make belongs to the road being built: a rebuild replaces it, the shared component too, and
leaves the other roads' alone.

## Build your own

1. Make the profile and set its [settings](/attributes/GenerateAttributes.md#profile-settings): **Length Of
   Segment**, **Sampler** (**Between Keys** for one object per key interval), **Align World Up Vector**.
2. Override the events in the profile's graph, by the pattern you need:
   - **One component per segment:** in **GenerateAsset**, place it with **Calc Slice Transform At Spline Offset**, size
     it with **Calc Widths At Spline Offset**, make it with **Add Generated Component**.
   - **One shared component** (an instanced mesh, one procedural mesh): make it in **BeginGenerateAsset** with **Get Or
     Add Generated Component**, feed it from **GenerateAsset** with the same node, finish it in **EndGenerateAsset**.
   - **One actor per segment:** in **GenerateAsset**, call **Spawn Generated Actor** with the transform from **Calc
     Slice Transform At Spline Offset**.
3. Do one-time setup, such as the mesh and materials, under **Out Was Created**, so it does not run for every segment.
4. Add the profile to a lane and place keys in [Attribute mode](/editing/AttributeMode.md).

For example, an instanced mesh scattered along the lane takes three nodes: **Get Or Add Generated Component** (class
**Instanced Static Mesh Component**, mesh set under **Out Was Created**) in **BeginGenerateAsset**; the same node and
**Add Instance**, fed from **Calc Slice Transform At Spline Offset**, in **GenerateAsset**; and, for a hierarchical
instanced mesh, **Build Tree If Outdated** in **EndGenerateAsset**. The sample **InstancedmeshSample** in
`/MetaRoad/MetaRoad/Profiles/Custom` is built this way.

## See also

- [Generate Attributes](/attributes/GenerateAttributes.md): the family, its settings and key fields.
- [Attribute Profile](/profiles/AttributeProfile.md): make the profile this Blueprint lives in.
- [Attribute mode](/editing/AttributeMode.md): place keys once your type exists.
