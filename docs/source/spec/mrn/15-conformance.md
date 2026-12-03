<!-- Generated from the MetaRoad MR Network specification by docs/tools/sync_mrn_spec.py. Do not edit by hand. -->

(mrn-15)=

# 15. Conformance

A writer conforms when its documents validate against the schema, keep the rules a schema cannot say (unique ids, every
reference named, ascending stations), and, read by the reference evaluation, give the points of every spline and the edges of
every lane within the tolerances below of the network the writer holds. A reader conforms when it reads every valid document,
ignores what it does not know, and reconstructs the same points within the same tolerances.

The tolerances are measured (`reference/mr_check.py conform`, against a probe of MetaRoad's own numbers; it fails a document
beyond them) on the reference corpus — the Komenda and BigRoundabout levels — and on a synthetic level of the cases the corpus
may lack:

| Quantity | Tolerance | Measured |
|---|---|---|
| ACROSS: a lane edge from the reference point it is offset from (the frame, the offset, the widths) | 0.05 mm | Komenda 0.0025 mm, BigRoundabout 0.0027 mm, synthetic 0.0022 mm (a turned component where a point is rolled by 20° and turned by 40° about its up beside a point stored with its sign turned) |
| ALONG: the reference point at a station, found through the table of lengths (section {ref}`5.2 <mrn-5-2>`) | 0.15 mm | Komenda 0.065 mm, BigRoundabout 0.035 mm, synthetic 0.083 mm — at hundreds of metres along a road; MetaRoad's own table holds its stations in single precision (0.02 mm at 300 m) |
| a derived `reparamTable` or `length` against the table section {ref}`5.2 <mrn-5-2>` builds | 0.15 mm | Komenda 0.012 mm, BigRoundabout 0.019 mm, synthetic 0.028 mm |

- *Informative:* measured by the exact arc length instead of the table, the same stations are up to 294 mm (Komenda), 403 mm
  (BigRoundabout) and 1674 mm (a synthetic segment whose speed changes fourfold along it) from the editor's points, and a
  derived length up to 17.2 mm from the arc's.
- A length the application holds in single precision may move by up to 0.0006 mm in a write and a read (below 10 m, where a
  float's step is finer than a micron); that is not a difference of the network. A length, a station or a slope printed, read,
  held as a float or a double and printed again gives the same digits, to 20 km from the origin.
- Outside the tolerances, by construction: a segment after a `constant` point (section {ref}`5.1 <mrn-5-1>`), a point where dP/du is zero, and
  a road whose component MetaRoad scales unevenly — the engine squares the frame with the tangent before the scale, so the
  lanes of such a road are not square to the road the file draws: 2.4 m across at 5.5 m from the reference line on a synthetic
  road scaled (1.5, 0.6, 2). The stations of such a road are within the tolerance (0.05 mm). Only MetaRoad's binding tells
  such a road: its world scale -- the scale of its actor's transform (`actors[].extensions.METAROAD.transform.scale`) times
  that of its own (the road's `extensions.METAROAD.transform.scale`), axis by axis as the engine composes transforms, an absent
  one 1 -- is not one number on all three axes.
  A document without MetaRoad's extensions does not say it; its reader holds every road to the tolerances, and such a road's
  lanes are outside them.
