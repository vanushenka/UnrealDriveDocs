<!-- Generated from the MetaRoad MR Network specification by docs/tools/sync_mrn_spec.py. Do not edit by hand. -->

(mrn-5)=

# 5. Roads

```
road    { "id", "actor"?, "subGroup"?, "kept"?, "spline", "layout" }
spline  { "points": [point, …], "closedLoop"?, "stationaryEndpoints"?, "reparamStepsPerSegment"? }
point   { "id"?, "p": [x, y, z], "in": [x, y, z], "out": [x, y, z], "rotation"?: [x, y, z, w], "type"? }
```

`subGroup` (string, default none) names the group, inside the actor, whose roads are built into one surface. `kept`
(default false) says the application does not lay this road again by itself: a rebuild nobody asked for carries its shape.

A point's `id` is its own identity, unique among the points of its spline: what an anchor on the point names (section {ref}`4.1 <mrn-4-1>`). It is
written where the point has one; a reader that edits keeps it with the point.

(mrn-5-1)=

## 5.1 The spline

The reference line of a road is a piecewise cubic Hermite curve in the world frame. With N points, an open spline has N − 1
segments, segment i from point i to point i + 1; a spline with `"closedLoop": true` (default false) has N, the last from point
N − 1 back to point 0. A spline MUST have at least two points.

For u in [0, 1] on segment i, with a = point i and b = the point it runs to:

```
P(u) = (2u³ − 3u² + 1)·a.p + (u³ − 2u² + u)·a.out + (−2u³ + 3u²)·b.p + (u³ − u²)·b.in
```

`in` and `out` are the derivative dP/du arriving at and leaving the point, in metres per unit of u. They are always written.
A `linear` segment's two tangents are both its chord, whatever an editor holds there.

`type` (default `curve`) is the editor's point type — `linear`, `curve`, `constant`, `curveClamped`, `curveCustomTangent`,
`arc`, `broken`. **An automatic point's tangents are derived from its neighbours, not stored:** for a `curve` point the
curve's `in` and `out` are both the rule's tangent below, and the written ones are informative — a reader takes the rule's, and
says (a warning, not a refusal) where a written one is more than 10⁻⁵ m a unit from it (`TOLERANCE_TANGENT_M`: ten times the
most six places can round a tangent by, a float step of a tangent of 100 m a unit in single-precision centimetres). A tool that
moves a point leaves its neighbours' derived tangents to the rule; one that writes them writes the rule's. Every other point's
tangents written are the curve. **The point an `arc` ends on** (the point after an `arc` point) arrives by the arc whatever its
type: its `in` is the arc's arriving tangent, written and held as written, and its own type draws the segment after it — a
`linear` one a line; an automatic one leaves along the arc, so the curve does not turn there: a `curve` point's `out` is the
rule's tangent below turned to the way its `in` gives, of the rule's length (the rule's own where the `in` is zero), and a
`curveClamped` point's written `out` is said apart from that. *Informative:* a point of its own tangents an arc ends on (`curveCustomTangent`, `broken`) leaves as its `out` is written, and a reader holds it so; the editor's next edit of the road turns that `out` along the arc, its length kept. With i the point, its predecessor i₋ and successor i₊ (an open spline's first point is its own
predecessor, its last its own successor; a closed spline's are cyclic), and the key of a point its index:

- with `"stationaryEndpoints": true` (default false) the first point's tangent, and an open spline's last point's, is zero;
- after a `linear` point (i₋ is one) the tangent is that line's chord, i.p − i₋.p; after a `constant` point it is zero;
- else T = ((i.p − i₋.p) + (i₊.p − i.p)) / (k₊ − k₋), k₋ and k₊ the neighbours' keys — 2 apart inside and across a closed
  spline's seam (k₋ = −1 for its first point, k₊ = N for its last), 1 at an open spline's end.

*Informative:* the engine's spline may close a ring at a key of its own, L, instead of N (its loop position override); no spline
of MetaRoad's does -- a road's and a component's alike clear such a key, as the engine's table of lengths takes that ring's closing
segment as one key from N − 1 and its stations there would not follow its curve --, MetaRoad writes none, and its reader reads a
spline's `extensions.METAROAD.loopPosition` (another tool's) as absent and says so, the ring read by the rules above ({ref}`Appendix A <mrn-appendix-a>`).

A `curveClamped` point's rule is the editor's clamp, coordinate by coordinate of T (zero where the point is a crest or a trough
of that coordinate, the slope flattened toward the nearer neighbour within a third of the rise: `mr_check.clamped_slope`), but
**its written tangents are its curve**: a reader takes them as written and says where the rule parts from them. *Informative:*
the editor gives a clamped point the rule's tangents whenever it updates the road's curve (an edit of the road, the load of a
level MetaRoad 3.x saved); a file an earlier MetaRoad wrote may hold the
tangents UE 5.6's own clamp gave there (it reads a vector of doubles as six floats) — a few millimetres a unit, or none. `type` also says how an editor re-derives the tangents when a point moves; a reader that does not edit needs it
for the rule only.
A `constant` point makes the segment after it a step in the editor: there MetaRoad's road follows no curve — every station of
the segment falls on the point, with no direction of travel — so nothing on it can be reproduced. Its tangents are written as
stored, and a reader evaluates the Hermite form as written.

**The rotation.** `rotation` (default `[0, 0, 0, 1]`) is the point's rotation in the world frame of section {ref}`3 <mrn-3>`, a unit
quaternion [x, y, z, w] (unit to the rounding of its digits): the whole rotation the editor stores for the point — its roll
and its turn about the road's up alike. The road's up at the point is rotation·Z, Z = [0, 0, 1]; the frame of the road takes
only that up from a rotation (section {ref}`5.3 <mrn-5-3>`), the rest of it shows in how the up turns between points. Between points the
rotations are interpolated as the editor interpolates them (quaternions with the Hamilton product; q·v the rotation of v;
q⁻¹ = (−x, −y, −z, w)):

```
qᵢ    = the rotation of point i, as written
cᵢ    = qᵢ · exp(−½ (log(qᵢ⁻¹ qᵢ₋₁) + log(qᵢ⁻¹ qᵢ₊₁))) / dᵢ   a control rotation; the division scales all four components
U(u)  = q(u) · Z,   q(u) = normalize(slerpFull(slerpShort(qa, qb, u), slerpFull(ca, cb, u), 2u(1 − u)))
```

- the neighbours of a point: an open spline's first point is its own predecessor and its last its own successor, with dᵢ = 1
  there and 2 elsewhere; a closed spline's are cyclic, dᵢ = 2;
- `slerpShort(p, q, t)`: σ = 1 if p·q ≥ 0 else −1, c = σ p·q; if c < 0.9999, with ω = acos c,
  (sin((1 − t)ω)·p + σ sin(tω)·q) / sin ω; else (1 − t)·p + σ t·q. Not normalised;
- `slerpFull(p, q, t)`: θ = acos(clamp(p·q, −1, 1)); if θ < 10⁻⁴, p; else (sin((1 − t)θ)·p + sin(tθ)·q) / sin θ. Not normalised;
- `log(v, w)` = (θ / sin θ · v, 0) with θ = acos w, when |w| < 1 and |sin θ| ≥ 10⁻⁸, else (v, 0);
  `exp(v, 0)` = (sin|v| / |v| · v, cos|v|) when |sin|v|| ≥ 10⁻⁸, else (v, cos|v|).

The turn about the up is part of the road: a point rolled and turned about its up leans differently on the way to its
neighbours than a point only rolled to the same up. **A quaternion's sign is part of it too:** q and −q are one rotation, but
the control rotations and `slerpFull` tell them apart — a writer writes the sign it holds, and a reader keeps it.

(mrn-5-2)=

## 5.2 Station

The station s of a point of the spline is its distance from the spline's start, in metres, as the editor measures it — through
a **table of lengths**. The table is the definition: a station names the point the table puts it at, and the length of the road,
L, is the table's last entry.

**The table.** With n = `reparamStepsPerSegment` (default 10, at least 1) and N the number of segments, the table has an entry
for every segment i = 0 … N − 1 and every k = 0 … n − 1, in that order, and one entry after them:

```
entry (i, k):   D = Sᵢ + λᵢ(k / n)      K = i + k / n
last entry:     D = S_N                 K = N
Sᵢ = λ₀(1) + … + λᵢ₋₁(1)                the length before segment i; S₀ = 0
```

λᵢ(u) is the length of segment i from its start to u:

- after a `linear` point, u·|b.p − a.p|;
- after a `constant` point, 0 for u < 1 and |b.p − a.p| for u = 1;
- otherwise the five-point Gauss–Legendre quadrature of the speed |dP/du| (section {ref}`5.1 <mrn-5-1>`, the curve's tangents) over [0, u]:

```
λ(u) = u/2 · Σₘ wₘ |P′(u/2 · (1 + xₘ))|
xₘ   0                    ±0.5384693101056831    ±0.9061798459386640
wₘ   0.5688888888888889   0.4786286704993665     0.2369268850561891
```

The five products are added one after another from zero, in this order of xₘ: 0, −0.5384693101056831, +0.5384693101056831,
−0.9061798459386640, +0.9061798459386640 — as the editor adds them. A compensated sum moves a length in its last bit (a road
of 60 m comes out 60.00000000000001 m), and a box measured to ⌈L⌉ (section {ref}`12 <mrn-12>`) gets one station more.

**From a station to the curve.** For 0 < s < L, take the last entry (Dⱼ, Kⱼ) with Dⱼ ≤ s and the entry after it:
K = Kⱼ + (s − Dⱼ) / (Dⱼ₊₁ − Dⱼ) · (Kⱼ₊₁ − Kⱼ). A station s ≤ 0 has K = 0, one s ≥ L has K = N. The segment is ⌊K⌋ (N − 1 for
K = N) and u = K − ⌊K⌋ (1 for K = N).

A closed spline's table includes its closing segment: station 0 and station L are different places at one point.

**The road's end as the editor holds it.** Where a boundary is held against L (section {ref}`6 <mrn-6>`: every boundary below L), L is the
table's last entry in the editor's precision: single-precision centimetres. The points as written and the tangents the curve
holds (section {ref}`5.1 <mrn-5-1>`), in centimetres (section {ref}`3 <mrn-3>`) — a written number's digits with the point moved, a rule's tangent from the points
so read; xₘ and wₘ the floats nearest those above, in the same order; each product added to a float
sum and that sum halved in a float; the segments' lengths added one after another in a float. A boundary is at or past the end
where its `s` in centimetres (a double) is not below that float. The two Ls part in their last digits: by up to 0.04 mm on the
reference corpus (a straight road of 600 m: 600.0000000000001 m by the table, 59999.99609375 cm by the editor), either way.

**A station that names the end.** The road's end is its last point, and a station names a point within the tolerance along
(section {ref}`15 <mrn-15>`) of it (section {ref}`5.3 <mrn-5-3>`): every station from the nearer of the two Ls less 0.15 mm to the farther plus 0.15 mm names the
end, and a reader takes it as L. A writer writes its own L as its last station -- MetaRoad the editor's to 6 places (240.00002 m
on a road the table puts at 240.0 m; on another a float step, 5 micrometres, below the editor's L as this section builds it: the
editor sums the same lengths in its own frame), another writer the table's. A station past that band is no station of the road:
a reader refuses it.

*Informative.* The table is the editor's rule, not the length of the curve: within an entry the parameter grows in a straight
line with the station, so where a segment's speed changes along it the station departs from the arc length — by up to 0.4 m
on the reference corpus, and 1.7 m on a synthetic segment whose speed changes fourfold. Found through the table, every point is
where the editor puts it, within the tolerance of section {ref}`15 <mrn-15>`.

(mrn-5-3)=

## 5.3 A point of the road

At station s — the segment and the parameter section {ref}`5.2 <mrn-5-2>` gives — with T the unit tangent of the spline and U the road's up
there (section {ref}`5.1 <mrn-5-1>`):

```
N = normalize(U × T)      the left
H = T × N                 the up of the road frame
point(s, t, h) = P(s) + t·N + h·H
```

Where dP/du is zero the frame is not defined; nor is it at a station within the tolerance along (section {ref}`15 <mrn-15>`) of a point where
it is not defined on one side (a zero tangent, a step): such a station names the point, and a writer's station and a reader's
may fall on either side of it. What a derived member holds there: section {ref}`12 <mrn-12>`, where the format gives no value.
