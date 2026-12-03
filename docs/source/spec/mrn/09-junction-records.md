<!-- Generated from the MetaRoad MR Network specification by docs/tools/sync_mrn_spec.py. Do not edit by hand. -->

(mrn-9)=

# 9. Junction records

One record for any place where roads meet — a seam of two road ends, a slip road, a T, a crossing, a built junction. What kind
it is, is never stored.

```
junction  { "id", "approaches": [approach, …], "pairingMode"?, "pairs"?: [pair, …], "control"?,
            "interiorRoads"?: [id, …], "interior"?, "roadsBetweenParts"?: [id, …], "buildRecipe"? }
approach  { "end": place, "bendToThePoint"?, "heldAtItsCap"? }
pair      { "from": laneEnd, "to": laneEnd, "state"? }
place     { "road": id, "kind", "boundary"?: id, "side"?, "boundarySide"? }
laneEnd   { "end": place, "lane": id }
```

A record MUST name each of its places once and each road of its inside once; a road is the inside of one record at most, and
a road of an inside is its record's from end to end: no other record's approach stands on it, at an end or at a boundary of its
body. A place — an approach, an end of a road of an inside, a place a pair names on such a road — is one record's. A closed
road (`"closedLoop": true`, section {ref}`5.1 <mrn-5-1>`) has no end: no approach stands at its `lowS` or `highS`. A record of fewer
than two approaches MUST hold what a person wrote: a `control` other than `none`, an `authored` pair whose two places it names
(its approaches' or on the roads of its inside), or an assembled inside (`interior` `assembled`, with `interiorRoads`).

- **`approaches`** — the seams of the record's boundary: the places where roads arrive. Never a place on a road of its own
  inside — its ends are joined by the record's pairs. An approach's lanes follow their neighbours': when the width of a lane they meet at the seam is edited, an application
  that edits the network writes that width into their `width` curves at the seam, as keys. The record holds no width: a lane's
  width is its curve (section {ref}`6.1 <mrn-6-1>`), and a reader takes the widths as the curves give them. An approach has no
  length of its own over which a width is written (a `widthBlendLength` of an earlier document is an unknown member, section {ref}`2 <mrn-2>`).
- **`bendToThePoint`** — how far the approach's road turned on the stretch a junction's set back cut away, from its end as it
  stands to the point where the roads met: radians, counter-clockwise seen from above, in (-pi, pi], written as a heading is.
  Absent (0) where nothing was cut away, and at a place on a road's body, which is built where it stands. An application reads
  it for one question only: whether a movement between two approaches doubles back. A movement doubles back only where it does
  at the ends as they stand and at that point too, each end's heading turned by its bend; every other turn is read at the ends.
- **`heldAtItsCap`** — `true` where the build left the approach's road end at its cap under a crude inside: every end of the
  junction set back as far as it may go, the mouths still over each other there. The cap cannot be read again from the end as it
  stands, since the set back cut away what it was measured from; a build asks a held end to go no further, and a junction whose
  every end is held is built from where its ends stand. Written only when true; absent where the end is not held or nothing is
  known (a reader then reads the end as it stands). Never at a place on a road's body. An application that moves, turns or lays
  the end again, or changes the record's approaches or its `buildRecipe`, drops it.
- **`pairs`** — the only truth about movement: a pair says traffic drives from one lane end to another. `state` says who wrote
  it: `authored` (default; a person, or an import's laws written as pairs), `measured` (read off the roads), `inside` (the application's own link inside the
  junction).
- **`pairingMode`** — `auto` (default): the application's rule generates the movements and the pairs are written over it;
  `exhaustive`: the pairs are the whole table, and a movement no pair names is not driven. The generated movements of an
  `auto` record are not stored (they may be given in `derived`).
- **`control`** — `none` (default), `uncontrolled`, `stop`, `yield`, `signal`.
- **`interiorRoads`** — the roads that ARE the inside of the junction (turns, connecting roads); they are ordinary roads of the
  document. **`interior`** — how the inside is treated: `built` (default; the inside is the build's, read whole and laid again by every
  edit) or `assembled` (the inside is made of the roads `interiorRoads` names -- an import's connecting roads, a merge, a road
  taken in -- read by the places of what was put together and kept as it stands).
- **`roadsBetweenParts`** — of a record that merged junctions whose insides an application built, the roads of its inside that
  ran between them: the rest of its inside, cut at these roads, falls into the parts. An application never builds one inside over
  such a record (it would take these roads away): it builds each part and keeps these roads, or builds nothing. A subset of `interiorRoads`, present only with `interior` `assembled`;
  absent (the normal case), the inside is one.
- **`buildRecipe`** — what an application builds inside: `{ "forwardSplines"?: true, "turnSplines"?: true,
  "armStubs"?: true, "forwardIndent"?: 6, "armStubInMouth"?: true, "corners"?: "atTheKerb", "ownCornerKerb"?: 5 }`
  (the defaults shown; `forwardIndent` and `ownCornerKerb` in metres).
  `armStubs` false: nothing is built in front of the junction's road ends — the inside starts at its seams, and
  `forwardIndent` and `armStubInMouth` say nothing about it.
  `corners` — the radius the junction's corners turn their kerb with: `atTheKerb`, the road's lanes out to the kerb;
  `roundThePavement`, that and the pavement beyond it; `own`, `ownCornerKerb` on every side that drives, never less than its
  outermost driving lane. Other than `atTheKerb`, the sharp corners of two roads that cross at an angle are arcs of that
  radius too.

**A place** is where on a road:

| `kind` | Names | Other members |
|---|---|---|
| `lowS` | the start of the road | — |
| `highS` | the end of the road | — |
| `sectionBoundary` | the full-width boundary at which the section `boundary` starts | `boundarySide` |
| `subSectionBoundary` | one side's boundary at which the sub-section `boundary` starts | `side`: `left` or `right`; `boundarySide` |

`boundarySide` says which piece of the road arrives at the boundary: `upstream` — the piece with the lower stations, which
ends there and behaves as a road's `highS` end; `downstream` — the piece above, which begins there and behaves as `lowS`. A
place is written as stored: a boundary at the very start of a road is NOT rewritten as `lowS`.

**The lane of a lane end** is looked for among the lanes of the piece the place names, at the place: one side's for a
`subSectionBoundary`; both sides' otherwise, of which one at most holds it (a lane id is on one side of its road, section {ref}`2 <mrn-2>`). A pair may name a lane that no longer reaches its place; such a
pair is kept and is not driven. Likewise a place may name a boundary its road no longer has: it is kept and resolves to nothing
(MetaRoad's `missing`), a verdict a reader reports, not a reason to refuse the document.
