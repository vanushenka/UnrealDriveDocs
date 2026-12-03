<!-- Generated from the MetaRoad MR Network specification by docs/tools/sync_mrn_spec.py. Do not edit by hand. -->

(mrn-16)=

# 16. Reading a document into an application

What a reader that puts a document's network into an application does.

- **It adds.** The network joins what the application holds. A document that names an actor, a road or a record the
  application already holds is refused as a whole, and nothing of it is written.
- **It refuses rather than repairs.** A document that breaks a MUST of this specification — a missing `id`, an id given twice,
  stations that do not ascend, a section at or past the road's end, a sub-section not strictly inside its section, a spline of fewer than two points, a lane without a `zone` or a width key,
  a record that names a place twice, stands at another's place or joins one place holding nothing a person wrote (section {ref}`9 <mrn-9>`), a major version the reader does not
  know, another `unit` or `axes`, a text that is not JSON or holds a lone surrogate (section {ref}`1 <mrn-1>`), a header `mr` of the draft before the rename (section {ref}`14 <mrn-14>`) — is refused. Where the application changes what a valid document
  gives (MetaRoad removes a lane narrower than 2 cm all along, and reads open a road's closed spline that would run back over itself or whose last point stands on its first, without a section past the open end — the road then has its ends, and an approach at one stands), the reader says so; it never corrects in silence.
- **`derived` is not read** (section {ref}`2 <mrn-2>`): the reader derives what it needs from the authored members. Nor is it kept: a document
  written again carries the derived members its writer is asked for, and no others.
- **A fragment is read like a document.** What it refers to and does not hold stays a reference: a record's place on a road
  the application does not hold resolves to nothing, as such a place does in a level.
- **Unknown members** (section {ref}`2 <mrn-2>`) are kept by the object that holds them and written back after the members the writer knows,
  by name, with another application's `extensions` namespaces and the attributes of a type the reader's application does not
  have (and its `types` entry). An object deleted after the read writes nothing of them.
- **Extensions** of the reader's own namespace give the application's bindings back (MetaRoad: the transforms of actors and
  roads, the default up vector, asset paths, an actor's own fields, a road's class); without them a road is read in the frame of
  the level, its actor at the origin.
- **Components** (section {ref}`4.1 <mrn-4-1>`) are read once the network they name is in place: each made of the class its type names, its own
  identifier given, its points' ids given, its fields read, a reference to a road or a component found by its identifier; a
  spline component's curve is the file's. A component of a type the reader's application does not have is kept whole, with the
  description of every type it names, and written back; the reader says so once per type.

A document read and written again by the same application is the document read, byte for byte, when the document was written
by that application's canonical writer (section {ref}`13 <mrn-13>`) and its derived members follow the rule of section {ref}`12 <mrn-12>`.
