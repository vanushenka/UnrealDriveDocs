<!-- Generated from the MetaRoad MR Network specification by docs/tools/sync_mrn_spec.py. Do not edit by hand. -->

(mrn-14)=

# 14. Versions and compatibility

`mrn.version` is `"major.minor"`.

- A document whose header is `mr` instead of `mrn` is of a draft from before the format was named MR Network; a reader refuses it
  and says so -- it is written again by the application that holds its network.

- A minor version only adds optional members, new values where a reader is told to expect unknown ones, and new derived
  members. A reader of version M.n MUST read every document of version M.m, and reads those with m > n by ignoring what it
  does not know.
- A major version may change or remove. A reader MUST refuse a document of a major version it does not know.
- Extensions and `derived` are outside the version: adding to them changes no version.
- From 1.0 on a document of 1.0 stays readable by every later 1.x reader, and a frozen 1.0 file is part of the reference
  corpus.
- Versions 0.x promise nothing.
- A 0.1 draft may name an approach's `widthPolicy` (`match`, `keep`). An application's reader reads past it and says so once per
  document: every approach follows its neighbours (section {ref}`9 <mrn-9>`). A tool that keeps the members it does not know keeps it as one.
- A 0.1 draft may name a lane's `exitMovements` (a list of `straight`, `left`, `right`). An application's reader reads past it and says
  so once per document: a lane's arrow is its junction's pairs (section {ref}`9 <mrn-9>`). A tool that keeps the members it does not know keeps it as
  one.
- Version 1.0 is declared with the release of MetaRoad 4.0 and of its MCP feature, its tests and its examples; until then the
  format is 0.x. The round trip of section {ref}`16 <mrn-16>` holding on the reference corpus is a condition of 1.0, not the moment it is declared.
