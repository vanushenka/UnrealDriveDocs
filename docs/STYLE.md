# Writing the MetaRoad user docs

For everyone who writes or edits a page under `docs/source/`. Not published. Pictures: `IMAGES.md`. Words: `TERMS.md`.

## The reader

A level designer or technical artist who knows Unreal and has never seen MetaRoad's code. They came to do one thing.

## The one rule

**Write the least that lets the reader act, and show before you tell.** A picture, then a table, then a sentence.
A page that explains everything is a page nobody reads.

## Show the outcome

A page that tells the reader to do something shows what comes out: a picture or a video of the state after its
steps, not only the window or the first move. Where the outcome is a file, no picture is needed.

## The product as shipped

- A page describes the plugin as it ships. Every UI label, menu path, default, key and statement of what happens is
  checked against the plugin's code; where an outline or an older page disagrees, the code wins. What could not be
  checked is not written.
- No promises about future versions.
- A product defect met while documenting goes to the owner. It is not written into a page or any file of this
  repository; the page shows the product as it is.
- Editing a page: fix what is wrong, add what a user needs, take out what is gone. A sentence that is already plain
  and true stays as it is.

## Plain language

| Do | Not |
|---|---|
| One idea a sentence, 20 words at most | A sentence with three clauses and a parenthesis |
| "You", present tense, active voice: "Click **Junction**." | "The Junction tile should then be clicked by the user." |
| Start a step with its verb | "In order to add a lane, you will first need to…" |
| What the reader sees and does: "The junction is rebuilt at once." | How the code does it: "The record's pairs are written again." |
| The word on the screen, in bold, spelled as the place you describe shows it (two labels for one setting: `TERMS.md`) | A synonym, or the code's name |
| One word for one thing, every time (`TERMS.md`) | "junction" here, "intersection" there |
| A number with its unit; defaults in a table | "a reasonable value" |
| One warning for one real trap, where the reader meets it | The same caveat on three pages; limits nobody can hit |

- No class or function names in running text. A concept page may give a class once, in parentheses; the Runtime & API
  pages use them freely.
- No history: "since 4.0", "no longer", "used to" belong only in What's New, Upgrading and the Release Notes.
- No filler: "simply", "just", "note that", "please", "in order to", "it is important to".
- American spelling in prose, as the editor's own labels: color, center, gray. A label keeps the spelling its screen
  shows, whatever it is.
- One fact lives on one page. Another page that needs it says it in one line and links there.
- Do not explain why an algorithm works or what was tried. Say what to set, which option to pick, what breaks.

## Budgets

| Page kind | Words | Shape |
|---|---|---|
| Concept | up to 900 | what it is in two sentences → a figure → its parts, each with a figure → how you make and edit it (links) |
| Tool | 400-800 | where it is → what it makes (a video) → the steps, seven at most → the options (table) → traps |
| Mode | 400-800 | where it is → what you see (an annotated screenshot) → "you want / you do" (table) → the panel (table) → keys (table) |
| Attribute, profile | 150-250 | what it does, one sentence and a picture → the properties (table) → one trap |
| Quick start | a screen a step | numbered steps: one action, one video or screenshot; the result at the end |
| Reference, API | as needed | tables |

Over budget means cut, not split: move detail into a table or drop it.

## Markup

- **Titles:** Title Case for the page title, sentence case below it.
- **Where it is,** first thing on a tool or mode page, as a `{note}`: the palette, the tile, the edition.
- **UI labels** bold, exactly as on screen. A path through the UI: **Edit → Junction**.
- **Keys** with the `kbd` role: {kbd}`Space`, {kbd}`Ctrl+Z`. Mouse: "click", "right-click", "drag".
- **Labels** of the screen -- a tile, a button, a menu entry, an option or property as its panel shows it -- in **bold**,
  in running text and in tables alike.
- **Identifiers** a reader types or reads in code -- console commands, file names, values to type, Blueprint and C++
  names on the Runtime & API pages -- as `code`.
- **Editions:** the Pro badge, typed `{{pro}}`, after the feature's name, once per page section; `{{experimental}}`
  beside it where the feature is experimental. No badge means Free and Pro.
- **Options** as a table: `Option | Default | What it does`. One line a row.
- **Pictures:** `{figure}` with a caption when the picture needs words, a plain image otherwise. The alt text says what
  the picture shows, never "screenshot". A video with the `video` directive and its four options:

  ````
  ```{video} /img/junctions/connect-drag-t.mp4
  :autoplay:
  :loop:
  :muted:
  :playsinline:
  ```
  ````
- **Admonitions:** `{important}` for loss of data or a step that cannot be undone; `{tip}` rarely; two a page at most.
- **Links** root-relative with the extension: `/concepts/Junctions.md#seams`. "See also" at the end: five links at most.

## Where a page goes

- A new page is a file in the folder of its kind under `docs/source/` and a line in one toctree of
  `docs/source/index.md`. The toctree's caption is the menu section it shows under; the folder does not decide that.
- The left menu stays flat: every page is a line of the index's toctrees, under its section's caption, never under
  another page. The MR Network specification is the one section with pages of its own.
- A page that moves or is renamed keeps its old address working: a line in `redirects` of `docs/source/conf.py`.
- The MR Network specification, `docs/source/spec/mrn/`, is a copy of the plugin's own specification made by
  `docs/tools/sync_mrn_spec.py --plugin <folder>` or `METAROAD_PLUGIN` (`--check` says whether the copy is stale). It is never edited by hand: a change goes
  into the plugin's specification, then the tool runs.
- `docs/source/FAB_STORE_PAGE.md` is the text of the store page, kept here and excluded from the site.

## Release notes

`docs/source/reference/ReleaseNotes.md`: a heading a version, and under it **Major**, **Minor** and **Fixes**. A
feature the product is presented by -- a new format, an importer, a tool -- is Major (the MR Network format is one).

## Before a page is handed in

1. Every UI label, menu path, default and key was checked against the plugin's code as it is now. The list of what was
   checked, with file and line, goes into the hand-in note, not into the page.
2. The word count is within the budget.
3. Every picture line is there, with its spec (`IMAGES.md`); nothing is left as a TODO.
4. No word from the "Do not write" column of `TERMS.md`.
5. The gate of `AGENTS.md` passes: the site builds with no warning.
