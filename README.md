# agent-config

Shared agent instructions for my repos. [context-packs](https://github.com/mjewell/context-packs) copies them into each repo's `AGENTS.md` as the `core` pack, so Claude Code (local and cloud), Codex and agy all read the same rules. `scripts/context-packs` here runs it at the version this repo is checked against.

## How it fits together

I start agent sessions in the workspace, so session history stays in one place and a session can work across repos. The workspace is a repo of its own, `mjewell/workspace`, which holds the shared rules and a table of the other repos. On the laptop it's the folder every other repo is cloned into (`~/src` in the commands below). In a cloud session it's the only repo checked out at the start, and the agent attaches others when it needs them. Each kind of session gets the rules from here:

| Session | Where its rules come from |
|---|---|
| Started in the workspace, on the laptop or in the cloud | The workspace's `AGENTS.md`, synced like any repo's. Also each repo's `AGENTS.md` before working in that repo: Claude Code loads it on opening a file there, or once a cloud session has attached the repo, and the shared rules tell other agents to read it |
| Started inside a repo | The repo's `AGENTS.md`, plus the workspace's in Claude Code, which also reads `CLAUDE.md` in the folders above |
| Cloud session started on one repo, or anyone who clones it | The repo's `AGENTS.md` only |

- **Each repo carries its own copy**, because a cloud session started on one repo sees only what's committed to it: not the workspace, not `~/.claude`, and not plugins from your machine.
- **The copy sits inline in `AGENTS.md`**, because Codex and agy read `AGENTS.md` and Codex can't include another file. `CLAUDE.md` is a symlink to `AGENTS.md`, so Claude Code reads the same file.

[context-packs/project/design.md](context-packs/project/design.md) explains why the workspace gets a copy too, and why local sessions can load the rules twice on purpose.

## One-time setup

### Laptop

1. Clone the workspace, which comes with the shared rules. `/context-packs` updates them from then on, whenever it updates a repo in it, and leaves the change for you to commit:
   ```bash
   git clone https://github.com/mjewell/workspace.git ~/src
   ```
2. Clone this repo and the others into the workspace, and open VS Code once so its `User` folder exists. Clone context-packs as `context-packs-cli`, since the workspace keeps its own packs in `context-packs/`:
   ```bash
   cd ~/src
   git clone https://github.com/mjewell/agent-config.git
   git clone https://github.com/mjewell/context-packs.git context-packs-cli
   ```
3. Link these files from the repo into place. `ln -sf` replaces whatever is already there, and `-n` makes a rerun replace a folder link instead of nesting a new one inside it:
   ```bash
   cd ~/src/agent-config
   mkdir -p ~/.claude/skills ~/.agents/skills ~/.config/git ~/.gemini/config
   ln -sf "$PWD/laptop/claude/settings.json" ~/.claude/settings.json
   ln -sf "$PWD/laptop/git/config" ~/.config/git/config
   ln -sf "$PWD/laptop/git/ignore" ~/.config/git/ignore
   ln -sf "$PWD/laptop/agy/skills.json" ~/.gemini/config/skills.json
   ln -sf "$PWD/laptop/vscode/settings.json" ~/Library/Application\ Support/Code/User/settings.json
   ln -sf "$PWD/laptop/vscode/keybindings.json" ~/Library/Application\ Support/Code/User/keybindings.json
   ```
   - Claude Code and VS Code write their settings through the links, so their changes show up in `git status`. Read those diffs before committing: Claude Code records permission rules there, and anything in its `env` would go into git too. Leave VS Code Settings Sync off, since it would compete with this repo over the same files.
   - The `autoMode` entry in `claude/settings.json` trusts github.com/mjewell, so auto mode allows pushes and draft PRs to your own repos. Force pushes, secrets and other people's repos stay blocked.
   - `agy/skills.json` holds an absolute path, because agy rejects `~` paths despite its docs. Change it if your home directory differs.
4. Source the shared zsh config from `~/.zshrc`:
   ```bash
   echo "source $PWD/laptop/zsh/zshrc" >> ~/.zshrc
   ```
   `~/.zshrc` stays a local file rather than a link, because installers append to it and some replace it outright, which would silently swap a link for a copy. Installer lines and secrets stay there; put what you write yourself in `zsh/zshrc`.
5. Install the other skills; see [Skills](#skills).

### Cloud environment

#### Codex

Paste `cloud/setup-codex.sh` into **Install script** and include `cloud/start-codex.md` in **Start skill**. Publish the environment. In a new task on `mjewell/workspace`, ask Codex to read `~/.agents/skills/tdd/SKILL.md` and summarize its instructions.

The installer keeps pinned checkouts in `~/.local/share/workspace-skills` and links each skill into `~/.agents/skills`. If a previous install left a directory at a skill’s path, the installer stops. Check that directory for local edits and move it aside before rerunning the script.

The start instructions let the agent use installed files directly. The local Codex CLI can list these skills even when the Cloud picker omits them. For repository discovery, Cloud documents `.agents/skills/<name>/SKILL.md` in the checked-out revision. The workspace ignores that directory by default.

The script installs 33 skills in `~/.agents/skills` from pinned commits of Matt Pocock’s skills, context-packs and agent-config. It stops if an installed copy differs. To refresh the set, update the pins and expected count, then paste the revised script into a clean environment.

#### Claude Code

Cloud sessions don't load plugins installed on your machine or turned on in a repo's `.claude/settings.json`. The mattpocock and context-packs skills, and this repo's own, come in through the cloud environment instead, which is configured on claude.ai, not in repos. Paste `cloud/setup.sh` into the environment's **Setup script** and `cloud/env` into its **Environment variables**. Then start a cloud session on `mjewell/workspace` alone, and check that its skill list includes `mattpocock-skills`, `context-packs` and `agent-config`. Attaching every repo at the start instead would load the shared rules once per repo.

## Skills

Codex reads skills from `~/.agents/skills`, agy reads the same folder through `agy/skills.json`, and Claude Code reads `~/.claude/skills`.

| Skill | Install for every agent |
|---|---|
| `context-packs`, from [mjewell/context-packs](https://github.com/mjewell/context-packs) | `npx skills add mjewell/context-packs -g -a codex -a claude-code` |
| `ask`, from [mjewell/ask-agent](https://github.com/mjewell/ask-agent) | `npx skills add mjewell/ask-agent -g -a codex -a claude-code` |
| [mattpocock/skills](https://github.com/mattpocock/skills) | `npx skills add mattpocock/skills -g -a codex -a claude-code` |
| `system-overview`, from this repo's `skills/` | `npx skills add mjewell/agent-config -s system-overview -g -a codex -a claude-code` |
| `spec-tree`, from this repo's `skills/` | `npx skills add mjewell/agent-config -s spec-tree -g -a codex -a claude-code` |

`npx skills` installs into `~/.agents/skills` and links each skill into `~/.claude/skills` for Claude Code. Update them with `npx skills update -g`.

Skills written here live in `skills/`. On a machine with this repo checked out, link each into `~/.agents/skills` instead of installing it, and link Claude Code's copy to that, as `npx skills` does. Edits here then take effect without reinstalling:

```bash
cd ~/src/agent-config
for s in skills/*; do
  n="${s#skills/}"
  ln -sfn "$PWD/$s" ~/.agents/skills/"$n"
  ln -sfn ../../.agents/skills/"$n" ~/.claude/skills/"$n"
done
```

To use the mattpocock skills in claude.ai chats too, turn on the `mattpocock-skills` plugin for your claude.ai account. Claude Code then lists each one twice, as `tdd` and `mattpocock-skills:tdd`, which costs some context but breaks nothing.

## Set up a repo

- **No `AGENTS.md` or `CLAUDE.md`**: in the repo, run `npx context-packs add core https://github.com/mjewell/agent-config.git --path packs/core`. It creates `AGENTS.md` holding the shared rules, and `CLAUDE.md` as a symlink to it.
- **Has a `CLAUDE.md`**: move its contents into `AGENTS.md` (`git mv CLAUDE.md AGENTS.md` if there's no `AGENTS.md` yet, so the rename reviews as a move), reword anything that addresses Claude Code alone, delete `CLAUDE.md`, and commit that on its own. Then follow the next step.
- **Has an `AGENTS.md`**: in the repo, run `npx context-packs add core https://github.com/mjewell/agent-config.git --path packs/core`. It stops and prints two marker lines. Paste them where the shared rules belong, after the intro and before the project-specific sections, and run it again.

Commit the result in the repo and open a PR. Add a row for the repo to the table in the workspace's `AGENTS.md`. Keep each repo's `AGENTS.md` under 24 KB: agy cuts off the rest of a longer file, and the shared block takes about 7 KB of that.

## Change the shared rules

Edit `packs/` here (see [Docs](#docs) for what goes where), run `scripts/context-packs` so this repo's own `AGENTS.md` matches, and commit both together; the tests fail until you do. Then push to `main`. Repo-specific rules go in the repo's `AGENTS.md`, outside the synced block.

Repos pull changes; this repo never pushes them out. When you next work in a repo, run `/context-packs` (or ask the agent to update the repo's shared rules) and commit the result with that work. The skill runs `update` on the repo and on the workspace above it; it doesn't commit.

Each repo's import pack for `core`, `context-packs/core/pack.md`, records the commit it's pinned to, and `update` moves it to `main`'s latest. See the [context-packs README](https://github.com/mjewell/context-packs#readme) for the other commands. agent-config's own import pack for `core` holds just `path: packs/core`, which reads this repo's working tree, so a rule change and its resync go in one commit. A repo nobody works in keeps the rules it last synced, which is fine. In a cloud session the workspace sits beside the repos, not above them, so ask the agent to update it too.

The sync stops without changing anything when the synced block or a generated doc was edited in the repo, `CLAUDE.md` isn't that symlink, or something else is off, and the error says what to fix.

## Docs

Everything synced lives in `packs/`, a folder for each context pack, laid out like what a repo receives. `packs/core/` is the one every repo gets, installed as a pack named `core`: `AGENTS.md` gets one block, holding a header explaining context packs, then the pack's rules and table. Each other folder, such as `packs/typescript/`, is a pack for one stack or kind of project, which a repo installs only if it applies.

| In agent-config | In each repo |
|---|---|
| `packs/core/pack.md` | The `core` rules in the context-packs block of `AGENTS.md` |
| `packs/core/<name>.md` | `context-packs/gen/core/<name>.md` |
| `packs/<name>/pack.md` | `context-packs/gen/<name>/pack.md`, with a row in the block's `## Context` table, if the repo installs it |

Rules needed only for some kind of task live in docs that agents read when a table row's `When` matches, which keeps the block small. Each doc starts with front matter saying when to read it:

```markdown
---
when: Writing or changing tests, or fixing a bug
---
```

- **Docs** (`packs/core/<name>.md`) are your own working standards, such as how to write tests or PRs. Every repo and the workspace gets them.
- **Other packs** (`packs/<name>/`, whose `pack.md` has front matter saying when to read it, plus any docs beside it) depend on a repo's stack or kind of project, where a repo might not use the stack or follow other conventions, such as TypeScript standards. Each repo, and the workspace, installs the ones that apply, such as with `npx context-packs add typescript https://github.com/mjewell/agent-config.git --path packs/typescript`.

To decide which kind a rule needs, ask whether a repo could legitimately want something different. `/context-packs` adds or removes a repo's packs when you ask it to.

## Tests

```bash
python3 -m unittest discover tests
npm install   # once
npm run typecheck && npm run lint && npm test
```

The `npm` ones cover the scripts in `skills/`, and need Node 22.18 or later. The `test` workflow runs them on every PR.
