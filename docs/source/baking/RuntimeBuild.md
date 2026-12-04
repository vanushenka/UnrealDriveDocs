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

Put the graph in any Blueprint, for example on **Event BeginPlay**.

![A BeginPlay graph, steps 1-4: Spawn Runtime Road, Add Road Spline, Make Road Zone Driving into Make Instanced Struct, Make Road Lane](/img/runtime/runtime-build-blueprint-graph.png)

1. **Spawn Runtime Road** (category **MetaRoad → Runtime**): a new MetaRoad actor made by the game.
2. **Add Road Spline**: **Actor** is that actor, **World Points** the road's points. The road has no lanes yet.
3. **Make Road Zone Driving** into **Make Instanced Struct**: the zone of a driving lane.
4. **Make Road Lane**: plug the zone in; **Width Cm** is 350 by default.

![The same graph, steps 5-8: Make Lane Section, Replace Layout, Construct Object from Class with Meta Road Runtime Build Host, Build Road](/img/runtime/runtime-build-blueprint-graph-2.png)

5. **Make Lane Section**: **Left Lanes** and **Right Lanes**, each listed from the center lane out. The graph feeds one
   list of one lane to both.
6. **Replace Layout**: **Road** is the road from step 2, **Sections** the section from step 5.
7. **Construct Object from Class**: pick **Meta Road Runtime Build Host**, the object that builds meshes (the node's
   title then reads **Construct Meta Road Runtime Build Host**). Keep it in a variable and reuse it.
8. **Build Road**: **Road** is the actor. The mesh is there when the node returns.

Each Network node returns a result. **Done** off means it refused and changed nothing; **Verdict** says why.

The build host has two settings:

| Option | Default | What it does |
|---|---|---|
| **Mesh Output** | **Dynamic Mesh Component** | What each built layer becomes (below) |
| **Require Runtime Authored** | On | Keeps the stored snapshot of roads placed in the editor ([why](#roads-placed-in-the-editor)) |

| Mesh Output | Use it for |
|---|---|
| **Dynamic Mesh Component** | Roads that change in play: cheap to rebuild |
| **Transient Static Mesh** | Roads built once: cheaper to draw |
| **None** | The snapshot only, no mesh |

A lane's material comes from **Override Material** in its zone (set it in **Make Instanced Struct**). The zone types'
materials in Project Settings exist in the editor only.

## The same in C++

Add both runtime modules to your `.Build.cs`: `MetaRoad` holds the roads, the junctions and the Network library;
`MetaRoadMeshBuild` builds the meshes.

```csharp
PublicDependencyModuleNames.AddRange(new string[] { "MetaRoad", "MetaRoadMeshBuild" });
```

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

The actor builds with the default [build settings](/baking/Triangulation.md). To change them, get them with
`UMetaRoadBuildSettings::GetForActor(Actor, true)` (`true`: create them if the actor has none) before **Build Road**.
To react to every built road, subscribe to `FMetaRoadDelegates::OnRoadSnapshotCommittedDelegate`: it fires each time
an actor's snapshot is stored.

## Junctions in a game

Make them with [the Network library](/runtime/NetworkBlueprint.md). Three rules:

- **Nothing rebuilds by itself.** After a node, call **Build Road** on every actor in its result's **Actors To
  Rebuild**, before **Compile Channel** (what may be driven) reads the junction.
- **Remove a road with Remove Road.** A road destroyed directly stays named by its junctions: in a game they read it
  as not loaded, and `meta.road.ValidateNetwork` counts it in `approachesUnloaded`.
- **Move points with Move Road Points**, or call **Sync Joints Of** after you move them or their actor. Otherwise the
  seams come apart.

## Roads placed in the editor

**Build Road** builds the meshes of such a road but keeps its stored snapshot, and says so in the log. The editor's
snapshot holds more than a game can build, so it is kept. Untick **Require Runtime Authored** only when you mean to
overwrite it.

A junction the game makes between such roads goes into a new MetaRoad actor of its own, which the game builds. The
roads keep their old snapshot, so a cut the game makes in one of them is missing from it.

## What costs time

**Build Road** runs to the end before the frame goes on. Its time grows with the road's length and its
[build settings](/baking/Triangulation.md). Build a large network a few actors a frame, not in one call.

## See also

- [The Network Blueprint Library](/runtime/NetworkBlueprint.md)
- [The Road Snapshot](/concepts/RoadSnapshot.md)
- [Console Commands](/runtime/ConsoleCommands.md): `meta.road.ValidateNetwork` checks the network in a game too.
