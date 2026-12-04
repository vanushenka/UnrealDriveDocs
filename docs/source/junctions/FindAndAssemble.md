# Find Junctions and Assemble

```{note}
Select a MetaRoad actor and click **Junction** in the **Edit** palette. The first row of the panel switches the view:
**Select**, **Assemble**, and the **Find Junctions** button at its right end.
```

Roads already in the level can meet without being one junction: ramps drawn between two roads, a level made in
MetaRoad 3.x. **Find Junctions** suggests where they make one; **Assemble** makes one of the seams you pick. Both keep
the roads as they are.

## Find Junctions

```{video} /img/junctions/find-assemble-find.mp4
:autoplay:
:loop:
:muted:
:playsinline:
```

1. Click **Find Junctions**. Each suggested junction is drawn dashed orange; the junctions already there are dimmed.
2. Click a suggestion. It turns yellow, and the panel shows its card: **Suggested Junction**, with the roads it holds.
3. Click **Create Junction**. Or click **Adjust Seams...** to change its seams in **Assemble** first.

**Create All N** makes every suggestion in the level a junction, in one undo step. **Hide** goes back to **Select**.

A suggestion grows from the junctions already there, through the roads that join them. Roads that only cross or end
near each other are never found: build those with the [Junction Tool](/create-tools/JunctionTool.md). Neither is a road
with a free end, or one with no driving lane.

## Assemble

```{video} /img/junctions/find-assemble-make.mp4
:autoplay:
:loop:
:muted:
:playsinline:
```

1. Click **Assemble**. The viewport shows only the seams and the junctions' outlines.
2. Click a seam on the edge of the junction you want.
3. {kbd}`Ctrl`+click or {kbd}`Shift`+click more seams; the same click lets one go. **Seams Held** counts them.
4. Hold the boundary, not the roads beyond it: everything the seams close in becomes the inside.
5. Click **Make Junction (N seams)**.

To change a junction that is there, click its outline, then right-click a seam for **Add Seam** or **Remove Seam**.
**Split to Places** makes one junction of each place it stands on. In **Select**, right-click a road for **Take into
Inside** or **Release from Inside**.

## Built or assembled

| | Built | Assembled |
|---|---|---|
| Made by | the Junction tool, a drag, **Rebuild** | **Make Junction**, **Create Junction**, **Take into Inside**, an import |
| Outline, badge | green, **Built** | violet, **Assembled**; the card shows **Kept as It Stands** |
| A lane arrow | lays the inside again at once | lays again only the roads of the movements it changes |
| A shape option | lays the inside again at once | waits for **Rebuild** |
| To the other | **Take into Inside**, or draw a road inside for a turn it lacks | **Rebuild**; **Hand Over to MetaRoad** also drops the authored movement table |

A junction with nothing inside shows **Not built**: **Build...** opens the Junction tool on it.

## Kept as It Stands and kept roads

**Kept as It Stands** is a row of the card, with a pin. It shows on an assembled junction, and on a built one with lane
pairs set on its roads. It counts the roads inside: "N roads inside: K kept, M MetaRoad's own". There is no switch:
**Rebuild** or **Hand Over to MetaRoad** takes the mark off.

A **kept road** is a road inside that MetaRoad does not lay again by itself: one you reshaped, drew over or took in,
one whose shape a **Rebuild** carried, an import's connecting road. On a built junction the **Kept Roads** row counts them.

| You do | A kept road |
|---|---|
| A lane arrow or a shape option on a built junction; **Rebuild** | keeps its shape on the road laid in its place, where that road has the same ends and lanes; otherwise it is laid MetaRoad's way, and you are told which |
| **Full Rebuild**, **Hand Over to MetaRoad** | is replaced by MetaRoad's road |
| A lane arrow on an assembled junction | is never touched |

{kbd}`Ctrl+Z` brings back each of these in one step.

## Interchanges

An interchange is several places joined by ramps, kept as one junction. The roads it joins run through it; the ramps
between them are its inside.

- **Find Junctions** suggests one where ramps join junctions already there, as in a level made in 3.x.
- In **Assemble**, hold the seams where the ramps meet the through roads, then **Make Junction**.

![The card of an assembled interchange: the Assembled badge, Kept as It Stands with its roads, Through Roads](/img/junctions/find-assemble-interchange-card.png)

**Through Roads** counts the roads that run through it. **Technical Details** lists each road inside as "(kept)" or
"(MetaRoad's)".

## Traps

- **A suggestion over junctions MetaRoad built keeps the roads between them.** The card then says "it cannot be
  rebuilt as one junction", and **Rebuild** is refused. To lay it anew, **Dissolve** it and build each junction again.
- **The viewport shows the suggestions stored on the selected actor; Create All takes the whole level.** Its number
  counts every suggestion in the level.

## See also

- [Junctions](/concepts/Junctions.md) -- what a junction is, its states.
- [Edit a Junction](/editing/JunctionMode.md) -- the card, lane arrows, Rebuild.
- [Junction Tool](/create-tools/JunctionTool.md) -- build a junction from road ends.
- [Connect Roads by Dragging](/junctions/ConnectByDragging.md) -- join a road end to another road.
- [Upgrading from 3.x](/introduction/Upgrading.md) -- opening a level made in MetaRoad 3.x.
