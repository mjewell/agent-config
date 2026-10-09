# agent-config

Shared agent instructions for my repos. `sync.py` copies them into each repo's `AGENTS.md`, so Claude Code (local and cloud), Codex and agy all read the same rules.

## How it fits together

Every repo lives in one folder, the workspace (`~/src` in the commands below), and I usually start agent sessions in the workspace itself, so session history stays in one place and a session can work across repos. Each kind of session gets the rules from here:

| Session | Where its rules come from |
|---|---|
| Started in the workspace | The workspace's `AGENTS.md`, a link to `context/agents.md`, and its `docs/agents/synced`, a link to `context/`, so both are always current and never synced. Also each repo's `AGENTS.md` before working in that repo: Claude Code loads it on opening a file there, and the shared rules tell other agents to read it |
| Started inside a repo | The repo's `AGENTS.md` only |
| Cloud session, or anyone who clones a repo | The repo's `AGENTS.md` only |

- **Each repo carries its own copy**, because cloud sessions see only what's committed to the repo: not the workspace, not `~/.claude`, and not plugins from your machine.
- **The copy sits inline in `AGENTS.md`**, because Codex and agy read `AGENTS.md` and Codex can't include another file. `CLAUDE.md` is a symlink to `AGENTS.md`, so Claude Code reads the same file.

[docs/design.md](docs/design.md) explains why the workspace gets a copy too, and why workspace sessions load the rules twice on purpose.

## One-time setup

### Laptop

1. Clone this repo into the workspace, and open VS Code once so its `User` folder exists.
2. Link these files from the repo into place. `ln -sf` replaces whatever is already there, and `-n` makes a rerun replace a folder link instead of nesting a new one inside it:
   ```bash
   cd ~/src/agent-config
   mkdir -p ~/.claude/skills ~/.agents/skills ~/.config/git ~/.gemini/config ~/src/docs/agents
   ln -sf "$PWD/context/agents.md" ~/src/AGENTS.md
   ln -sfn "$PWD/context" ~/src/docs/agents/synced
   ln -sf "$PWD/laptop/claude/settings.json" ~/.claude/settings.json
   ln -sf "$PWD/laptop/git/config" ~/.config/git/config
   ln -sf "$PWD/laptop/git/ignore" ~/.config/git/ignore
   ln -sf "$PWD/laptop/agy/skills.json" ~/.gemini/config/skills.json
   ln -sf "$PWD/laptop/vscode/settings.json" ~/Library/Application\ Support/Code/User/settings.json
   ln -sf "$PWD/laptop/vscode/keybindings.json" ~/Library/Application\ Support/Code/User/keybindings.json
   ln -sfn "$PWD/skills/sync-agent-config" ~/.agents/skills/sync-agent-config
   ln -sfn ../../.agents/skills/sync-agent-config ~/.claude/skills/sync-agent-config
   ```
   - Never add a `CLAUDE.md` to the workspace: Claude Code would then load the workspace copy inside every repo too.
   - Claude Code and VS Code write their settings through the links, so their changes show up in `git status`. Read those diffs before committing: Claude Code records permission rules there, and anything in its `env` would go into git too. Leave VS Code Settings Sync off, since it would compete with this repo over the same files.
   - The `autoMode` entry in `claude/settings.json` trusts github.com/mjewell, so auto mode allows pushes and draft PRs to your own repos. Force pushes, secrets and other people's repos stay blocked.
   - `agy/skills.json` holds an absolute path, because agy rejects `~` paths despite its docs. Change it if your home directory differs.
3. Install the other skills; see [Skills](#skills).

### Cloud environment

Cloud sessions don't load plugins installed on your machine or turned on in a repo's `.claude/settings.json`. The mattpocock skills come in through the cloud environment instead, which is configured on claude.ai, not in repos. Paste `cloud/setup.sh` into the environment's **Setup script** and `cloud/env` into its **Environment variables**. Then start a cloud session and check that its skill list includes `mattpocock-skills`.

## Skills

Codex reads skills from `~/.agents/skills`, agy reads the same folder through `agy/skills.json`, and Claude Code reads `~/.claude/skills`.

| Skill | Claude Code | Codex and agy |
|---|---|---|
| `sync-agent-config`, from this repo | Linked in setup step 2 | Linked in setup step 2 |
| `ask`, from [mjewell/ask-agent](https://github.com/mjewell/ask-agent) | `npx skills add mjewell/ask-agent -g -a codex -a claude-code` | Same command |
| [mattpocock/skills](https://github.com/mattpocock/skills) | Turn on the `mattpocock-skills` plugin for your claude.ai account | `npx skills add mattpocock/skills -g -a codex` |

`npx skills` installs into `~/.agents/skills` and links each skill into `~/.claude/skills` for Claude Code. Update them with `npx skills update -g`.

`sync-agent-config` is linked rather than installed with `npx skills`, so it runs from this checkout: editing or pulling this repo updates it, and it runs this checkout's `sync.py` anyway.

## Set up a repo

- **No `AGENTS.md` or `CLAUDE.md`**: run `./sync.py ~/src/<repo>`. It creates `AGENTS.md` holding the shared block, and `CLAUDE.md` as a symlink to it.
- **Has a `CLAUDE.md`**: move its contents into `AGENTS.md` (`git mv CLAUDE.md AGENTS.md` if there's no `AGENTS.md` yet, so the rename reviews as a move), reword anything that addresses Claude Code alone, delete `CLAUDE.md`, and commit that on its own. Then follow the next step.
- **Has an `AGENTS.md`**: run `./sync.py ~/src/<repo>`. It stops and prints two marker lines. Paste them where the shared rules belong, after the intro and before the project-specific sections, and run it again.

Commit the result in the repo and open a PR. Keep each repo's `AGENTS.md` under 24 KB: agy cuts off the rest of a longer file, and the shared block takes about 7 KB of that.

## Change the shared rules

Edit `context/` here (see [Docs](#docs) for what goes where), run `./sync.py .` so this repo's own `AGENTS.md` and synced docs match, and commit both together; the tests fail until you do. Then push to `main`. Repo-specific rules go in the repo's `AGENTS.md`, outside the block.

Repos pull changes; this repo never pushes them out. When you next work in a repo, run `/sync-agent-config` (or ask the agent to sync the agent config) and commit the result with that work. The skill pulls this repo and runs `sync.py` on the repo; it doesn't commit. A repo nobody works in keeps the rules it last synced, which is fine. Cloud sessions can't reach this repo, so syncing happens on the laptop.

The sync stops without changing anything when the block or a synced doc was edited in the repo, `CLAUDE.md` isn't that symlink, or something else is off, and the error says what to fix.

## Docs

Everything synced lives in `context/`, laid out like what each repo receives:

| In agent-config | In each repo |
|---|---|
| `context/agents.md` | The block in `AGENTS.md` |
| `context/<name>/` | `docs/agents/synced/<name>/`, if it's required or the repo chose it |

Rules needed only for some kind of task live in doc sets that agents read when a table row's `When` matches, which keeps the block small. Each set's `index.md` is its entry point, starting with front matter saying when to read it, and its other files are for the entry point to link to, like any index doc:

```markdown
---
when: Writing or changing tests, or fixing a bug
tier: required
---
```

- **Required sets** (`tier: required`) are your own working standards, such as how to write tests or PRs. Every repo gets them, and the workspace links to them. Their table is generated into `context/agents.md` itself, so the workspace's link to the rules shows it too; `./sync.py .` here regenerates it, and syncing any other repo stops if it's out of date.
- **Optional sets** (no `tier`) depend on a repo's stack or kind of project, where a repo might not use the stack or follow other conventions, such as TypeScript standards. Each repo chooses its own, and they're listed in a Synced context table at the end of its block. The workspace gets none.

To decide which kind a set is, ask whether a repo could legitimately want something different. `/sync-agent-config` asks which sets a repo wants when you set one up or ask to change them. Under the hood, `./sync.py <repo> --list` shows the sets and marks the installed and required ones, `./sync.py <repo> --docs a,b` installs exactly the optional sets `a` and `b` alongside the required ones, and a plain `./sync.py <repo>` keeps what's installed and updates it.

## Tests

```bash
python3 -m unittest discover tests
```
