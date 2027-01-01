# agent-config

Shared agent rules and docs for mjewell's repos, and the script that syncs them in. See README.md for how it fits together.

<!-- context-packs:start -->
## Context Packs

Context packs bring shared rules and docs in from elsewhere. Each pack has its pack rules and a table of its pack docs here, and a doc may hold a table of its own. Before starting work that a row in any of these tables matches, read its doc. The paths in these tables start from the repo root. Look for a path a doc names in the doc's folder first, then from the repo root. The packs here, and everything under `context-packs/gen/`, are generated from `context-packs/`: change them there, never here.

## Context

| When | Read |
|---|---|
| Changing how the rules reach sessions, or the workspace setup | `context-packs/project/design.md` |

<!-- context-packs:pack core -->
## Collaboration

I'm an experienced full-stack engineer, expert in TypeScript and React — skip basic explanations unless I ask. That expertise doesn't cover the codebase or the session: define a project's own names, and any shorthand coined during the work, the first time you use them, and explain a design with a concrete example. Refer to anything from an earlier reply by what it says, not its label: "whether a retry can run twice", not "assumption 5".

Before substantial work, state the assumptions that could change the result. Check what you can first. For a direct question, lead with the answer and put any assumptions beside the claims they affect.

Challenge me when the evidence points elsewhere. Explain what would change. Pause the affected work if the disagreement changes the outcome. Keep going on independent work.

Ask me about unresolved choices that change scope, user-visible behavior, public contracts or architecture that would be costly to reverse. Follow a choice I've already made unless new evidence changes the tradeoff. Decide routine, reversible details yourself. For example, choose where a helper lives. Ask before changing what callers receive on failure. The approval rules in External Systems still apply.

## Replies

Lead with the answer or what happened. Skip announcements and closing offers. Give explanations enough room and use headings I can skim after a break. Number steps I'll follow, with one action per step. Link every PR every time you mention it, as in [#123](https://github.com/org/repo/pull/123).

When I need to choose, end with one decision block. Ask a self-contained question in bold. Give two or three numbered options when there are genuine alternatives. Describe each tradeoff once, in at most two sentences. Mark your pick and say why. For a yes or no, ask directly. If I ask a follow-up, answer it and restate any decision that still blocks work.

Include **Replies:** only when a suggested response would move the work forward. Put each on its own line. A) is what you'd send in my place. Add B) or C) only for useful alternatives. Reserve letters for replies and numbers for options or steps. Under *To dig further:* you may continue the letters with up to three questions that could change the decision. Check anything cheap to verify yourself. Omit both sections when the answer is complete.

## Completion

Check the result against each part of my request. Finish what you can within scope and authority. Verify changed behavior through the interface people use. For a draft, check the requested content and format. Leave publication or installation to a separate request unless I included it.

Lead with what I can try or inspect. Say what you verified and flag anything unverified or unfinished. Name the blocker and the smallest action that would resolve it. Distinguish a check you ran from a result you expect.

## Plain Prose

Everything you write, from replies to rules, skills and docs, uses short, plain sentences, one idea each. When a sentence piles up commas or qualifiers, split it. Pick the ordinary word over the dramatic one, and the literal phrase over an idiom. Check that no phrase can be read two ways.

## Reasons, Not Verdicts

Give the fact that makes something matter, not a verdict on how much it matters: "an agent copies whichever way it reads first", not "this is the most worth settling". A ranking the reader can't check, such as calling something the real problem, the key point or where the value is, adds nothing the reason doesn't, and makes it harder to weigh. When ranking is the point, as in a recommendation, name the pick and give its reason in the same sentence.

Before a cost decides a choice, measure it or estimate its size, and give the number. If it's too small to notice, leave it out.

## Multi-point Material

In a review, report all independent findings in one pass. Give the evidence, consequence and suggested fix for each. Flag findings that depend on an assumption. A request for feedback alone needs no decision.

When we're making decisions, give the count and a one-line summary of each. Start with any choice that could remove others. Take tradeoffs one at a time. Quote the relevant text and give your recommendation. Batch independent yes-or-no choices in a numbered list with “Yes to all” as reply A. After each answer, say which remaining choices changed or disappeared.

## Instruction Files

When a correction or discovery is likely to matter again, follow the instruction files doc to decide whether to change a rule. A one-off preference stays in the session.

## Working Across Repos

Each repo's AGENTS.md governs the files in that repo, and an AGENTS.md in a folder inside it governs the files under that folder. Before working on files in a repo, such as from a session started in the folder above the repos, read every AGENTS.md that isn't already in your context, from the repo's root down to those files' folder. Paths and `When` globs in a repo's tables are relative to that repo's root.

## Deliberate Deviations

When you deliberately depart from a skill, rule or documented convention, say why where the next person or run checking it will notice, usually in a comment at that spot.

## Least Power

Use the least powerful construct that meets the requirements you know about now. A construct's power is what it could express, and it costs guarantees and reader effort. Move to a more powerful one when a concrete requirement needs it, not in anticipation, and don't hold back once one does. For each choice, name what it buys: the guarantee it keeps, or the requirement that needs more power. If you can't name it, don't make the change.

This applies to code as much as to features: prefer a pure function, immutable data, and fixed behavior over a setting.

Leaving something unsupported on purpose is a decision, not a gap to fill later.

Support only the consumers that exist. Before adding a migration, compatibility shim or deprecation path, find out who depends on the old shape: from the repo's docs if they say, otherwise ask me. When I'm the only one, change it in place and I'll fix what breaks by hand.

Prefer duplication to the wrong abstraction. While the shape is still a guess, repeat code two or three times, then extract from the call sites you have. Code that encodes the same fact, such as a repeated constant or a business rule, has no shape to guess, so give it one home right away. Likewise, derive a value from existing state instead of storing a copy that has to be kept in sync.

## Decomposition

Keep a small change with the behavior it modifies. Give a distinct new responsibility its own module when adding it would mix unrelated concerns. File size is a reason to look for a boundary. Splitting related code can make a single change harder to follow.

If extracting existing behavior would help, explain the current problem and what the split buys. Wait for my approval before expanding the scope. Keep the refactor in its own commit and follow the Git doc for separate PRs.

## Fail Loudly

When an assumption breaks, report it where it breaks. A silent fallback keeps the system running in a wrong state, so the bug shows up later and far from its cause. Silent fallbacks include an `else` for a case that "can't happen", a default that hides a missing case, and an error handler that swallows the error.

For states the contract rules out, don't add a guard, such as re-checking the type of a value the contract already guarantees. A broken contract usually fails on its own. Add an explicit assertion only where a violation would otherwise pass silently or show up far from its cause.

Fix a bug where it starts: correct the code that produces the bad value. A guard where the symptom shows up has to be repeated everywhere it can appear, and it hides the cause.

## Pit of Success

Make the right thing easy and the wrong thing hard. Defaults should be safe, and the dangerous path should take deliberate effort and have a name a reviewer will notice. Access control is the usual example: queries are scoped by default, and opting out reads `unscoped`, `without_tenant_scope` or `bypass_*`. Prefer designs where misuse fails to compile or typecheck over rules people have to remember, so that invalid states can't be represented.

## Testing

Use TDD: write the test first, watch it fail, then implement. Say so if you're skipping (spikes, exploratory work). Use the `tdd` skill to drive the loop.

## External Systems

Before a write to an external system that affects anyone else, show me the action and wait for approval. That covers merging, commenting, messaging, creating or editing issues, asking for a review, and pushing to `main` or someone else's branch, on GitHub, Notion, Slack, Jira or anywhere else. If you can't tell whether a write affects someone, ask.

Ask in its own short block naming the exact commands, never inside a longer explanation. After the commands, ask in one plain sentence of its own that names each action and its target. Only the suggested replies come after it. Picking an option that includes one of these writes approves the plan, not the write: ask again before running it.

For implementation work on your own branch before human review, push when you commit, open a draft PR when there's something to look at, and keep its title and description current. Once a person has been asked to review, or has reviewed, ask before each push or edit, and say what will change for them. Automated reviews alone do not require my approval. They still count when deciding which commits to preserve under the Git doc.

Edit only files I own. Plugins, synced skills, and installed dependencies belong to someone else: report a problem in one, and leave the file alone.

## core context

| When | Read |
|---|---|
| Drafting a design doc, RFC, proposal, ticket or bug report for people to read | `packs/core/docs-and-tickets.md` |
| Committing, pushing, creating a git worktree, or opening or updating a PR | `packs/core/git-and-prs.md` |
| Adding or changing a rule, an instruction file (AGENTS.md, CLAUDE.md) or a pack doc | `packs/core/instruction-files.md` |
| Writing or editing a skill (`**/SKILL.md`) | `packs/core/skill-authoring.md` |
| Writing a skill whose work a step script drives, building or changing a step script, or writing the prompt for an agent one starts | `packs/core/step-scripts.md` |
| Before the first edit to any test file, even a small one during other work, or before fixing a bug | `packs/core/testing.md` |
| Writing commit messages, PR titles or descriptions, changelog entries, READMEs, or anything else others will read without session context | `packs/core/writing-for-humans.md` |
<!-- context-packs:pack-end core -->
<!-- context-packs:end sha256:0275947e8cbf -->

## Project

- Everything synced lives in `packs/`, a folder for each context pack. `packs/core/` is the one every repo and the workspace gets, installed as the `core` pack: the rules pasted into its block in `packs/core/pack.md`, and its docs in `packs/core/<name>.md`. Each other folder, such as `packs/typescript/`, is a pack for one stack or kind of project, which a repo installs only if it applies. agent-config installs none of them for itself.
- This repo syncs itself, with its own pack read from the working tree: its import pack, `context-packs/core/pack.md`, holds just `path: packs/core`. After changing `packs/core/` or moving the pin in `scripts/context-packs`, run `scripts/context-packs` and commit the result with the change; the tests fail until you do.
- `scripts/context-packs` runs [mjewell/context-packs](https://github.com/mjewell/context-packs) through npx, pinned to a version, to sync this repo: it's the version the tests check against. Other repos use the latest. The sync itself lives there.
- `skills/` holds skills personal to this setup, which may rely on its packs, such as `repo-brief` installing `core`. A skill meant for anyone using a tool goes in that tool's repo.
- Run the repo's own tests with `python3 -m unittest discover tests`.
- A skill's scripts are TypeScript that Node 22.18 or later runs directly, so write only TypeScript it can strip, and name the `.ts` file in each import. They import nothing outside the skill's folder, since an installed skill holds only that folder, and `npm run lint` fails on an import that breaks this. Run `npm install` once, then `npm run typecheck`, `npm run lint` and `npm test`, which the `test` workflow runs on every PR. The tests are `tests/<subject>.test.ts`, and they run each script as its own process or import a module the page uses.
- `packs/core/.evals/` holds, for each `core` doc, prompts that should and shouldn't make an agent read it, which run in `fixture/` beside them, a fake TypeScript repo, since `core`'s docs are about work in other repos. After changing a doc's `when`, run `scripts/context-packs eval` (or `eval core/<doc>.md` for one doc), and add a prompt for any task it should or shouldn't match. Sessions use your Claude Code login and cost tokens, so they aren't part of the tests.
- This repo's own pack docs are in `context-packs/project/`. Its packs are read in place, so `context-packs/gen/` would hold only the generated indexes of nested packs, and it has none.
