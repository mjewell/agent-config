# agent-config

Shared agent instructions for my repos. `sync.py` copies them into each repo's `AGENTS.md`, so Claude Code (local and cloud), Codex and agy all read the same rules.

## Sync a repo

```bash
./sync.py ~/src/<repo>
```

- Edit the shared rules in `shared/instructions.md`, then sync each repo. Repo-specific rules go outside the synced block.
- A repo with no `AGENTS.md` or `CLAUDE.md` gets both: `AGENTS.md` holding the block, and `CLAUDE.md` as a symlink to it.
- The sync stops without changing anything when the block was edited in the repo, when `AGENTS.md` has no block, or when `CLAUDE.md` isn't that symlink. The error says what to do.
- It doesn't run git: review the diff in the repo and commit it there.

## Cloud environment

Cloud sessions don't load plugins installed on your machine or turned on in a repo's `.claude/settings.json`. The mattpocock skills come in through the cloud environment instead, which is configured on claude.ai, not in repos. Paste `cloud/setup.sh` into the environment's **Setup script** and `cloud/env` into its **Environment variables**.

## Tests

```bash
python3 tests/test_sync.py
```
