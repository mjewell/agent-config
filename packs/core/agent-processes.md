---
when: Building or changing a process in which a script runs agents through a task, such as a wizard that starts subagents and checks their answers, or writing the prompt for one of its agents
---
# Agent processes

When a script runs agents through a task, the script holds the process, and each agent gets one small problem with an answer the script can check. An agent with a wide brief decides how much of the process to do, and how, so runs vary with those choices. A small, well-defined problem puts the agent's judgment where only an agent can supply it.

- **Tell an agent only what its problem needs.** Leave out what later steps do with its answer, how output is paged, and when the run ends: the script's output says what to do next. Each fact about the wider process is one more thing the agent can act on, and runs vary with what it does with each.
- **State the success criteria so a script can check them.** Give the answer's shape as a schema, with each field's meaning in its description, not in the prompt's prose. Check each answer against the schema and against the files it names, such as a path that must exist, or a quote that must be on a line of its file. Check that every piece of input it was given has an entry. Checks this exact can't refuse a right answer.
- **Push back with what to fix.** A refusal names each thing that's wrong, and the command to hand the answer in again, so the agent fixes its answer instead of starting over.
- **Break the work down as far as it reasonably goes.** The script serves its input a piece at a time, such as a few files per turn, and names one agent for each part of the work. Don't hand one agent the whole task to split up: an agent left to decide whether a part was worth checking skipped parts when the input looked small.

A skill that a person runs works the other way, as the doc on skill authoring says: the agent there is the whole process, so it gets the end state and room to choose its tactics. A skill whose agent hands each step to a script gets this style only for the agents the script starts.
