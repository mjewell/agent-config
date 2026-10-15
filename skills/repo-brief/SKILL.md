---
name: repo-brief
description: Map an unfamiliar repo's stack, patterns and conventions into a context pack every later session there loads, so new work copies what exists.
argument-hint: "[feature or area to weight the recon toward]"
disable-model-invocation: true
---

# Repo brief

Done when:

- the repo holds a context pack at `context-packs/repo-brief/` and the user's `core` pack, synced into its instruction file, so any new session there starts with their rules and tables;
- every convention in it cites a file that exists, and every area a feature could touch has a **precedent** to copy;
- the user has read an overview in chat and knows what changed in their tree.

The brief is a **cache** of what the repo doesn't say for itself. Its instruction files, README, configs and manifests stay the source of truth: point at them, and spend words on what an agent can't find by looking: the golden path, the pattern winning a migration, the unwritten convention, the gotcha. It usually runs at the start of a timed task, so favour breadth and precedents over depth.

If `context-packs/repo-brief/` already exists, refresh it in place.

## 1. Read what the repo already says

Read its instruction files (`AGENTS.md`, `CLAUDE.md`, `.cursor/rules`, `.github/copilot-instructions.md` and the like), README, CONTRIBUTING, `docs/`, any ADRs or glossary, and the manifests. Note the newest commit's date: the checkout may be rolled back from the repo's present, so history stops there, and the last commits before it show where the codebase is heading.

Start the baseline in the background with the repo's own scripts: typecheck, lint, test. It's done when you know whether the tree starts green and how long each check takes.

## 2. Fan out

Dispatch parallel Explore agents, one per dimension, handing each what step 1 found so it doesn't re-derive it. Choose dimensions that fit this repo; a typical split:

- **Architecture**: entry points, module boundaries, how a request or user action flows end to end, state and data fetching.
- **Conventions**: naming, file layout, errors, validation, types, logging, UI components and styling, config and env.
- **Tests**: frameworks, where tests sit, fixtures and factories, mocking style, which kinds of test a feature ships with.
- **History**: the last ~100 commits. Find 2–3 recent feature commits or merged PRs and their file lists: the **anatomy** of a feature here. Find **coexisting patterns**, two ways of doing one thing, and which one recent commits grow. Find the repo's **extension points**, the kinds of thing a feature adds a new one of (an env var, job, email, audit event, permission, error code, webhook event), and for each, a commit that added one and every file it touched.

If the user passed a feature or area, add an agent for it: the closest existing feature, and every file a change like it touches.

Each agent returns claims with file paths, and names one or two **exemplars** per area: recent, idiomatic files worth copying. Done when every dimension has reported.

## 3. Write the pack

Check that every cited path exists: agents invent plausible ones, and a wrong precedent is worse than none. Settle disagreements between agents by reading the code.

Each file but `pack.md` is a doc with a `when:` in its front matter naming what the agent will be doing or touching, as a path glob or a kind of task:

```markdown
---
when: Editing `src/api/**`
---
```

- `pack.md`, with `when: always`. Every session loads it, so keep it to ~30 lines:
  - the stack in a line, and the commands that check work, with any gotcha the scripts don't confess;
  - the **precedent rule**: before adding a file, function, component, endpoint or test, find the existing one it mirrors and name it, and give every piece of a proposed plan its precedent. Where nothing fits, say so and ask;
  - for each pair of coexisting patterns, the one new code follows;
  - that the pack is a generated summary: where the code disagrees, the code wins, and the doc gets fixed.
- `anatomy.md`, `when: Planning or building a feature`: the files a typical feature touches, in the order they're built, each with its exemplar, traced from a real recent commit; then each extension point and every file adding one touches.
- One doc per area worked on separately, such as `frontend.md`, `api.md`, `data.md`, `testing.md`: its conventions, exemplars and gotchas.
- `domain.md`, `when: Naming or discussing domain concepts`: the core domain nouns, what each means, and where it lives in code. If the repo has a glossary, point at it from `pack.md` instead.

Done when every area the agents found has a doc or a line, and every convention cites a path.

## 4. Sync it in

Sync with the `context-packs` skill. In the same pass, install the user's working rules, unless `context-packs/core/` already exists: `add core https://github.com/mjewell/agent-config.git --path packs/core`. If the repo has both `AGENTS.md` and a separate `CLAUDE.md`, put the block in `CLAUDE.md`.

## 5. Report

In chat, for the user to read themselves: the stack; a sketch of the architecture and how a feature flows through it; the patterns to copy, and the coexisting ones to avoid; the baseline results; the gotchas. Then what changed in the tree, from `git status`, left uncommitted, and that any new session in the repo loads the pack: start one for the feature, such as with `/grill-with-docs`.
