<!-- Generated from the MetaRoad MR Network specification by docs/tools/sync_mrn_spec.py. Do not edit by hand. -->

# MR Network — MetaRoad Network Format


**Version 0.1 — draft.** Version 1.0 is declared with the release of MetaRoad 4.0 and of its MCP feature; until then the format
is 0.x and may change without notice. From 1.0 on the compatibility rules of section {ref}`14 <mrn-14>` apply.

MR is the family of MetaRoad's formats: **MR Network** (this specification, files `.mrn`) describes a road network, and **MR
Style** (`.mrs`, `Docs/mrs/MRS-Specification.md`) describes how one is drawn. An MR Network document describes a road network:
roads with their lanes, and the records of the places where roads meet. The data model is the one of the MetaRoad editor — its
objects, their nesting and their words. The format is plain JSON so that any tool can read, select from and compare documents. The
file extension is `.mrn`.

The key words MUST, MUST NOT, SHOULD, SHOULD NOT and MAY are to be read as in RFC 2119. Passages marked *provisional* are
expected to change before 1.0. Alongside this text: the JSON Schema `mr.schema.json`, the examples in `examples/`, the
reference evaluation `reference/mr_check.py`, which computes every geometric quantity defined here with nothing but this text,
`reference/mrn_text.py`, which writes the canonical text of section {ref}`13 <mrn-13>` from this text alone, and `reference/mrn_address.py`,
which prints and parses the addresses of section {ref}`10 <mrn-10>` from it.

```{toctree}
:maxdepth: 1

01-the-document
02-general-rules
03-coordinates-and-units
04-actors
05-roads
06-the-layout
07-curves
08-zones-attributes-and-their-types
09-junction-records
10-addresses
11-selection
12-derived-members
13-canonical-form
14-versions-and-compatibility
15-conformance
16-reading-a-document-into-an-application
appendix-a-metaroad-to-mr-network-informative
```

## Files

- {download}`mr.schema.json <mr.schema.json>`: the JSON Schema
- {download}`examples/components.mrn <examples/components.mrn>`
- {download}`examples/lane-edges.mrn <examples/lane-edges.mrn>`
- {download}`examples/loop-fill.mrn <examples/loop-fill.mrn>`
- {download}`examples/road-fragment.mrn <examples/road-fragment.mrn>`
- {download}`examples/straight-sections.mrn <examples/straight-sections.mrn>`
- {download}`examples/t-junction.mrn <examples/t-junction.mrn>`
- {download}`examples/variable-width.mrn <examples/variable-width.mrn>`
