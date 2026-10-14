# Building Roads at Runtime

The mesh build is a **runtime** module, so a running game — packaged, no editor — can create a road, build its
surface and read its [snapshot](/concepts/RoadSnapshot.md). This is for roads **created at runtime**: a road
authored in the editor is baked, not rebuilt in the game (see [the rule](#editor-roads-are-not-rebuilt) below).

<!-- ![A road spawned and built from Blueprint at BeginPlay, drawn as dynamic mesh components](/img/runtime-road.png) -->

## Two nodes and a setting

| | Meaning |
|---|---------|
| **Spawn Runtime Road** (World Context, Transform) | Spawns an `AMetaRoad` declared *runtime-authored* — the supported way to make a road in a game |
| **Build Road** (Road, Target Actor) | Builds the road **synchronously** and puts its meshes on the road actor (or on `Target Actor` if given). Also commits the snapshot |
| `Mesh Output` | What each built layer becomes — see below |

`Build Road` lives on a **Meta Road Runtime Build Host** object: *Construct Object* one, set `Mesh Output`, and
keep it for as many roads as you like.

| `Mesh Output` | Becomes | Use when |
|---------------|---------|----------|
| **Dynamic Mesh Component** *(default)* | One `UDynamicMeshComponent` per layer piece — no asset, collision from the mesh, cheap to rebuild | The road may change during play |
| **Transient Static Mesh** | An in-memory `UStaticMesh` per piece, drawn by a static mesh component | Many roads built once; the cheaper draw path |
| **None** | Nothing — the data only | The snapshot is the point (projection, PCG) and something else draws the road |

```{note}
The build is synchronous by design — a game that spawned a road wants to drive on it now. Cost grows with the
road, so build a network in pieces rather than in one call if a frame budget matters.
```

## Filling the lanes

The road's lanes are its **road layout** — sections and lanes on each `URoadSplineComponent`, exactly what
[Section Mode](/editing/SectionMode.md) edits. Blueprint can read it but not write it, so authoring lanes at
runtime is C++ (add `MetaRoad` and `MetaRoadMeshBuild` to your module's dependencies):

```cpp
AMetaRoad* Road = UMetaRoadRuntimeBuildHost::SpawnRuntimeRoad(this, Transform);

URoadSplineComponent* Spline = NewObject<URoadSplineComponent>(Road);
Spline->OnComponentCreated();
Road->AddInstanceComponent(Spline);
Spline->AttachToComponent(Road->GetRootComponent(), FAttachmentTransformRules::KeepRelativeTransform);
Spline->RegisterComponent();
Spline->SetSplinePoints(Points, ESplineCoordinateSpace::Local);

// One section, two driving lanes on each side, stored inside-out.
FRoadLaneSection& Section = Spline->RoadLayout.Sections.AddDefaulted_GetRef();
for (int32 i = 0; i < 2; ++i)
{
    FRoadLane Lane;
    Lane.RoadZone.InitializeAs<FRoadZoneDriving>();
    Lane.Width.AddKey(0.0, 350.0); // cm, constant along the lane
    Section.Left.Add(Lane);
    Section.Right.Add(Lane);
}
Spline->UpdateRoadLayout();

UMetaRoadRuntimeBuildHost* Host = NewObject<UMetaRoadRuntimeBuildHost>(this);
Host->BuildRoad(Road); // meshes on the road actor, snapshot committed
```

A road spawned this way builds with the default [build settings](/baking/Triangulation.md); change them through
`UMetaRoadBuildSettings::GetForActor(Road, true)` before building. Materials come from `Override Material` on each
[Road Zone](/concepts/RoadZones.md#road-zones-per-surface) — the Zone Type defaults from Project Settings are
editor-only. Every [attribute type](/concepts/Attributes.md) is available; the
[detail splines](/concepts/DetailSplines.md) and [crosswalks](/create-tools/DrawCrosswalkTool.md) are not.

## Editor roads are not rebuilt

Calling `Build Road` on a road placed in the editor **builds its meshes but leaves its stored snapshot alone**, and
says so in the log. The editor built that road with things the game does not have — detail splines, crosswalks,
the zone-type materials — so a runtime rebuild would replace a good snapshot with a poorer one, silently.
**Untick** `Require Runtime Authored` on the host to turn the protection off; do that only when overwriting
really is the intent.

## After the build

- **Blueprint** — [Make Road Projector](/concepts/RoadSnapshot.md#in-a-packaged-game) on the new road to query
  the surface; in a PCG graph, the PCG nodes *(Pro)* read it.
- **C++** — `FMetaRoadDelegates::OnRoadSnapshotCommittedDelegate` fires once per built road; subscribe to it to
  regenerate whatever depends on the surface.

## See also

- [The Road Snapshot](/concepts/RoadSnapshot.md) — what a build produces besides meshes.
- [Baking](/baking/BakeStaticMesh.md) — the editor route to permanent assets.
- [The Road Model](/concepts/RoadModel.md) — sections, lanes and zones, which is what the C++ above fills.
