---
when: Changing how the rules reach sessions, or the workspace setup
---
# Why the rules load the way they do

The [README](../../../README.md#how-it-fits-together) covers where each kind of session gets the shared rules. This covers the choices behind that which look like mistakes until you know the reason.

- **The workspace gets the full rules, not just a pointer to the repos.** A workspace session needs the rules on how we work before any repo is touched, and the rules on git and PRs before it runs `git push` or `gh`, which don't make Claude Code load a repo's rules. Repos without an `AGENTS.md` would otherwise get no rules at all.
- **Required doc sets exist.** The rules point at them, and a plain sync keeps only what a repo already has, so optional standards would go missing by accident. Opt-in is for docs a repo could legitimately want different, which no repo does for your own working standards.
- **The workspace is synced like a repo, in workspace mode.** Linking its `AGENTS.md` to the rules instead would keep it current without syncing, but a link can't get the per-target table of synced docs, so the table would have to be generated into the rules themselves. Workspace mode only skips the git check and the `CLAUDE.md`. The skill syncs the workspace after each repo, so it lags `main` no more than a repo does. Without the flag, the sync refuses the workspace for not being a git repo, so it can't get a `CLAUDE.md` by accident.
- **A workspace's optional doc sets apply only there.** Workspace sessions get a repo's own choice from its `AGENTS.md`, which the shared rules say to read before working in that repo.
- **Workspace sessions load the rules twice, on purpose.** Once a workspace session opens a file in a synced repo, that repo's copy loads on top of the workspace copy, costing about 2.5K tokens per repo. That's accepted because `context/agents.md` is kept small and the alternatives cost more:
  - Splitting the rules between the workspace and the repos means deciding where every rule goes, and anything left out of the repos disappears from cloud sessions.
  - User-level instruction files for each agent would load twice in every local session, not only workspace ones.
- **Sessions started inside a repo load only the repo's copy.** The repo's `CLAUDE.md` makes Claude Code skip every `AGENTS.md`, including the workspace's, and Codex and agy stop at the repo root. That relies on the `CLAUDE.md` link and on Codex not reading above the repo root. If either changes, these sessions load the rules twice as well. The cost is the same as above, and nothing breaks.
- **The workspace has no `CLAUDE.md`.** One there would make Claude Code load the workspace copy inside every repo too.
- **agent-config syncs itself.** It gets an `AGENTS.md` like any repo, so its own sessions and cloud sessions get the rules, and it has a place for its own project rules. The copy duplicates `context/` within one repo, so a test fails whenever the copy doesn't match a fresh sync, and every rule change carries its own resync.
- **The rules arrive as a context pack.** [context-packs' design doc](https://github.com/mjewell/context-packs/blob/main/docs/agents/project/design.md) covers why packs work the way they do. agent-config's own block is `from=. path=context`, read from the working tree, which is what lets a rule change and its resync go in one commit.
