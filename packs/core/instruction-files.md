---
when: Adding or changing a rule, an instruction file (AGENTS.md, CLAUDE.md) or a pack doc
---
# Instruction files and pack docs

Use the guidance here whether or not the `pack-rule` skill is installed. The skill can help with placement and verification.

If a rule already covers the lesson, find out why it didn't help. If the agent missed the doc, check its `when` and the path to it. If the agent read the rule and misunderstood it, sharpen the wording. Leave a rule that already works alone.

After editing a pack, run the repo's sync command. Check that the rule reaches the agent for a task it covers and leaves room for a similar case where it doesn't apply.

## Where a rule goes

A rule that fits an existing pack goes in that pack, at its source. Leave generated copies to the sync command. A rule that holds across repos but fits no existing pack goes in a new pack, which each repo installs only if it applies.

Project-specific rules go in the repo's own instruction file or docs. They cover only what's structurally unique to that project — its architecture, commands, and environment quirks — never general working rules.

## How it's written

Instruction files state the current rule or fact, never the history of what changed. They describe a pattern in general terms rather than pointing at files that show it, since a committed doc outlives the files it names and the pointer goes stale unnoticed. Writing used right away, such as a plan or a handoff, can point at files, since they're still where it says. So can a doc whose `when` covers changing the files it names, such as one on why a module works the way it does. Every change to those files brings the agent to the doc, so a moved or renamed file is caught in the same change.

Illustrate a rule with a general case, not one taken from a particular codebase or framework, such as a named field or one language's idiom. A reader without that context can't tell what the example stands for, and an agent may treat it as the whole rule. A project's own docs, or a pack for one stack, can draw on that project or stack, since everyone reading them works in it.
