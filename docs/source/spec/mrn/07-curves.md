<!-- Generated from the MetaRoad MR Network specification by docs/tools/sync_mrn_spec.py. Do not edit by hand. -->

(mrn-7)=

# 7. Curves

```
curve  { "keys": [key, …], "default"?, "pre"?, "post"? }
key    { "s", "value", "interp"?, "tangentMode"?, "tangentWeightMode"?, "arrive"?, "leave"?, "arriveWeight"?, "leaveWeight"? }
```

Keys are in strictly ascending `s`: two keys at one station are refused — one station as the editor holds a key's, in single
precision: the station in centimetres (section {ref}`3 <mrn-3>`), the nearest float. Keys at 1000.00001 m and
1000.00002 m are one station (100000 cm; a float's step there is 0.0078 cm). **The curve's time** at a station S of the road,
its keys measured from an origin O (section {ref}`6 <mrn-6>`: a sub-section's `s` for a lane's curves, 0 for `offset`), is S less O, each in
centimetres as a reader holds it (section {ref}`3 <mrn-3>`), in double, then the nearest float — what MetaRoad hands its curve; s below is
that time. The metres' difference times 100 parts from it by a float's step at a float's midpoint (109.40161621093749 m from
0.1 m is before a key at 109.30162109375 m; the metres say on it). A key lies on the road at O and its `s` summed in their
digits (10.1 + 20.2 is 30.3, whose time is the key's own; the doubles' sum is 30.299999999999997). Which two keys s lies
between, and whether it lies before the first or after the last, is decided the same way: s in centimetres as the nearest
float against the keys' floats (at 100 m, 100.000014 m is on a key at 100.00001 m: one float, 10000.0009765625 cm). Between two keys k₀ and k₁, with
Δ = k₁.s − k₀.s and τ the editor's -- (s − k₀.s) / Δ of those floats, in single precision --, the value is decided by
`k₀.interp`:

- `constant` — k₀.value (k₁.value at k₁.s);
- `linear` — (1 − τ)·k₀.value + τ·k₁.value;
- `cubic` (default) — (2τ³ − 3τ² + 1)·k₀.value + (τ³ − 2τ² + τ)·Δ·k₀.leave + (−2τ³ + 3τ²)·k₁.value + (τ³ − τ²)·Δ·k₁.arrive,
  unless the piece is weighted (below).

`arrive` and `leave` (default 0) are slopes, value per metre. `tangentMode` (default `auto`; `user`, `break`, `none`,
`smartAuto`) says how an editor re-derives them; the slopes are written as they are. **The slopes written are the curve**;
`tangentMode` is a hint to an editor, and this specification does not say how an editor derives slopes from it. An application
that adds, moves or removes a key answers for the slopes that change with it, the key's own and its neighbours', and writes them.

**A weighted piece** — `k₀.tangentWeightMode` is `weightedLeave` or `weightedBoth`, or `k₁.tangentWeightMode` is
`weightedArrive` or `weightedBoth` (default `weightedNone`) — is a cubic Bézier in the plane (s, value) through
(k₀.s, k₀.value), H₀, H₁, (k₁.s, k₁.value), with handles at the slopes' angles:

```
H₀ = (k₀.s + l₀ cos θ₀, k₀.value + l₀ sin θ₀)      θ₀ = atan(k₀.leave)
H₁ = (k₁.s − l₁ cos θ₁, k₁.value − l₁ sin θ₁)      θ₁ = atan(k₁.arrive)
```

l₀ is `k₀.leaveWeight` when k₀'s mode is `weightedLeave` or `weightedBoth`, else √(Δ² + (k₀.leave·Δ)²) / 3; l₁ is
`k₁.arriveWeight` when k₁'s mode is `weightedArrive` or `weightedBoth`, else √(Δ² + (k₁.arrive·Δ)²) / 3. The weights are lengths
in that plane, in the curve's unit. The value at s is the Bézier's value at the parameter v where its s-coordinate is
k₀.s + τ·Δ, τ the editor's (above): the real root of that cubic, the largest of those in [0, 1] when there are three.

Before the first key and after the last the value is decided by `pre` and `post`: `constant` (default) — the nearest key's
value; `linear` — the line through the nearest key with the slope of the first two keys (the last two) as the editor takes it,
slope × (s − key.s) + key.value in single-precision centimetres: their stations and values, s, the differences, the quotient,
the product and the sum in single precision — keys
a float step apart part from their digits' slope by any factor (10 and 10.0000009 m, values 3 and 3.0000009 m: a slope of 1.5,
not 1); where the stations' difference is no more than 10⁻⁸ cm, as `constant`, the nearest key's value (keys 10⁻⁹ m apart give
a slope, keys 10⁻¹¹ m apart do not). A curve with one key is that key's value; a curve with no
keys has the value `default`. *Provisional: `cycle`, `cycleWithOffset` and `oscillate` repeat the curve as the editor's curve
does; no lane or offset of the reference corpus uses them, and their evaluation is not yet specified.*
