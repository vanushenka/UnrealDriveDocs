# AI Agents over MCP {{pro}}

An AI agent (Claude Code, Cursor, VS Code, Codex …) builds and checks the road network of the open level for you, through
the same operations the editor's tools use: you ask in words, the roads appear in the viewport, and every change is one
Ctrl+Z.

<!-- ![Claude Code beside the editor: asked to add a T junction to the selected road, its tool calls listed, the new junction selected and framed in the viewport](/img/mcp-agent-beside-editor.png) -->

## Start the server

Pro turns on Epic's **Python Editor Script Plugin** by itself; the server runs in the editor's own Python. Type in the
console:

```
meta.road.mcp.Start
```

The Output Log answers `MRMCP server on http://127.0.0.1:8010/mcp, … tools`. `meta.road.mcp.Stop` stops it,
`meta.road.mcp.Status` says where it listens.

<!-- ![Editor Preferences, Plugins, MetaRoad MCP: Auto Start off, Port 8010, Register Tools in Epic's Toolset Registry off](/img/mcp-settings.png) -->

**Editor Preferences → Plugins → MetaRoad MCP** — your own settings, not saved with the project:

| Setting | Default | |
|---|---|---|
| **Auto Start** | off | start the server with the editor (never in `-game`, a commandlet or a test run) |
| **Port** | 8010 | `meta.road.mcp.Start Port=<n>` overrides it once |
| **Register Tools in Epic's Toolset Registry** | off | offer MetaRoad's tools to Epic's **Unreal MCP** too (UE 5.8) |

## Connect your client

Type `meta.road.mcp.Config <client>`: the Output Log prints the client's settings and where they go, and copies them to
the clipboard.

| Client | `<client>` | Paste into |
|---|---|---|
| Claude Code | `ClaudeCode` | `.mcp.json` in the folder you run `claude` in — or run `claude mcp add --transport http metaroad http://127.0.0.1:8010/mcp` |
| Cursor | `Cursor` | `.cursor/mcp.json` in the project (`~/.cursor/mcp.json` for every project) |
| VS Code | `VSCode` | `.vscode/mcp.json` in the workspace |
| Codex | `Codex` | `~/.codex/config.toml` |

For Claude Code it is:

```json
{
  "mcpServers": {
    "metaroad": { "type": "http", "url": "http://127.0.0.1:8010/mcp" }
  }
}
```

The client then lists the server as `metaroad`. Start the editor's server before the client, or reconnect the client after
(Claude Code: `/mcp`).

## "This road"

<!-- ![The Spline sub-mode's context menu, Utils, Copy Address at its end](/img/mcp-copy-address.png) -->

Select a road, a lane, a junction in the viewport and say *this road*:

- **Claude Code:** `meta.road.mcp.Config ClaudeCodeHook` prints a hook for `.claude/settings.json`; with every prompt Claude
  Code then asks the server for your selection:

  ```json
  {
    "hooks": {
      "UserPromptSubmit": [
        { "hooks": [ { "type": "mcp_tool", "server": "metaroad", "tool": "selection", "timeout": 5,
                       "input": { "beside_prompt": true } } ] }
      ]
    }
  }
  ```
- **Any client:** **Copy Address** — the last entry of **Utils** in the Spline, Section, Width, Attribute, Offset and
  Junction menus — copies the selection as an address (`r:3fa2c1d0/1/R2`) to paste into the chat.

The agent shows you its result by selecting and framing it.

## What the agent can do

- **Edit** — roads and their lanes, widths, offsets and attributes at a station, junctions, crossings, a road's end landed on
  another, filled loops, mark splines; then rebuild the changed actors' meshes.
- **Check** — the roads, junctions and movements, and the validator's verdict with the place of every defect.
- **Read and write MR Network** (`.mrn`), **look** — top-view pictures (`meta.road.Eyes.py install` once per project,
  online) — and **import OpenStreetMap**.

In a World Partition level the agent sees only the loaded cells: load the area it works on.

## Safety

- The server listens on this machine only (`127.0.0.1`) and refuses a web page of another site. It has no password: any
  program on this computer can call it.
- Every edit is **one undo step**. The agent's own `undo` takes back only the agent's steps, never yours.
- An edit is refused while the editor plays the level (Play In Editor); while a dialog is open or a slow task runs, a call
  waits for it.
- The agent reads files only inside the project, the plugin's folder and `<Project>/Saved/MetaRoad/MCP/`, where its pictures
  and long answers go.
- **An OpenStreetMap import of an area with no file goes to the internet** (the public Overpass server), on the agent's word.
- No MetaRoad tool runs arbitrary code. Epic's **Unreal MCP** with **All Toolsets** on lets a client run any Python in the
  editor; MetaRoad's tools appear there only with **Register Tools in Epic's Toolset Registry** on.
- Save the level before a long session.

## When it says no

| The editor or the agent says | Do |
|---|---|
| `port 8010 is in use (another editor?)` | `meta.road.mcp.Start Port=8011`, then `meta.road.mcp.Config <client>` again |
| `the editor's Python is not available` | turn on **Python Editor Script Plugin** (Edit → Plugins) and restart; do not start the editor with `-DisablePython` |
| the client: *failed to connect* · `no session … initialize again` | start the server (`meta.road.mcp.Status`), then reconnect the client |
| `stop Play In Editor first` | stop playing, ask again |
| `the next undo step "…" is a person's` | your step is on top of the agent's: Ctrl+Z it yourself, or leave both |
| `… job j7` | a call past 20 seconds; the agent asks until it ends. In the background the editor is slow: keep it in front, or turn off **Use Less CPU when in Background** (Editor Preferences → General → Performance) |
| roads look unchanged after an edit | ask the agent to rebuild, or press **Rebuild** on the viewport's [out-of-date notice](/concepts/RoadSnapshot.md#keeping-it-up-to-date) |
