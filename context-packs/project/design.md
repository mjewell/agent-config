---
when: Changing how the rules reach sessions, or the workspace setup
---
# Why the rules load the way they do

The [README](../../README.md#how-it-fits-together) covers where each kind of session gets the shared rules. This covers the choices behind that which look like mistakes until you know the reason.

- **The workspace gets the full rules, not just a pointer to the repos.** A workspace session needs the rules on how we work before any repo is touched, and the rules on git and PRs before it runs `git push` or `gh`, which don't make Claude Code load a repo's rules. Repos without an `AGENTS.md` would otherwise get no rules at all.
- **Working standards are docs in the core pack, which every repo gets.** The rules point at them, so they have to arrive wherever the rules do: in a pack of their own, a repo could leave them out by accident. Separate packs are for rules a repo could legitimately want different, which no repo does for your own working standards.
- **The workspace is synced like a repo.** Linking its `AGENTS.md` to the rules instead would keep it current without syncing, but a link can't get the per-target table of synced docs, so the table would have to be generated into the rules themselves. It gets the same `CLAUDE.md` link as a repo. The skill syncs the workspace after each repo, so it lags `main` no more than a repo does.
- **A workspace's packs apply only there.** Workspace sessions get a repo's own choice from its `AGENTS.md`, which the shared rules say to read before working in that repo.
- **Workspace sessions load the rules twice, on purpose.** Once a workspace session opens a file in a synced repo, that repo's copy loads on top of the workspace copy, costing about 2.5K tokens per repo. That's accepted because `packs/core/pack.md` is kept small and the alternatives cost more:
  - Splitting the rules between the workspace and the repos means deciding where every rule goes, and anything left out of the repos disappears from cloud sessions.
  - User-level instruction files for each agent would load twice in every local session, not only workspace ones.
- **Claude Code sessions started inside a repo load the workspace copy too, accepted.** Claude Code reads `CLAUDE.md` in every folder above the session, so the workspace's link loads alongside the repo's. When the two are pinned to different commits, the session sees both versions. That's accepted because local sessions start in the workspace, and the ones that start inside a repo are cloud sessions, which don't have the workspace. Codex and agy stop at the repo root, so they load only the repo's copy.
- **agent-config syncs itself.** It gets an `AGENTS.md` like any repo, so its own sessions and cloud sessions get the rules, and it has a place for its own project rules. The copy duplicates `packs/core/` within one repo, so a test fails whenever the copy doesn't match a fresh sync, and every rule change carries its own resync.
- **The rules arrive as a context pack.** [context-packs' design doc](https://github.com/mjewell/context-packs/blob/main/context-packs/project/design.md) covers why packs work the way they do. agent-config's own import pack for `core` holds just `path: packs/core`, read from the working tree, which is what lets a rule change and its resync go in one commit.
