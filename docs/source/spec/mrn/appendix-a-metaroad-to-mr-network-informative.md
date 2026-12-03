<!-- Generated from the MetaRoad MR Network specification by docs/tools/sync_mrn_spec.py. Do not edit by hand. -->

(mrn-appendix-a)=

# Appendix A. MetaRoad to MR Network (informative)

| MetaRoad (engine units: centimetres, X forward, Y right, Z up) | MR Network |
|---|---|
| world point (X, Y, Z) | (X / 100, −Y / 100, Z / 100) |
| spline tangent | the same mapping |
| a point's rotation: Q in `SplineCurves.Rotation`, R the component's rotation, D the spline's `DefaultUpVector` | `rotation` = m(R · Q · F), with F the shortest turn from Z to D / \|D\| and m(x, y, z, w) = (−x, y, −z, w) — the level's mirror on a quaternion; Q as stored, neither its sign nor its length changed |
| `ReparamStepsPerSegment`, `SplineCurves.ReparamTable` | `reparamStepsPerSegment`; the derived `reparamTable` (each entry's distance / 100) |
| station `SOffset` | s = SOffset / 100 |
| lateral coordinate R, positive to the right | t = −R / 100 |
| lane index +k / −k | `Rk` / `Lk` |
| `FRoadLayout::ROffset` | `offset` = −ROffset / 100 (slopes change sign) |
| lane width key (time, value, weights) | (time / 100, value / 100, weights / 100); slopes unchanged |
| `ForwardIndentCm` | / 100 |
| `FRoadEndAddress` `LowS`, `HighS`, `SectionBoundary`, `SubSectionBoundary`; `Upstream`, `Downstream` | `kind`, `boundarySide`, the same words in lowerCamelCase |
| the editor's "Section N", "Lane ±k" | span N, `Rk` / `Lk` |
| `FGuid` | 32 lowercase hexadecimal digits |
| an actor | its object name; `<level>.<name>` where another level of the world holds an actor of that name; a level whose actor's (or a component's) name breaks section {ref}`2 <mrn-2>`'s rule for an `id` is not written — the refusal names the actor (and the component) and the character by its code point, and asks for a rename |
| an attribute descriptor class | its type's name: `URoadLaneAttributeSpeedDescriptor` → `Speed`, a Blueprint class → its asset's name; two classes of one name numbered `Speed`, `Speed2`, … over every road of the level (the native class first, then by path), so a fragment and the level's file name a type alike; the class's path in `types.<Name>.extensions.METAROAD.class` |
| a record's home actor | `extensions.METAROAD.home` |
| the spline's default up vector, the component's transform | `extensions.METAROAD.defaultUpVector`, `.transform` of the road — the engine's own numbers; with them a point's stored rotation comes back from `rotation` as Q = R⁻¹ · m(rotation) · F⁻¹, within 1.2·10⁻⁷ rad on the reference corpus |
| the actor's transform | `actors[].extensions.METAROAD.transform` — a road surface is built in its actor's frame |
| `AMetaRoad`'s own saved fields (`bReplaceOnRegenerate`, `bUseWithPCG`, `bUseWithZoneGraph`, `SnapshotCookMode`, `SurfaceStorage`, the landscape's, `BuildSettings`, …) | `actors[].extensions.METAROAD`, beside the transform, by reflection: the fields that differ from the class's defaults, a reference by its path, the instanced build settings inline with their class and their property sets; not its records (the document's `junctions`), its built surface or its counter of edits |
| a spline point's identity (a road's `URoadSplineMetadata::PointGuids`, a detail spline's per-point `PointGuid` -- what a node is anchored to; found by reflection in the spline's per-point data) | the point's `id` |
| the spline's own settings beyond its curve (`Duration`, …; `bStationaryEndpoints` is the spline's `stationaryEndpoints`, section {ref}`5.1 <mrn-5-1>`); the points' scales (a road holds no loop key of its own: the engine's loop position override is cleared by the road's update, section {ref}`5.1 <mrn-5-1>`) | the road's `extensions.METAROAD`, by reflection; no `loopPosition` — one a document gives a road is not read, and said; `pointScales` where a scale is not one |
| a lane whose `RoadZone` held no zone (a level saved so by an older build) | none to write: a lane always has a zone -- the road's update gives such a lane the zone of no type (`RoadZone`, `zoneType` none) and says which, in its log (`MRZONE`); it is written as any lane |
| a road whose spline holds fewer than two points | not written; the writer says which road and its actor, in its log; a record that names it lists it in `external` |
| a road component of a class of its own (a Blueprint of `URoadSplineComponent`: an arrow) | `extensions.METAROAD.class` of the road, the class's path; a reader without the class reads a road of MetaRoad's own class and says so |
| a component of an `AMetaRoad` whose class is the plugin's (a Mark or Sidewalk detail spline, a crosswalk, a traffic controller) | an object of `components`: `id` its own identifier (`SplineId`, `ControllerId`: the first guid field named `…Id` its class declares) or its object name; `type` its class's name (a Blueprint without `_C`), numbered on collisions over every document component class of the world: native first, then full class path, reserving all preferred component names and the attribute types' resolved names; a fragment uses the level's names; the class in `types.<Name>.extensions.METAROAD.class`; the fields its plugin classes declare, a subobject of its own (a detail spline's per-point data) inline, the points' identities taken out to the points' `id`; in `extensions.METAROAD` its transform, its object name, its attachment where not the root, no `loopPosition` (one a document gives a component's spline is not read, and said: section {ref}`5.1 <mrn-5-1>`), the engine's fields that differ from the class's defaults; the units of its fields from a table of the format (the classes' names as text: the format includes no header of another edition) |
| a detail spline's anchor (`FMagneticSplineAnchor_LaneCorner` / `_SplinePoint`) | an instanced value `{ "type", "end": laneEnd, "corner" }` / `{ "type", "targetSplineId", "targetPointGuid" }` -- the lane end in a record's form; `targetPointGuid` the `id` of a point of the spline `targetSplineId` names |
| a traffic controller's signal on a road (`FMetaTrafficSignalLink`: the road's id and the signal's id there) and the controller it follows (`SyncReference`) | `{ "signalId", "spline": { "road": id } }` -- the road's id kept as read, whether or not the road is in the level; `"syncReference": { "component": id }` |
| the fields MetaRoad derives again (a table of the format: `UMagneticSplineComponent::CopySourceSplineId`) | not written |
| an actor's build settings (`UMetaRoadBuildSettings`: a property set per class, made with its defaults by the first build that needs it) | the sets that differ from their class's defaults; no `buildSettings` when every set is a default one -- a build changes nothing of the file |
| a component's structural key | its derived `key` (section {ref}`12 <mrn-12>`); `mr_check.py same` and MetaRoad's comparison of a level against its frozen file compare components under it; `ck:<key>` in an address (section {ref}`10 <mrn-10>`), printed when the address book is set to print keys (`FAddressBook::SetComponentPrint`), parsed always |
| `meta.road.mr.Write … Compact`, `FWriteOptions::bCompact` | the same document without indents and line feeds; the canonical text is the one without it |
| a transform in the extensions | `{ location?, rotation?, scale? }`, the engine's units; location and scale in the shortest form that reads back; the rotation as a component holds it — the quaternion of its rotator — to 10 decimals; a road's under its actor's as the actor will hold it |
| `meta.road.mr.Read File=<file>` | the document's network added to the level (section {ref}`16 <mrn-16>`), one undo step |
| `meta.road.mr.Write`, `meta.road.mr.Fragment` | the level's document (its table of contents derived, more on request: `Derived=<names>`, `<kind>.<name>` for one kind of object, `all`; the polylines' tolerance `Sample=<m>`), one object's fragment: a road's, a record's, an actor's (`a:<id>`, `MetaRoad::Format::WriteActorFragment`) |
| the editor's I/O > Export > MRN | the level's document, or the selected actors' fragment (`MetaRoad::Format::WriteActorsFragment`: the actors whole, and every record that has an approach on their roads, with the roads of its inside); the derived blocks by a preset in the words of `Derived=` |
| the registry of derived blocks (`MetaRoad::Format::RegisterDerivedBlock`, `meta.road.mr.Derived` lists it) | the derived members a document can carry: the format's own (section {ref}`12 <mrn-12>`) and those another module registers -- written on request, by the same rule |
| a record's structural key | `jk:<key>` in an address (section {ref}`10 <mrn-10>`); printed when the address book is set to print keys, parsed always |
