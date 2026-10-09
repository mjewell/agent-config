# Context packs: the plan

`sync.py` is being turned into a tool other people can use to sync context packs into their repos: shared rules and context docs that come from somewhere else, such as each plugin in a team's plugin marketplace. A repo can install several packs. Each gets its own block in `AGENTS.md` and its own folder in `docs/agents/packs/`. agent-config becomes one pack among them, and the tool moves to its own repo.

The on-disk format is in place: the header block, one block per pack, and the folder per pack (see [design.md](design.md)). The sync still knows only the pack it ships in. What follows is decided but not built.

## Decisions

- **Each pack's start marker records where it comes from**, as `from=github:org/repo//path/to/pack` plus `ref=<commit>`. The blocks are the list of installed packs, so there's no separate manifest to keep in step with them. A pack's name is the last segment of its origin.
- **Packs are pinned.** A plain sync reproduces each block at its recorded `ref`, and `update` moves it forward. Teammates syncing the same repo then get the same result.
- **Packs are added and removed explicitly**, with `add <origin>` and `remove <name>`. Installing a Claude Code plugin doesn't add its pack. That would tie which packs a repo has to one agent's settings, while what the sync writes works for every agent that reads `AGENTS.md`. A trigger for each agent can come later without changing the format.
- **Origins are git repos only.** The tool fetches each one into `~/.cache/context-packs/` using the developer's own git credentials, so private marketplaces work.
- **The tool stays a single Python script using only the standard library.** Its repo, `context-packs`, is also a Claude Code plugin holding the script and a `/context-packs` skill, so a team's marketplace can list it.

## Steps

Each step is its own commit, done test-first.

1. Format: the header block, pack blocks and pack folders, and the migration from the old `agent-config` block. Done.
2. Git origins, `ref` pinning and the fetch cache.
3. `add`, `remove`, `update`, `docs` and `list`.
4. Move the tool into the `context-packs` repo, and make agent-config a pack it syncs.
5. Try it with one plugin from a work marketplace.
