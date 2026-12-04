# Find Junctions and Assemble

```{note}
Select one MetaRoad actor and click **Junction** in the **Edit** palette. The first row of the panel switches the view:
**Select**, **Assemble**, and the **Find Junctions** button at its right end.
```

Roads already in the level can meet without being one junction, for example ramps drawn between two roads.
**Find Junctions** suggests where they make one; **Assemble** makes one of the seams you pick. Both keep the roads as
they are.

## Find Junctions

```{video} /img/junctions/find-assemble-find.mp4
:autoplay:
:loop:
:muted:
:playsinline:
```

1. Click **Find Junctions**. Each suggestion on the selected actor's roads is drawn dashed orange; the junctions
   already there are dimmed.
2. Click a suggestion. It turns yellow, and the panel shows its card: **Suggested Junction**, with the roads it holds.
3. Click **Create Junction**. Or click **Adjust Seams...** to change its seams in **Assemble** first.

**Create All N** makes every suggestion in the level a junction, in one undo step. **Hide** goes back to **Select**.

**Find Junctions** suggests a junction only where junctions already there are joined by roads. It never finds roads
that only cross or end near each other (build those with the [Junction Tool](/create-tools/JunctionTool.md)), a road
with a free end, or a road with no driving lane.

## Assemble

```{video} /img/junctions/find-assemble-make.mp4
:autoplay:
:loop:
:muted:
:playsinline:
```

1. Click **Assemble**. The roads are drawn dimmed, and the seams show as white lines.
2. Click a seam on the edge of the junction you want.
3. {kbd}`Ctrl`+click or {kbd}`Shift`+click the other seams around it. The same click on a held seam lets it go;
   **Seams Held** counts them. Hold the seams on its edge, not on the roads beyond: all they close in becomes the inside.
4. Click **Make Junction (N seams)**.

To change a junction that is there, click its outline, then right-click a seam for **Add Seam** or **Remove Seam**.
**Split to Places** makes one junction of each place it stands on. In **Select**, right-click a road for **Take into
Inside** or **Release from Inside**.

A junction made here is assembled: violet, kept as it stands. What an edit does to it, and how to make it built:
[Built, assembled, not built](/concepts/Junctions.md#built-assembled-not-built).

## Kept as It Stands and kept roads

**Kept as It Stands** is a row of the card, with a pin. It shows on an assembled junction, and on a built one with lane
pairs set on its roads. It counts the roads inside: "N roads inside: K kept, M MetaRoad's own". **Rebuild** or
**Hand Over to MetaRoad** takes the mark off; there is no switch.

A **kept road** is a road inside that MetaRoad does not lay again by itself. It is a road you reshaped, drew or took
into the inside, one whose shape a **Rebuild** kept, or an import's connecting road. On a built junction the
**Kept Roads** row counts them.

| You do | A kept road |
|---|---|
| A lane arrow or a shape option on a built junction; **Rebuild** | keeps its shape if the road laid in its place has the same ends and lanes; otherwise MetaRoad lays it and says which |
| **Full Rebuild**, **Hand Over to MetaRoad** | is replaced by MetaRoad's road |
| A lane arrow on an assembled junction | is never touched |

{kbd}`Ctrl+Z` brings back each of these in one step.

## Interchanges

The roads an interchange joins run through it; the ramps between them are its inside.

- **Find Junctions** suggests one where ramps join junctions already there.
- In **Assemble**, hold the seams where the ramps meet the through roads, then **Make Junction**.

![The card of an assembled interchange: the Assembled badge, Kept as It Stands with its roads, Through Roads](/img/junctions/find-assemble-interchange-card.png)

**Through Roads** counts the roads that run through it. **Technical Details** lists each road inside as "(kept)" or
"(MetaRoad's)".

## Traps

- **A suggestion over junctions MetaRoad built cannot be rebuilt as one junction.** It keeps the roads between them;
  the card says so and **Rebuild** is refused. To lay it anew, **Dissolve** it and build each junction again.
- **The viewport shows the suggestions stored on the selected actor; Create All takes the whole level.** Its number
  counts every suggestion in the level.

## See also

- [Junctions](/concepts/Junctions.md) -- what a junction is, its states.
- [Edit a Junction](/editing/JunctionMode.md) -- the card, lane arrows, Rebuild.
- [Junction Tool](/create-tools/JunctionTool.md) -- build a junction from road ends.
- [Connect Roads by Dragging](/junctions/ConnectByDragging.md) -- join a road end to another road.
- [Upgrading from 3.x](/introduction/Upgrading.md) -- opening a level made in MetaRoad 3.x.
