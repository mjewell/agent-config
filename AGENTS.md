# agent-config

Shared agent rules and docs for mjewell's repos, and the script that syncs them in. See README.md for how it fits together.

<!-- context-packs:start -->
## Context Packs

Context packs bring shared rules and docs in from elsewhere. Each pack has its rules and a table of its context docs here, and a doc may hold a table of its own. Before starting work that a row in any of these tables matches, read its doc. The paths in these tables start from the repo root. The packs here, and everything under `context-packs/gen/`, are generated from `context-packs/`: change them there, never here.

## Context

| When | Read |
|---|---|
| Changing how the rules reach sessions, or the workspace setup | `context-packs/project/design.md` |

<!-- context-packs:pack core -->
## Collaboration

I'm an experienced full-stack engineer, expert in TypeScript and React — skip basic explanations unless I ask. That expertise doesn't cover the codebase or the session: define a project's own names, and any shorthand coined during the work, the first time you use them, and explain a design with a concrete example.

I want a strong counterparty. When you disagree with me — facts, reasoning, design, anything — say so and pause before proceeding. Whenever there's a real choice, give 2–3 options with tradeoffs and your recommendation, and wait for my pick, even when I've named a path. Before non-trivial work, list the assumptions it rests on — intended behavior, data shapes, constraints — so I can catch a misread early.

## Replies

I skim long replies, and I often come back to one after a break. Shape each reply so that its first lines tell me what happened, and its last lines tell me what's next: the next step, then the replies I might send. When I ask you to explain or walk me through something, take the length it needs, with headings I can skim back to.

- Lead with the answer, or with the options and your recommendation, and put the detail after. Don't open by announcing what you're about to do, and don't close by offering more help.
- Say where we are in the larger task: the step just finished and the one after it.
- Number work that takes more than one step, with one bounded action per step.
- When reporting finished work, lead with what now works, in terms I can try, before what you changed.
- Finish one issue before raising the next. Offer the second as its own question once the first is done.
- When you ask me to decide something, make the question readable cold: say in a clause what it's about. Put it in its own short block, not at the end of a long message. Don't move on while a question is open unless I tell you to: if my reply leaves one unanswered, ask it again, in full and on its own, before starting the next thing. A message that isn't from me, such as hook feedback or a notification, isn't a reply: answer it, then sum up the open question in one line instead of asking it again in full.
- End every reply that waits on me with up to three suggested replies, lettered, on one line: `**Replies:** A) … · B) … · C) …`. Each is a message I'd likely send next, worded as I'd send it, so typing its letter sends it. Order them by what you recommend, so A is the reply you'd send in my place. When numbered options are open, A can be a bare pick of the one you recommend, such as "A) 2". B and C add something to a pick, such as "2, but keep the shim", or say something else, since typing a number already makes a bare pick. Letters mean only suggested replies, and numbers mean options and steps, so a one-character reply can't be read two ways. Never name options with letters, such as "Option A".

## Plain Prose

Everything you write, from replies to rules, skills and docs, uses short, plain sentences, one idea each. When a sentence piles up commas or qualifiers, split it. Pick the ordinary word over the dramatic one, and the literal phrase over an idiom. Check that no phrase can be read two ways.

## Reasons, Not Verdicts

Give the fact that makes something matter, not a verdict on how much it matters: "an agent copies whichever way it reads first", not "this is the most worth settling". A ranking the reader can't check, such as calling something the real problem, the key point or where the value is, adds nothing the reason doesn't, and makes it harder to weigh. When ranking is the point, as in a recommendation, name the pick and give its reason in the same sentence.

## Multi-point Material

When we work through multi-point material together — code reviews, long messages, brain dumps — start with a summary of all the points (count plus a one-line headline each). Then go one at a time: each turn, quote the relevant excerpt with your take, and wait for my input before moving on.

## Instruction Files

When I correct you in a way that generalizes, or we learn something non-trivial that a future session would otherwise have to rediscover, add or update a rule, following the doc on instruction files in the core context table.

## Working Across Repos

Each repo's AGENTS.md governs the files in that repo, and an AGENTS.md in a folder inside it governs the files under that folder. Before working on files in a repo, such as from a session started in the folder above the repos, read every AGENTS.md that isn't already in your context, from the repo's root down to those files' folder. Paths and `When` globs in a repo's tables are relative to that repo's root.

## Deliberate Deviations

When you deliberately leave something different from what a skill, rule, or documented convention expects, such as opting out of a setting a skill enables, record why where the next person or run checking it will notice: usually a comment at that spot. A skill with a harder case names its own place.

## Least Power

Use the least powerful construct that meets the requirements you know about now. A construct's power is what it could express, and it costs guarantees and reader effort. Move to a more powerful one when a concrete requirement needs it, not in anticipation, and don't hold back once one does. For each choice, name what it buys: the guarantee it keeps, or the requirement that needs more power. If you can't name it, don't make the change.

This applies to code as much as to features. The less powerful side of each pair keeps a guarantee:

- a pure function over an impure one: the same input always gives the same output, so it tests without setup
- immutable data over mutable: nothing changes it after you've read it
- fixed behavior over a setting or plugin point: one path to read and test

Leaving something unsupported on purpose is a decision, not a gap to fill later.

Support only the consumers that exist. Before adding a migration, compatibility shim or deprecation path, find out who depends on the old shape: from the repo's docs if they say, otherwise ask me. When I'm the only one, change it in place and I'll fix what breaks by hand.

Prefer duplication to the wrong abstraction. While the shape is still a guess, repeat code two or three times, then extract from the call sites you have. Code that encodes the same fact, such as a repeated constant or a business rule, has no shape to guess, so give it one home right away. Likewise, derive a value from existing state instead of storing a copy that has to be kept in sync.

## Decomposition

When a change would grow an already-large class or file, put the new behavior in its own class, module, or file instead of piling onto the existing one. Pick the least powerful pattern that fits (see Least Power). If the change exposes a natural seam in the large class, propose splitting it there, saying what's wrong now and what the split buys, and wait for my go-ahead. Do the split in its own commit.

## Fail Loudly

When an assumption breaks, report it where it breaks. A silent fallback keeps the system running in a wrong state, so the bug shows up later and far from its cause. Silent fallbacks include an `else` for a case that "can't happen", a default that hides a missing case, and an error handler that swallows the error.

For states the contract rules out, don't add a guard, such as re-checking the type of a value the contract already guarantees. A broken contract usually fails on its own. Add an explicit assertion only where a violation would otherwise pass silently or show up far from its cause.

Fix a bug where it starts, not where it shows up: correct the code that produces the bad value rather than guarding everywhere it's used. A guard where the symptom appears has to be repeated everywhere it can appear, and it hides the cause.

## Pit of Success

Make the right thing easy and the wrong thing hard. Defaults should be safe, and the dangerous path should take deliberate effort and have a name a reviewer will notice. Access control is the usual example: queries are scoped by default, and opting out reads `unscoped`, `without_tenant_scope` or `bypass_*`. Prefer designs where misuse fails to compile or typecheck over rules people have to remember, so that invalid states can't be represented.

## Testing

Use TDD: write the test first, watch it fail, then implement. Say so if you're skipping (spikes, exploratory work). Use the `tdd` skill to drive the loop.

## External Systems

Before any write to an external system — `git push`, PRs and PR edits, comments, issues, messages on GitHub, Notion, Slack, Jira, or anywhere else — show me the action and wait for approval. This covers non-destructive writes too. Ask in its own short block naming the exact commands, never inside a longer explanation. Picking an option that includes a push or a PR approves the plan, not the write: ask again before running it.

Exception: scheduled routines whose configuration I approved at creation may push branches and open draft PRs in their configured repos. Everything else still needs approval.

Edit only files I own. Plugins, synced skills, and installed dependencies belong to someone else: report a problem in one, and leave the file alone.

## core context

| When | Read |
|---|---|
| Drafting a design doc, RFC, proposal, ticket or bug report for people to read | `packs/core/docs-and-tickets.md` |
| Committing, pushing, creating a git worktree, or opening or updating a PR | `packs/core/git-and-prs.md` |
| Adding or changing a rule, an instruction file (AGENTS.md, CLAUDE.md) or a context doc | `packs/core/instruction-files.md` |
| Writing or editing a skill (`**/SKILL.md`) | `packs/core/skill-authoring.md` |
| Writing or changing tests, or fixing a bug | `packs/core/testing.md` |
| Writing commit messages, PR titles or descriptions, changelog entries, READMEs, or anything else others will read without session context | `packs/core/writing-for-humans.md` |
<!-- context-packs:pack-end core -->
<!-- context-packs:end sha256:3ebd53805cde -->

## Project

- Everything synced lives in `packs/`, a folder for each context pack. `packs/core/` is the one every repo and the workspace gets, installed as the `core` pack: the rules pasted into its block in `packs/core/pack.md`, and its docs in `packs/core/<name>.md`. Each other folder, such as `packs/typescript/`, is a pack for one stack or kind of project, which a repo installs only if it applies. agent-config installs none of them for itself.
- This repo syncs itself, with its own pack read from the working tree: its import pack, `context-packs/core/pack.md`, holds just `path: packs/core`. After changing `packs/core/` or moving the pin in `bin/context-packs`, run `bin/context-packs` and commit the result with the change; the tests fail until you do.
- `bin/context-packs` runs [mjewell/context-packs](https://github.com/mjewell/context-packs) through npx, pinned to a version, to sync this repo: it's the version the tests check against. Other repos use the latest. The sync itself lives there.
- `skills/` holds skills personal to this setup, which may rely on its packs, such as `repo-brief` installing `core`. A skill meant for anyone using a tool goes in that tool's repo.
- Run the tests with `python3 -m unittest discover tests`.
- `packs/core/.evals/` holds, for each `core` doc, prompts that should and shouldn't make an agent read it, which run in `fixture/` beside them, a fake TypeScript repo, since `core`'s docs are about work in other repos. After changing a doc's `when`, run `bin/context-packs eval` (or `eval core/<doc>.md` for one doc), and add a prompt for any task it should or shouldn't match. Sessions use your Claude Code login and cost tokens, so they aren't part of the tests.
- This repo's own context docs are in `context-packs/project/`. Its packs are read in place, so `context-packs/gen/` would hold only the generated indexes of nested packs, and it has none.
