<!-- Generated from the MetaRoad MR Network specification by docs/tools/sync_mrn_spec.py. Do not edit by hand. -->

(mrn-11)=

# 11. Selection

A document is built for selection by ordinary JSON tools: the collections are flat arrays of whole objects with identifiers,
and no object needs another to be read. Taking any roads and junctions out of a document gives a valid fragment when it also
takes:

- the `types` the taken objects name (a zone's or an instanced value's `type`, an attribute's name, a component's type);
- the `actors` the taken roads and components name, and the homes the taken records name in their extensions;
- `external`: every road, junction and actor the taken objects refer to — places, lane ends, interior roads, links — and that
  was left behind;
- `"fragment": true`.

`reference/mr_check.py select` does this for a road, a record (with the roads of its inside) and a box (the roads whose box in
the table of contents meets it, and the records with an approach on them), and writes the fragment in the canonical text
(section {ref}`13 <mrn-13>`): each object it takes is the same text as in the document it was taken from.

**An actor's fragment** — what its address `a:<id>` names — holds the actor, every road that names it, every record it is the
home of and every component it holds, whole; whatever they refer to outside the actor (the roads a record joins, the lanes a
link names, what a component's value names) is listed in `external`.
