# Welcome to MetaRoad documentation!

Build road networks, junctions and HD maps in Unreal Engine: draw a spline, shape its lanes and attributes, bake clean meshes.

::::{grid} 1 2 2 3
:gutter: 3

:::{grid-item-card} Get Started
:link: introduction/About
:link-type: doc

What MetaRoad is, what differs between Free and Pro, and your first road.
:::

:::{grid-item-card} Core Concepts
:link: concepts/Workflow
:link-type: doc

The Create, Edit, Bake loop and the road model.
:::

:::{grid-item-card} Roads
:link: create-tools/DrawSplineTool
:link-type: doc

Draw, shape and edit roads.
:::

:::{grid-item-card} Junctions
:link: editing/JunctionMode
:link-type: doc

Connect roads, then build and tune junctions.
:::

:::{grid-item-card} Import & Export
:link: integrations/OpenStreetMap
:link-type: doc

OpenStreetMap, OpenDRIVE, MR Network and FBX.
:::

:::{grid-item-card} Runtime & API
:link: baking/RuntimeBuild
:link-type: doc

Build networks in a running game, from Blueprint or C++.
:::

::::

```{toctree}
:hidden:
:maxdepth: 2
:caption: Introduction

introduction/About
introduction/WhatsNew
introduction/ProVsFree
introduction/Installation
introduction/Upgrading
```

```{toctree}
:hidden:
:maxdepth: 2
:caption: Getting Started

getting-started/QuickStart
getting-started/QuickStartConnect
getting-started/QuickStartJunction
```

```{toctree}
:hidden:
:maxdepth: 2
:caption: Core Concepts

concepts/Workflow
concepts/DataModel
concepts/RoadModel
concepts/Junctions
concepts/ActorsAndGrouping
concepts/RoadZones
concepts/Attributes
concepts/RoadSnapshot
concepts/Glossary
```

```{toctree}
:hidden:
:maxdepth: 2
:caption: The Editor

editor-mode/MetaRoadEditorMode
misc/Visibility
```

```{toctree}
:hidden:
:maxdepth: 2
:caption: Roads

create-tools/DrawSplineTool
editing/SplineMode
editing/SectionMode
editing/OffsetMode
editing/WidthMode
create-tools/RoundaboutTool
concepts/ClosedLoopSpline
```

```{toctree}
:hidden:
:maxdepth: 2
:caption: Junctions

junctions/ConnectByDragging
create-tools/JunctionTool
editing/JunctionMode
junctions/FindAndAssemble
traffic/TrafficController
```

```{toctree}
:hidden:
:maxdepth: 2
:caption: Surface Details

concepts/DetailSplines
create-tools/MarkSplineTool
create-tools/SidewalkSplineTool
create-tools/DrawCrosswalkTool
```

```{toctree}
:hidden:
:maxdepth: 2
:caption: Attributes

editing/AttributeMode
attributes/SpeedAttribute
attributes/SignalAttribute
attributes/RoadMarkAttribute
attributes/RoadZoneAttribute
attributes/CrossSectionAttribute
attributes/CurbCutAttribute
attributes/LandscapeAttribute
attributes/SidewalkHeightAttribute
attributes/PolygonAttribute
attributes/GenerateAttributes
attributes/GenerateBlueprintAPI
attributes/SplineMeshAttribute
attributes/ComponentTemplateAttribute
attributes/ActorTemplateAttribute
attributes/LoftingAttribute
```

```{toctree}
:hidden:
:maxdepth: 2
:caption: Profiles & Presets

profiles/Profiles
profiles/RoadProfile
profiles/CurbProfile
profiles/MarkProfile
profiles/AttributeProfile
profiles/PolygonProfile
profiles/BuildPreset
editing/PresetMode
```

```{toctree}
:hidden:
:maxdepth: 2
:caption: Build & Bake

baking/BakeStaticMesh
baking/Triangulation
baking/Texturing
baking/Decals
baking/Overlays
misc/Performance
```

```{toctree}
:hidden:
:maxdepth: 2
:caption: Import & Export

io/MRN
spec/mrn/index
integrations/OpenStreetMap
integrations/TileWindow
integrations/OpenDrive
baking/FbxExport
```

```{toctree}
:hidden:
:maxdepth: 2
:caption: Integrations

integrations/Landscape
integrations/PCG
integrations/AiAgents
integrations/ZoneGraph
integrations/Eyes
integrations/CitySamplePack
```

```{toctree}
:hidden:
:maxdepth: 2
:caption: Runtime & API

baking/RuntimeBuild
runtime/NetworkBlueprint
reference/CPP_API
runtime/ConsoleCommands
```

```{toctree}
:hidden:
:maxdepth: 2
:caption: Reference

reference/ReleaseNotes
```
