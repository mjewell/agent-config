## Reads

- Write a skill that checks each migration against our rules, with a script that gives each file to a subagent.
- Add a step to the review script that starts a subagent to group the findings, and checks the groups it sends back.
- Rewrite the prompt we give the subagent that picks which files to check.

## Skips

- Write a skill that summarizes yesterday's commits.
- Add a CLI flag that prints the review's findings as JSON.
