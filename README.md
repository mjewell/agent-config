# agent-config

Shared agent instructions for my repos. `sync.py` copies them into each repo's `AGENTS.md`, so Claude Code (local and cloud), Codex and agy all read the same rules.

## How it fits together

Every repo lives under `~/src`, and I usually start agent sessions in `~/src` itself rather than inside a repo, so session history stays in one place and a session can work across repos. Each kind of session gets the rules from here:

| Session | Where its rules come from |
|---|---|
| Started in `~/src` | `~/src/AGENTS.md`, a link to `shared/instructions.md`. In Claude Code, also each repo's `AGENTS.md` once the session opens a file in that repo |
| Started inside a repo | The repo's `AGENTS.md` only |
| Cloud session, or anyone who clones a repo | The repo's `AGENTS.md` only |

Why it's set up this way:

- **Each repo carries its own copy.** Cloud sessions see only what's committed to the repo: not `~/src`, not `~/.claude`, and not plugins from your machine. So the rules are copied into every repo instead of kept in one place.
- **The copy sits inline in `AGENTS.md`.** Codex and agy read `AGENTS.md`, and Codex can't include another file, so the rules are pasted in, not linked. `CLAUDE.md` is a symlink to `AGENTS.md`, so Claude Code reads the same file and Claude-only rules can't drift from what the other agents read.
- **`~/src` gets a full copy too.** A `~/src` session needs the rules on how we work, and on git and PRs, before Claude opens any repo file. Claude Code loads a repo's rules only once it opens a file in that repo; git and `gh` commands don't trigger it.
- **`~/src` sessions load the rules twice, on purpose.** Once a `~/src` session opens a file in a synced repo, that repo's copy loads on top of the `~/src` copy, costing about 2.5K tokens per repo. That's accepted because `shared/instructions.md` is kept small and the alternatives cost more:
  - Splitting the rules between `~/src` and the repos means deciding where every rule goes, and anything left out of the repos disappears from cloud sessions.
  - User-level instruction files for each agent would load twice in every local session, not only `~/src` ones.
- **Sessions started inside a repo load only the repo's copy.** The repo's `CLAUDE.md` makes Claude Code skip every `AGENTS.md`, including the one in `~/src`, and Codex and agy stop at the repo root. That relies on the `CLAUDE.md` link and on Codex not reading above the repo root. If either changes, these sessions load the rules twice as well. The cost is the same as above, and nothing breaks.

## One-time setup

### Laptop

1. Clone this repo to `~/src/agent-config`.
2. Link these files from the repo into place. `ln -sf` replaces whatever is already there:
   ```bash
   cd ~/src/agent-config
   mkdir -p ~/.config/git ~/.gemini/config
   ln -sf "$PWD/shared/instructions.md" ~/src/AGENTS.md
   ln -sf "$PWD/laptop/claude/settings.json" ~/.claude/settings.json
   ln -sf "$PWD/laptop/git/config" ~/.config/git/config
   ln -sf "$PWD/laptop/git/ignore" ~/.config/git/ignore
   ln -sf "$PWD/laptop/agy/skills.json" ~/.gemini/config/skills.json
   ln -sf "$PWD/laptop/vscode/settings.json" ~/Library/Application\ Support/Code/User/settings.json
   ln -sf "$PWD/laptop/vscode/keybindings.json" ~/Library/Application\ Support/Code/User/keybindings.json
   mkdir -p ~/.agents/skills ~/.claude/skills
   ln -sfn "$PWD/skills/sync-agent-config" ~/.agents/skills/sync-agent-config
   ln -sfn ../../.agents/skills/sync-agent-config ~/.claude/skills/sync-agent-config
   ```
   - `~/src/AGENTS.md` gives sessions started in `~/src` the shared rules; see [How it fits together](#how-it-fits-together). Never add a `CLAUDE.md` to `~/src` or run `sync.py` on it, because Claude Code would then load the `~/src` copy inside every repo too.
   - `claude/settings.json` is your Claude Code user settings. Claude Code writes through the link (`/config`, `/permissions`, plugin commands), so its changes show up in this repo's `git status`. Read those diffs before committing: Claude Code records permission rules there, and anything you put in `env` would go into git too. Its `autoMode` entry trusts github.com/mjewell, so auto mode doesn't block pushes and draft PRs to your own repos as external writes. Force pushes, secrets and other people's repos stay blocked.
   - `git/config` sets your commit name and email. The email must be one GitHub has verified for your account: without it, git makes one up from the laptop's hostname, and Vercel won't deploy commits GitHub can't match to an account.
   - `git/ignore` ignores `.claude/worktrees/` in every repo, which is where the shared rules put worktrees.
   - `agy/skills.json` points agy at `~/.agents/skills`, where Codex's skills are installed. The path is absolute because agy rejects `~` paths, despite its docs, so change it if your home directory differs.
   - `vscode/settings.json` and `vscode/keybindings.json` are your VS Code user settings and keybindings. Open VS Code once first so its `User` folder exists. VS Code writes through the links, so changes from its Settings and Keyboard Shortcuts editors show up in `git status`. Leave VS Code Settings Sync off: it would compete with this repo over the same files.
   - `sync-agent-config` is the skill that brings a repo's copy of the shared rules up to date; see [Change the shared rules](#change-the-shared-rules). Codex and agy read it from `~/.agents/skills`, and Claude Code from `~/.claude/skills`, which links to that. `-n` makes a rerun replace the link instead of nesting a new one inside the linked folder.
3. Install the mattpocock skills for each agent:
   - **Claude Code**: turn on the `mattpocock-skills` plugin for your claude.ai account. Claude Code syncs it to the terminal.
   - **Codex and agy**: run `npx skills add mattpocock/skills -g` and choose Codex only, since Claude Code already has them. This installs into `~/.agents/skills`, which Codex reads and `agy/skills.json` points agy at.

### Cloud environment

Cloud sessions don't load plugins installed on your machine or turned on in a repo's `.claude/settings.json`. The mattpocock skills come in through the cloud environment instead, which is configured on claude.ai, not in repos. Paste `cloud/setup.sh` into the environment's **Setup script** and `cloud/env` into its **Environment variables**. Then start a cloud session and check that its skill list includes `mattpocock-skills`.

## Set up a repo

- **No `AGENTS.md` or `CLAUDE.md`**: run `./sync.py ~/src/<repo>`. It creates `AGENTS.md` holding the shared block, and `CLAUDE.md` as a symlink to it.
- **Has a `CLAUDE.md`**: run `git mv CLAUDE.md AGENTS.md`, reword anything that addresses Claude Code alone, and commit that on its own so the rename reviews as a move. Then follow the next step.
- **Has an `AGENTS.md`**: run `./sync.py ~/src/<repo>`. It stops and prints two marker lines. Paste them where the shared rules belong, after the intro and before the project-specific sections, and run it again.

Commit the result in the repo and open a PR. Keep each repo's `AGENTS.md` under 24 KB: agy cuts off the rest of a longer file, and the shared block takes about 11 KB of that.

## Change the shared rules

Edit `shared/instructions.md` here, then commit and push it. Repo-specific rules go in the repo's `AGENTS.md`, outside the block.

Repos pull changes; this repo never pushes them out. When you next work in a repo, bring its copy up to date with `/sync-agent-config` (or ask the agent to sync the agent config) and commit the result with that work. The skill pulls this repo and runs `sync.py` on the repo; it doesn't commit.

A repo nobody works in keeps the rules it last synced, which is fine. Syncing happens on the laptop: cloud sessions can't reach this repo.

The sync stops without changing anything when the block or a synced doc was edited in the repo, or `CLAUDE.md` isn't that symlink, and the error says what to do. It doesn't run git.

## Context doc sets

A doc set is a folder of context docs that repos can choose to install, such as standards for writing TypeScript. Each lives in `context/<name>/`, and its `index.md` is the entry point. That file starts with front matter saying when an agent should read it:

```markdown
---
when: Editing `**/*.ts`
---
```

The set's other files are for the entry point to link to, like any index doc (see Context Docs in `shared/instructions.md`).

`/sync-agent-config` asks which sets a repo wants, with the installed ones already chosen. Under the hood, `./sync.py <repo> --list` shows the sets and marks the installed ones, and `./sync.py <repo> --docs a,b` installs exactly `a` and `b`, removing any others. A plain `./sync.py <repo>` keeps what's installed and updates it. Installed sets are copied to the repo's `docs/agents/synced/`, and each gets a row in a Synced context table at the end of the block.

## Tests

```bash
python3 tests/test_sync.py
```
