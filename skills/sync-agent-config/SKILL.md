---
name: sync-agent-config
description: Bring a repo's copy of the shared agent rules (the context-packs blocks in its AGENTS.md) up to date with mjewell/agent-config, and choose which shared context doc sets it installs. Use when asked to sync the agent config, update a repo's shared rules, or add or remove shared context docs.
---

# Sync agent config

Done when the target repo's and the workspace's context-packs blocks and synced docs match agent-config's `main`, the target installs the doc sets the user wants, and the user has seen what changed, left uncommitted.

1. Pick the target repo: the one the user names, else the repo this session is working in. Ask when neither settles it. Its root's absolute path is `<repo>` below. agent-config itself is never the target: it syncs with `./context-packs .` in the same commit as each rule change.
2. Find the agent-config checkout, `<agent-config>` below. This skill's folder links into it, and the folder containing it is the workspace, `<workspace>` below:
   ```bash
   git -C <skill-root> rev-parse --show-toplevel
   ```
3. Make sure agent-config is on `main` with no uncommitted change to `context-packs`, the script that pins the sync's version, since it runs from this checkout:
   ```bash
   git -C <agent-config> branch --show-current
   git -C <agent-config> status --porcelain -- context-packs
   ```
   Unless that prints `main` and nothing else, stop and show the user. Otherwise pull, and if the pull fails, stop and show the error:
   ```bash
   git -C <agent-config> pull --ff-only
   ```
4. Note what's already changed in the target, so the report can tell the sync's changes apart:
   ```bash
   git -C <repo> status --short -- AGENTS.md CLAUDE.md docs/agents/synced docs/agents/packs
   ```
5. Update the repo's packs to their latest versions, which also creates `AGENTS.md` and `CLAUDE.md` if they're missing:
   ```bash
   <agent-config>/context-packs <repo> update
   ```
   When it exits with an error, show the user the message; it says what to fix. Then list the packs and their doc sets:
   ```bash
   <agent-config>/context-packs <repo> list
   ```
   Each pack's line is `name  origin  path @ ref`, followed by its doc sets: `[x] set: when` for an installed optional set, `[ ] set: when` for one that isn't, or `[x] set (required): when` for one every repo gets, which isn't a choice.
6. If there's no `agent-config` pack, add it, then list again:
   ```bash
   <agent-config>/context-packs <repo> add agent-config https://github.com/mjewell/agent-config.git --path context
   ```
   Then show the user every optional set with its `when` line and ask which the repo should have. Otherwise change doc sets only when the user's request adds or removes some. To change them, pass every chosen optional set, installed ones included (`''` removes them all); required sets are always installed:
   ```bash
   <agent-config>/context-packs <repo> docs agent-config typescript
   ```
7. Update the workspace too, so sessions started there get the same rules. It's synced like a repo, but gets no `CLAUDE.md`:
   ```bash
   <agent-config>/context-packs <workspace> --workspace update
   ```
   When it exits with an error, show the user the message.
8. Report what the repo sync changed, from the same `git status` as step 4: no new changes means the repo was already current. Leave it uncommitted for the user.
