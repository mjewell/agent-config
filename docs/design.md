# Why the rules load the way they do

The [README](../README.md#how-it-fits-together) covers where each kind of session gets the shared rules. This covers the choices behind that which look like mistakes until you know the reason.

- **The workspace gets the full rules, not just a pointer to the repos.** A workspace session needs the rules on how we work before any repo is touched, and the rules on git and PRs before it runs `git push` or `gh`, which don't make Claude Code load a repo's rules. Repos without an `AGENTS.md` would otherwise get no rules at all.
- **The workspace's copy is a link, not a sync.** Linking `AGENTS.md` straight to `shared/instructions.md` keeps it current with no syncing. A synced copy would add only what the workspace doesn't need: markers to protect text around the block, and a `CLAUDE.md`, which the workspace must not have (see below).
- **The workspace installs no doc sets.** Each repo chooses its own, and a workspace table would override that choice in every repo. Workspace sessions get a repo's doc sets from its `AGENTS.md`, which the shared rules say to read before working in that repo.
- **Workspace sessions load the rules twice, on purpose.** Once a workspace session opens a file in a synced repo, that repo's copy loads on top of the workspace copy, costing about 2.5K tokens per repo. That's accepted because `shared/instructions.md` is kept small and the alternatives cost more:
  - Splitting the rules between the workspace and the repos means deciding where every rule goes, and anything left out of the repos disappears from cloud sessions.
  - User-level instruction files for each agent would load twice in every local session, not only workspace ones.
- **Sessions started inside a repo load only the repo's copy.** The repo's `CLAUDE.md` makes Claude Code skip every `AGENTS.md`, including the workspace's, and Codex and agy stop at the repo root. That relies on the `CLAUDE.md` link and on Codex not reading above the repo root. If either changes, these sessions load the rules twice as well. The cost is the same as above, and nothing breaks.
- **The workspace has no `CLAUDE.md`.** One there would make Claude Code load the workspace copy inside every repo too.
