@AGENTS.md

## Claude Code only

- `.claude/agent-docs.json` lets the `agent-docs` plugin's hook run `docs/tools/check_docs.py` after an edit of a doc it
  watches; the faults the edit added show beside the edit's result. Fix those of the edited file in the same change.
