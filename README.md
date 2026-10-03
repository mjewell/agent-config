# agent-config

Shared agent instructions for my repos. `sync.py` copies them into each repo's `AGENTS.md`, so Claude Code (local and cloud), Codex and agy all read the same rules.

## One-time setup

### Laptop

1. Clone this repo to `~/src/agent-config`.
2. Link these files from the repo into place. `ln -sf` replaces whatever is already there:
   ```bash
   cd ~/src/agent-config
   mkdir -p ~/.config/git ~/.gemini/config
   ln -sf "$PWD/shared/instructions.md" ~/src/AGENTS.md
   ln -sf "$PWD/laptop/claude-settings.json" ~/.claude/settings.json
   ln -sf "$PWD/laptop/gitignore" ~/.config/git/ignore
   ln -sf "$PWD/laptop/agy-skills.json" ~/.gemini/config/skills.json
   ```
   - `~/src/AGENTS.md` gives sessions started outside a repo the shared rules. Synced repos ignore it: Claude Code reads their `CLAUDE.md` instead, and Codex and agy stop at the repo root.
   - `claude-settings.json` is your Claude Code user settings. Claude Code writes through the link (`/config`, `/permissions`, plugin commands), so its changes show up in this repo's `git status`. Read those diffs before committing: Claude Code records permission rules there, and anything you put in `env` would go into git too. Its `autoMode` entry trusts github.com/mjewell, so auto mode doesn't block pushes and draft PRs to your own repos as external writes. Force pushes, secrets and other people's repos stay blocked.
   - `gitignore` ignores `.claude/worktrees/` in every repo, which is where the shared rules put worktrees.
   - `agy-skills.json` points agy at `~/.agents/skills`, where Codex's skills are installed.
3. Install the mattpocock skills for each agent:
   - **Claude Code**: turn on the `mattpocock-skills` plugin for your claude.ai account. Claude Code syncs it to the terminal.
   - **Codex and agy**: run `npx skills add mattpocock/skills -g` and choose Codex only, since Claude Code already has them. This installs into `~/.agents/skills`, which Codex reads and `agy-skills.json` points agy at.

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
