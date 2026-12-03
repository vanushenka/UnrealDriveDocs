# Release Notes

## v2.0.2
  - Added **ConvertSplineToPolyline_InDistanceRange2()** method to URoadSplineComponent
  - Fixed GraphOp for **Build Mesh Tool**
  - Fixed redirects (Engine.ini -> CoreRedirects)
  - Fixed ZoneGraphData connections
  - Fixed default road materials assets
  
## v2.0.3
  - Fixed ZoneGraphData connections
  - Added **LandscapeLayerFactor** property for URoadSplineComponent
  - Added **ZoneTags** property for FRoadLane
    
## v2.0.4
  - Fixed decals generation in the **Build Mesh Tool**
  - Fixed ctrl+z in the **Draw Spline Tool**
  - Fixed landscape layer painting in UE5.7
  - Supported of Mac
  
## v2.0.5
  - Fixed landscape spline intersections
  - Added collision profiles to the [Build Mesh Tool](/baking/BakeStaticMesh.md)

## v2.0.6
  - Fixed UV maps for long road splines
  - Fixed wrong error messages in the **Build Mesh Mode** 
  - Fixed the movement of multiple road actors simultaneously
  
## v2.0.7
  - Fixed UV maps bug from v2.0.6 release

## v2.1.0
  - The mechanism of preset has been completely refactored:
    - `UMetaRoadPreset` has been deprecated and is no longer used.
    - Road profiles, markings, curbs and attributes have been added as separate assets. See [Profiles](/profiles/Profiles.md).
  - More advanced **Lane Types** have been added and the ability to create new **Lane Types** has become available. See [Lane Types](/baking/Texturing.md#lane-materials).
  - Improved approach to assigning materials to road lanes. See [Lane Types](/baking/Texturing.md#lane-materials).
  
## v2.2.0
  - Ability to create a road profile from a selected road section 
  - Ability to automatically align the width of lanes at connections 
  - Quick lane direction change
  - Ability to quickly re-attach a road spline between different actors
  - Automatic fit of the width of the lanes at the end of the spline 
  - Added Landscape Attribute
  - FixedG of "shooting triangles" in the landscape due to sharp spline curvature
  
## v2.3.0
  - New [Curb Cut](/attributes/CurbCutAttribute.md) road attribute
  - New [Sidewalk Height](/attributes/SidewalkHeightAttribute.md) attribute
  - Improved UI/UX for working with road attributes 
  - Added attribute spline mesh collision
  - Fixed crashes when working with road attributes
  - Improved "Sidewalk Height" workflow
  - Fixed build for linux

## v2.4.0
  - Added [Polygon Profile](/profiles/PolygonProfile.md) includes new [Attribute](/attributes/PolygonAttribute.md) , and  [Polygon Profile Editor](/profiles/PolygonProfile.md)
  - Supported of [Crosswalk](/create-tools/DrawCrosswalkTool.md)
  - Minor fixes and improvements 
   
## v2.5.0
  - Refactored (renamed): FLaneInstance -> FRoadZone, FLaneType -> FRoadZoneType, FLaneTypeDetails -> FRoadZoneTypeDetails, etc
  - Hot fix: Height (Z coordinates of vertices) of the generated mesh

## v2.6.0
  - New [Lofting](/attributes/LoftingAttribute.md) attribute *(Pro)* — extrude 2D cross-section profiles along a lane into bridges, tunnels, and walls, with a dedicated 2D cross-section editor
  - New [Roundabout Tool](/create-tools/RoundaboutTool.md) *(Pro)* — draw circular roundabouts and ring roads
  - Roads are now **`AMetaRoad`** actors
  - **Spline grouping** — group a road's splines so they bake into one seamless mesh; added road underside generation
  - Added a segment **sampler** mode for generative attributes (by segment length / between keys)
  - Landscape improvements *(Pro)* and smoother meshes on sharp spline curvature
  - Fixes: looped road marks, SVG-imported polygons *(Pro)*, loft cap normals *(Pro)*

## v2.7.0
  - New **Chevron Marking Tool** *(Pro)* — chevron guide-island markings (now the [Mark Spline Tool](/create-tools/MarkSplineTool.md))
  - **Drag & drop** — drag Mark / Polygon / Attribute profiles from the Content Browser straight onto a road lane
  - **Multiple lane selection** — edit several lanes at once
  - Dedicated **Road Profile editor**
  - New selected-key **overlay widget** and reworked attribute-editor UI
  - Fix: broken spline node handling

## v2.7.1
  - Fixed a baking bug where cleanup could **delete user meshes**
  - Added an **undoable Clean Strategy** for re-bakes — *Move to Trash* or *Permanent Delete* (see [Auto-cleaning](/baking/BakeStaticMesh.md#auto-cleaning-previous-assets))

## v3.0.0
  - Supported of UE5.8
  - Unified **Meta Road** editor mode — a single entry point for all road authoring (drawing, editing, live preview, baking) with an integrated tile palette (Create / Edit / Bake / Misc)
  - Baking is now a **mode action** ([Bake Selected / Bake All](/baking/BakeStaticMesh.md), asynchronous with a progress notification); the separate interactive "Build Mesh Tool" was removed
  - New **Schematic / Preview** view toggle with a live, non-destructive mesh preview
  - New [FBX Export](/baking/FbxExport.md)
  - **Closed-loop splines** to fill areas — plazas, parking lots, and intersection interiors (see [Closed-Loop Spline](/concepts/ClosedLoopSpline.md))
  - Roads can **drape onto the landscape** (Snap-to-Ground overlap strategy)
  - The generative attribute family "Curve" was renamed to **[Generate](/attributes/GenerateAttributes.md)** (Spline Mesh / Component / Actor / Lofting)
  - Road-spline editing is now available even outside the Meta Road editor mode
  - Documentation fully restructured for this release

## v3.1.0

### Major
  - New **[Detail Splines](/concepts/DetailSplines.md)** *(Pro)* — a second class of spline that lays surface detail on top of the road and bakes with it. Anchor a node to a lane corner, then flag a segment (or a whole chain) as **Magnetic Segment** to follow the road's real geometry, curb-cut ramps and junction seams included. Off by default, so existing content is unaffected
    - **[Mark splines](/create-tools/MarkSplineTool.md)**, replacing the Chevron Marking Tool — sweep a [Mark Profile](/profiles/MarkProfile.md) stripe, fill a closed loop with chevrons or a repeating pattern (`Waffle`, `Diagonal Hatch`), or stamp a [Polygon Profile](/profiles/PolygonProfile.md) at a fixed interval, with per-node overrides
    - **[Sidewalk splines](/create-tools/SidewalkSplineTool.md)** — a closed outline fills as a raised sidewalk with a [curb](/profiles/CurbProfile.md) around it, both driven by its [Road Zone](/concepts/RoadZones.md). A node can override the height or curb profile, and carry a **curb cut** directly
  - New **[Signal attribute](/attributes/SignalAttribute.md)** and **[Traffic Controller](/traffic/TrafficController.md)**, both **Free** — place traffic and pedestrian lights on lanes, link them from the viewport and drive them through named phases from Blueprint or C++. The clock runs in PIE and packaged builds only; the light model still comes from a [Spline Mesh](/attributes/SplineMeshAttribute.md) or [Actor Template](/attributes/ActorTemplateAttribute.md) attribute
  - New **[Road Zone attribute](/attributes/RoadZoneAttribute.md)** — change a lane's surface type, material or texture density along its length without splitting it into more [lane sections](/concepts/RoadModel.md#lane-sections)
  - **Texturing rework** — one **[Default UV Density](/baking/Texturing.md#uv-density)** in UV per cm drives the whole surface (curbs and lofts excepted), overridable per [Zone Type](/concepts/RoadZones.md#zone-types-project-wide) and per [Road Zone](/concepts/RoadZones.md#road-zones-per-surface). Every filled shape carries one **[Texture](/baking/Texturing.md#per-shape-texture-group)** group — `Angle`, `Scale` and a new world-cm `Shift`. **Breaking:** filled shapes no longer normalize the texture to their own bounding box, so their appearance changes and `Scale` may need re-tuning
  - **Breaking: two property groups were merged without redirects, so their saved values reset on first load** — the per-shape `Texture` group, and the Mark spline's `Chevron Profile` group *(Pro)*, whose `Road Zone` now defaults to **Marking**
  - **`Sub Group` now applies to every road component** — Mark splines, Sidewalk splines and [Crosswalks](/create-tools/DrawCrosswalkTool.md) too, edited from a shared **Road → Sub Group** row. **Breaking:** generation is partitioned by sub-group for all of them, so each feature belongs to exactly one — check yours after upgrading

### Minor
  - **Per-point tangent modes on detail splines** *(Pro)* — `Auto`, `Aligned` and `Broken` in a unified **Spline Point Type** list, a matching **Tangent Type** on the draw tools, and a `Chord Tolerance (cm²)` driving the spline's sampling
  - **[Curb Cuts](/attributes/CurbCutAttribute.md) and [Sidewalk Height](/attributes/SidewalkHeightAttribute.md) on sidewalk island rings** — a curb cut *(Pro)* can now sit on the center line of a closed sidewalk island, where a new `Depth` replaces `Alpha`; a Sidewalk Height key there now lifts the island instead of leaving it flat
  - **Landscape** *(Pro)* — Mark and Sidewalk splines gained the [Landscape](/integrations/Landscape.md) group and flatten the area inside their closed loop. `Landscape Side Offset` lost its zero minimum here, on the road spline and on the [Landscape attribute](/attributes/LandscapeAttribute.md), so a negative value narrows the band inward
  - New **[Split Spline](/editing/SectionMode.md)** — right-click a section to cut a road spline in two. The second half becomes a new spline on the same actor, taking the connections of the lanes that moved with it. Closed loops are not supported
  - **Schematic view LOD** — the schematic thins out with distance and stops drawing past a cull threshold, tuned in **Project Settings → Plugins → Meta Road Editor → Performance**. A new `Road Always Visible` toggle in [Visibility](/misc/Visibility.md) draws roads outside the Meta Road mode
  - **[Generate attribute](/attributes/GenerateAttributes.md) Blueprint API** — the new `Add Generated Component` node creates a component per call, so a descriptor can emit one per segment; `Begin` / `End Generate Asset` now fire once per output actor

### Fixes
  - Fixed: **Alt+dragging the first or last node of a road spline** could crash, stuttered from re-rasterizing the Landscape every frame, and sent the duplicated endpoint flying off
  - Fixed: **three failures from invalid targets or stale selection** — [Width Mode](/editing/WidthMode.md) handles from indices that no longer existed, targeting the section center line with **Curb Cut** or **Sidewalk Height** active, and a stale spline-point selection after undo or Split Spline
  - Fixed: **attribute-editor glitches** — a key that looked selected on every lane, the Selection panel showing a stale lane, a new center-line key's gizmo landing on the reference line, and six attribute types showing the generic icon
  - Fixed *(Pro)*: **per-point edits on detail splines could not be undone**, and anchored nodes ignored Add Lane / Delete Lane / Reverse Direction / Delete Section
  - Fixed: **only the first sub-group of an actor was rebuilt**, so the preview of the others went stale
  - Fixed: the **closed-loop fill could fail to draw in Schematic view**
  - Fixed *(Pro)*: **markings and curbs cracked against the road surface** — every feature line is now welded into the triangulation or matched onto the road's real edges, and one running off the surface is clipped
  - Fixed: **island curbs sat 0.5 cm below the lane curbs** they stitch to
  - Fixed: **Blueprint attribute descriptors lost components** created with Unreal's built-in *Add Component* node — use `Get Or Add Generated Component` instead
  - Fixed: **UV artefacts on bake** — splines shorter than ~5 m produced collapsed UVs, and UVs could drift between successive bakes of the same road
  - Fixed: materials used by detail splines and crosswalks could be **garbage-collected mid-bake** *(Pro)*, and a **material-verification error** appeared in the log after editing settings or a hot reload

## v3.2.0

### Major
  - New **[Surface density](/baking/Triangulation.md#surface-density)** — the road surface can be filled with generated vertices instead of being a strip of edge-to-edge triangles, so draping, smoothing and the gutter below finally have something to work on. One dial (`Target Edge Length`) and two modes: `Refined (Delaunay)` for anything with crossings, `Aligned rows (S-R)` for a single spline. Defaults to **`None`**, which reproduces the pre-3.2 mesh exactly — **an upgraded project is unchanged until you opt in**
  - New **[Edge profile](/baking/Triangulation.md#edge-profile)** and the **[Cross Section attribute](/attributes/CrossSectionAttribute.md)** — sink the driving surface toward its edges into a gutter, so a road drains instead of holding water. Depth, width and shape are authored along the road on the section center line. Needs surface density
  - **[Holes in a Polygon Profile](/profiles/PolygonProfile.md#holes)** *(Pro)* — a polygon can carry inner contours cut out of it, so one shape can be a ring, a stencilled letter or an arrow with a cut-out. Authored from the canvas context menu; the canvas also gained a translucent fill you can click to select

### Minor
  - **[Curb cuts](/attributes/CurbCutAttribute.md) now hold across the seam** *(Pro)* — the ramp carries into whatever abuts it, so a road's sidewalk lane ramps down with a Sidewalk spline's cut instead of standing at full height beside it. On a closed-loop spline the ramp no longer points out of the island. **Breaking:** an island-ring cut comes out about half as dense as before — raise its `Mesh Density`
  - **Normals are taken from the smoothed surface**, so shading matches the geometry you see. Any multi-spline road with `Smooth` on shades slightly differently
  - **[Preset mode](/editing/PresetMode.md) commits from the viewport** — `Apply To Selected` moved into the viewport bar where a drawing tool shows Accept, and is now just **`Apply`**
  - One more broken-line profile in the shipped **Mark** library

### Fixes
  - Fixed: the **Free edition's [Traffic Controller](/traffic/TrafficController.md)** failed to build in the Free package
  - Fixed *(Pro)*: a **magnetized detail spline lost its exact follow after a level load or an undo**, silently falling back to its own curve until the spline was edited again
  - Fixed: **undo and redo on a road spline** now rebuild the preview mesh and every detail spline anchored to it
  - Fixed *(Pro)*: **unlinking a node made the incoming segment snap**. It now keeps its shape
  - Fixed: a **constrained edge the triangulator refused to insert** was silent, showing up only as unexplained holes in the surface. It now reports how many were lost

## v3.3.0

### Major
  - **The [Road Snapshot](/concepts/RoadSnapshot.md)** — every build (the live Preview included) now stores the **built** road as data on the actor: lane lines, the outline of the paved area and, when a reader asks for it, the surface itself with its heights. ZoneGraph, PCG, the landscape fit and Blueprint's **Make Road Projector → Project** read it, so none of them need a bake any more. A **Snapshot** category on the road actor shows whether it is up to date, with an **Update** button; a level-wide notice at the top right of the viewport counts out-of-date roads and offers **Rebuild**. `Cook Mode` decides what ships in a packaged game and `Surface Storage` whether the surface is saved with the level. **Breaking:** ZoneGraph no longer reads a `URoadGraphDataComponent` from a bake. That class is gone, so opening a pre-3.3 level logs a missing-class warning for every baked `_Gen` actor — expected, and cleared by re-baking. Rebuild the snapshot (any Preview does it) and then run **Build → Build ZoneGraph**, which is required, not optional: nothing invalidates the existing graph for you
  - **[Build roads at runtime](/baking/RuntimeBuild.md)** — the mesh build is a runtime module: a running game can **Spawn Runtime Road**, fill its lanes and **Build Road** with no editor and no assets, as dynamic mesh components (default), in-memory static meshes or data only. Roads authored in the editor are deliberately not rebuilt in the game
  - **[Fit the landscape to the generated mesh](/integrations/Landscape.md#fit-mode)** *(Pro)* — `Fit Mode = Generated Mesh` fits the terrain to the road's built surface, so junction seams, the gutter and snapped heights all match the real mesh; it refreshes with the snapshot. The Landscape settings moved onto the road **actor** as defaults, with a checkbox override per spline; an upgraded level migrates itself, lifting each spline's landscape onto the actor and ticking the overrides it needs. **One case needs a hand:** an actor whose splines pointed at *different* Landscapes keeps only the first — re-point the others
  - **[Nine more PCG nodes](/integrations/PCG.md#the-nodes)** *(Pro)* — **Get Road Boundary** (the outline of the built road, holes included), **Get Road Surface** (the built road as a mesh to scatter over), **Get Road Features** (crosswalks, island fills, curb and mark lines), **Get Road Attribute Keys** (one point per key you authored, with the key's own fields as attributes), **Get Road Info** (one row per road) **Project To Road** (annotate your own points with the road, lane, zone, height and distance to the edge under them) and **Make Road Patch Mesh** (cut patches out of the road's own triangles, one per input point, so they follow its camber and gutter exactly) — plus the two mesh nodes below. A gallery of 29 sample graphs ships in `/MetaRoad/Samples/PCG`, with a level that names them
  - **The junction interior is a surface of its own** — a new [Zone Type](/concepts/RoadZones.md#zone-types-project-wide) **Undirected** is what a junction's filled interior takes by default (`Island Zone Type` in the Drive Surface settings), with a material slot of its own; `Include Junction Interior` in the [Decals](/baking/Decals.md) settings lays a decal over it. **Breaking:** on the next bake a road with a junction gains one material slot. With the shipped defaults it still looks the same, because `Undirected` and `Driving` are both `MI_Undirected` — but a project that overrode the `Driving` material must now set `Undirected`'s too, or the interior stops matching the carriageway around it
  - **[Surface Mode, and overlays are stamped rather than woven in](/baking/Overlays.md)** — whether a filled shape *defines the road's shape* is now a property of the shape, not of the Zone Type it is paved with. `Is Decal` is replaced by a three-step **`Surface Mode`** — `Surface`, `Inlay`, `Overlay` — set by whatever produces the fill. `Overlay` keeps the shape out of the road mesh entirely and stamps it on afterwards, into a mesh of its own (`RoadOverlays`), so a crosswalk stops splitting the lane edges beneath it. **Breaking, with no migration:** a looped zone fill typed `Marking` loads as `Surface` and starts setting height — set it back to `Inlay` or `Overlay` by hand, on mark splines *and* on closed road splines; a lane typed `Marking` is always `Surface` now; and a baked road gains a `RoadOverlays` mesh, so check any material assigned by slot index and any PCG graph filtering `Marking` out of the surface's zone types
  - **[Decal overlap budget](/baking/Decals.md#overlap-budget)** — where lanes merge and cross, the decal layer now caps how many decals are drawn over one spot (`Max Overlapping Decals`, 2) and fades the losers out, and writes each decal's **share** into vertex color so stacked copies composite back to a single decal's strength. `Limit Overlapping Decals` is **on by default**: on a complex interchange some ruts are now cut where they were stacked eight deep; the build log's `decal overlap` line says what it did

### Minor
  - **[Edge Density](/baking/Triangulation.md#surface-density)** — a finer triangle size near the edges of the driving surface than across the middle, which is where the gutter and the curb need it; usually lowers the vertex count. `Target Edge Length` is now called `Triangle Size`. Six more labels were renamed with redirects, so nothing resets, but written-down setups need the mapping: `Edge Density Falloff` → `Edge Size Blend Distance`, `Min Segment Length` → `Max Segment Length` (the meaning inverted with it), `Surface Triangle Size` → `Triangle Size`, `Vertex Snap Tol` → `Vertex Snap Tolerance`, `UV Max Size` → `UV Wrap Period`, `Object Type` → `Output Mesh Type`
  - **[A curb on any surface](/concepts/RoadZones.md#curb-any-surface)** — the curb settings moved from the Sidewalk zone onto every Road Zone. On a driving zone the curb hangs *below* the lane: the edge of a bridge deck or of a road over open ground. Existing roads are unchanged — curbs stay on by default only on sidewalks
  - **[Start Mesh / End Mesh](/attributes/SplineMeshAttribute.md) on the Spline Mesh attribute** — a terminal piece for the first and last segment of every run, keeping its own length instead of being stretched to `Length Of Segment`
  - **[Overlap Blend Height](/baking/Triangulation.md#overlapping-roads-and-the-ground)** tells a junction from an overpass: two surfaces further apart than it in height are no longer blended into one. **[Smooth Seams Only](/baking/Triangulation.md#smoothing)** confines smoothing to the joints where splines meet, so a road with big height changes keeps its climb
  - **[Two vertex-color masks on the drive surface](/baking/Texturing.md#vertex-color)** — a **rut** mask for UV0 and a **patch** mask for UV1, each fading where its channel breaks, each in a component of its own, with the fade width in centimetres on the ground. The rut mask can also fade out over the **middle of a junction** (`Mask Junction Interior`), which has no rut direction at all. **Breaking:** these settings moved into two groups and a property redirect cannot follow a property into a group, so **every road and every Build Preset saved before 3.3 loads these masks at their defaults** — note down what you tuned before upgrading. `Default Vertex Color` is now `Base Vertex Color` and resets with them; `Edge Vertex Color` is gone
  - **[A lane that changes zone type along its length exports as one ZoneGraph lane per stretch](/integrations/ZoneGraph.md#a-lane-that-changes-type-along-its-length)** *(Pro)* — a parking bay along a driving lane used to reach the graph as plain carriageway. Whether traffic runs through the join is decided by the two types' tag masks, so give them an overlapping mask if it should
  - **[Surface noise](/baking/Triangulation.md#surface-noise)** — break up the flatness of the drive surface, with the amplitude on the road (5 cm) and the pattern shared by the whole project (**Project Settings → Plugins → Meta Road → Surface Noise**), sampled in world coordinates so two roads meeting at a junction agree about the ground between them. Off by default; needs surface density, since it moves interior vertices
  - **A deliberate split between two roads stops showing.** Two connected units now put the **same vertices** on the edge they share, agree about the normal there and divide that edge by one agreed length — so splitting a network across actors or sub-groups costs only what you meant it to. Give both roads the same density settings; the build warns when it has to build a shared edge at the finer of two, and when a neighbour at `Surface Density Mode = None` cannot be matched at all. Editing one road now also marks every road connected to it out of date
  - **The [Preset](/editing/PresetMode.md) sub-mode can be searched**, in both places it needed it: a filter box over the preset list, and a search box over the build settings that spans every section at once
  - **The `Driving` zone type ships with a decal.** Its default Mesh Material is now `MI_Undirected` and it has a Decal Material, `MI_TireTrack`, where it had none — so a new project's driving lanes build a tire-track decal layer out of the box. `Tram` and `Rail` likewise moved their rails into the decal layer. A project that overrode these materials is unaffected
  - **Breaking, C++ only: every public header moved.** The build core is its own module, `MetaRoadMeshBuild`, and each module's public folder is now named after it: `MetaRoad/Public/RoadComponent.h` → `MetaRoad/Public/Components/RoadComponent.h`, the attribute headers → `MetaRoad/Public/Attributes/`, and everything under `MetaRoadEditor/Public/RoadMeshBuild/` → `MetaRoadMeshBuild/Public/MetaRoadMeshBuild/`. Five headers went Private. C++ code against the plugin needs its includes updated and, for the build core, `MetaRoadMeshBuild` added to its `.Build.cs`. Blueprint and content are unaffected
  - **New `Spawn Generated Actor` node** for [Blueprint attribute descriptors](/attributes/GenerateBlueprintAPI.md#creating-components-that-persist) — spawns and attaches an actor per segment. **Breaking:** a descriptor Blueprint that used the editor-only *Spawn Actor From Class* no longer compiles; replace the node
  - The **Preset** sub-mode commits the snapshot like any other edit, and **Apply** marks the road for a rebuild
  - **[Edge Profile Blend Radius](/baking/Triangulation.md#edge-profile) is an explicit override.** It used to read `0 = auto`; there is now an `Override Edge Profile Blend Radius` checkbox beside it, and the value has a real default and minimum. **Breaking:** a road with a hand-tuned radius comes back with the box unticked, i.e. on the automatic radius — tick it again and re-enter the value
  - `Lane Cuts Are Edges` stays editable with **`Edge Profile` off**: it also decides whether a lane's cut attracts finer triangles
  - **[Pick the roads once for the whole graph](/integrations/PCG.md#choosing-the-roads-once)** *(Pro)* — a road node can take its actors from a pin instead of its own Actor Selector. Set **Actor Filter** to **From Input**, wire one `Get Road Info` into the rest, and the whole graph follows one selection. **Project To Road** gained a **Roads** pin for the same purpose, and its Actor Selector is now driveable from a graph parameter like every other road node's
  - **New PCG node: [Spawn Road Decal Mesh](/integrations/PCG.md#spawn-road-decal-mesh)** *(Pro)* — spawns a generated mesh onto the road with the settings a decal needs: no shadow, no collision, receives no decals, and **its own material**. The engine's own spawner exposes none of these, so a patch laid on the road used to arrive as the same asphalt as its surroundings, casting a shadow nobody asked for
  - **New PCG node: [Assign Road Patch Variants](/integrations/PCG.md#assign-road-patch-variants)** *(Pro)* — scattered patches are cut out of the road as one mesh, so they all looked identical. This gives every separate patch one look drawn at random from a weighted list, as a vertex colour (one material that varies itself, plus a per-patch random in the alpha) or as its own material slot. The look follows **where** a patch is, so adding one does not change the others
  - **[Project To Road finds dropped curbs](/attributes/CurbCutAttribute.md#finding-the-ramp-from-pcg)** *(Pro)* — two new columns, `bOnRamp` and `DistanceToCurbCut`. A [curb cut](/attributes/CurbCutAttribute.md) is far shorter than the spacing a lane is sampled at, so no height query could find one; the road now records each cut and answers directly. Use it to keep bollards and planters off a wheelchair ramp
  - **New `Lane From Surface` on [Project To Road](/integrations/PCG.md)** *(Pro)* — the road now stores which lane, junction interior or feature actually paved each triangle, so the node can report that instead of guessing from the nearest center line. The guess is least reliable exactly at a seam, where two lanes are equally close. **Off by default on purpose:** it is a different answer, not a fix, and on a junction about a tenth of the paved area reports a different lane with it on — so existing graphs keep scattering as they did until you tick it

### Fixes
  - Fixed: **a road with no [Cross Section](/attributes/CrossSectionAttribute.md) could inherit a neighbouring road's gutter**, sinking a vertex into a pit metres deep in the middle of a junction. A road that authored nothing now stays flat
  - Fixed: **a hard step where a profiled road met an unprofiled one**, landing exactly at the blend radius. The two now ramp into each other
  - Fixed: **a sidewalk rode down to an unrelated road's depth** while the carriageway beside it stayed flat. Both sides of a curb now follow that same curb
  - Fixed: **the ground between two facing roads stepped by the whole difference in their `Depth`** along the line midway between them. It is now a ramp
  - The build now **reports a pit** it cannot explain, naming the spline and the offset along it that the depth came from — including a depth published by a road in another actor
  - Fixed *(Pro)*: **Actor Filter = From Input read the wrong column** on every road node. It defaulted to the last attribute written, so the node complained about a column you never picked and returned nothing. It now reads `ActorReference`, which every `Get Road *` node writes
  - Fixed *(Pro)*: a road node fed **From Input** that resolved no roads **blamed the Actor Selector**, pointing at a dropdown that was not the problem. The message now names the pin and the attribute it read, and says whether the paths were missing, unresolved or not roads
  - Fixed *(Pro)*: **roads carrying a detail spline came back "Out of date" after every editor restart**, and Rebuild-and-save could not clear it
  - Fixed: **Ctrl+Z with the Preview open could crash the editor** when the undo reached back past a preview rebuild
  - Fixed: **a steep road pulled its own surface upward** — a vertical curtain along every climbing road with `Overlap Radius` on. Blending now happens only between different splines
  - Fixed: **smoothing bent a road that had no seam** — adding any second spline to the actor, however far away, flattened the first one's climb. It now says so in the log when there is nothing to smooth
  - Fixed: **spline-mesh segments cracked at their joints** on roads whose curvature changes, every `Length Of Segment`. Both sides of a joint now share one frame
  - Fixed *(Pro)*: **points scattered onto a pavement through `Get Road Surface` sank by a curb** — the surface now carries the curb lift, per triangle, so the carriageway beside it is not ramped
  - Fixed *(Pro)*: **`Get Road Surface` filtered by `Undirected` dropped every junction interior**, and `Project To Road` named the wrong zone standing in one. The interior was recorded under the first driving lane's zone instead of the road's `Island Zone Type`
  - Fixed *(Pro)*: **`Project To Road` reported the offset along the road of the previous sample** for points between two samples — up to half the sampling spacing out. Heights were unaffected; on a junction about a twelfth of the points also change which lane they report
  - Fixed: **a pavement queried from Blueprint came back a curb too low at its edges**, and ramped across its width, on roads storing no surface — `Use With PCG` off and no `Generated Mesh` fit
  - Fixed: **Draw Boundaries showed a roundabout as a filled disc** — the overlay drew a set of contours with the holes deleted, while every reader saw the ring
  - Fixed: the **Preset sub-mode froze the snapshot of every previewed road** until the level was reloaded
  - Fixed: **a fill with no Road Zone set took the editor down mid-build** — a Polygon Profile built from Python, or a Blueprint fill that never set one. It is now painted with the default material slot and says so once
  - Fixed: **roads stopped streaming under World Partition.** Assigning a Landscape used to force a road, and its baked `_Gen` actor, to stay loaded for the whole session; a baked mesh took the world's default placement instead of the road's, which a partitioned map reports as an error; and **Build ZoneGraph** replaced the whole world's graph with whatever happened to be loaded. The bake now copies the road's runtime grid, HLOD layer and data layers onto the `_Gen` actor, and the ZoneGraph build refuses while any road is unloaded rather than deleting what it cannot see. **Still a sharp edge:** a landscape layer update only redraws roads in memory, so a road in an unloaded cell loses its terrain cut — the log names how many
  - Fixed *(Pro)*: **correct PCG graphs were flagged as errors** on every generate — `Get Road Boundary`'s dropped-contour count, `Get Road Surface`'s filtered-triangle count, and `Project To Road`'s off-surface count, which also advised switching on a flag that was already on
  - Fixed *(Pro)*: **building ZoneGraph twice duplicated every zone and lane**, with each lane then linked to its own copy
  - Fixed *(Pro)*: **a spatial ZoneGraph query on a pavement found nothing.** A zone's bounds came from the contour at street level while its lanes carried the curb lift, so a lane sat outside its own zone's box. A zone's bounds now contain its lanes, and its tags are the union of theirs
  - Fixed *(Pro)*: **a hand-placed ZoneShape lost its lane links** wherever a MetaRoad road connected to it, so agents could leave its lanes but never enter them. Links are now written from both sides
  - Fixed *(Pro)*: **`Distance To Edge` read the joint between two roads as a road edge**, so a filter like `DistanceToEdge > 180` quietly removed a stripe of carriageway at every joint. `Scope Seams Are Edges` brings the old behaviour back
  - Fixed: the **Linux package** failed to build

## v4.0.0

```{important}
Opening a 3.x level in 4.0 changes it at once, and there is no way back. **Back up your project first**, then follow
*Upgrading from 3.3* below.
```

### Major
  - **Junctions are free** — the [Junction Tool](/create-tools/JunctionTool.md), the new **Junction** sub-mode, drag-to-connect T-junctions and slip roads, and the solver that builds a junction's interior now ship in **MetaRoad Free**. Roundabout and Crosswalk stay {{pro}}
  - **A junction is a record you can see and edit** — every place where roads meet, from two road ends joined to a built crossing, is one junction on its actor: its approaches, which lane may drive into which, a control (`Stop`, `Yield`, `Signal` …) and the roads of its interior. **Edit → Junction** shows the actor's junctions; click one to change its lane arrows, control and shape -- rebuilt at once --, merge or split it, take a road into its interior, change its arms or **Dissolve** it; **Find Junctions** suggests the junctions a level does not record yet. Each change is one undo step
  - **Connect roads by dragging** — drag a road end onto another end to join them, whichever way either road was drawn, or onto the road's own other end (where no traffic can cross, the target is yellow and says so); let it go on another road's body with **Space** held to make a T or a slip road, built for you. While you drag, every target shows — a lane end, a whole road end, a section boundary — and its colour is the verdict: green, yellow (allowed, with a note) or red, with the reason on the status line. A joined end drags the whole joint with it; **Disconnect** is in the Junction sub-mode
  - **Crossing roads** — drag or draw a road across a road of another actor and both are cut where they cross, into a junction in an actor of its own. Draw Road across several roads opens the Junction Tool on each crossing in turn
  - **Junctions in a running game** — create roads, link their ends, build, rebuild and dissolve junctions, set arrows and controls, from C++ or Blueprint (**MetaRoad → Network**), with no editor; a junction built in the game is the same as one built in the editor. See [Building Roads at Runtime](/baking/RuntimeBuild.md)
  - **[OpenStreetMap import](/integrations/OpenStreetMap.md)** {{pro}} {{experimental}} — a real area's streets and junctions into the level, from a file or an Overpass query, with lane widths, pavement sides and speed limits from OSM's `width`, `sidewalk` and `maxspeed` tags. Experimental in 4.0: some junctions can come out unbuilt or imperfect; the page lists the known limits
  - **[OpenDRIVE import and export](/integrations/OpenDrive.md)** {{pro}} — `.xodr` road networks into the level, and the level's roads back out
  - **[AI agents over MCP](/integrations/AiAgents.md)** {{pro}} — Claude Code, Cursor, VS Code or Codex build and check the network in the open editor, through the same operations you use, each edit one undo step; with **the eyes**, top-view pictures of the network an agent can read

### Minor
  - **The mode's palettes are Create, Edit, I/O and Misc.** **Bake** is the last tile of Create; **I/O** holds every format in two groups, **Import** above **Export**; FBX export is **I/O → Export → FBX**, a window with the same settings; OSM and OpenDRIVE moved to I/O, and the File menu has no MetaRoad entries
  - **MR Network (`.mrn`)** — **I/O → Import → MRN** and **I/O → Export → MRN** read and write a whole road network as one file, in Free too
  - **The width where two roads meet follows your edit** — change a lane's width at a joint and the neighbour's lane follows in the same step, by width keys of its own. **Fit Lanes Width** makes a road follow its neighbours; **Level width here** in a seam's menu fixes one joint
  - **A lane's arrow menu is three boxes** — Forward, Left, Right (none ticked closes the lane, `No Entry`) — plus `Default`, in the Junction sub-mode and the Junction Tool alike. Every arrow has its own icon, and it stands on the lane before the junction
  - **A traffic controller drives lights in any actor** — a junction's controller drives the lights of its approach roads in their own actors; a road cut in two keeps its lights' links
  - **Draw a turn inside a built junction** — with a road selected hold **Space**, start on a lane arrow inside the junction and end on one where traffic leaves it: a U-turn, a turn into another lane, or your own shape for a turn MetaRoad laid. A new turn makes the junction yours (violet); a reshaped one changes nothing else. From code and Blueprint: **Put Road Drawn Inside**
  - **Copy and paste carry junctions** — pasted road components bring the junctions they took part in
  - **Deleting a road keeps the rest** — removing a junction's host or one of its arms leaves the other roads and joints in place
  - **Draw Road**: every click is one undo step; the `Up Vector Mode` setting is gone
  - A section boundary dragged toward its neighbour or the road's end now **stops just short of it**
  - The lane field `Traffic Priority` is shown as **`Decal Priority`** — it only decides whose decals stay where too many overlap
  - **`meta.road.ValidateNetwork`** (console) counts what is wrong with the network: links that did not upgrade, joints apart, width steps at joints

### Upgrading from 3.3
  1. **Back up.** Opening a 3.x level upgrades it at once and marks it modified: road links become junctions, and the old link objects are emptied. There is no command to undo it
  2. **Open and save every 3.x level in the 4.0 editor before you cook it.** A 3.x level cooked without that has no junctions in the game
  3. **World Partition:** load every cell that holds roads before the first save. A link whose far road sits in an unloaded cell waits for it, and is lost if the level is saved first; the Output Log warns (`MRMIGRATE`)
  4. **Roads must be on MetaRoad actors.** A road on a plain actor is ignored — not connected, not built. The mode's panel counts such roads; press **Convert** (or right-click the actors → **Convert to MetaRoad Actor**). One undo step brings everything back. A Blueprint actor is not converted: set its parent class to `MetaRoad`
  5. **Confirm the old junctions.** A junction built in 3.x shows dashed until you confirm it: **Edit → Junction**, **Find Junctions**, **Create All**. Until then it works as in 3.x
  6. **Intersection Edit and Join Selected Ends Into Junction are gone** — select a junction in the Junction sub-mode instead; **Change Arms…** is a button in its panel
  7. **Breaking:** on a one-way road whose lanes all lie on one side of its line, the pavement, shoulder, border or parking lane on the far kerb now runs the way that kerb flows. A spline mesh, component or actor along it stays put, but a **Polygon stamp on it turns 180°** {{pro}} — check them
  8. Run **`meta.road.ValidateNetwork`** after the upgrade; `linksWithoutRecord` above 0 almost always means a cell was not loaded (step 3)

### Blueprint and C++
Old Blueprint graphs keep working through 4.x; a deprecated node warns and names what replaces it. **5.0 removes them.**

  - **`Update Magic Transform`** is deprecated — use **`Sync Joints Of`** (**MetaRoad → Network → Road**)
  - **`Set Road Spline Point Type`** with the `Update Spline` pin is deprecated; the new node of the same name has no pin and checks the new type against the road's ends
  - **`Road Connection` / `Lane Connection`** are deprecated and no longer Blueprint types: read links from the actor's **Junctions** and the **MetaRoad → Network** nodes. In C++ they are `UDEPRECATED_RoadConnection` / `UDEPRECATED_LaneConnection`; connect through `MetaRoad::Linking`, read through `MetaRoad::Network` (`PartnersOfLaneEnd`, `JointsOfRoad`, `LaneEndTransform`)
  - The road layout's **`Dont Create Lane Connections`** had no effect any more and left Blueprint and the Details panel
  - The 3.3 tools **Intersection Draw** and **Intersection Solver** are removed; the Intersection button, now **Junction**, opens the new `UJunctionTool`
  - **C++: a road edit no longer updates the network by itself.** After editing a road from code, call the matching operation in `Network/Operations/RoadOperations.h` (the Blueprint nodes do it for you); the network's types are in `MetaRoad/Public/Model/Network/` and `MetaRoad/Public/Network/`, namespace `MetaRoad::Network`
  - **C++: a traffic controller's link names its road by id** — `Spline` / `SplineName` are `_DEPRECATED`, `HealLinksAfterPaste(OldToNew)` replaces `HealLinksAfterPaste()`
  - **C++:** `GatherSeamDependentsDelegate` → `GatherSeamDependentsOfEditedDelegate`; `SetFbxExportEditorMode()` opens the FBX window; `ERoadSurfaceResidency::StrippedOnCook` → `StrippedOnCook_DEPRECATED`
  - **Lane-arrow assets:** the eight `T_*` textures under `EditorAssets/Textures/Dir` and the editor settings `LaneTransition*Tex` / `LaneTransition*Mat` are deleted; C++ asks `UMetaRoadEditorSettings::LaneTransitionMatOf(Flags)`


