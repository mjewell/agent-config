# agent-config

Shared agent instructions for my repos. `sync.py` copies them into each repo's `AGENTS.md`, so Claude Code (local and cloud), Codex and agy all read the same rules.

## One-time setup

### Laptop

1. Clone this repo to `~/src/agent-config`.
2. Link the shared rules into `~/src`, so sessions started outside a repo get them too:
   ```bash
   ln -sf ~/src/agent-config/shared/instructions.md ~/src/AGENTS.md
   ```
   Synced repos ignore this file: Claude Code reads their `CLAUDE.md` instead, and Codex and agy stop at the repo root.
3. Let Claude Code's auto mode push to your own repos. Add this to `~/.claude/settings.json`, or add the same line under `/permissions` → **Auto mode**:
   ```json
   "autoMode": {
     "environment": [
       "$defaults",
       "Source control: github.com/mjewell and all repos under it (my personal GitHub account)"
     ]
   }
   ```
   Without it, auto mode treats a push as an external write when the session started outside that repo or its remote was added mid-session. Force pushes, secrets and pushes to other people's repos stay blocked either way.
4. Install the mattpocock skills for each agent:
   - **Claude Code**: turn on the `mattpocock-skills` plugin for your claude.ai account. Claude Code syncs it to the terminal.
   - **Codex**: run `npx skills add mattpocock/skills -g` and choose Codex only, since Claude Code already has them. This installs into `~/.agents/skills`, which Codex reads.
   - **agy**: point it at the same folder in `~/.gemini/config/skills.json`:
     ```json
     { "entries": [{ "path": "~/.agents/skills" }] }
     ```
5. Ignore worktree folders in every repo, since the shared rules put worktrees in `.claude/worktrees/`:
   ```bash
   mkdir -p ~/.config/git && echo '.claude/worktrees/' >> ~/.config/git/ignore
   ```

### Cloud environment

Cloud sessions don't load plugins installed on your machine or turned on in a repo's `.claude/settings.json`. The mattpocock skills come in through the cloud environment instead, which is configured on claude.ai, not in repos. Paste `cloud/setup.sh` into the environment's **Setup script** and `cloud/env` into its **Environment variables**. Then start a cloud session and check that its skill list includes `mattpocock-skills`.

## Set up a repo

- **No `AGENTS.md` or `CLAUDE.md`**: run `./sync.py ~/src/<repo>`. It creates `AGENTS.md` holding the shared block, and `CLAUDE.md` as a symlink to it.
- **Has a `CLAUDE.md`**: run `git mv CLAUDE.md AGENTS.md`, reword anything that addresses Claude Code alone, and commit that on its own so the rename reviews as a move. Then follow the next step.
- **Has an `AGENTS.md`**: run `./sync.py ~/src/<repo>`. It stops and prints two marker lines. Paste them where the shared rules belong, after the intro and before the project-specific sections, and run it again.

Commit the result in the repo and open a PR. Keep each repo's `AGENTS.md` under 24 KB: agy cuts off the rest of a longer file, and the shared block takes about 9.5 KB of that.

## Change the shared rules

Edit `shared/instructions.md`, commit and push it, then run `./sync.py` on each repo and commit there. Repo-specific rules go in the repo's `AGENTS.md`, outside the block.

The sync stops without changing anything when the block was edited in the repo or `CLAUDE.md` isn't that symlink, and the error says what to do. It doesn't run git.

## Tests

```bash
python3 tests/test_sync.py
```
