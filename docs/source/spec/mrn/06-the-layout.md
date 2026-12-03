<!-- Generated from the MetaRoad MR Network specification by docs/tools/sync_mrn_spec.py. Do not edit by hand. -->

(mrn-6)=

# 6. The layout

```
layout      { "direction"?, "offset"?, "loopedZone"?, "loopedTexture"?, "loopedSurfaceMode"?, "sections"?: [section, …] }
section     { "id", "s", "label"?, "attributes"?, "left": [subSection, …], "right": [subSection, …] }
subSection  { "id", "s"?, "label"?, "lanes": [lane, …] }
lane        { "id", "zone", "width", "direction"?, "attributes"?, "tags"?, "label"? }
```

- **Sections** are full-width slices of the road, in strictly ascending `s`; the first section's `s` MUST be 0, every other's
  MUST be below L as the editor holds it (section {ref}`5.2 <mrn-5-2>`), and each section ends where the next begins (the last at L). A road with no lanes has no sections, or one
  whose sides hold no lanes.
- **Each side of a section** is one or more **sub-sections**, in strictly ascending `s`, tiling the section exactly. The first
  sub-section of a side starts where its section starts and its `s` is not written (where it is, it MUST be its section's);
  the others' `s` MUST lie strictly inside the section, each after the one before. A one-sided change of the lanes cuts a
  sub-section, never a section.
- **Lanes** are listed from the spline outwards. A side with no lanes is an empty array — a one-way road has one.
- `direction` of the layout: `rightHand` (default) or `leftHand` — the side traffic keeps to.
- `direction` of a lane: `default` (default) or `invert`. A lane runs FORWARD — towards increasing s — when exactly one or
  all three of these hold: it is on the right side; its `direction` is `invert`; the layout's is `leftHand`. (That is: right
  side XOR invert XOR left-hand.)
- `tags` — `{ "strings"?: { key: string }, "floats"?: { key: number } }`; `label` — a free name.
- `loopedZone` — the zone (section {ref}`8 <mrn-8>`) that fills the inside of a closed spline: an arrow, an island, a painted area. A road
  with a `loopedZone` and no lanes is still a road. `loopedTexture` — how that fill is textured: `{ "angle"?: degrees,
  "scale"?: number, "shift"?: [x, y] centimetres }` (defaults 0, 1, [0, 0]; the editor's units). `loopedSurfaceMode` — how
  deeply the fill takes part in the road's surface: `surface` (default), `inlay`, `overlay`.

**Origins of stations.** A section's and a sub-section's `s`, and the keys of `offset`, are measured from the start of the
road. The keys of a lane's `width` and of its attributes are measured from the start of the sub-section that holds the lane.
The keys of a section's own `attributes` (the centre line's) are measured from the start of the section. One rule: a key is
measured from the start of the object that holds it -- its `s` as written, also where that `s` names the road's end (section
5.2): a station read as L names a point, and the origin of a curve's keys is none. A key MAY lie outside its object's range; it
belongs to the curve that lists it.

**A lane MUST have at least one width key**, and SHOULD NOT be narrower than 0.02 m over its whole length: MetaRoad removes
such a lane when it reads one.

(mrn-6-1)=

## 6.1 Lanes across the road

At station s, on each side, the lanes are those of the sub-section that covers s. With t₀(s) = `offset` evaluated at s
(0 when absent) and wᵢ(s) the width of lane i of that side (1 the nearest the spline):

```
left lane k:   inner edge t₀ + Σ w₁…wₖ₋₁    outer edge t₀ + Σ w₁…wₖ
right lane k:  inner edge t₀ − Σ w₁…wₖ₋₁    outer edge t₀ − Σ w₁…wₖ
```

Lanes are named by side and number: `L1, L2, …`, `R1, R2, …`, and `C` for the centre line. There is no signed lane number.

**The width of a lane** at s is its `width` curve at s − (the start of its sub-section) — everywhere, at a seam too: a junction
record holds no width (section {ref}`9 <mrn-9>`), and where two lanes that meet at a seam have different widths, the step is in their curves.
That difference is the curve's time (section {ref}`7 <mrn-7>`): s and the sub-section's `s` each in centimetres as a reader holds them, one
less the other.
The value is the curve's as authored, not clamped: where a lane tapers out its curve may dip a little below 0.

(mrn-6-2)=

## 6.2 Spans

A **span** is the stretch of a road between two neighbouring boundaries of any kind — a section's start, a sub-section's start
on either side, the road's ends. Spans are not stored; they are numbered from 0 along the road. Within a span the lanes of both
sides do not change, so a span number and a lane name address one lane (section {ref}`10 <mrn-10>`). Boundaries are compared as a reader holds
them: two are one boundary only where their `s` is the same number in centimetres (section {ref}`3 <mrn-3>`) — there is no tolerance:
boundaries at 1.0 and 1.000001 cut a span a micrometre long, and 99.924979 and 99.92497900000001 are one boundary (9992.4979 cm).
Every boundary lies below L as the editor holds it (section {ref}`6 <mrn-6>`), so the last span ends at L. A boundary whose `s` names the
road's end (section {ref}`5.2 <mrn-5-2>`: within 0.15 mm of either L -- a hair below the table's L, or at or past it by less than the two Ls part)
is the end: every span it opens is a point of the road, from L to L, of no length, and the span before it ends at L; the last
is the piece `highS` names (section {ref}`9 <mrn-9>`), at L. A place at such a boundary is at L too; its sub-sections' keys are measured from
their `s` (section {ref}`6 <mrn-6>`, origins). No stretch of a road lies past L.
