# The Network Blueprint Library

The Network library (`UMetaRoadNetworkLibrary`) adds roads, joins them and builds junctions from a Blueprint or a
script, in the editor and in a packaged game. Change roads only through it: a road changed some other way leaves its
junctions behind ([Runtime Build](/baking/RuntimeBuild.md#junctions-in-a-game)).

Every node is in the Blueprint menu under **MetaRoad > Network**. All of them work in the editor and in a packaged
game. In the editor each node is one undo step.

## Example: build a T-junction

Three roads whose ends meet at one point become one junction.

![A Blueprint graph, steps 1-2: three Road End nodes into a Make Array, into Make Junction's Ends](/img/runtime/network-blueprint-make-junction-graph.png)

1. **Road End** for each road: **Road** the road, **High S** on for its far end, off for its start.
2. **Make Array** of the three, into **Make Junction** as **Ends**. Leave the other pins at their defaults.

![The same graph, steps 3-4: the result broken, a Branch on Done prints the Verdict, a For Each Loop runs Build Road over Actors To Rebuild](/img/runtime/network-blueprint-make-junction-graph-2.png)

3. Break the result. **Done** off means nothing changed; print **Verdict** to see why.
4. In a game, call **Build Road** of the runtime build host ([Runtime Build](/baking/RuntimeBuild.md)) on every actor in
   **Actors To Rebuild**, in a **For Each Loop**. Nothing rebuilds a road in a game by itself.

![The three streets after the graph ran in the editor: one T-junction built where their ends met](/img/runtime/network-blueprint-make-junction-result.png)

Two road ends only? **Create Link** joins them as a joint. Ask **Plan Junction** first, with the same pins, to learn
what **Make Junction** would do without changing anything.

## What every node answers

Every node except **Make Road Lane**, **Make Lane Section** and **Road End** returns a result. Break it for these pins:

| Pin | What it holds |
|---|---|
| **Done** | On: the node did what was asked. Off: it refused and wrote nothing |
| **Verdict** | One line: what was done, with its numbers, or why it was refused |
| **Junction Id** | The junction the node made, edited or read; empty for a road node |
| **Approaches**, **Pairs**, **Interior Roads** | That junction afterwards: its seams, its lane pairs, the roads of its inside |
| **Records Before** / **After**, **Roads Before** / **After** | Junctions and roads in the world before and after the node |
| **Actors To Rebuild** | MetaRoad actors whose meshes and snapshot are now out of date |

The pins that name a place:

| Name | What it is |
|---|---|
| **Road End Address** | Where a junction meets a road: a road's own end (**Road End**), or one side of a cut across a road (**Node on Body** gives the two) |
| **S** | Distance along the road from its start, in centimeters |
| **Span Index** | The stretch of road between two section boundaries; 0 is the first |
| **Lane Index** | +1 is the first lane right of the center lane, -1 the first left |

## Road

| Node | What it does |
|---|---|
| **Add Road Spline** | Adds a road to a MetaRoad actor through **World Points**; **Point Type** is Curve by default. The road has no lanes until **Replace Layout** |
| **Make Road Lane** | One lane: a zone (**Make Instanced Struct** of a Road Zone) and a width, 350 cm by default |
| **Make Lane Section** | A section of **Left Lanes** and **Right Lanes**, each listed from the center lane out |
| **Replace Layout** | Replaces all the road's lanes. A lane passed back with its id stays that lane, with its attributes and lane pairs. Refused while a junction stands on the road's side |
| **Move Road Points** | Moves points (index to world location) in one edit; joined roads and junctions follow. All or nothing |
| **Sync Joints Of** | Makes the road's junctions follow its points after you moved them some other way |
| **Set Width Key** | Sets a lane's width at **S**; the lanes joined to it follow |
| **Set Offset Key** | Shifts every lane sideways at **S**, in cm, positive to the right |
| **Set Attribute Key** | Writes an attribute key on a lane at **S**: **Kind** by name (Speed, Mark, Signal or an Attribute Profile's name), **Fields** as struct text, for example `(MaxSpeed=13.9)` in meters per second |
| **Carry Width Along Route** | Passes one lane's width from both its ends on to the roads joined to it, as **Width Along Route** in Width mode |
| **Split Section** | Adds a section boundary at **S** |
| **Delete Section** | Removes the section boundary that opens **Span Index** (1 or more) |
| **Split Road** | Cuts the road in two at **Spline Key** (2.5: halfway from point 2 to 3); the halves stay joined. **Out New Road** is the far half |
| **Remove Road** | Takes the road off its junctions, then removes it. The one way to remove a road: one destroyed otherwise stays named by its junctions |
| **Set Closed Loop** | Closes the road into a loop, or opens one |
| **Set Loop Fill** | Fills a closed road's middle with a zone: an island, a lawn, a parking area. An empty zone removes the fill. Rebuild the actor to see it |

## Address

| Node | What it does |
|---|---|
| **Road End** | A road's start, or its far end with **High S** on |
| **Lane Ends At** | The lanes at a road end address that leave their road into the junction (**Outgoing**) or arrive on it (**Incoming**) |
| **Entering Lanes Of** | The lanes entering a junction: where its lane arrows stand |

Three more nodes are on the MetaRoad subsystem (`UMetaRoadSubsystem`), category **MetaRoad > Network**:

| Node | What it does |
|---|---|
| **Resolve Road** | The road with this id, or why there is none: not loaded, or missing |
| **Find Lane** | Where a lane is, by road id and lane id: its road, section, lane index and side |
| **Resolve End** | The road and **S** of a road end address |

## Junction (category Record)

| Node | What it does |
|---|---|
| **Create Link** | Joins two road ends end to end: a new joint, or the second end added to the junction of the first. Refused onto a built junction: use **Add Approach** |
| **Create Junction** | A junction over these road ends, with no inside yet. Ends at different places: use **Make Junction** |
| **Add Approach** | Adds a road end to a junction. A built junction is built again to take it |
| **Add Approaches** | Adds several at once, such as both sides of a cut from **Node on Body** |
| **Remove Approach** | Takes a road end off a junction. A built junction is built again; a junction left with nothing set by hand is removed |
| **Remove Seams** | Takes seams off a junction in one step, as **Remove Seam** in Junction mode |
| **Node on Body** | Cuts a road at **S**, or reuses a section boundary within **Tolerance Cm** (200). Returns the cut's two road end addresses. Pin **Cut**: **Full Width**, or **One Side** on the **Side** you give |
| **Land on One Side** | Lands a slip road's end on a road's side at **S**, coming from **Near Side**. Nothing is built between them: the slip road itself carries the traffic on |
| **Merge Junctions** | Makes several junctions one, with these seams and extra **Interior Roads**. The result is assembled |
| **Split Junction to Places** | One junction per place the junction stands on, as **Split to Places** |
| **Confirm All Offers** | Makes every suggested junction a junction, as **Create All** in Find Junctions |
| **Set Control** | Sets the junction's Traffic Control: **None**, **Uncontrolled**, **Stop**, **Yield** or **Signal** |
| **Set Build Recipe** | Sets the Shape Options the next **Rebuild Interior** uses: **Forward Splines**, **Turn Splines**, **Forward Indent Cm**, **Arm Stub in Mouth**, **Arm Stubs** |
| **Level Seam Widths** | Makes the lanes at this seam take the widths across it, as **Level width here** |
| **Set Boundary Width** | Widens a cut in a road's side to the full width, or narrows it to one side |

## Junction inside (category Interior)

| Node | What it does |
|---|---|
| **Make Junction** | A junction over these road ends with its inside built, all or nothing. Ends at one point get a MetaRoad actor of their own; a junction on a road's side goes into that road's actor; **Into New Actor** always makes a new one |
| **Plan Junction** | The same pins as **Make Junction**; writes nothing. **Verdict** says what it would build, or why it would refuse |
| **Land End** | Lands a road end on another road's side and builds it. Pin **Width**: **Full Width** makes a T-junction; **One Side** makes a slip road or a one-sided T, read from the lanes and the angle |
| **Cross Roads** | Crosses two roads: both are cut where they cross, one junction, its inside built. **Near A Point** and **Point** pick one crossing of several. Refused for roads meeting at less than 30° |
| **Can Build Interior** | Whether **Rebuild Interior** would lay an inside here; writes nothing |
| **Rebuild Interior** | Lays the inside again MetaRoad's way; your edits to the inside are lost, the Movement Table stays |
| **Hand Over to Meta Road** | **Rebuild Interior** that also gives the Movement Table back to **Default** |
| **Dissolve Junction** | Removes the inside, then the junction; its roads stay |
| **Cut the Through Roads** | Cuts the roads that run through a built crossing or T into road ends, keeping its arrows and lane pairs |
| **Set Junction Corners** | Rebuilds a built junction with **Corners**: **At the Kerb**, **Round the Pavement** or **Own** (**Own Corner Kerb Cm**, 500) |
| **Take Into Interior** | Adds a road to the junction's inside; the junction becomes assembled |
| **Put Road Drawn Inside** | Takes a road you drew from a lane end in (**From**) to a lane end out (**To**) of a built junction. If an inside road lies between them, it is reshaped; if not, the road joins the inside as a movement of its own |
| **Release from Interior** | Lets a road out of the inside: an ordinary road again |
| **Release from Interior by Id** | The same by road id, for a road no longer in the level. Until it leaves, **Rebuild Interior** and **Dissolve Junction** refuse |

## Movement

| Node | What it does |
|---|---|
| **Set Lane Exit** | Sets a junction's lane arrow. **Movements**: **Straight**, **Left**, **Right**; none closes the lane, all three is **Default**; **Any Direction** allows every legal way. Makes the Movement Table **Authored** |
| **Set Pair** | Sets a lane pair from a lane leaving its road (**From**) into a lane arriving (**To**), for example a U-turn |
| **Clear Pair** | Removes a lane pair |

## Read

| Node | What it does |
|---|---|
| **Compile Channel** | What may be driven on an actor: its lanes and movements, read from its snapshot and junctions, as last built. In a game, rebuild the actor first |
| **Movement Rows Of** | A junction's movements, row by row, from a channel **Compile Channel** gave |
| **Validate Network** | Checks the whole level, as `meta.road.ValidateNetwork` does: every count by name in **Out Counters**, the damage counts above zero in **Out Damage** (empty: nothing to repair), and where each count is in **Out Places** |
| **Joint Records Of** | The junction read as the joints between its roads, as the mesh build reads them |
| **Zone Types** | The project's zone types. In a packaged game their descriptions are empty |

## See also

- [Runtime Build](/baking/RuntimeBuild.md) -- spawn and build road actors in a game.
- [Junctions](/concepts/Junctions.md) -- seams, inside, movements, built and assembled.
- [C++ API](/reference/CPP_API.md) -- the same nodes from C++.
- [Console Commands](/runtime/ConsoleCommands.md) -- `meta.road.ValidateNetwork`.
