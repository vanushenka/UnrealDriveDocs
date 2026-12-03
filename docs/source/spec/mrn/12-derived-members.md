<!-- Generated from the MetaRoad MR Network specification by docs/tools/sync_mrn_spec.py. Do not edit by hand. -->

(mrn-12)=

# 12. Derived members

All optional. A writer writes the ones it is asked for; MetaRoad writes a level's file with its table of contents and nothing
else derived unless asked ({ref}`Appendix A <mrn-appendix-a>`).

A derived member is a value of **the network the document describes** -- computed from the authored members as written, their
digits read back -- not of the unrounded network the application holds: a reader that computes it again from the document gets
the digits the document holds, and a document read and written again keeps them. (MetaRoad: every derived value is measured on
the spline and the layout as a reader of the file holds them.) In a fragment,
a value about an object the fragment does not hold (a record's approach on a road it lists in `external`) is the one the whole
level's document gives, and so is every value that takes one in: the centre and the box of a record that names such a road. A
reader of the fragment alone cannot recompute them.

**The set is open.** A writer MAY write derived members this section does not list -- its own, or another application's, by
the same rule; a reader MUST skip a derived member it does not know, and adding one changes no version (section {ref}`14 <mrn-14>`). Within an
object, the members this section lists come first, in the order of the table below for that kind of object, then the others by
name (compared as section {ref}`13 <mrn-13>` compares text). MetaRoad keeps them in a registry another module adds to ({ref}`Appendix A <mrn-appendix-a>`). An actor
(section {ref}`4 <mrn-4>`) has a `derived` member too: this section lists its `address` there, and an application's module may write its own
(MetaRoad's word for the kind: `actor`).

| Where | Member | Is |
|---|---|---|
| document | `index` | the table of contents: `{ "counts": { "actors", "roads", "sections", "subSections", "lanes", "attributes", "junctions", "approaches", "pairs", "components" }, "roads": [ { "road", "length", "box" } ] }` — `attributes` counts attribute curves (of lanes and centre lines); a road's `box` as the road's own (below) |
| document | `box` | the box of the roads and the records the document holds |
| document | `junctions` | `[ { "junction": id, "key", "kind", "approaches": count, "box"? } ]` — the records the document holds, by id: what a reader needs to choose one |
| road | `length` | L, metres |
| road | `spans` | the stations of the span boundaries, from 0 to the end of the last span (L; section {ref}`6.2 <mrn-6-2>`) |
| road | `reparamTable` | the table of lengths (section {ref}`5.2 <mrn-5-2>`): every entry's D, metres, in order — n a segment, then L |
| road | `address` | the road's address, `r:<id>` cut as the level's addresses cut it (section {ref}`10 <mrn-10>`) |
| road | `box` | its reference line and the outer edges of its outermost lanes (a side with none: the offset line), from 0 to L |
| road | `polyline` | the reference line (t = 0), sampled: `{ "sample", "s": [s, …], "points": [[x, y, z], …] }` from 0 to L |
| road | `ends` | `{ "lo": end, "hi": end }`, `end = { "point": [x, y, z], "heading", "address" }` — the reference line's point at the end, the heading out of the road there, the place's address |
| road | `junctions` | the records standing on the road: `{ "junction": id, "key", "end": place, "address" }` for each approach of theirs on it, `{ "junction": id, "key", "inside": true }` where the road is one of their `interiorRoads`; by id, then place |
| section | `sEnd` | the station where the section ends: where the next one starts, or L (section {ref}`6.2 <mrn-6-2>`) |
| section | `spans` | the numbers of the spans it covers (section {ref}`6.2 <mrn-6-2>`) |
| subSection | `sEnd`, `spans` | the same for one side's piece |
| lane | `forward` | true when the lane runs towards increasing s (section {ref}`6 <mrn-6>`) |
| lane | `links` | `{ "lo": [link, …], "hi": [link, …] }` — the lane ends each end of the lane is joined to (below) |
| lane | `address` | the lane's address by the first span it covers: `r:<road>/<span>/L<k>` or `R<k>` |
| lane | `spans` | the numbers of the spans it covers |
| lane | `box` | its two edges over the stretch it covers |
| lane | `length` | the length of that stretch in stations: the end of its sub-section less the start, metres |
| lane | `edges` | its two edges and its width, sampled at one list of stations from the start of its sub-section to the end -- the first the start of its stretch and the last its end, as section {ref}`6.2 <mrn-6-2>` has them (L where its `s` names the end): `{ "sample", "s": [s, …], "inner": [[x, y, z], …], "outer": [[x, y, z], …], "width": [w, …] }` -- `inner` the edge nearer the spline, a cross section at every station, so the two make a ribbon of triangles (where the lane overlaps itself, so does the ribbon); within a span, the stations of every lane of the span, and an edge two lanes share the same points (below) |
| lane | `centre` | its middle line, halfway between its edges, at the stations of `edges`: `{ "sample", "s": [s, …], "points": [[x, y, z], …] }` |
| lane | `widths` | its width: `{ "start", "end", "min", "max" }` — min and max at the stations of its box and at every station where its edges may break (below) |
| junction | `kind` | `link`, `junction` or `direct` |
| junction | `key` | a name of the record that depends only on its places — the same wherever the record's `id` is not: 32 hexadecimal digits of the MD5 of its places' canonical keys (section {ref}`13 <mrn-13>`), sorted, joined by line feeds (of `inside\|<road>` for each interior road when it has no approach) |
| junction | `address` | the record's address, `j:<id>` (section {ref}`10 <mrn-10>`) |
| junction | `box` | the cross sections at its approaches (the reference point and both outermost edges at the place, on the piece the place names) and the boxes of the roads of its inside; an approach whose place resolves to nothing (section {ref}`9 <mrn-9>`) has no cross section |
| junction | `centre` | `[x, y, z]`: the mean of the points of its approaches whose places resolve (section {ref}`9 <mrn-9>`); of a record with none, the middle of its box |
| approach | `address` | the place's address |
| approach | `point` | `[x, y, z]`: the reference line's point at the place |
| approach | `heading` | the heading out of the road at the place: into the record |
| component | `key` | a name of the component that depends only on what it is — the same wherever its `id` is not: 32 hexadecimal digits of the MD5 of the UTF-8 of its compact canonical text (section {ref}`13 <mrn-13>`) without its `id` and its `derived`, every string of 32 hexadecimal digits in it written as the empty string `""` |
| actor | `address` | the actor's address, `a:<id>` (section {ref}`10 <mrn-10>`) |

A component's key is computed after canonicalizing in the document's `types` context, including the declared order of fields
of nested typed values. Reordering these input members does not change the key.

**Stations.** Every station a derived member writes -- a row's, a span's, an `sEnd` -- lies from 0 to L: one that names the end
(section {ref}`5.2 <mrn-5-2>`) is L, wherever its writer's L lies, and one past the end is refused. A span's and an `sEnd`'s are the boundaries'
`s` as the layout writes them, digit for digit, and the last one the writer's L: a boundary whose `s` names the end (section
6.2) is written as its own `s` and read, as every station that names the end, as L -- the start and the end of the span of no
length it opens. A lane's `edges` and `centre` start and end where its sub-section's stretch does, by the same reading: a line
that stops short is refused.

**Geometry.** A point `[x, y, z]` and a row `[s, x, y, z]` are points of section {ref}`5.3 <mrn-5-3>` at the station s (a place's station: 0 at
`lowS`, L at `highS`, a boundary's section's or sub-section's `s`, L for one whose `s` names the end) and the lateral offset t:
0 for the reference line, a lane's edge t₀ ± Σw (section {ref}`6.1 <mrn-6-1>`, the lane's own sub-section's lanes), or halfway between its two edges; metres to 4 places (a station,
a length and a width to 6, as everywhere). A `box` is
`[xmin, ymin, zmin, xmax, ymax, zmax]` of points measured at the stations s₀ + (s₁ − s₀)·k / n, k = 0 … n, n = ⌈(s₁ − s₀) / 1 m⌉,
and at every entry of the table of lengths (section {ref}`5.2 <mrn-5-2>`) between s₀ and s₁: for a road its reference point and its outermost
edges from 0 to L, for a lane its two edges over its stretch; a record's and the document's are the boxes of what they hold
together. A `heading` is the direction of dP/du (section {ref}`5.1 <mrn-5-1>`) in plan, atan2(dy, dx) in radians, counter-clockwise from east,
in (−π, π], to 6 places -- out of the road at the place: along increasing s where the piece of road it names ends there
(`highS`, `upstream`), against it where it begins. West has one text: an angle whose 6 places are those of −π (atan2 gives −π
itself where dy is a negative zero) is written `3.141593`, never `-3.141593`.

**Where the format gives no value.** A derived value is measured by the rule of section {ref}`5 <mrn-5>`, and where the rule gives nothing
there is nothing to write. On a step — inside a segment after a `constant` point (section {ref}`5.1 <mrn-5-1>`), or at a station within the
tolerance along (section {ref}`15 <mrn-15>`) of a point a step begins or ends at — the road has no point the format reproduces. Where the frame
is not defined (section {ref}`5.3 <mrn-5-3>`) it has no frame, and a station on a step has none either. A road's ends, at 0 and at L, are its first
and last points whatever the segment. A writer MUST leave out what needs what is missing, per end and per station, and says what
it left out (to whoever asked for the document; the document holds no mark of it):

- a value that is a point — a `polyline` row, an end's or an approach's `point` — is left out on a step, and so is a record's
  `centre` that would take one in;
- a value that needs the frame — a `heading` — is left out where the frame is not defined: at that end alone (the other end of
  the road, an end's `point` and `address` stay);
- a lane's `edges` and `centre` are left out **whole**, each, where the frame is not defined at any of their stations: within a
  span they are one list of stations with the span's boundaries among them (below), and a row left out alone would break that
  list (the `width` rows of its `edges` go with them; its `length` and `box` stay);
- a `box` takes in, at a station where the frame is not defined, the reference point alone where it has one (a lane's box, of
  its edges only, nothing there; a record's, at such an approach, its point), and nothing on a step;
- a value that needs neither — a lane's `widths` and `length`, the stations and numbers of the spans, an `address`, `links`, a
  `key`, a `kind` — stays.

A value written there anyway is the writer's own, not the format's: a reader MUST NOT take it for one, and the reference
evaluation refuses it (`conform`). So is a value left out where the format gives one — an end's or an approach's heading where
the frame is defined, a lane's `edges` or `centre` beside its sub-section's other lanes' where the frame is defined along its whole
stretch: refused too. Both are measured on the document's curve (section {ref}`5.1 <mrn-5-1>`: an automatic point's tangents by the rule).

**Sampled lines** (`polyline`, `edges`, `centre`) are one list of stations `s` and, parallel to it, a list per curve -- a point
`[x, y, z]` at each station (and a lane's `width`); `sample` is the tolerance, metres, they were sampled to. The stations are the
writer's choice: every station where a curve may break (the ends of the stretch -- for a lane, of its sub-section -- the spline's
points, every span boundary inside the stretch, the keys of the offset, of the lane's width and of the widths of the lanes between
it and the spline) and, between them, as many as it takes for EVERY curve of the block to stay within `sample` of the chord
between two neighbouring points (a lane's: both edges; its middle, halfway between them, then is too), no two stations further
apart than a step. MetaRoad tries the chord at a quarter, a half and three quarters; its tolerance is 0.05 m unless the document is
asked for another from 0.0125 m to 0.25 m (`Sample=` refuses a value outside; a program's value outside is taken as the
nearest end -- `sample` says the value used), its step 10 m. A reader MAY
interpolate between two points linearly, within `sample`. A road's stations need not be its lanes'.

**The lanes of a span share their stations.** Within each span (section {ref}`6.2 <mrn-6-2>`), the `edges` and the `centre` of every lane that
covers it, on both sides, MUST have the same stations there, the span's two boundaries among them; a lane that covers several
spans has their stations one after another. So the outer edge of lane k and the inner edge of lane k + 1 of one side are the same
points at the same stations, digit for digit, and so are the inner edges of the first lanes of both sides (the offset line): a
reader that fills the lanes as ribbons leaves no gap between them. MetaRoad's stations of a span are every station the sampler
chooses for any edge of any of its lanes -- the offset line and the boundary outside each lane, each breaking where it may --
together, two within 0.01 mm taken as one, but never a boundary: a station that near one of the span's two boundaries is the
boundary, and a span shorter than that keeps both. The spans are the book's (section {ref}`6.2 <mrn-6-2>`, no tolerance) and the sampler follows
them: two boundaries a micrometre apart are two spans, and every lane over both has a row at each, the boundary between two
spans once; each edge is the offset and the widths of the lanes up to it summed from the spline
outwards, one sum for the edge two lanes share.

*Informative.* Every derived point of the reference corpus is within 0.14 mm of the point this section's rule gives, every box
within 0.07 mm, every heading within 10⁻⁶ rad (`mr_check.py conform`; a road whose component is scaled unevenly or a step
segment are outside by construction, as in section {ref}`15 <mrn-15>`).

**Links.** `link = { "end": place, "lane": id, "kind", "turn"?, "state"?, "junction"?, "key"? }`. `lo` lists what is joined to
the lane's start, `hi` to its end: at the end where traffic leaves the lane (`hi` of a forward lane), the lane ends it may carry
on into; at the end where it arrives, those it may come from. `kind`: `continuation` (the same stream carrying on: a seam, a lane
across a boundary of its own road) or `maneuver` (a movement across a junction). `turn` (`straight`, `left`, `right`, `uTurn`)
and `state` (`auto` — the application's rule; `authored` — a stored pair; `stale`, `conflict` are never links) are those of the
record's movement, `junction` the record and `key` its structural key — all four absent for a lane carrying on across a boundary
of its own road. A movement the inside of a junction carries is not a link: its lanes are joined through the roads of the
inside. **Every link is listed on both lanes it joins** — at the lane traffic leaves, naming the lane it enters, and at that
lane, naming the first — wherever the document holds both, whichever of them an application compiled it from. A lane end
nothing joins is an empty list. A document that writes `links` writes them on every lane it holds: what joins a lane is
known for every lane, or for none; a document whose lanes have no `links` says nothing about what is joined (MetaRoad writes
none where it cannot compile the network: a world without its registry).
