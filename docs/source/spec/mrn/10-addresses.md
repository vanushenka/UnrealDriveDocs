<!-- Generated from the MetaRoad MR Network specification by docs/tools/sync_mrn_spec.py. Do not edit by hand. -->

(mrn-10)=

# 10. Addresses

An address is the text name of an object: what a picture labels, what a query asks for and what a command acts on. It is
resolved against one document. Identifiers inside the document are stable; the numbers of an address are a snapshot — cutting
a road renumbers the spans after the cut.

```
address    = road / span / side / lane / centre / attribute / place / lane-end / point / junction / approach / pair
           / component / actor / key / spline-point
road       = "r:" id
span       = road "/" ( number / ref )            ; ref: a section or a sub-section — its first span
side       = span "/" ( "L" / "R" )               ; the sub-section of that side that covers the span
lane       = span "/" ( "L" / "R" ) number        ; number from 1, the spline outwards
           / span "/" ref                         ; by lane id, the span given by a sub-section's ref
centre     = span "/C"
attribute  = ( lane / centre ) "/" name
place      = road end / span end / side end
           / road "@" ref [ "L" / "R" ] ( "+" / "-" )
end        = "@lo" / "@hi"
lane-end   = place "/" ( ( "L" / "R" ) number / ref )
point      = road "@" decimal [ "," decimal ]     ; station, then lateral offset t from the spline
junction   = "j:" id / "jk:" key                  ; key: a record's structural key (section 12, `key`)
approach   = junction "/" place
pair       = lane-end ">" lane-end
ref        = "#" id
component  = "c:" id / "c:" actor "/" id          ; another component of an actor (section 4.1)
           / "ck:" key                            ; key: a component's structural key (section 12, `key`)
actor      = "a:" id                              ; an actor (section 4), its id whole
key        = ( attribute / lane "/width" / road "/offset" ) "@" decimal   ; a key of a curve by its station on the road
spline-point = road "/P" ( number / ref )         ; a point of the road's spline (section 5): its index, or its `id`
```

A component (section {ref}`4.1 <mrn-4-1>`) is addressed `c:<id>` — an id of 32 hexadecimal digits cut as a road's is, a name whole — and
`c:<actor>/<id>` where components of two actors share an id or name, or where an unqualified hexadecimal name would resolve
as a different identifier. Unqualified hexadecimal tokens are resolved as identifier prefixes before matching names; an
actor-qualified id or name is matched exactly, without abbreviation. **By its key**, `ck:<key>` names the component whose
structural key (section {ref}`12 <mrn-12>`, `key`) is `<key>`, cut as an id is, among the keys of the document's components — what holds where an application
gives a component a new id at every load (MetaRoad, for a detail spline saved before it had one of its own). As with `jk:`, a
parser accepts `ck:` always, a key two components share names neither, and a printer prints `c:` unless asked to print keys.

Address stations and lateral offsets MUST be finite numbers representable by a double before rounding; a decimal that
overflows that range is refused.

**A key** of a curve (section {ref}`7 <mrn-7>`) — an attribute's (section {ref}`8 <mrn-8>`), a lane's `width`, the layout's `offset` (section {ref}`6 <mrn-6>`) — is
addressed by its **station on the road**, in metres: the start of the object that holds the curve (section {ref}`6 <mrn-6>`, origins: the
lane's sub-section, the centre line's section, the road for `offset`) and the key's own `s`, each to six places, summed.
`r:X/1/R1/width@52.5` is the width key of lane R1 of span 1 that lies 52.5 m along the road, whatever its sub-section's start. A
station is printed to six places and matched on them: it names the key whose station is that number to six places, and nothing
where the curve has none there — a parser refuses it, it does not take the nearest key. Two keys of one curve at one station to
six places (section {ref}`7 <mrn-7>` refuses only keys on one float) have no address: that station names neither, as a key two records share
does. After a lane, `width` names the lane's own curve, never an attribute; a curve is named only through a key (`width` and
`offset` alone are no address). A station is the sum of the digits of the document the address is resolved against: an
application that holds a key in single precision (MetaRoad: centimetres in a float, a step of 0.0078 cm at 1 km) names the key
by the digits it writes for it, which may differ in the sixth place from another writer's digits for the same key.

**A spline point** (section {ref}`5 <mrn-5>`) is addressed `r:X/P<i>`, its index — a snapshot, as a span number is: a point inserted before it
renumbers it — or `r:X/P#<id>`, its `id`, cut among the points of its road, which names the point whatever is inserted or
removed. A printer prints the index unless asked to print ids, and the index where the point has no `id`.

An actor (section {ref}`4 <mrn-4>`) is addressed `a:<id>`, its `id` exactly as `actors[]` holds it and never cut: an actor's id is a name the
document chose (MetaRoad's: the actor's object name, or `<level>.<name>`), not a run of digits to shorten. A parser takes
everything after `a:` as the id, whatever it holds. The actor's address names the actor whole: its roads, the records it is the
home of, its components (the fragment of section {ref}`11 <mrn-11>`).

| Address | Place it names |
|---|---|
| `r:X@lo`, `r:X@hi` | `lowS`, `highS` |
| `r:X/n@lo` | `sectionBoundary` of the section that starts where span n starts, `downstream` |
| `r:X/n@hi` | `sectionBoundary` of the section that starts where span n ends, `upstream` |
| `r:X/n/R@lo`, `r:X/n/R@hi` | the same for the right side's `subSectionBoundary` |
| `r:X@#B+`, `r:X@#B-` | `sectionBoundary` B, `downstream` / `upstream` |
| `r:X@#BR+`, `r:X@#BL-` | `subSectionBoundary` B of that side |

- **Letter case.** An address is read as written, its case counted: the letters of its forms (`r:`, `C`, `L`, `R`, `@lo`,
  `width`, `offset`, `P`, `jk:` …) and a name (an attribute's, a component's, an actor's) are exactly as above and as the
  document writes them; only the hexadecimal digits of an `id` or a key may be written in either case. `r:X/1/R1/Width@3` names
  nothing, and neither does an attribute `speed` where the document's is `Speed`.
- **Abbreviation.** An `id` in an address MAY be cut to a prefix that no other identifier of its kind and scope in the document
  shares. A printer uses the first of 8, 12, 16 or all characters that is unique, for each identifier on its own (one id of a
  road may need 12 where every other needs 8); an identifier the document does not hold is printed whole, and an actor's
  always is. The kinds and scopes: the roads of the document; the sections and sub-sections of one road together; the lanes of
  one road; the points of one road's spline; the records; the records' keys; the components' ids that are 32 hexadecimal
  digits; the components' keys.
- **A record by its key.** `jk:<key>` names the record whose structural key (section {ref}`12 <mrn-12>`, `key`) is `<key>`, cut as an id is,
  among the keys of the document's records. It names what holds where a record's `id` does not: an application that makes its
  records afresh on every load (MetaRoad, for a level saved before version 4.0's records) gives them new ids each time and the
  same keys. A parser accepts `jk:` always; a key two records share names neither, and such a record is printed by its `id`. A
  printer prints `j:<id>` unless asked to print keys.
- **Canonical print.** An object that covers several spans is printed by its first; a place is printed by span numbers when
  the document can, and by `#` otherwise (a road not in the document, a boundary that is gone, the piece upstream of the
  first section); a lane end whose lane does not reach the place is printed `<place>/#<lane id>`.
- A parser accepts every form above; for every object of the document, parse(print(x)) = x.
