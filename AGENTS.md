# MetaRoad user documentation -- the core, for whoever writes it

This repository is the user documentation of **MetaRoad**, a plugin for Unreal Engine that builds road networks,
junctions and HD maps. It is a Sphinx site (MyST Markdown, the Furo theme) published on Read the Docs. The pages and
their pictures are under `docs/source/`; the rest of `docs/` is for the people and agents who write them and is not
published. The reader of the site is a level designer who knows Unreal and has never seen MetaRoad's code.

**The repository is public.** Every file and every picture frame is read by anyone.

## How to work here

- **Branches.** `main` is what the site publishes. A release's docs are written on a branch of their own; an older
  release stays readable as a version of the site. Nothing is pushed, and nothing is merged into `main`, without the
  owner's word.
- **Commits** stage named files, never `git add -A`.
- **Line ends.** Text is UTF-8. Keep the line ends a file has (`git ls-files --eol`); a new file gets LF.
- **The product is the truth.** A page describes the plugin as it ships, checked against its code; a product defect
  met on the way goes to the owner, not into this repository (`docs/STYLE.md`, "The product as shipped").
- **Reading.** `docs/TERMS.md` and `docs/capture/README.md` are long: grep a heading or a word, read that section.
- **Generated files** are never edited by hand: `docs/IMAGES-TODO.md` and the placeholder cards
  (`docs/tools/placeholder.py`), the MR Network specification under `docs/source/spec/mrn/`
  (`docs/tools/sync_mrn_spec.py`).

## Public: what never goes in

- None of the plugin's source code. A page may quote a UI label, a property name, a console command or a short
  Blueprint / C++ call a user types; nothing more.
- No path or name of a machine, and no private name of a person, a run or a work session -- in a file, a commit
  message or a picture frame (a window title, a log line, a folder in a dialog).
- Scratch files, run outputs and local tools stay outside the repository.

## The agreements every task keeps

Each line is the rule in short; its home holds the detail.

| Agreement | Home |
|---|---|
| **Minimal text.** Laconic, structured, plain words: the least that lets the reader act, a picture before a paragraph | `docs/STYLE.md`, "The one rule", "Plain language", "Budgets" |
| **Show the outcome.** A page that tells the reader to do something shows the state after its steps; a file needs no picture | `docs/STYLE.md`, "Show the outcome" |
| **True pictures.** What the product gives after the page's own steps, repeatable by a reader; nothing dressed by hand, no defect hidden | `docs/IMAGES.md`, "True pictures" |
| **One look.** Plain ground, no grid, gizmo or axis triad, the result view for a result, numbered callouts only where there are things to find | `docs/IMAGES.md`, "Captures from the editor", "Diagrams and model figures" |
| **Pictures by script.** Taken by `docs/capture` wherever a script can; else a placeholder card with a Russian description and a row in `docs/IMAGES-TODO.md`, both by `docs/tools/placeholder.py`; every picture has its entry in its page's shot list | `docs/IMAGES.md`, "Placeholders", "The shot list"; `docs/capture/README.md` |
| **Motion is video.** A looping mp4 with a PNG poster, never a gif on a page | `docs/IMAGES.md`, "Action videos"; `docs/STYLE.md`, "Markup" |
| **Labels as on screen.** A control's label is quoted as its own place on screen shows it | `docs/STYLE.md`, "Plain language"; `docs/TERMS.md`, "Two labels for one thing" |
| **One word for one thing**, never a word of the "Do not write" column | `docs/TERMS.md` |
| **Maps.** The OpenStreetMap street map may show, with the credit caption where its screen hides it; no satellite imagery; the Tile Map Window page names no map service | `docs/IMAGES.md`, "Maps" |
| **Badges.** `{{pro}}` and `{{experimental}}`; what is experimental now: `git grep -l "{{experimental}}" docs/source` | `docs/STYLE.md`, "Markup" |
| **Release notes.** Major / Minor / Fixes per version; a feature the product is presented by is Major | `docs/STYLE.md`, "Release notes" |
| **Structure.** A page's place is a toctree line in `docs/source/index.md`; the left menu stays flat; a moved page keeps a redirect | `docs/STYLE.md`, "Where a page goes" |

## The map

| Doc or tool | Read or run when |
|---|---|
| `docs/STYLE.md` | before writing or editing a page: the reader, plain language, budgets by page kind, markup, where a page goes |
| `docs/TERMS.md` | for every thing a page names (grep it); the UI's label wins |
| `docs/IMAGES.md` | before adding, retaking or reviewing a picture: kinds, files, the look, maps, the shot list |
| `docs/capture/README.md` | before writing a storyboard or running a capture: the runner, scenes, cameras, videos, traps |
| `docs/capture/shots/` | a page's shot list, `<section>/<Page>.json`: one entry a picture |
| `docs/IMAGES-TODO.md` | to see which pictures are still placeholders (generated) |
| `docs/source/index.md` | to place a page in the menu |
| `docs/source/conf.py` | the theme, the badges, the redirects of moved pages, what the site excludes |
| `docs/tools/placeholder.py` | after a shot list changes: cards for missing pictures, `IMAGES-TODO.md`; `--check` in the gate |
| `docs/tools/sync_mrn_spec.py` | when the plugin's MR Network specification changed: refreshes `docs/source/spec/mrn/` (`--plugin <folder>` or `METAROAD_PLUGIN`) |
| `docs/tools/model_figure.py` | to draw a model figure from its `.figure.json` (`docs/capture/model/`) |
| `docs/tools/make_sheet.py` | before a picture review: one HTML sheet of every picture with its state, written to a folder you name |
| `docs/tools/pro_badges.py` | `--check` finds an old text marker of Pro / Experimental that should be a badge |
| `docs/tools/check_docs.py` | after editing this file or a doc of `docs/`: every pointer resolves, the core keeps its budget |

A doc here is not checked against the plugin unless it says so; where a doc and the plugin disagree, the plugin wins and
the doc is fixed in the same change.

## The gate

Before work is handed in:

1. The site builds with no warning. With the packages of `docs/requirements.txt` installed, from the repository's
   top: `python -m sphinx -b html docs/source <out> -q -w <warnings file>`, `<out>` outside the repository; the
   warnings file is empty.
2. `python docs/tools/placeholder.py --check` prints nothing.
3. `python docs/tools/check_docs.py` prints nothing.
4. Every new or changed picture was looked at by someone who did not take it, against its shot entry
   (`docs/IMAGES.md`, "Before pictures are handed in").
