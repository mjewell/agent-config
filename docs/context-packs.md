# Context packs: the plan

`sync.py` is being turned into a tool other people can use to sync context packs into their repos: shared rules and context docs that come from somewhere else, such as each plugin in a team's plugin marketplace. A repo can install several packs. Each gets its own block in `AGENTS.md` and its own folder in `docs/agents/packs/`. agent-config becomes one pack among them, and the tool moves to its own repo.

Built so far: the header block, one block per pack and a folder for each (see [design.md](design.md)), and packs pinned to a commit in their git origin, which `--update` moves forward. Any number of pack blocks sync, but a repo with no pack still gets only the one in the checkout running the sync, since nothing can add others yet. What follows is decided but not built.

## Decisions

- **The blocks are the list of installed packs**, so there's no separate manifest to keep in step with them.
- **Packs are added and removed explicitly**, with `add <origin>` and `remove <name>`. Installing a Claude Code plugin doesn't add its pack. That would tie which packs a repo has to one agent's settings, while what the sync writes works for every agent that reads `AGENTS.md`. A trigger for each agent can come later without changing the format.
- **The tool stays Python using only the standard library and `git`.** Its repo, `context-packs`, is also a Claude Code plugin holding the tool and a `/context-packs` skill, so a team's marketplace can list it.

## Steps

Each step is its own commit, done test-first.

1. Format: the header block, pack blocks and pack folders, and the migration from the old `agent-config` block. Done.
2. Git origins, `ref` pinning, `--update` and the fetch cache. Done.
3. `add`, `remove`, updating one pack by name, and `docs` and `list` for each pack.
4. Move the tool into the `context-packs` repo, and make agent-config a pack it syncs.
5. Try it with one plugin from a work marketplace.
