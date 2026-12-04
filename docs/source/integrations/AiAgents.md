# AI Agents over MCP {{pro}}

```{note}
A server inside the editor gives an AI agent (Claude Code, Cursor, VS Code, Codex) MetaRoad's tools over the
[Model Context Protocol](https://modelcontextprotocol.io). It is started from the console. Pro only.
```

The agent edits the open level through the same operations the editor's tools use. Each edit is one undo step.

## Start the server

Pro turns on Epic's **Python Editor Script Plugin**; the server runs in the editor's Python. In the console type:

```
meta.road.mcp.Start
```

The Output Log answers `MRMCP server on http://127.0.0.1:8010/mcp, N tools`. `meta.road.mcp.Stop` stops it;
`meta.road.mcp.Status` says where it listens.

![Editor Preferences, Plugins, MetaRoad MCP: Auto Start off, Port 8010, Register Tools in Epic's Toolset Registry off](/img/integrations/ai-agents-settings.png)

**Editor Preferences → Plugins → MetaRoad MCP**, your own settings, not saved with the project:

| Option | Default | What it does |
|---|---|---|
| **Auto Start** | off | Start the server with the editor. Never in `-game`, a commandlet or a test run |
| **Port** | 8010 | `meta.road.mcp.Start Port=<n>` overrides it once |
| **Register Tools in Epic's Toolset Registry** | off | Offer MetaRoad's tools to Epic's **Unreal MCP** too (UE 5.8) |

## Connect your client

Type `meta.road.mcp.Config <client>`. The Output Log prints the client's settings and where they go, and copies them to
the clipboard.

| Client | `<client>` | Paste into |
|---|---|---|
| Claude Code | `ClaudeCode` | `.mcp.json` in the folder you run `claude` in, or run `claude mcp add --transport http metaroad http://127.0.0.1:8010/mcp` |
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

The client lists the server as `metaroad`. Start the editor's server first, or reconnect the client after it (Claude
Code: `/mcp`).

## "This road"

Select a road, a lane or a junction and say *this road*:

- **Claude Code:** `meta.road.mcp.Config ClaudeCodeHook` prints a hook for `.claude/settings.json`. Claude Code then
  sends your selection with every prompt.
- **Any client:** right-click and choose **Utils → Copy Address**. It copies the selection as an address, such as
  `r:3fa2c1d0/1/R2`, to paste into the chat.

![The right-click menu of a selected road, Utils section, with Copy Address highlighted](/img/integrations/ai-agents-copy-address.png)

The agent shows you a result by selecting it and framing it in the viewport.

## The tools

| Group | Tools | For |
|---|---|---|
| Edit | Tools made from the nodes of the [Network library](/runtime/NetworkBlueprint.md) and the **Detail Splines** library | Roads, lanes, widths, offsets, attributes, junctions, Mark splines |
| Read | `list_roads`, `list_junctions`, `movements_of`, `validate`, `zone_types` | The roads, the junctions and their movements, the validator's verdict |
| Session | `add_actor`, `rebuild_actors`, `selection`, `focus`, `undo`, `redo`, `batch` | A new MetaRoad actor, rebuilding meshes, your selection, undo of the agent's own steps |
| Eyes | `view`, `at`, `show`, `strip` | [Pictures of the network](/integrations/Eyes.md) and what stands at a point |
| Files | `mrn_read`, `mrn_write`, `osm_import`, `job` | [MR Network](/io/MRN.md) files, an [OpenStreetMap](/integrations/OpenStreetMap.md) import, calls longer than 20 seconds |
| Skills | `skill` | Read a skill below |

The server also gives the agent skills, documents on building road networks, shipped with Pro:

| Skill | What it covers |
|---|---|
| `NetworkCraft`, `NetworkCraft-Details` | What a network is made of; which tool or gesture makes which junction |
| `NetworkCases` | Typical and unusual junctions: how each is built and checked |
| `NetworkDraft` | Writing new roads as a draft MR Network file |
| `NetworkEyes`, `NetworkEyes-Details`, `metaroad-eyes/SKILL` | Judging a network from the eyes' pictures; the eyes' commands |
| `OsmImport`, `OsmCases` | The OpenStreetMap import, and what it makes of each situation a map holds |
| `OpenDriveImport` | OpenDRIVE import and export |
| `Tools` | Each tool's full description and refusals |

In a World Partition level the agent sees only the loaded cells: load the area it works on.

## Safety

- The server listens on this computer only (`127.0.0.1`) and refuses web pages of other sites. It has no password: any
  program on this computer can call it.
- The agent's `undo` takes back only the agent's steps, never yours.
- An edit is refused while the level plays in the editor. While a dialog is open or a slow task runs, a call waits.
- The agent reads files only inside the project, the plugin's folder and `<Project>/Saved/MetaRoad/MCP/`, where its
  pictures and long answers go.
- **An OpenStreetMap import with no file goes to the internet** (the public Overpass server).
- No MetaRoad tool runs arbitrary code. Epic's **Unreal MCP** with all its toolsets on lets a client run any Python in
  the editor.
- Save the level before a long session.

## When it says no

| The editor or the agent says | Do |
|---|---|
| `port 8010 is in use (another editor?)` | `meta.road.mcp.Start Port=8011`, then `meta.road.mcp.Config <client>` again |
| `the editor's Python is not available` | Turn on **Python Editor Script Plugin** (**Edit → Plugins**) and restart; do not start the editor with `-DisablePython` |
| The client: *failed to connect*; `no session … initialize again` | Start the server (`meta.road.mcp.Status`), then reconnect the client |
| `stop Play In Editor first` | Stop playing, ask again |
| `the next undo step "…"` is yours | Your step is on top of the agent's: press {kbd}`Ctrl+Z` yourself, or leave both |
| `job j7` | A call past 20 seconds; the agent asks until it ends. In the background the editor is slow: keep it in front, or turn off **Use Less CPU when in Background** (**Editor Preferences → General → Performance**) |
| Roads look unchanged after an edit | Ask the agent to rebuild, or press **Rebuild** on the viewport's [out-of-date notice](/concepts/RoadSnapshot.md#keeping-it-up-to-date) |

## See also

- [Eyes](/integrations/Eyes.md): pictures of the network an agent reads.
- [MR Network](/io/MRN.md): the file the agent reads and writes.
- [The Network Blueprint Library](/runtime/NetworkBlueprint.md): the operations behind the edit tools.
