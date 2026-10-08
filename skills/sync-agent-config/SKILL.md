---
name: sync-agent-config
description: Bring a repo's copy of the shared agent rules (the agent-config block in its AGENTS.md) up to date with mjewell/agent-config, and choose which shared context doc sets it installs. Use when asked to sync the agent config, update a repo's shared rules, or add or remove shared context docs.
---

# Sync agent config

1. Pick the target repo: the one the user names, else the repo this session is working in. Ask when neither settles it.
2. Pull the shared rules:
   ```bash
   git -C ~/src/agent-config pull --ff-only
   ```
   If the pull fails, stop and show the user the error.
3. From the target repo's root, list the doc sets:
   ```bash
   ~/src/agent-config/sync.py . --list
   ```
   Each line is `[x] name: when` for an installed set, `[ ] name: when` for one that isn't. No output means agent-config has none: skip to step 5 and run the sync without `--docs`.
4. Choose the sets. When the user's request already says which to add or remove, apply that to the installed ones. Otherwise show the user every set with its `when` line, mark the installed ones, and ask which the repo should have; keeping the installed ones unchanged is the default answer.
5. Sync, passing every chosen set, installed ones included, since `--docs` replaces the installed list (`--docs ''` removes them all):
   ```bash
   ~/src/agent-config/sync.py . --docs typescript,skills
   ```
   When it exits with an error, show the user the message; it says what to fix.
6. Report the result from `git status --short -- AGENTS.md CLAUDE.md docs/agents/synced`: no output means the repo was already current. Leave the change uncommitted for the user.
