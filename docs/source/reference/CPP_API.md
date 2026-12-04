# C++ API

This page tells a C++ user which module to depend on and which header to open for each task. The headers' own comments
document each function.

## Modules

Add the modules you use to `PublicDependencyModuleNames` (or `PrivateDependencyModuleNames`) in your `.Build.cs`:

```csharp
PublicDependencyModuleNames.AddRange(new string[] { "MetaRoad", "MetaRoadMeshBuild" });
```

| Module | For | Edition |
|---|---|---|
| `MetaRoad` | Read and edit roads and junctions, the snapshot, attributes. Runtime | Free and Pro |
| `MetaRoadMeshBuild` | Build road meshes in a running game. Runtime | Free and Pro |
| `MetaRoadFormat` | Read and write [MR Network](/io/MRN.md) text: `MetaRoad::Format::ReadLevelFile`, `WriteLevel`. Runtime | Free and Pro |
| `MetaRoadPCG` | Use MetaRoad's [PCG](/integrations/PCG.md) nodes from C++ | {{pro}} |

## Where to start

Paths are relative to the module's `Public` folder.

| You want | Header | Start from |
|---|---|---|
| Find the roads | `MetaRoadActor.h` | `AMetaRoad`: MetaRoad sees roads only on it. Each road is one of its `URoadSplineComponent`s |
| Read a road's lanes | `Components/RoadSplineComponent.h`, `Model/Road/RoadLayout.h` | `GetRoadLayout()`; `FRoadLayout::FindSpanAtSOffset(S)`, `LanesInSpan(Span, Side)`, `LanesAt(Side, S)`; `GetRoadLane(Span, LaneIndex)`. `S`: distance along the road from its start, cm; `Span`: the stretch between two section boundaries |
| A point on a lane | `Components/RoadSplineComponent.h` | `EvalLanePosition`, `GetRoadPosition`, `GetLaneRange`, `LineTrace` |
| The road model's types | `Model/Road/RoadLane.h`, `RoadCrossSection.h`, `RoadZone.h`, `LaneIndexing.h` | `FRoadLane`, `FRoadLaneSection`, `FRoadZone`; lane numbers: `MetaRoad::ZeroLaneIndex` is the center lane, +1 the first lane right of it, -1 the first left |
| Read junctions | `Model/Network/RoadRecords.h`, `Model/Network/RoadAddress.h` | `AMetaRoad::GetJunctions()`, `FRoadJunction`; addresses `FRoadEndAddress`, `FRoadLaneEndRef` |
| Find a road or a lane by id | `MetaRoadSubsystem.h` | `UMetaRoadSubsystem`: `ResolveRoad`, `FindLaneAddress`, `ResolveEndAddress` |
| Make, edit or remove junctions | `MetaRoadNetworkLibrary.h` | `UMetaRoadNetworkLibrary`: the [Blueprint nodes](/runtime/NetworkBlueprint.md) as static functions, each answering `FRoadNetworkOperationResult` |
| The layer the library calls | `Network/Edit.h`, `Network/Build/JunctionPlan.h`, `Network/Build/Landings.h` | `FRoadNetworkEdit` (the stored junction data); `MetaRoad::Network::MakeJunction`, `PlanJunctionBuild`; `LandEnd`, `CrossRoads` |
| Edit a road | `Network/Operations/RoadOperations.h` | `MetaRoad::Network::MoveRoadPoints`, `SyncJointsOf`, `ReplaceLayout`, `SetWidthKey`, `SplitRoad`, `RemoveRoad` |
| What may be driven | `Network/Compiler.h`, `Model/Network/RoadChannel.h` | `MetaRoad::Network::Compile(World, Actor)` gives an `FRoadNetworkChannel` |
| Check the network | `Network/Validation.h` | `MetaRoad::Network::ValidateNetwork(World)`, as `meta.road.ValidateNetwork` |
| Build meshes in a game | `MetaRoadMeshBuild/MetaRoadRuntimeBuildHost.h` | `UMetaRoadRuntimeBuildHost`: `SpawnRuntimeRoad`, `BuildRoad`. See [Runtime Build](/baking/RuntimeBuild.md) |
| The built surface as data | `RoadSnapshot.h`, `RoadProjector.h` | `AMetaRoad::RoadSnapshot`; `FRoadProjector`: which road and lane lie under a point. See [The Road Snapshot](/concepts/RoadSnapshot.md) |
| Lane attributes | `Attributes/RoadLaneAttribute.h`, one header per kind | `FRoadLane::Attributes`, `FRoadLaneAttribute::Evaluate<T>(S)` |
| Zone types | `MetaRoadSettings.h` | `UMetaRoadSettings::RoadZoneTypes` |
| React to a build | `MetaRoadDelegates.h` | `FMetaRoadDelegates::OnRoadSnapshotCommittedDelegate` |

`MetaRoadTypes.h` includes the whole road model. New code includes the headers above.

## Edits go through the network

```{important}
**A road component changes what it holds and nothing else.** Set its points or its layout directly and its junctions
stay where they were: their seams come apart. Make the edit with the matching function of
`Network/Operations/RoadOperations.h` (or the library node), or call `MetaRoad::Network::SyncJointsOf(Road)` after it.
Remove a road with `MetaRoad::Network::RemoveRoad`: a component destroyed directly stays named by its junctions.
```

The junctions an actor keeps are read-only from outside: `AMetaRoad::GetJunctions()` is `const`. They are written only
by the network's functions above.

## Build a junction

The library's functions are the simplest way in: each checks its input and returns a result with a `Verdict` text.
Three road ends meeting at one point; `RoadA`, `RoadB` and `RoadC` are `URoadSplineComponent*` you already have, `this`
is any `UObject` in the world:

```cpp
#include "MetaRoadNetworkLibrary.h"
#include "MetaRoadMeshBuild/MetaRoadRuntimeBuildHost.h"

const TArray<FRoadEndAddress> Ends = {
    UMetaRoadNetworkLibrary::RoadEnd(RoadA, /*bHighS=*/true),
    UMetaRoadNetworkLibrary::RoadEnd(RoadB, /*bHighS=*/false),
    UMetaRoadNetworkLibrary::RoadEnd(RoadC, /*bHighS=*/false)};

const FRoadNetworkOperationResult Result = UMetaRoadNetworkLibrary::MakeJunction(this, Ends);
if (!Result.bDone)
{
    UE_LOG(LogTemp, Warning, TEXT("%s"), *Result.Verdict); // nothing was changed
    return;
}

// In a game nothing rebuilds by itself.
UMetaRoadRuntimeBuildHost* Host = NewObject<UMetaRoadRuntimeBuildHost>(this);
for (AMetaRoad* Actor : Result.ActorsToRebuild)
{
    Host->BuildRoad(Actor);
}
```

## Read lanes and attributes

```cpp
#include "Components/RoadSplineComponent.h"
#include "Attributes/RoadLaneAttributeSpeed.h"

const FRoadLayout& Layout = Road->GetRoadLayout();
const int32 Span = Layout.FindSpanAtSOffset(S);

// The middle of the first lane right of the center lane, at S
const FVector Middle = Road->EvalLanePosition(Span, /*LaneIndex=*/1, S, /*Alpha=*/0.5, ESplineCoordinateSpace::World);

// Its speed limit at S, in metres per second
if (const FRoadLane* Lane = Road->GetRoadLane(Span, 1))
{
    if (const FRoadLaneAttribute* Speed = Lane->Attributes.Find(URoadLaneAttributeSpeedDescriptor::StaticClass()))
    {
        const double MaxSpeed = Speed->Evaluate<FRoadLaneAttributeValueSpeed>(S).MaxSpeed;
        UE_LOG(LogTemp, Log, TEXT("%s: %.1f m/s"), *Middle.ToString(), MaxSpeed);
    }
}
```

## Your own attribute

1. Derive a `USTRUCT` from `FRoadLaneAttributeValue` and add your fields.
2. To blend the value between keys (the default is a step), override `CanInterpolate` and `Interpolate`.
3. To place its key across the lane, override `GetKeyAlpha`.
4. Derive a `UCLASS` from `URoadLaneAttributeDescriptor` and return a default value of your struct from
   `GetAttributeValueTemplate()`.

The new kind appears in Attribute mode by itself. Read it as above, with your descriptor's class and your struct. See
[Attributes](/concepts/Attributes.md).

## Deprecated names

These still compile, with a warning that names the replacement:

| Deprecated | Use instead |
|---|---|
| `URoadSplineComponent::UpdateMagicTransform` | `MetaRoad::Network::SyncJointsOf` (`Network/Operations/RoadOperations.h`) |
| `URoadSplineComponent::SetRoadSplinePointType(Point, Mode, bUpdateSpline)` | `SetRoadSplinePointType(Point, Mode)`; `SetRoadSplinePointTypeWhileWriting` while you write the whole curve |
| `URoadSplineComponent::SplitSection(SplineKey, Side)` | `MetaRoad::Network::SplitSection`, `SplitSide` |
| `URoadSplineComponent::EvalLanePoistion`, `GetLaneRang`, `FRang` | `EvalLanePosition`, `GetLaneRange`, `FStationRange` |
| `URoadSplineComponent::SetRotationAtSplinePoint_Fixed` | `URoadSplineComponent::TurnSplinePoint` |
| `URoadSplineComponent::SetSelectedLane` and the other lane-selection calls | Nothing: the editor keeps its own selection |
| `FRoadLaneSection::EvalLaneROffset`, `GetCenterLaneEdgeROffsets` | `FRoadLayout::EvalLaneROffsetInSpan`, `CenterLaneEdgeROffsetsInSpan` |
| `FRoadLane::GetStartSectionIndex`, `GetEndSectionIndex` | `GetFirstSpanIndex`, `GetLastSpanIndex`; the section holding the lane: `GetOwnerSectionIndex` |
| `UMetaTrafficController::HealLinksAfterPaste()` | `HealLinksAfterPaste(OldToNew)` |
| `FMetaRoadDelegates::GatherSeamDependentsDelegate` | `GatherSeamDependentsOfEditedDelegate` |
| `URoadLaneAttributeActortTemplateDescriptor` | `URoadLaneAttributeActorTemplateDescriptor` |

These were renamed with a `_DEPRECATED` suffix (or a `DEPRECATED_` prefix for a class), so code that names them no
longer compiles. Old levels still load them:

| Old name | Use instead |
|---|---|
| `FRoadLaneSection::Left`, `Right` | `FRoadLaneSection::LeftSide`, `RightSide` (`FRoadLaneSide`); to replace a road's lanes, `ReplaceLayout` |
| `FRoadLaneSection::Side`, `ERoadLaneSectionSide` | A section always spans the whole road; one side's stretch is a side section. The side: `ERoadSide` |
| `PredecessorConnection`, `SuccessorConnection` (of a road and of a lane); `URoadConnection`, `ULaneConnection` | Junctions: `AMetaRoad::GetJunctions()`, `FRoadJunction`; edits through the network's functions |
| `FRoadLayout::bDontCreateLaneConnections` | Nothing: the flag has no effect |
| `FMetaTrafficSignalLink::Spline`, `SplineName` | `RoadId` |

Every C++ change of this version: [Release Notes](/reference/ReleaseNotes.md#blueprint-and-c).

## See also

- [The Network Blueprint Library](/runtime/NetworkBlueprint.md)
- [Runtime Build](/baking/RuntimeBuild.md)
- [The Data Model](/concepts/DataModel.md)
- [Console Commands](/runtime/ConsoleCommands.md)
