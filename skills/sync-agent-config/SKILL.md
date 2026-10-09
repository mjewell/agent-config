---
name: sync-agent-config
description: Bring a repo's copy of the shared agent rules (the context-packs blocks in its AGENTS.md) up to date with mjewell/agent-config, and choose which shared context doc sets it installs. Use when asked to sync the agent config, update a repo's shared rules, or add or remove shared context docs.
---

# Sync agent config

Done when the target repo's and the workspace's context-packs blocks and synced docs match agent-config's `main`, the target installs the doc sets the user wants, and the user has seen what changed, left uncommitted.

1. Pick the target repo: the one the user names, else the repo this session is working in. Ask when neither settles it. Its root's absolute path is `<repo>` below. agent-config itself is never the target: it syncs with `./sync.py .` in the same commit as each rule change.
2. Find the agent-config checkout, `<agent-config>` below. This skill's folder links into it, and the folder containing it is the workspace, `<workspace>` below:
   ```bash
   git -C <skill-root> rev-parse --show-toplevel
   ```
3. Make sure agent-config is on `main` with no uncommitted changes to the sync itself, since it runs from this checkout:
   ```bash
   git -C <agent-config> branch --show-current
   git -C <agent-config> status --porcelain -- sync.py origins.py
   ```
   Unless that prints `main` and nothing else, stop and show the user. Otherwise pull, and if the pull fails, stop and show the error:
   ```bash
   git -C <agent-config> pull --ff-only
   ```
4. Note what's already changed in the target, so the report can tell the sync's changes apart:
   ```bash
   git -C <repo> status --short -- AGENTS.md CLAUDE.md docs/agents/synced docs/agents/packs
   ```
5. Choose the doc sets only when the user's request adds or removes some, or the repo has no `AGENTS.md` yet. Otherwise skip to step 6 and sync without `--docs`, which keeps the installed sets. To choose, list them:
   ```bash
   <agent-config>/sync.py <repo> --list
   ```
   Each line is `[x] name: when` for an installed optional set, `[ ] name: when` for one that isn't, or `[x] name (required): when` for a set every repo gets, which isn't a choice. Apply the user's requested change to the installed optional sets, or for a new repo show every optional set with its `when` line and ask which it should have.
6. Sync. `--update` moves each pack to its origin's latest commit; without it the sync keeps the commit each pack is pinned to. `--docs` replaces the installed optional sets, so pass every chosen one, installed ones included (`--docs ''` removes them all); required sets are always installed:
   ```bash
   <agent-config>/sync.py <repo> --update --docs typescript
   ```
   When it exits with an error, show the user the message; it says what to fix.
7. Sync the workspace too, so sessions started there get the same rules. It's synced like a repo, but gets no `CLAUDE.md`:
   ```bash
   <agent-config>/sync.py <workspace> --workspace --update
   ```
   When it exits with an error, show the user the message.
8. Report what the repo sync changed, from the same `git status` as step 4: no new changes means the repo was already current. Leave it uncommitted for the user.
