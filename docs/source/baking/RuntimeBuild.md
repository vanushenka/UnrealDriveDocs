# Runtime Build

A running game, packaged and with no editor, can make roads, join them into junctions and build their meshes. This page
shows the shortest way to make and build one road, and what a game cannot do.

## What a game can do

| You want | In a game |
|---|---|
| Make a road and build its mesh | Yes: the steps below |
| Join roads, build and edit junctions | Yes: [the Network library](/runtime/NetworkBlueprint.md) |
| Read the built surface | Yes: [the Road Snapshot](/concepts/RoadSnapshot.md#in-a-packaged-game) |
| Add a mark spline {{pro}} | Yes: **Add Mark Spline** |
| Lay lanes from a Road Profile asset | No: make the lanes with **Make Road Lane** and **Make Lane Section** |
| Draw a roundabout, export to ZoneGraph, bake | No: editor only |
| Rewrite the snapshot of a road placed in the editor | No: see [Roads placed in the editor](#roads-placed-in-the-editor) |

## Build a road from Blueprint

![A BeginPlay graph: Spawn Runtime Road, Add Road Spline, Make Road Lane, Make Lane Section, Replace Layout and Build Road in a chain](/img/runtime/runtime-build-blueprint-graph.png)

1. **Spawn Runtime Road** (category **MetaRoad → Runtime**): a new MetaRoad actor made by the game.
2. **Add Road Spline**: **Actor** is that actor, **World Points** the road's points. The road has no lanes yet.
3. **Make Instanced Struct** of **Road Zone Driving** into **Make Road Lane** (**Width Cm**, 350 by default).
4. **Make Lane Section**: **Left Lanes** and **Right Lanes**, each listed from the reference line out.
5. **Replace Layout**: the road and its sections.
6. **Construct Object from Class**: **Meta Road Runtime Build Host**. Keep it in a variable and reuse it.
7. **Build Road**: **Road** is the actor. The mesh is there when the node returns.

Each Network node answers a result. **Done** off means it refused and changed nothing; **Verdict** says why.

The build host has two settings:

| Option | Default | What it does |
|---|---|---|
| **Mesh Output** | **Dynamic Mesh Component** | What each built layer becomes. **Dynamic Mesh Component**: cheap to rebuild, for a road that changes in play. **Transient Static Mesh**: a cheaper draw for roads built once. **None**: the snapshot only, no mesh |
| **Require Runtime Authored** | On | Keeps the snapshot of roads placed in the editor |

A lane's material comes from **Override Material** in its zone (set it in **Make Instanced Struct**). The zone types'
materials in Project Settings exist in the editor only.

## The same in C++

Add `MetaRoad` and `MetaRoadMeshBuild` to your module's dependencies.

```cpp
#include "MetaRoadNetworkLibrary.h"
#include "MetaRoadMeshBuild/MetaRoadRuntimeBuildHost.h"

AMetaRoad* Actor = UMetaRoadRuntimeBuildHost::SpawnRuntimeRoad(this, FTransform::Identity);

URoadSplineComponent* Road = nullptr;
UMetaRoadNetworkLibrary::AddRoadSpline(Actor, { FVector(0, 0, 0), FVector(10000, 0, 0) }, Road);

FInstancedStruct Driving;
Driving.InitializeAs<FRoadZoneDriving>();
const FRoadLane Lane = UMetaRoadNetworkLibrary::MakeRoadLane(Driving, 350.0);
const FRoadNetworkOperationResult Laid = UMetaRoadNetworkLibrary::ReplaceLayout(
    Road, { UMetaRoadNetworkLibrary::MakeLaneSection({ Lane, Lane }, { Lane, Lane }) });
if (!Laid.bDone)
{
    UE_LOG(LogTemp, Warning, TEXT("%s"), *Laid.Verdict);
}

UMetaRoadRuntimeBuildHost* Host = NewObject<UMetaRoadRuntimeBuildHost>(this);
Host->BuildRoad(Actor);
```

The actor builds with the default [build settings](/baking/Triangulation.md); change them through
`UMetaRoadBuildSettings::GetForActor(Actor, true)` before **Build Road**. To react to every built road, subscribe to
`FMetaRoadDelegates::OnRoadSnapshotCommittedDelegate`.

## Junctions in a game

Make them with [the Network library](/runtime/NetworkBlueprint.md). Three rules:

- **Nothing rebuilds by itself.** After a node, call **Build Road** on every actor in its result's **Actors To
  Rebuild**, before **Compile Channel** reads the junction.
- **Remove a road with Remove Road.** A road destroyed directly stays named by its junctions.
- **Move points with Move Road Points**, or call **Sync Joints Of** after you move them or their actor. Otherwise the
  seams come apart.

## Roads placed in the editor

**Build Road** builds the meshes of such a road but keeps its stored snapshot, and says so in the log. The editor built
that snapshot with more than a game has. Untick **Require Runtime Authored** only when you mean to overwrite it.

A junction the game makes between such roads goes into a new MetaRoad actor of its own, which the game builds. The
roads keep their old snapshot, so a cut the game makes in one of them is not in it.

## What costs time

**Build Road** runs to the end before the frame goes on. Its time grows with the road's length and its
[build settings](/baking/Triangulation.md). Build a large network a few actors a frame, not in one call.

## See also

- [The Network Blueprint Library](/runtime/NetworkBlueprint.md)
- [The Road Snapshot](/concepts/RoadSnapshot.md)
- [Console Commands](/runtime/ConsoleCommands.md): `meta.road.ValidateNetwork` checks the network in a game too.
- [The C++ API](/reference/CPP_API.md)
