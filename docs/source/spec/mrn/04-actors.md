<!-- Generated from the MetaRoad MR Network specification by docs/tools/sync_mrn_spec.py. Do not edit by hand. -->

(mrn-4)=

# 4. Actors

`{ "id": id }` — a group of roads. An application that builds a road surface builds the roads of one actor together, and may
stream an actor in and out as one. A road names its actor; an actor does not list its roads. What an application keeps on the
actor itself — how its surface is built, which consumers read it, the landscape it fits — is its binding, in the actor's
`extensions` (MetaRoad: {ref}`Appendix A <mrn-appendix-a>`).

(mrn-4-1)=

## 4.1 Other components

```
component  { "id", "actor", "type", "spline"?, field: value, …, "extensions"? }
```

Besides its roads an actor may hold other objects an author keeps on it: a detail spline (a road marking, a sidewalk island)
that follows a road's lanes, a crosswalk, a traffic controller. Each is a **component**, whole, in the document's flat
`components` array:

- `id` — the component's own identifier where its application gives it one, else a name unique among the components of its
  actor; a component is identified by its actor and its `id`, and addressed `c:<id>` (section {ref}`10 <mrn-10>`). `actor` names the actor that
  holds it.
- `type` — its type, described in `types` with `"kind": "component"`: its fields (section {ref}`8 <mrn-8>`'s type words) and their units. An
  application finds its own class in the type's `extensions`.
- `spline` — a component that is a spline gives its curve in the form of a road's (section {ref}`5.1 <mrn-5-1>`): points in the world frame,
  metres, each with its `id` where it has an identity of its own, tangents, rotations, `type`, `closedLoop`,
  `reparamStepsPerSegment`; a point at a distance along it is found through its table of lengths as a road's station is
  (section {ref}`5.2 <mrn-5-2>`). A point's identity is its `id` and is not repeated among the component's fields.
- its fields, by section {ref}`8 <mrn-8>`'s rules for a zone: the members that differ from the type's defaults, as stored, in the units
  `types.<Name>.units` gives; references to an application's assets in `extensions`. **A place and a lane end inside a value are
  written in the forms of a record's** (section {ref}`9 <mrn-9>`) — a detail spline anchored to a lane's corner names `{ "end": place, "lane" }`
  — and an anchor on a point of a spline names the spline by its id and the point by its `id`. **A reference to a road or to
  another component is written by its identifier**, `{ "road": id }` or `{ "component": id }` (type words `road`, `component`),
  never by the path of the level the network was authored in; a reader finds the object by that identifier where it reads the
  document. Every road or component a value names that the document does not hold is listed in `external`.
- What a component's application derives again, it does not write: a field that mirrors another (the name of the road a
  reference holds; a copy's mirror of its own identifier), an element of a set of settings that equals its class's defaults, an
  object that holds nothing but defaults and that the application makes when it needs one (MetaRoad: {ref}`Appendix A <mrn-appendix-a>`).
- Its derived `key` (section {ref}`12 <mrn-12>`) names it by what it is — where an application gives a component a new identifier at every load,
  two documents of one level compare their components under it.

A reader that does not have a component's type keeps the component whole, with its type's description, and writes it back
(section {ref}`16 <mrn-16>`). Components are a set: ordered by `id`, then `actor`.
