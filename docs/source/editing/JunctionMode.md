# Junction Mode

```{note}
This is the **Junction** tile in the **Edit** palette of the Meta Road editor mode, next to **Width**
(see [The Meta Road Editor Mode](/editor-mode/MetaRoadEditorMode.md)). Free and Pro.
```

<!-- ![Junction sub-mode: a crossing selected, its card in the panel](/img/junction-mode.png) -->

**Junction Mode** shows the [junctions](/concepts/Junctions.md) of the selected road actor and edits them: which way
each lane may drive, the traffic control, the shape of the inside. It also finds junctions the level does not record yet,
and makes junctions out of roads you drew yourself — ramps, an interchange.

Select a road actor, then click **Junction**. Only that actor's junctions are edited here; a junction kept on another
actor is drawn grey, "belongs to …" — **Select Owner Actor** goes to it.

## Select, Assemble, Find Junctions

The panel's first row:

| | You see | You do |
|------|---------|--------|
| **Select** | the junctions' outlines, coloured by what is inside: **green** built by MetaRoad, **violet** assembled (kept as it stands), **grey** not built; on the selected one (orange) its inside and lane arrows | click a junction and edit it in its card |
| **Assemble** | only the seams (the lines where roads meet) | click seams (Ctrl/Shift+click for more), then **Make Junction**: the seams held are its boundary, everything they close in is its inside |
| **Find Junctions** | dashed orange suggestions: places that look like a junction the level does not record | click one: **Create Junction**, or **Adjust Seams…** (its seams held in Assemble); **Create All** takes them all; **Hide** goes back |

<!-- ![Assemble: the seams round an interchange held, before Make Junction](/img/junction-mode-assemble.png) -->

## The junction's card

Click a junction in **Select**, or pick it in the list of the actor's junctions — each row has a dot in its outline's colour. The
selected row shows what it is (*Junction · 4 arms*, *Slip Road*, *Joint*) and its state:

| Badge | Means |
|-------|-------|
| **Built** | MetaRoad built the inside; every change below rebuilds it **at once**, one undo step |
| **Built · N kept roads** | the same; N roads you reshaped keep their shape through the rebuild |
| **Built · lane pairs set inside** | built, with lane pairs you set on its roads: kept as they stand |
| **Assembled** | made of roads somebody named (an import, a merge, a road you took in): **kept as it stands**, see [below](#kept-as-it-stands) |
| **Not built** | nothing inside yet: **Build…** |
| **Can't be rebuilt** | several built junctions merged with the roads between kept: arrows work, shape options and Rebuild do not |

| Row | Does |
|-----|------|
| **Traffic Control** | None, Uncontrolled, Stop, Yield, Signal — for traffic and export; the mesh is the same |
| **Change Arms…** | opens the [Junction Tool](/create-tools/JunctionTool.md) on the junction: take arms off, add more; **Accept** rebuilds it, **Cancel** leaves it as it was |
| **Dissolve** | removes the junction and the roads inside it; the roads around it stay, their ends free |
| **Movement Table** | **Default**, or **Authored · N lane pairs** (an arrow or an import wrote it). Where **Reset to Default** cannot give the junction back, **Hand Over to MetaRoad**: the authored table is dropped and the inside is laid again as for an ordinary junction; **Ctrl+Z** brings it all back |
| **Without a Road** | only when there are some: *N movements — no traffic drives them*. The table lists them, no road carries them (after a Rebuild of an imported junction). Untick them on their arrows, or Hand Over. Pavement and shoulder links straight across the junction are not counted |
| **Lane Directions** | only where a lane's directions are not its default (you set them, or an import did): how many lanes; **Reset to Default** |
| **Shape Options** | Straight Roads, Turn Roads, Arm Stubs, Stub Length, Stub in Mouth — how the inside is laid |
| **Technical Details** | collapsed: the last action's message, and the record as stored — seams, roads inside, the movement table, lane pairs. A refusal also pops up as a notification |

## Lane arrows

Each lane that enters the selected junction shows an arrow. **Click it** for the **Traffic Direction** menu — the same
menu as in the [Junction Tool](/create-tools/JunctionTool.md#turn-directions): tick **Forward**, **Left**,
**Right** (untick all three to close the lane -- **No Entry**), or pick **Default**. The junction is rebuilt with the new turns at once; **Ctrl+Z** takes back
both.

An arrow's colour says whose it is: **white** -- the junction's own; **yellow** -- set by you or by an import (**Reset to Default** in the card
gives every lane back); **grey** -- nothing to set (a through lane goes straight on only) or the lane leads nowhere.

<!-- ![Clicking a lane's arrow and ticking Left: the turn road appears](/img/junction-mode-arrows.gif) -->

Right-click for more: on a road, **Take into Inside** / **Release from Inside**; on a lane end, **Set a pair…** /
**Clear a pair…** (a U-turn is only ever such a pair).

## Kept as it stands

When the inside is **Assembled** (made from seams or a suggestion, taken in, merged, or imported — for example from
OpenDRIVE), or has lane pairs set on it, a lane's arrow changes only the turns it touches. The roads of the other turns stay as
they are; a road no turn uses any more is removed. **Ctrl+Z** takes the whole arrow back.

The card counts the roads inside: *N roads inside: K kept, M MetaRoad's own*, and marks each road in its list **(kept)** or
**(MetaRoad's)**. An arrow lays MetaRoad's own roads again, grouped as Rebuild groups them: three lanes set to **Forward** give
**one road of three lanes**, and a lane you close makes its road one lane narrower. A **kept** road is never touched by an arrow.
This reaches only roads that run alone from street to street, never behind an Arm Stub; a regrouped road is a new road, so a
selection of it is lost.

A shape option would lay the whole inside again, so the card shows one row, **Kept as It Stands**, with **Rebuild**: MetaRoad lays
its roads in place of the kept ones and keeps the shape of each wherever it lays a road between the same ends; the others are laid
MetaRoad's way and you are told which. After that, shape options work and the shapes stay. **Ctrl+Z** takes it back.
**Traffic Control** is never locked.

A road you **draw inside the junction** ([Draw Spline Tool](/create-tools/DrawSplineTool.md#drawing-inside-a-junction): hold **Space**,
start on a lane arrow inside it, end on one where traffic leaves) makes the junction **Assembled** when it adds a turn MetaRoad does not
lay (a U-turn, a turn into another lane): the outline turns **violet**, and a **Rebuild** lays MetaRoad's inside again without your
road, as the line before **Accept** tells you. Draw over a turn MetaRoad already laid and nothing changes: that turn takes your shape
and stays green.

A **kept road** is one MetaRoad does not lay again by itself — you reshaped it, or a Rebuild carried its shape. Reshaping a road
inside changes nothing else, and its shape stays: a lane direction, a shape option or a new arm lays the junction again and puts your
curve on the road in its place. Where that road's turn is gone, or its ends or lanes changed, it is laid as MetaRoad lays it and you
are told which; **Ctrl+Z** brings your shape back. The **Kept Roads** row counts them, and its **Full Rebuild** gives you MetaRoad's
roads instead.

An imported junction keeps its authored table through **Rebuild**, which lays a road for every movement of that table. A movement
stays **Without a Road** only where MetaRoad has no way to lay it (it is then named). To stop honouring the file's table, **Hand Over
to MetaRoad**.

## See also

- [Intersections and Junctions](/concepts/Junctions.md) — what a junction is.
- [Junction Tool](/create-tools/JunctionTool.md) — build a junction from road ends.
