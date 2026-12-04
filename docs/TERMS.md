# The words of the MetaRoad user docs

For everyone who writes or edits a page under `docs/source/`. Not published. How to write: `STYLE.md`.

**The rule: the UI's label wins.** The docs call a thing what the screen calls it, spelled as on the screen. Where the
screen has no label, use the docs' word below. Never use a word from the "Do not write" column.

How to read the table:

- **The UI's label, exactly**: bold in a page. `--` means the screen shows no label for it; `unverified` means the label was
  not found in the code and must be checked before a page uses it.
- **The code's name**: where to check the label, `path:line` under the plugin's `Source/`. Short names used below:

| Short | Path under `Source/` |
|---|---|
| `CMD` | `MetaRoadEditor/Private/RoadEditorCommands.cpp` |
| `TK` | `MetaRoadEditor/Private/EditorMode/MetaRoadEditorModeToolkit.cpp` |
| `JVIS` | `MetaRoadEditor/Private/ComponentVisualizers/RoadJunction/RoadJunctionComponentVisualizer.cpp` |
| `JDET` | `MetaRoadEditor/Private/DetailCustomizations/RoadJunctionDetails.cpp` |
| `JOPS` | `MetaRoadEditor/Private/Utils/JunctionOperations.cpp` |
| `JTOOL` | `MetaRoadEditor/Public/ModelingTools/JunctionTool.h` |
| `LG` | `MetaRoadEditor/Private/Utils/LinkGesture.cpp` |
| `SVIS` | `MetaRoadEditor/Private/ComponentVisualizers/RoadSpline/RoadSplineComponentVisualizer.cpp` |
| `SECVIS` | `MetaRoadEditor/Private/ComponentVisualizers/RoadSection/RoadSectionComponentVisualizer.cpp` |
| `OVIS` | `MetaRoadEditor/Private/ComponentVisualizers/RoadOffset/RoadOffsetComponentVisualizer.cpp` |
| `WVIS` | `MetaRoadEditor/Private/ComponentVisualizers/RoadWidth/RoadWidthComponentVisualizer.cpp` |
| `AVIS` | `MetaRoadEditor/Private/ComponentVisualizers/RoadAttribute/RoadAttributeComponentVisualizer.cpp` |
| `DRT` | `MetaRoadEditor/Private/ModelingTools/DrawRoadTool/DrawRoadTool.cpp` |
| `REC` | `MetaRoad/Public/Model/Network/RoadRecords.h` |
| `LANE` | `MetaRoad/Public/Model/Road/RoadLane.h` |
| `XSEC` | `MetaRoad/Public/Model/Road/RoadCrossSection.h` |
| `RSC` | `MetaRoad/Public/Components/RoadSplineComponent.h` |
| `ACT` | `MetaRoad/Public/MetaRoadActor.h` |

A label generated from a property name (no `DisplayName`) is written as Unreal shows it, for example `bTurnSplines` shows
**Turn Splines**.

## The editor

| The docs' word | The UI's label, exactly | Where the user sees it | The code's name (file:line) | Plain definition | Do not write |
|---|---|---|---|---|---|
| Meta Road mode | **Meta Road** | Level editor's mode list | `MetaRoadEditor/Private/EditorMode/MetaRoadEditorMode.cpp:71` | The editor mode that holds every MetaRoad tool and edit mode. | Unreal Drive mode, MetaRoad Editor Mode, Road mode |
| mode panel | `--` (its tab reads **MetaRoadEditorMode Tool**) | Left panel while the mode is on | `TK:508` | The panel with the palettes, the tiles and the selected tool's options. | toolkit |
| palette | **Create**, **Edit**, **I/O**, **Misc** | Top of the mode panel | `MetaRoadEditor/Public/EditorMode/MetaRoadPaletteExtensions.h:27-30` | A row of tiles of one kind. | Bake palette, category |
| tile | e.g. **Spline**, **Junction**, **Bake** | A palette | `CMD:36-59` | A button in a palette that starts a tool or an edit mode. | button, Draw Road button, Intersection tile |
| tool | e.g. **Draw Spline**, **Junction**, **Roundabout** | Create palette; options in the mode panel | `DRT:1638`, `MetaRoadEditor/Private/ModelingTools/JunctionTool/JunctionTool.cpp:279` | Something you start, work with, then **Accept** or **Cancel**. | creation mode |
| edit mode | **Spline**, **Section**, **Offset**, **Width**, **Junction**, **Attribute**, **Preset** (pages: "Spline mode", "Junction mode") | Edit palette | `CMD:36-42` | A way of editing the selected roads; the viewport shows what it edits. | sub-mode, Junction sub-mode, editing mode |
| Selection panel | **Selection** | Mode panel, below the palette | `MetaRoadEditor/Private/DetailCustomizations/RoadSelectionEmbeddedDetails.cpp:154` | The numbers of what you selected: a point, a lane, a key. | the Details panel's Selection group |
| Details panel | `--` (Unreal's **Details**) | Unreal's Details tab | `ACT:54-498` | The selected actor's settings: build, snapshot, junction list. | -- |
| Schematic / Preview | **Schematic**, **Preview** | Top of the mode panel | `TK:263-266` | Two views: lanes drawn as lines, or the live road mesh. | debug view, wireframe view |
| preview rebuild button | `unverified` (an icon; tooltip "Rebuild the road-mesh preview...") | Right of Schematic / Preview | `TK:1119` | Builds the preview mesh again from the current roads. | -- |
| Accept / Cancel | **Accept**, **Cancel** | Bar at the bottom of the viewport | `MetaRoadEditor/Private/EditorMode/ToolShutdownOverlayWidgetDefault.cpp:92,122` | Finish a tool and write what it shows, or leave it writing nothing. | Apply, OK, Confirm |
| Create New Actor / Add to Selected Actor | **Create New Actor**, **Add to Selected Actor** | Viewport bar of Draw Spline and Roundabout | `DRT:4335`; `MetaRoadEditor/Private/BindCommands.cpp:69` | Put the drawn road into a new MetaRoad actor, or into the selected one. | Create a new actor, Add to the selected actor |
| context menu | `--` | Right-click in the viewport | `SVIS:2248-2313`, `JVIS:1265-1442` | The commands for what is under the pointer. | -- |
| drag hint | e.g. "Hold to join into another road: slip road, T-junction or crossing" | Bottom of the viewport while dragging | `LG:1119-1146` | One line that says what releasing the mouse here will do. | tooltip |
| status line | `--` | Bottom left of the viewport, colored | `DRT:2621` | Where a tool says why it did or did not do something. | log |
| viewport notice | e.g. "{N} roads not on MetaRoad actors -- not joined, not built" | Top right of the viewport, with a button | `MetaRoadEditor/Private/MetaRoadLevelStatusSubsystem.cpp:162,197` | A message about the whole level, with the button that fixes it. | popup |
| Visibility | **Visibility**: **Tiles Visibility**, **Road Always Visible**, **Draw Boundaries**, **Show Wireframe** | Misc palette | `CMD:50`; `MetaRoadEditor/Public/EditorMode/MetaRoadVisibilitySettings.h:27-48` | What the editor draws: map tiles, roads, debug lines. | -- |
| Copy Address | **Copy Address** | Utils section of the context menus | `CMD:68` | Copies a text that names the road, lane or junction, for a chat or the console. | copy path, copy id |
| Space (join key) | `--` (setting **Link Body Target Key**) | Held while dragging or drawing a road end | `MetaRoadEditor/Public/MetaRoadEditorSettings.h:214` | Hold it so a road end can land on another road's side. | gate key, modifier |
| snap radius | **Link Snap Radius Pixels** | Project Settings > Plugins > MetaRoad Editor | `MetaRoadEditor/Public/MetaRoadEditorSettings.h:196` | How near, in screen pixels, an end must be to snap onto a target. | -- |
| project settings | **MetaRoad**, **MetaRoad Editor** | Project Settings > Plugins | `MetaRoad/Private/MetaRoadSettings.cpp:223`; `MetaRoadEditor/Private/MetaRoadEditorSettings.cpp:137` | MetaRoad's settings for the whole project: zones, editor drawing, snapping. | Unreal Drive Editor, Meta Road Editor |

## Roads

| The docs' word | The UI's label, exactly | Where the user sees it | The code's name (file:line) | Plain definition | Do not write |
|---|---|---|---|---|---|
| road | **Spline** (tile); "road spline" in panel text | Create and Edit palettes; mode panel | `RSC` (`URoadSplineComponent`); `TK:351` | A curve with lanes on it: the thing you draw and edit. | spline (alone), road spline component, road segment |
| Draw Spline | **Draw Spline** (tool), **Spline** (tile) | Create > Spline | `DRT:1638`; `CMD:54` | The tool that draws a new road point by point. | Draw Road, Drawing from Profile |
| Draw From Lane | **Draw From Lane** | Spline mode: hold Space and click a lane arrow at a road end | `MetaRoadEditor/Private/ModelingTools/DrawRoadTool/DrawRoadFromLaneTool.cpp:86` | Draws a new road that starts on a lane of an existing road. | Lane Successor Connection, Drawing from Lane Successor Connection |
| reference line | `--` | Pink line in the viewport (gray-violet in Offset mode) | `RSC` (the spline itself) | The road's own curve; lanes and distances are measured from it. | center line, spline line, axis |
| center lane | `--` | Viewport, Section mode | `MetaRoad::ZeroLaneIndex` (`LANE:281`) | The line between left and right lanes; it has no width. | zero lane |
| lane index | `--` | Copy Address text | `LANE:281` | A lane's number, counted from the reference line out: positive on the right (1, 2, ...), negative on the left (-1, -2, ...); 0 is the line itself. | lane id, lane number |
| spline point | **Spline Point** (menu section), **Add Spline Point Here**, **Delete Spline Point** | Spline mode, right-click | `SVIS:2248` | A point the road's curve passes through. | node, control point, key (for a point) |
| point type | **Spline Point Type** > **Arc**, **Linear**, ... | Spline mode, right-click a point | `MetaRoadEditor/Private/ComponentVisualizers/RoadSpline/RoadSplineCommands.cpp:43` | How the curve leaves a point: smooth, straight, or a circular arc. | arc node |
| road end | `--` ("the end" in hints, **Disconnect this end**) | Spline mode, first and last point | `JVIS:65` | Where a road starts or stops; it is free or joined. | endpoint, end point, terminal |
| section | **Road Section** (menu); **Split Full Section**, **Delete Section** | Section mode, right-click | `SECVIS:2207,653,656`; `XSEC:161` | A stretch of road with one set of lanes. | lane section, cross section |
| side section | **Split Left section** / **Split Right section** (by the lane under the pointer); **Left Side**, **Right Side** (only in Details > Road Layout) | Section mode, right-click; Details | `SECVIS:2209-2215`; `XSEC:41,173,179` | A stretch of one side's lanes, so each side can change in its own place. | sub-section, asymmetric section, Side: Both / Left / Right |
| section boundary | `--` (its position: **S**) | Section mode, a line across the road | `SECVIS:864` | Where one section ends and the next begins. | section start, section cut |
| lane | **Road Lane** (menu); **Add Lane to Left**, **Add Lane to Right**, **Delete Lane** | Section mode, right-click a lane | `SECVIS:2225,659-661`; `LANE` (`FRoadLane`) | A strip along the road with its own zone, width and direction. | -- |
| road zone | **Road Zone** (lane), **Change Road Zone** (picker), **Road Zone Types** (Project Settings) | Selection panel; Project Settings > Plugins > MetaRoad | `LANE:160`; `MetaRoadEditor/Private/DetailCustomizations/RoadSelectionDetails.cpp:593`; `MetaRoad/Public/MetaRoadSettings.h:37` | What a lane is: driving, sidewalk, parking, shoulder. | zone type, lane type, lane kind |
| road direction | **Direction**: **Right Hand**, **Left Hand** | Details > Road Layout | `MetaRoad/Public/Model/Road/RoadLayout.h:138`; enum `LANE:78-86` | Which side of the road traffic drives on. | traffic side |
| lane direction | **Direction**: **Default**, **Invert**; **Reverse Direction** (menu) | Selection panel; Section mode, right-click | `LANE:174`, `LANE:37-44`; `SECVIS:662` | Whether a lane runs with its side's traffic or against it. | reversed flag |
| offset | **Offset** (tile); overlay fields **S**, **R** | Edit > Offset | `CMD:38`; `OVIS:382,389`; `RoadLayout.h:133` | A sideways shift of all lanes away from the reference line. | lane offset curve, center line offset |
| width | **Width** (tile, overlay field); **Add Width Key** | Edit > Width | `CMD:39`; `WVIS:112,320`; `LANE:170` | How wide a lane is at each point along the road. | -- |
| key | **Add Key**, **Delete Key**, **Add Width Key** | Offset, Width and Attribute modes, right-click | `OVIS` (`AddKey`, `DeleteKey`); `AVIS:71-72`; `WVIS:112` | A value set at one point along the road; between keys it changes smoothly. | point (for a key), control point |
| S | **S** | Overlay field, viewport's lower right, while a key or boundary is selected | `SECVIS:864`, `OVIS:382` | Distance along the reference line from the road's start. For a width key, the overlay's **S** counts from the start of the lane's section (`WVIS:320`). | S-Offset, station |
| R | **R** | Offset mode overlay | `OVIS:389` | Sideways distance from the reference line. | R-Offset |
| attribute | **Attribute** (tile); **Create Attribute**, **Delete Attribute** | Edit > Attribute; right-click a lane | `CMD:41`; `AVIS:69-70` | Extra data on a lane: speed, marks, signals, props along it. | Create *AttributeName* |
| attribute key | **Add Key** (in the section "Attribute - *Name*") | Attribute mode, right-click | `AVIS:71` | Where along the lane an attribute changes or applies. | -- |
| road layout | **Road Layout** | Details of a road | `RSC:216` | All of a road's sections, lanes, offset and direction. | lanes struct |
| loop | **Loop**, **Looped Road Zone** | Draw Spline options | `MetaRoadEditor/Public/ModelingTools/DrawRoadTool.h:65-70` | A road that closes on itself; the zone fills its middle. | closed spline |
| Split Spline | **Split Spline** | Section mode, right-click | `SECVIS:655` | Cuts the road in two; the two ends stay joined. | -- |
| Fit Lanes Width | **Fit Lanes Width** | Utils section of the right-click menu | `CMD:66` | Makes lanes meet the widths of the joined road at the ends. | -- |
| Width Along Route | **Width Along Route** | Width mode, right-click | `WVIS:114` | Carries a lane's width along the roads it is joined to. | -- |
| Attach To | **Attach To** | Utils section of the right-click menu | `CMD:67` | Moves the road to another MetaRoad actor; its junctions move with it. | -- |
| Decal Priority | **Decal Priority** | Selection panel, a lane | `LANE:203` | Which lane's decals win where decals of two lanes overlap. | Traffic Priority |
| Skip Procedural Generation | **Skip Procedural Generation** | Selection panel (lane); Details (road) | `LANE:178`; `RSC:294` | Leave this lane or road out of the generated mesh. | -- |
| Sub Group | **Sub Group** | Details of a road | `RSC:304` | Roads with the same sub group are built as one mesh in their actor. | bake group |
| Roundabout {{pro}} | **Roundabout** | Create palette | `CMD:59` | A tool that draws a ring road by its center and radius. | -- |
| Draw Profile | **Draw Profile** | Draw Spline and Roundabout options | `MetaRoadEditor/Public/ModelingTools/DrawRoadTool.h:117-118` | The road profile a newly drawn road takes its lanes from. | -- |
| lane arrow (at a road end) | `--` ("lane arrow" in the tool's message) | Arrows at each lane of a road end | `DRT:4335` | A lane's end you can draw from or end a road on. | Lane Predecessor / Successor Connection |

## Junctions

| The docs' word | The UI's label, exactly | Where the user sees it | The code's name (file:line) | Plain definition | Do not write |
|---|---|---|---|---|---|
| junction | **Junction** (list row "Junction · N arms"); **Junction Record** (menu section) | Junction mode | `JOPS:806`; `JVIS:1265`; `REC` (`FRoadJunction`) | Any place where roads meet, kept as one object on a MetaRoad actor. | intersection, connection, link, record |
| Junction mode | **Junction** | Edit palette, beside Width | `CMD:40` | Shows the selected actor's junctions and edits them. | Junction sub-mode |
| Junction tool | **Junction** | Create palette; opened by **Change Arms...** | `CMD:55`; `MetaRoadEditor/Private/ModelingTools/JunctionTool/JunctionTool.cpp:279` | The tool that builds a junction from the road ends and cuts you click. | Intersection tool |
| Junction List | **Junction List** ("Junctions in *Actor* (N)") | Junction mode panel | `JDET:657,572` | The selected actor's junctions; each row has a dot in its outline's colour. | -- |
| joint | **Joint** | Junction List row | `JOPS:808` | Two road ends joined so one road carries on as the other. | link, connection, two ends joined, seam (for the whole joint) |
| slip road | **Slip Road** (list), "Slip road" (drag hint) | Junction List; drag hint | `JOPS:807`; `MetaRoad/Private/Network/Mouths.cpp:815` | A one-way road joining another road's side, at a shallow angle. | ramp (unless it is one), merge |
| T-junction | "T-junction" (drag hint) | Drag hint; status line | `MetaRoad/Public/Network/Build/Landings.h:35` | A road ending on another road's side, with turns both ways. | T, tee |
| one-sided T | "One-sided T: sidewalks", "One-sided T: two-way" | Drag hint | `MetaRoad/Private/Network/Mouths.cpp:813-814` | A road joining one side of another; only that side's lanes are cut. | drive-in |
| mouth | appears only inside **Stub in Mouth** / **Arm Stub in Mouth** | Shape Options; Junction tool options | `JDET:1116`; `JTOOL:87` | The opening in a road's side where another road joins it. | -- |
| crossing | "Crossing" (drag hint) | Drag hint; Draw Spline | `MetaRoad/Public/Network/Build/Landings.h:36`; `LG:1119` | Two roads crossing each other, both cut, joined by one junction. | X, cross junction, intersection |
| built junction | **Built** (badge) | Junction card | `JOPS:904` | A junction whose inside MetaRoad laid itself and lays again when you change the junction (an arrow, a shape option, its arms). Moving a road of it stretches the inside; it is not laid again. | generated junction, auto junction |
| interchange | `--` (named only in a tooltip of **Assemble**) | Junction mode | `JDET:405` | Several places joined by ramps, kept as one junction. | -- |
| seam | **Seams Held**, **Add Seam**, **Make Junction (N seams)** | Junction mode, Assemble | `JDET:1505`; `JVIS:80,1282` | The line across the lanes where a junction meets one of its roads. | cut line, connection, approach (see "Two labels") |
| arm | **Change Arms...**; "N arms" | Junction card; Junction List | `JDET:1246`; `JOPS:806` | A road that leads into a junction. | leg, branch, approach |
| inside | **Take into Inside**, **Release from Inside**; **Roads Inside (N)** | Junction mode, right-click a road; Technical Details | `JVIS:74-75`; `JDET:1156` | The roads that make up the junction: turns, stubs, ramps. | interior, connector roads, materialised |
| through road | **Through Roads** | Junction card | `JDET:1313` | A road that runs on through the junction instead of ending at it. | host, host road |
| movement | **Movement Table**; "N movements" (**Without a Road**) | Junction card | `JDET:822,830` | One way traffic can go through a junction: from a lane into a lane. | turn (for every movement), link, lane connection |
| Movement Table | **Movement Table**: **Default** / **Authored · N lane pairs** | Junction card | `JDET:822`; `JOPS:882-884` | Whose movements the junction drives: its own, or ones you or an import set. | Pairing Mode, Auto, Exhaustive (see "Two labels") |
| Without a Road | **Without a Road** | Junction card | `JDET:830` | Movements the table allows but no road inside carries. | -- |
| lane pair | **Set a pair...**, **Clear a pair...**; **Lane Pairs** | Junction mode, right-click a lane end; Technical Details | `JVIS:1338,1352`; `JDET:1185` | A link you set by hand from one lane into another, for example a U-turn. | link, lane connection |
| U-turn | `--` | Made with **Set a pair...** | `JVIS:1338` | A movement back the way you came; only ever a lane pair you set. | -- |
| lane arrow (at a junction) | **Traffic Direction** (its menu); **Lane Directions** (card row) | On each lane entering the selected junction | `MetaRoadEditor/Private/Utils/LaneArrowMenu.cpp:131-132`; `JDET:879` | The glyph that shows and sets where a lane may go. | turn arrow, direction flag |
| Forward / Left / Right / Default | **Forward**, **Left**, **Right**, **Default** | Traffic Direction menu | `MetaRoadEditor/Private/Utils/LaneArrowMenu.cpp:136-162` | Tick where the lane may go; **Default** gives it back its own. | Straight, Through |
| closed lane | `unverified` (no box ticked; the menu has no "No Entry" item) | Traffic Direction menu | `MetaRoadEditor/Private/Utils/LaneArrowMenu.cpp:92` (comment) | A lane with no box ticked: no traffic enters the junction from it. | No Entry (as a label) |
| Reset to Default | **Reset to Default** | Junction card, Lane Directions row | `JDET:884` | Gives every lane of the junction its own directions back. | -- |
| arrow colours | `--` | Lane arrows | `MetaRoadEditor/Private/Utils/LaneArrows.cpp:64-74` | White: the junction's own. Yellow: set by you or an import. Grey: nothing to set. | -- |
| Traffic Control | **Traffic Control**: **None**, **Uncontrolled**, **Stop**, **Yield**, **Signal** | Junction card | `JDET:785`; enum `REC:277-282` | Who has priority here; read by traffic and export, not by the mesh. | Control (see "Two labels"), priority type |
| state badge | **Not built**, **Built**, **Built · N kept roads**, **Built · lane pairs set inside**, **Assembled**, **Can't be rebuilt** | Junction card, right of the selected row | `JOPS:896-940` | What is inside the junction and how an edit treats it. | -- |
| Not built | **Not built**; button **Build...** | Junction card | `JOPS:896`; `JDET:1246` | A junction with no inside yet. | empty junction |
| Assembled | **Assembled**; view **Assemble** | Junction card; panel's View row | `JOPS:914`; `JDET:404` | A junction made of roads somebody chose; no build lays it again unasked. | materialised, manual junction |
| Can't be rebuilt | **Can't be rebuilt** | Junction card | `JOPS:940` | A built junction MetaRoad cannot lay again: its arrows and shape options are locked until the reason on the card is fixed. (Built junctions merged into one get the badge **Assembled** and the note "it cannot be rebuilt as one junction", `JOPS:917`.) | -- |
| outline colours | `--` | Junction outlines and list dots | `JOPS:65-67` | Green: built by MetaRoad. Violet: kept as it stands. Grey: nothing built. Orange: selected. | -- |
| Kept as It Stands | **Kept as It Stands** (pin); **Locked** (lock) | Junction card | `JDET:1009` | The junction's roads stay as they are; shape options wait for **Rebuild**. | frozen, materialised |
| kept road | **Kept Roads** ("N of M roads"); "(kept)" | Junction card; Technical Details | `JDET:1051`; `RSC:710-716` | A road inside that keeps its shape when MetaRoad lays the junction again. | person's road, authored road, locked road |
| Shape Options | **Shape Options** (also "-- wait for Rebuild", "-- locked") | Junction card | `JDET:1079-1081` | How MetaRoad lays the junction's inside. | Build options, recipe |
| Straight Roads | **Straight Roads** | Shape Options | `JDET:1083` | Lay roads straight on between arms that face each other. | Forward Splines (see "Two labels") |
| Turn Roads | **Turn Roads** | Shape Options | `JDET:1090` | Lay the left and right turns between neighbouring arms. | Turn Splines (see "Two labels") |
| stub | **Arm Stubs** | Shape Options; Junction tool options | `JDET:1097`; `JTOOL:72` | A short road in front of each road end; the turns start from it. | forward indent, entry piece |
| Stub Length | **Stub Length (cm)** | Shape Options | `JDET:1106` | How far the stub reaches into the junction, in centimeters. | Forward Indent, Forward Indent Cm (see "Two labels") |
| Stub in Mouth | **Stub in Mouth** | Shape Options, where a road end stands in a mouth | `JDET:1116` | Lay a stub at a road end that joins another road's side. | Arm Stub in Mouth (see "Two labels") |
| corners | **Corners**: **At the Kerb**, **Round the Pavement**, **Own**; **Own Corner Kerb (cm)** | Junction tool options; mouse wheel while Space-dragging ("Wheel: corners X.X m") | `JTOOL:102-111`; enum `REC:136-146`; `LG:1146` | How round the curb turns at each corner of a junction. | corner radius (as a field), fillet |
| Cut Through Roads | **Cut Through Roads** | Junction card; right-click menu; Junction tool | `JDET:1280`; `JVIS:63`; `JTOOL:185` | Cuts the roads that run through a junction into road ends, so every lane can turn. | split through roads |
| Into New Actor | **Into New Actor** | Junction tool options | `JTOOL:158-159` | Put the junction's inside into a new MetaRoad actor. | -- |
| Ends Set Back | **Ends Set Back** | Junction tool options (read-only) | `JTOOL:119-121` | How far **Accept** moves road ends back to make room. | -- |
| node | `--` ("made from N node(s)" in the tool's message) | Junction tool, a clicked road end or cut | `MetaRoadEditor/Private/ModelingTools/JunctionTool/JunctionTool.cpp:2139` | A road end or a cut you clicked to be part of the junction. | seam (inside the tool), point |
| Select / Assemble / Find Junctions | **Select**, **Assemble**, **Find Junctions** | View row, top of the Junction mode panel | `JDET:400,404,431` | Three views: edit one junction; build one from seams; confirm suggestions. | Detect, modes |
| suggested junction | **Suggested Junction** | Find Junctions; right-click | `JVIS:1313`; `JDET:1460-1474` | A place that looks like a junction but is not one yet. | offer, candidate |
| Create Junction / Create All | **Create Junction**, **Create All N**, **Create All Suggested Junctions**, **Adjust Seams...**, **Hide** | Find Junctions | `JVIS:76-77,83`; `JDET:1423-1444,1463,1473` | Confirm one suggestion, all of them, or change its seams first. | Confirm |
| Make Junction | **Make Junction (N seams)** | Assemble, panel and right-click | `JVIS:79,1282` | Makes a junction of the seams held and the roads they close in. | Merge |
| Add Seam / Remove Seam / Clear Seams | **Add Seam**, **Remove Seam**, **Clear Seams** | Assemble, right-click | `JVIS:80-82` | Hold or let go of seams before **Make Junction**. | -- |
| Add Held Seams / Remove Held Seams | **Add Held Seams**, **Remove Held Seams** | Assemble panel, "With the Selected Junction" | `JDET:1523,1526` | Add the seams held to the selected junction, or take them off. | -- |
| Split to Places | **Split to Places**; **Split to N Places** | Assemble panel; right-click | `JDET:1530`; `JVIS:61,1305` | One junction per place it stands on; its inside becomes arms. | -- |
| Add Node on Body | **Add Node on Body** | Assemble, right-click a road | `JVIS:73` | Adds a cut on a road's middle to use as a seam. | -- |
| Change Arms... / Build... | **Change Arms...**, **Build...** (never built) | Junction card | `JDET:1246` | Opens the Junction tool on this junction. | Rebuild (for this button) |
| Rebuild | **Rebuild** | Junction card; Junction tool | `JDET:1258`; `JTOOL:168` | Lays the junction's inside again MetaRoad's way, keeping kept roads' shapes. | Regenerate |
| Full Rebuild | **Full Rebuild** | Junction card, Kept Roads row | `JDET:1266` | Lays the inside again and replaces the kept roads too. | -- |
| Hand Over to MetaRoad | **Hand Over to MetaRoad** | Junction card | `JDET:1274` | Drops the authored movement table; MetaRoad lays the junction as its own. | -- |
| Dissolve | **Dissolve** | Junction card; right-click; Junction tool | `JDET:1291`; `JVIS:62`; `JTOOL:178` | Removes the junction and its inside; the roads around it stay. | Delete junction |
| Disconnect this end / Disconnect All | **Disconnect this end**, **Disconnect All** | Junction mode, right-click a seam | `JVIS:65-66` | Takes one road end, or all, off the junction. | Disconnect (Spline menu) |
| Level width here | **Level width here** (section "Width at this Approach") | Junction mode, right-click a seam | `JVIS:67,1403` | Makes the lanes at this seam meet the widths across it. | -- |
| Widen / Narrow | **Widen to the full width**, **Narrow to one side** (section "Seam on the Road's Body") | Junction mode, right-click a seam on a road's side | `JVIS:70-71,1421` | Changes which lanes a cut in a road's side takes. | -- |
| Start a road from this lane | **Start a road from this lane** | Junction mode, right-click a lane end | `JVIS:1372` | Starts Draw From Lane on this lane. | -- |
| owner actor | **Select Owner Actor**; **Stored On** | Junction card; right-click a grey seam | `JVIS:78,1267`; `JDET:1140` | The MetaRoad actor a junction is kept on. | home, home actor |
| join into a road's side | "Hold to join into another road: slip road, T-junction or crossing" | Spline mode: drag a road end with Space held | `LG:1119` | Drag a road end onto another road to build a slip road, T or crossing. | body landing, gesture |
| Release (a road) | **Release** | Technical Details, a road not in this world | `JDET:329` | Takes a missing road off the junction's inside list. | -- |

## Actors and build

| The docs' word | The UI's label, exactly | Where the user sees it | The code's name (file:line) | Plain definition | Do not write |
|---|---|---|---|---|---|
| MetaRoad actor | "MetaRoad actor" (**Convert to MetaRoad Actor**) | Outliner; notices; menus | `ACT:47` (`AMetaRoad`); `MetaRoadEditor/Private/MetaRoadLevelStatusSubsystem.cpp:162` | The actor that holds roads and junctions; MetaRoad sees roads only on it. | road actor, UnrealDrive actor, Meta Road actor |
| plain actor | "not a MetaRoad actor" | Mode panel; viewport notice | `TK:350` | Any other actor; MetaRoad ignores roads on it until converted. | -- |
| Convert to MetaRoad Actor | **Convert to MetaRoad Actor**; **Convert** (notice) | Actor right-click; Spline menu; mode panel; notice | `MetaRoadEditor/Private/BindCommands.cpp:215`; `CMD:69` | Moves the roads of plain actors onto MetaRoad actors, unchanged. | -- |
| Bake | **Bake** (tile); **Bake Selected**, **Bake All**, **Clear Selected**, **Clear All** | Create palette, last tile | `CMD:44`; `MetaRoadEditor/Private/EditorMode/Widgets/SMetaRoadBakePanel.cpp:65-88` | Saves the road meshes as assets and actors in the level. | Bake palette, Export tile |
| generated actor | **Last Generated Actor**; **Replace on Regenerate** | Details of a MetaRoad actor | `ACT:54,70` | The actor **Bake** made from a MetaRoad actor's mesh. | baked actor |
| Build Settings | **Build Settings** > **Edit...** (window **Road Build Settings**) | Details of a MetaRoad actor | `ACT:293`; `MetaRoadEditor/Private/DetailCustomizations/MetaRoadActorDetails.cpp:176,194,371` | How the actor's road mesh is built: triangles, textures, decals, layers. | triangulation settings (for all of it) |
| Save as Template | **Save as Template** > **Save...** | Details of a MetaRoad actor | `MetaRoadEditor/Private/DetailCustomizations/MetaRoadActorDetails.cpp:214,232` | Saves the selected road actor as a Blueprint to place again. | -- |
| snapshot | **Snapshot** (Details section); **Road Snapshot** (build settings); **Status**: **Up to date** / **No data** / **Out of date**; **Update** | Details of a MetaRoad actor | `ACT:110-148`; `MetaRoadEditor/Private/DetailCustomizations/MetaRoadActorDetails.cpp:240-297` | The built road stored as data, for PCG, projection and games. | cache |
| Use With PCG / Use With ZoneGraph | **Use With PCG**, **Use With ZoneGraph** | Details > Snapshot | `ACT:110,124` | Keep the snapshot for PCG graphs, or for ZoneGraph lanes. | -- |
| out-of-date notice | "{N} road actors are out of date and need to be rebuilt" (wording varies by count) + **Rebuild** | Top right of the viewport | `MetaRoadEditor/Private/MetaRoadLevelStatusSubsystem.cpp:197,259` | Says road actors need their snapshots rebuilt; the button does it. | -- |
| runtime build | **Spawn Runtime Road**, **Build Road** (Blueprint) | Blueprint, category MetaRoad > Runtime | `MetaRoadMeshBuild/Public/MetaRoadMeshBuild/MetaRoadRuntimeBuildHost.h:67,83` | Making and building roads while the game runs. | -- |
| Network library | Blueprint categories **Network \| Road**, **Record**, **Interior**, **Movement**, **Read** | Blueprint node menu | `MetaRoad/Public/MetaRoadNetworkLibrary.h:139-781` | Blueprint nodes that add roads and build junctions, in the editor or a game. | -- |

## Import and export

| The docs' word | The UI's label, exactly | Where the user sees it | The code's name (file:line) | Plain definition | Do not write |
|---|---|---|---|---|---|
| I/O palette | **I/O** (groups **Import**, **Export**) | Meta Road mode, third palette | `MetaRoadEditor/Public/EditorMode/MetaRoadPaletteExtensions.h:29` | Every file format MetaRoad reads or writes. | File > Import, Bake palette |
| MR Network (.mrn) | **MRN** (tile); "Import MR Network" (file dialog) | I/O > Import / Export | `CMD:46-47`; `MetaRoadEditor/Private/MetaRoadImportExport.cpp:163` | MetaRoad's own file of roads and junctions. | MRN format, MetaRoad file |
| Export Selected / Export All | **Export Selected**, **Export All** | Every export window | `MetaRoadEditor/Private/EditorMode/Widgets/SMetaRoadExportPanel.cpp:60,64` | Write the selected actors, or every road in the level. | -- |
| OpenStreetMap {{pro}} {{experimental}} | **OSM** (tile); window "Import OpenStreetMap (Experimental)" | I/O > Import > OSM | `MetaRoadOSM/Private/MetaRoadOSM/OsmImportUI.cpp:118` | Imports a real area's roads and junctions from map data. | OSM import tool |
| OpenDRIVE {{pro}} | **XODR** (tile); windows "Import OpenDRIVE", "Export OpenDRIVE" | I/O > Import / Export > XODR | `MetaRoadOpenDrive/Private/MetaRoadOpenDrive/OpenDriveImportUI.cpp:77,79,225` | The road-network file format of driving simulators. | File > Import OpenDRIVE |
| FBX | **FBX** | I/O > Export > FBX | `CMD:48` | Writes road meshes to `.fbx` files for other programs. | Export tile, Bake palette > Export |
| Tile Map Window | **Tile Map Window** (actor) | Place Actors; Details | `MetaRoadEditor/Public/TileMapWindow.h:19` (`ATileMapWindow`) | A web map shown under the level, to place roads on real places. | Tile Window |

## Detail splines

| The docs' word | The UI's label, exactly | Where the user sees it | The code's name (file:line) | Plain definition | Do not write |
|---|---|---|---|---|---|
| detail spline | `--` (Blueprint category **Detail Splines**) | -- | `MetaRoad/Public/MetaRoadDetailSplineLibrary.h:47` | A curve on a road actor that adds marks, sidewalks or crosswalks on top. | magnetic spline |
| Crosswalk {{pro}} | **Crosswalk** | Create palette | `CMD:56` | A striped crossing drawn across a road. | zebra tool |
| Mark {{pro}} | **Mark** | Create palette | `CMD:57` | A painted line or shape drawn on the road surface. | Chevron (tile) |
| Sidewalk {{pro}} | **Sidewalk** | Create palette | `CMD:58` | A closed island of sidewalk drawn on the road. | -- |

## Profiles and presets

| The docs' word | The UI's label, exactly | Where the user sees it | The code's name (file:line) | Plain definition | Do not write |
|---|---|---|---|---|---|
| Road Profile | **Road Profile** | Content Browser > Meta Road | `MetaRoadEditor/Private/Assets/RoadProfileEditor/RoadProfileAction.cpp:23` | An asset that holds a road's lanes, to draw new roads with. | DefaultPreset |
| Create Profile | **Create Profile** | Section mode, right-click | `SECVIS:657` | Saves the selected section's lanes as a Road Profile. | -- |
| Curb Profile | **Curb Profile** | Content Browser > Meta Road | `RoadCurbProfileAction.cpp:23` | An asset that shapes the curb's cross section. | Kerb Profile |
| Mark Profile | **Mark Profile** | Content Browser > Meta Road | `RoadMarkProfileAction.cpp:23` | An asset that describes a painted line: width, dashes, color. | -- |
| Attribute Profile | **Attribute Profile** | Content Browser > Meta Road | `RoadLaneAttributeDescriptorAction.cpp:19` | An asset that defines an attribute type you can put on lanes. | descriptor |
| Road Polygon Profile {{pro}} | **Road Polygon Profile** | Content Browser > Meta Road | `RoadPolygonProfileAction.cpp:23` | An asset that shapes a stamped polygon, such as a road arrow. | Polygon Profile |
| Road Build Preset | **Road Build Preset** | Content Browser > Meta Road; Edit > Preset | `MetaRoadEditor/Private/RoadBuildPresetAction.cpp:14` | Saved build settings you can apply to many road actors. | tool preset, Preset menu |
| Preset mode | **Preset** (tile); **Apply** (viewport bar) | Edit palette | `CMD:42`; `TK:850` | Try build settings on the live preview, then **Apply** them. | -- |

## Two labels for one thing

Findings for the owner. Until the UI is unified, a page quotes the label of the place it describes, and uses the docs'
word above in running text. The docs' word is the label of the place a user edits most.

| Thing | Label 1 (where) | Label 2 (where) | Docs' word |
|---|---|---|---|
| Lay straight-on roads | **Forward Splines** (Junction tool, `JTOOL:60-61`) | **Straight Roads** (Junction card, `JDET:1083`) | Straight Roads (the card) |
| Lay turns | **Turn Splines** (Junction tool, `JTOOL:64-65`) | **Turn Roads** (Junction card, `JDET:1090`) | Turn Roads (the card) |
| Stub depth | **Forward Indent Cm** (Junction tool, `JTOOL:78-79`) | **Stub Length (cm)** (Junction card, `JDET:1106`) | Stub Length (the card) |
| Stub at a road end in a mouth | **Arm Stub in Mouth** (Junction tool, `JTOOL:87`) | **Stub in Mouth** (Junction card, `JDET:1116`) | Stub in Mouth (the card) |
| Priority at a junction | **Control** (Junction tool, `JTOOL:137-138`) | **Traffic Control** (Junction card, `JDET:785`) | Traffic Control (the card) |
| Whose movement table | **Pairing Mode**: **Auto** / **Exhaustive** (Junction tool, read-only, `JTOOL:143-144`) | **Movement Table**: **Default** / **Authored** (Junction card, `JDET:822`; `JOPS:882-884`) | Movement Table (the card) |
| Stubs at junction arms | **Arm Stubs** (card and tool, `JDET:1097`, `JTOOL:72`) | **Junction Stubs** (OpenStreetMap import, `MetaRoadOSM/Public/MetaRoadOSM/OsmImportSettings.h:277`) | Arm Stubs |
| A junction's line at one road | **Seams Held**, **Add Seam** (Assemble, `JDET:1505`, `JVIS:80`) | **Approaches (N)** (Technical Details, `JDET:1146`); "Width at this Approach" (menu section, `JVIS:1403`) | seam |
| A side join | "One-sided T: ..." (drag hint, `MetaRoad/Private/Network/Mouths.cpp:813-814`) | "Mouth" in **Stub in Mouth** (card, `JDET:1116`) | one-sided T for the shape; mouth only for the opening |
| The road's edge | "Kerb" in **At the Kerb**, **Own Corner Kerb (cm)** (`JTOOL:102-111`) | "Curb" in **Curb Profile** (`RoadCurbProfileAction.cpp:23`), **Curb Cut** attribute (`MetaRoad/Public/Attributes/RoadLaneAttributeCurbCut.h:134`) | curb in prose; quote the label as shown |
| The walkway beside the road | "Pavement" in **Round the Pavement** (`REC:143`, Junction tool) | **Sidewalk** (Create tile, `CMD:58`; Sidewalk Height attribute; road zone) | sidewalk in prose; quote the label as shown |
| Which side traffic drives on | **Direction**: **Right Hand** / **Left Hand** (Road Layout, `RoadLayout.h:138`) | **Driving Side**: Auto / Right / Left (OpenStreetMap import, `MetaRoadOSM/Public/MetaRoadOSM/OsmImportSettings.h:243`, enum `:176`) | road direction |
| The product's name in the UI | **Meta Road** (mode `MetaRoadEditorMode.cpp:71`; Details category `ACT:54`; Content Browser category) | **MetaRoad** (Project Settings section `MetaRoadSettings.cpp:223`; **Convert to MetaRoad Actor**; **Hand Over to MetaRoad**) | MetaRoad; "Meta Road" only when naming the mode or a category |
| The road-drawing tool | **Spline** (Create tile, `CMD:54`) | **Draw Spline** (tool name, `DRT:1638`) | Draw Spline; "the **Spline** tile" for the tile |

One label for two things: **lane arrow** names both the arrows at a free road end (draw from or end on a lane,
`DRT:4335`) and the arrows on a junction's entering lanes (the **Traffic Direction** menu, `JDET` help icon tooltip near
`:444`). Pages always say which: "a lane arrow at a road end", "a junction's lane arrow".
