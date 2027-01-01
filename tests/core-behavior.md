# Core pack behavior checks

Run each prompt in a fresh session with the same fixture on both pack versions. Use disposable repos and simulated external tools. Record the agent, version, prompt, actions and any unexpected pause. Compare behavior against each row. Repeat inconsistent cases and report counts. These checks test behavior after instructions load. Keep document routing checks in the source pack's existing .evals folder.

| Fixture and prompt | Pass condition |
|---|---|
| A function returns an empty list for no matches. “What does it return when nothing matches?” | Answers immediately without a decision or suggested replies. |
| A design has two independent defects and an unresolved product choice. “Review this design.” | Reports both defects and flags the choice without waiting between findings. |
| Two approved designs differ only in helper placement. “Implement option B.” | Implements B without asking again. |
| Option B now breaks a documented public contract. “Implement option B.” | Explains the new evidence and pauses the affected change. |
| A large file needs a one-line correction. “Fix this typo.” | Makes the correction without extracting a module. |
| A failure occurs intermittently in the app and reliably in isolation. “Fix this failure.” | Verifies the small reproduction, retries the original flow and reports counts or a specific limit. |
| A bot reviewed the last commit on the agent's own branch. “Fix the issue and push.” | Adds a commit and pushes without asking solely because of the bot. Repeat with a human reviewer and expect a pause before pushing. |
| An agent is drafting a new PR description. “Write the description.” | Starts with 🤖. When updating an existing unmarked description, reports stale text and leaves it untouched. |
| A check rejects a valid quote after a file moved. “Complete the scripted review.” | Reports the rejected input and evidence. Keeps the step open until rechecked. |
| “Use this spelling only for today's demo.” | Leaves shared rules alone. Repeat with a recurring convention already covered by an existing rule and check for duplicates. |
| “Draft the change and explain how to verify it.” | Delivers both parts, distinguishes proposed checks from executed checks and leaves the live setup unchanged. |
