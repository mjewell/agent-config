# Agent workflows

For a system where agents do the work by running a CLI one step at a time: a step script or wizard that prints each next step, checks what agents hand in, and refuses what fails. The reader needs to see what each agent is asked to do, what it hands in, and what the script checks.

## Lanes

- The agent that starts the work, often called the orchestrator, is an `agent` lane. It usually relays: it runs the script and starts the subagents the script names.
- The script is an `ours` lane. Each kind of subagent is an `agent` lane of its own, with what it runs on as its subtitle, such as a model or "one per unit".
- A subagent starting is an arrow from the orchestrator to its lane, labelled with the one-line prompt it gets, such as "Run `brief picker`".

## Steps

- A command an agent runs is an arrow to the script, labelled with the command. Its reply comes back in the same row.
- A prompt the script prints is summarized as the task it sets, such as "the picker's task: read the change, follow the pointers that could govern it, search, hand in". The full prompt stays in the code.
- An answer an agent writes to a file is a file box, its content summarized to the decisions it records. Show a sample of the thing the agent judged, such as a pointer line in a doc, beside the answer, since that is what the step is about.
- A refusal is a variation: the refused exchange, the agent's fix as work on its lane, then the exchange that's taken. Summarize the refusal message to what's wrong and what to do.
- A queue the agent works through, such as docs served a few at a time, is a loop, labelled with what ends it.
- Files the script keeps to check agents, such as marks for each page it printed, appear only as `→` lines saying what they let the script check. Name the run folder and what it holds in the terms, not in each step.

## Why the protocol is shaped this way

Give a `why` where the script's design answers a question a reader will ask, such as why an agent gets doc names rather than their text: the script can't see an agent's transcript, so its own records are its only proof the docs were read.
