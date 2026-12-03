<!-- Generated from the MetaRoad MR Network specification by docs/tools/sync_mrn_spec.py. Do not edit by hand. -->

(mrn-1)=

# 1. The document

A document is one JSON object (RFC 8259), UTF-8 without a byte order mark. Its texts — every member's name and every string —
are text: one that holds a lone surrogate, half of a UTF-16 pair that a JSON escape such as `\ud800` can give and no UTF-8 can
hold (RFC 8259 section 8.2), is refused; a pair written as two escapes is one character. Its numbers are JSON numbers a double
holds: `NaN`, `Infinity` and a literal written otherwise than `true`, `false`, `null` are no JSON, and a number beyond the doubles
(`1e400`) is refused too; any JSON number is read by its value -- `1e-05`, `0.00001` and `1.0e-5` are one number.

| Member | Required | Is |
|---|---|---|
| `mrn` | yes | `{ "version": "0.1", "generator"?: string, "fragment"?: boolean }` |
| `frame` | yes | `{ "unit": "m", "axes": "ENU", "geo"?: … }` — section {ref}`3 <mrn-3>`. A reader MUST reject any other `unit` or `axes`. `geo` is reserved in 0.1. |
| `types` | no | descriptions of the zone and attribute types the document uses — section {ref}`8 <mrn-8>` |
| `actors` | no | array of actors — section {ref}`4 <mrn-4>` |
| `roads` | no | array of roads — section {ref}`5 <mrn-5>` |
| `junctions` | no | array of junction records — section {ref}`9 <mrn-9>` |
| `components` | no | array of an actor's other components — section {ref}`4.1 <mrn-4-1>` |
| `external` | no | `{ "actors"?: [id], "roads"?: [id], "junctions"?: [id], "components"?: [id] }` — the objects this document refers to and does not contain |
| `extensions`, `derived` | no | section {ref}`2 <mrn-2>`; the document's own derived member is its table of contents (section {ref}`12 <mrn-12>`) |

`generator` MUST NOT carry a date, a time or a build number: two writes of one network are byte-equal.

A document of a whole level holds every road and every record of it. A document with `"fragment": true` holds any set of whole
objects. Objects are never cut: a road is in a document with all its sections and lanes, or it is not there. Every identifier a
document refers to MUST name an object in the document or be listed in `external` — a level's document too, when a record names
a road the level no longer holds.
