<!-- Generated from the MetaRoad MR Network specification by docs/tools/sync_mrn_spec.py. Do not edit by hand. -->

(mrn-13)=

# 13. Canonical form

A canonical writer produces the same bytes for the same network, so that comparing two files shows what was edited.

- **Order of members** — as this specification lists them: `id` first, `extensions` and `derived` last. The derived members of
  an object in the order of section {ref}`12 <mrn-12>`'s table for its kind, then the others by name; a member the writer does not know after
  the ones it knows, by name (section {ref}`16 <mrn-16>`); the fields of a value — a zone's, a component's, an attribute key's, an instanced
  value's — in the order its type's `fields` lists them (section {ref}`8 <mrn-8>`).
- **Order of elements.** Sequences keep their order: points, sections, sub-sections, lanes, keys. Sets are sorted: actors,
  roads and junctions by `id`; components by `id`, then `actor`; a record's `interiorRoads` and `roadsBetweenParts` and the lists of `external` by the
  ids themselves; approaches by their place's key; pairs by `from`, then `to`; links by the lane end they name; the members of
  `types`, of an `attributes` object and of `tags` by name; in `derived`, the table of contents' `roads` by `road`, the
  document's `junctions` by `junction`, a road's `junctions` by `junction`, then place. **A place's key** orders by road, then
  `kind` in the order of the table of section {ref}`9 <mrn-9>` (`lowS`, `highS`, `sectionBoundary`, `subSectionBoundary`), then `boundary`, then
  `side` (`left` before `right`), then `boundarySide` (`upstream` before `downstream`); a lane end's by its place, then its lane.
  As text — what a record's `key` (section {ref}`12 <mrn-12>`) hashes — a place's key is `<road>|<k>`, and for a boundary
  `<road>|<k>|<boundary>|<side>|<piece>`: k the kind's position in that table from 0, side 0 for `left` or a section boundary
  and 1 for `right`, piece 0 for `upstream` and 1 for `downstream`.
  **Text is compared** code unit by code unit in UTF-16, case counted (`Z` before `_` before `a`): JavaScript's default order of
  strings, and within the Basic Multilingual Plane the order of the code points.
- **Numbers.** Lengths, stations, widths, the keys of curves and spline tangents — authored or derived — are rounded to 6
  decimal places (a micron: a length moves by at most half a micron); the points and boxes of the derived geometry (section
  12), the tolerance `sample` of a sampled line and a point's address (section {ref}`10 <mrn-10>`) to 4 (0.1 mm: they are samples within
  centimetres); slopes of curves to 8; the components of a unit vector and of a rotation to 9 (a turn of about 10⁻⁹ rad), as
  held — the sign is not chosen, the length not rescaled, so a rotation read back and stored writes the same digits again; a
  heading (section {ref}`12 <mrn-12>`) to 6, the digits of −π written as those of π; then written without trailing zeros and without an
  exponent, `-0` as `0`. Values of reflected fields are written in the shortest form that reads back to the same value.
- **Text.** Two spaces of indent a level, `\n` line ends, every member and every element on a line of its own, a member as
  `"name": value`; an array of numbers on one line, `[a, b, c]`; an empty array or object as `[]` or `{}`; no trailing
  whitespace, a final line feed. A string escapes `"`, `\` and the control characters (`\b`, `\f`, `\n`, `\r`, `\t`, the
  others `\u00xx` in lower case) and nothing else: every other character is itself, in UTF-8.
  *Informative:* a writer MAY also give the same document compact -- no indent, no line feed, a bare `,` and `:` -- for a reader
  that pays for every character; that text is not the canonical one two writes are compared by, and it is read as any other.
- Members equal to their defaults, empty arrays other than `left`, `right`, `lanes` and those of section {ref}`2 <mrn-2>`'s three exceptions,
  and empty objects are not written -- but a road's `layout`, which every road has.
