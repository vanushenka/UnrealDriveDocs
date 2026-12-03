<!-- Generated from the MetaRoad MR Network specification by docs/tools/sync_mrn_spec.py. Do not edit by hand. -->

(mrn-2)=

# 2. General rules

**Identifiers.** An `id` is a non-empty string that contains none of `/ : @ > , #`, no whitespace (what `\s` matches in
ECMA-262) and no control character (U+0000–U+001F, U+007F–U+009F).
A writer whose object would get an `id` outside this rule (an application's name of it holds such a character) MUST refuse to
write the document, naming the object and the character, and MUST NOT escape, drop or replace the character: the document
would then name an object its source does not hold. A reader refuses a document with such an `id`.
MetaRoad writes its GUIDs as 32 lowercase hexadecimal digits, and an actor by its name ({ref}`Appendix A <mrn-appendix-a>`). Uniqueness: actor, road and
junction ids — within the document; section and sub-section ids — together, within their road (a place names a boundary by
its id alone, section {ref}`9 <mrn-9>`); lane ids — within their sub-section, and on one side of their road: a lane end names a lane by its
id, not its side, and an id carries a lane across a boundary, so one id on both sides would be one lane. A reader refuses a
document that holds one.

**References** are by identifier, never by an index into an array, and can be read without the object they name.

**Defaults.** Every member with a default MAY be omitted; a canonical writer (section {ref}`13 <mrn-13>`) MUST omit a member whose value equals
its default. The defaults are the ones this specification states, whatever an application's own are. Two members are written
whatever their value, because their absence would say something else: a zone's `type` and `zoneType` (section {ref}`8 <mrn-8>`), and the two
lists of a lane's derived `links` (section {ref}`12 <mrn-12>`).

**Unknown members.** A reader MUST ignore a member it does not know, and an application that reads a document and writes it
again SHOULD write the unknown members back unchanged.

**Extensions.** Any object MAY have a member `extensions`: an object whose keys are namespaces — an application's name in
upper case, e.g. `METAROAD`. What an application binds to its own runtime (asset paths, build settings, a component's
transform) lives there. A reader that does not know a namespace treats it as an unknown member. Reference-shaped or
anchor-shaped objects inside an unknown namespace do not acquire network meaning; the same applies to unknown derived data.

**Derived data.** Any object MAY have a member `derived`: values computed from the rest of the document (or from the
application's own rules) and written for a reader's convenience. A reader MUST be able to do without `derived`, MUST NOT
treat it as authored data, and a writer MUST NOT put there anything that cannot be computed again. Section {ref}`12 <mrn-12>` lists the
members this version defines.
