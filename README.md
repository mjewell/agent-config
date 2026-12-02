# agent-config

Shared agent instructions for my repos. [context-packs](https://github.com/mjewell/context-packs) copies them into each repo's `AGENTS.md` as the `core` pack, so Claude Code (local and cloud), Codex and agy all read the same rules. `bin/context-packs` here runs it at the version this repo is checked against.

## How it fits together

Every repo lives in one folder, the workspace (`~/src` in the commands below), and I usually start agent sessions in the workspace itself, so session history stays in one place and a session can work across repos. Each kind of session gets the rules from here:

| Session | Where its rules come from |
|---|---|
| Started in the workspace | The workspace's `AGENTS.md`, synced like a repo's. Also each repo's `AGENTS.md` before working in that repo: Claude Code loads it on opening a file there, and the shared rules tell other agents to read it |
| Started inside a repo | The repo's `AGENTS.md`, plus the workspace's in Claude Code, which also reads `CLAUDE.md` in the folders above |
| Cloud session, or anyone who clones a repo | The repo's `AGENTS.md` only |

- **Each repo carries its own copy**, because cloud sessions see only what's committed to the repo: not the workspace, not `~/.claude`, and not plugins from your machine.
- **The copy sits inline in `AGENTS.md`**, because Codex and agy read `AGENTS.md` and Codex can't include another file. `CLAUDE.md` is a symlink to `AGENTS.md`, so Claude Code reads the same file.

[context-packs/project/design.md](context-packs/project/design.md) explains why the workspace gets a copy too, and why local sessions can load the rules twice on purpose.

## One-time setup

### Laptop

1. Clone this repo into the workspace, and open VS Code once so its `User` folder exists.
2. Sync the workspace, which gives sessions started there the shared rules. `/context-packs` keeps it current from then on, whenever it updates a repo in it:
   ```bash
   npx context-packs --dir ~/src add core https://github.com/mjewell/agent-config.git --path packs/core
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

Cloud sessions don't load plugins installed on your machine or turned on in a repo's `.claude/settings.json`. The mattpocock and context-packs skills come in through the cloud environment instead, which is configured on claude.ai, not in repos. Paste `cloud/setup.sh` into the environment's **Setup script** and `cloud/env` into its **Environment variables**. Then start a cloud session and check that its skill list includes both `mattpocock-skills` and `context-packs`.

## Skills

Codex reads skills from `~/.agents/skills`, agy reads the same folder through `agy/skills.json`, and Claude Code reads `~/.claude/skills`.

| Skill | Install for every agent |
|---|---|
| `context-packs`, from [mjewell/context-packs](https://github.com/mjewell/context-packs) | `npx skills add mjewell/context-packs -g -a codex -a claude-code` |
| `ask`, from [mjewell/ask-agent](https://github.com/mjewell/ask-agent) | `npx skills add mjewell/ask-agent -g -a codex -a claude-code` |
| [mattpocock/skills](https://github.com/mattpocock/skills) | `npx skills add mattpocock/skills -g -a codex -a claude-code` |
| `system-overview`, from this repo's `skills/` | `npx skills add mjewell/agent-config -s system-overview -g -a codex -a claude-code` |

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

Commit the result in the repo and open a PR. Keep each repo's `AGENTS.md` under 24 KB: agy cuts off the rest of a longer file, and the shared block takes about 7 KB of that.

## Change the shared rules

Edit `packs/` here (see [Docs](#docs) for what goes where), run `bin/context-packs` so this repo's own `AGENTS.md` matches, and commit both together; the tests fail until you do. Then push to `main`. Repo-specific rules go in the repo's `AGENTS.md`, outside the synced block.

Repos pull changes; this repo never pushes them out. When you next work in a repo, run `/context-packs` (or ask the agent to update the repo's shared rules) and commit the result with that work. The skill runs `update` on the repo and on the workspace; it doesn't commit.

Each repo's import pack for `core`, `context-packs/core/pack.md`, records the commit it's pinned to, and `update` moves it to `main`'s latest. See the [context-packs README](https://github.com/mjewell/context-packs#readme) for the other commands. agent-config's own import pack for `core` holds just `path: packs/core`, which reads this repo's working tree, so a rule change and its resync go in one commit. A repo nobody works in keeps the rules it last synced, which is fine. Cloud sessions can't reach this repo, so syncing happens on the laptop.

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
```
