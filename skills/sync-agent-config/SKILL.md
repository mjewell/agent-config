---
name: sync-agent-config
description: Bring a repo's copy of the shared agent rules (the agent-config block in its AGENTS.md) up to date with mjewell/agent-config. Use when asked to sync the agent config or update a repo's shared rules.
---

# Sync agent config

1. Pick the target repo: the one the user names, else the repo this session is working in. Ask when neither settles it.
2. Pull the shared rules:
   ```bash
   git -C ~/src/agent-config pull --ff-only
   ```
   If the pull fails, stop and show the user the error.
3. Sync, from the target repo's root:
   ```bash
   ~/src/agent-config/sync.py .
   ```
   When it exits with an error, show the user the message; it says what to fix.
4. Report the result from `git diff --stat -- AGENTS.md CLAUDE.md`: no diff means the repo was already current. Leave the change uncommitted for the user.
