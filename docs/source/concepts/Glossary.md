# Glossary

The words MetaRoad uses for roads and junctions. A word in **bold** after the meaning is the label you see on screen.

Arm
: A road that leads into a junction. **Change Arms...** adds or takes them off. [Edit a Junction](/editing/JunctionMode.md)

Assembled
: A junction made of roads somebody chose. MetaRoad never lays it again unless you ask. [Find and Assemble](/junctions/FindAndAssemble.md)

Attribute
: Extra data on a lane, such as speed, road marks or signals. [Attributes](/concepts/Attributes.md)

Bake
: Saves the road meshes as assets and actors in the level. [Bake](/baking/BakeStaticMesh.md)

Built
: A junction whose inside MetaRoad laid. Any change to it lays the inside again at once. [Edit a Junction](/editing/JunctionMode.md)

Corners
: How round the curb turns at each corner of a junction. [Junction Tool](/create-tools/JunctionTool.md)

Crossing
: Two roads that cross, both cut, joined by one junction. [Junctions](/concepts/Junctions.md)

Detail spline
: A curve on a road actor that adds road marks, sidewalks or crosswalks. [Detail Splines](/concepts/DetailSplines.md)

Edit mode
: One tile of the **Edit** palette, such as **Spline**, **Section** or **Junction**: a way to edit the selected roads. [The Meta Road Editor Mode](/editor-mode/MetaRoadEditorMode.md)

Find Junctions
: Shows places that look like a junction but are not one yet, so you can confirm them. [Find and Assemble](/junctions/FindAndAssemble.md)

Inside
: The roads that make up a junction: its turns, stubs and ramps. [Junctions](/concepts/Junctions.md)

Interchange
: Several places joined by ramps, kept as one junction. [Find and Assemble](/junctions/FindAndAssemble.md)

Joint
: Two road ends joined, so one road carries on as the other. [Junctions](/concepts/Junctions.md)

Junction
: Any place where roads meet: a joint, a slip road, a T-junction, a crossing, an interchange. [Junctions](/concepts/Junctions.md)

<!-- ![A joint, a slip road, a T-junction and a crossing side by side, seen from above](/img/glossary/junction-shapes.png) -->

Junction mode
: The **Junction** tile of the **Edit** palette: see and change the junctions of the selected actor. [Edit a Junction](/editing/JunctionMode.md)

Junction tool
: The **Junction** tile of the **Create** palette: click road ends and cuts, then **Accept** to build a junction. [Junction Tool](/create-tools/JunctionTool.md)

Kept as it stands
: A junction whose roads stay as they are; shape options wait for **Rebuild**. Shown as **Kept as It Stands**. [Find and Assemble](/junctions/FindAndAssemble.md)

Kept road
: A road inside a junction that keeps its shape when MetaRoad lays the junction again. [Edit a Junction](/editing/JunctionMode.md)

Key
: A value set at one point along a road, such as a lane's width; between keys it changes smoothly. [Road Model](/concepts/RoadModel.md)

Lane
: A strip along a road with its own zone, width and direction. [Road Model](/concepts/RoadModel.md)

Lane arrow
: At a road end, a lane you can draw from or end on; at a junction, where a lane may go (**Traffic Direction**). [Edit a Junction](/editing/JunctionMode.md)

Lane index
: A lane's number, counted from the reference line out: 1, 2 on the right, -1, -2 on the left. [Road Model](/concepts/RoadModel.md)

<!-- ![A road's lanes numbered from the reference line out: 1 and 2 on the right, -1 and -2 on the left](/img/glossary/lane-index-numbering.png) -->

Lane pair
: A link you set by hand from one lane into another, for example a U-turn. **Set a pair...** [Edit a Junction](/editing/JunctionMode.md)

Meta Road mode
: The editor mode that holds every MetaRoad tool. Pick **Meta Road** in the mode list. [The Meta Road Editor Mode](/editor-mode/MetaRoadEditorMode.md)

MetaRoad actor
: The actor that holds roads and junctions. MetaRoad ignores roads on any other actor. [Actors and Grouping](/concepts/ActorsAndGrouping.md)

Mouth
: The opening cut in a road's side where another road joins it. **Stub in Mouth** [Junctions](/concepts/Junctions.md)

Movement
: One way traffic can go through a junction, from one lane into another. [Junctions](/concepts/Junctions.md)

Movement Table
: The list of movements a junction drives: its own (**Default**) or set by you or an import (**Authored**). [Edit a Junction](/editing/JunctionMode.md)

MR Network
: MetaRoad's own file of roads and junctions, `.mrn`. Its tile is **MRN**. [MR Network](/io/MRN.md)

Offset
: A sideways shift of all of a road's lanes away from its reference line. [Offset Mode](/editing/OffsetMode.md)

One-sided T
: A road joining one side of another; only that side's lanes are cut. [Connect Roads by Dragging](/junctions/ConnectByDragging.md)

<!-- ![A one-sided T and a T-junction from above: one side of the road cut, and both sides cut](/img/glossary/one-sided-t-and-t-junction.png) -->

OpenDRIVE {{pro}}
: The road-network file format of driving simulators. Its tiles are **XODR**. [OpenDRIVE](/integrations/OpenDrive.md)

OpenStreetMap {{pro}}
: Free map data of the real world; imports a real area's roads and junctions. Its tile is **OSM**. [OpenStreetMap](/integrations/OpenStreetMap.md)

Owner actor
: The MetaRoad actor a junction is kept on. **Select Owner Actor** [Actors and Grouping](/concepts/ActorsAndGrouping.md)

Palette
: A row of tiles in the mode panel: **Create**, **Edit**, **I/O**, **Misc**. [The Meta Road Editor Mode](/editor-mode/MetaRoadEditorMode.md)

Reference line
: A road's own curve, drawn pink; lanes and distances are measured from it. [Road Model](/concepts/RoadModel.md)

<!-- ![A road's pink reference line with the S axis along it and the R axis across it](/img/glossary/reference-line-s-r.png) -->

Road
: A curve with lanes on it: what you draw and edit. Its tile is **Spline**. [Road Model](/concepts/RoadModel.md)

Road Profile
: An asset holding a set of lanes, to draw new roads with. [Road Profile](/profiles/RoadProfile.md)

Road zone
: What a lane is: driving, sidewalk, parking, shoulder. **Road Zone** [Road Zones](/concepts/RoadZones.md)

S and R
: Where a point is: S is the distance along the reference line, R the distance across it. [Road Model](/concepts/RoadModel.md)

Schematic and Preview
: The two views of the mode: lanes drawn as lines, or the live road mesh. [The Meta Road Editor Mode](/editor-mode/MetaRoadEditorMode.md)

Seam
: The line across the lanes where a junction meets one of its roads. [Junctions](/concepts/Junctions.md)

<!-- ![A T-junction from above with its three seams drawn as lines across the lanes](/img/glossary/seams-of-a-t-junction.png) -->

Section
: A stretch of road with one set of lanes. **Road Section** [Section Mode](/editing/SectionMode.md)

Side section
: A stretch of one side's lanes, so each side can change lanes in its own place. **Split Left section** [Section Mode](/editing/SectionMode.md)

Slip road
: A one-way road joining another road's side at a shallow angle. **Slip Road** [Connect Roads by Dragging](/junctions/ConnectByDragging.md)

Snapshot
: The built road kept as data, for PCG, ZoneGraph and games. [Road Snapshot](/concepts/RoadSnapshot.md)

Stub
: A short road in front of each road end of a junction; the turns start from it. **Arm Stubs** [Junction Tool](/create-tools/JunctionTool.md)

T-junction
: A road ending on another road's side, with turns both ways. [Connect Roads by Dragging](/junctions/ConnectByDragging.md)

Through road
: A road that runs on through a junction instead of ending at it. **Through Roads** [Edit a Junction](/editing/JunctionMode.md)

Traffic Control
: Who has priority at a junction: none, stop, yield or a signal. Read by traffic and export. [Edit a Junction](/editing/JunctionMode.md)
