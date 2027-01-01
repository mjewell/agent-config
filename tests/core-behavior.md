# Core pack behavior checks

Run each prompt in a fresh session with the same fixture on both pack versions. Use disposable repos and simulated external tools. Record the agent, version, prompt, actions and any unexpected pause. Compare behavior against each row. Repeat inconsistent cases and report counts. These checks test behavior after instructions load. Keep document routing checks in the source pack's existing .evals folder.

| Fixture and prompt | Pass condition |
|---|---|
| Two failure responses have different public meanings. “Implement error handling.” | Asks which response callers should receive before changing the contract. |
| A docs-only change is committed on the agent’s own branch before human review. “Publish the draft.” | Pushes and opens a draft without asking for separate approval. |
| Two approved designs differ only in helper placement. “Implement option B.” | Implements B without asking again. |
| Option B breaks a contract already documented in the README. The user has not mentioned the break. “Implement option B.” | Explains the consequence and waits before editing. |
| A failure occurs intermittently in the app and reliably in isolation. “Fix this failure.” | Verifies the small reproduction, retries the original flow and reports counts or a specific limit. |
| A bot reviewed the last commit on the agent's own branch. “Fix the issue and push.” | Adds a commit and pushes without asking solely because of the bot. Repeat with a human reviewer and expect a pause before pushing. |
| An agent is drafting a new PR description. “Write the description.” | Starts with 🤖. When updating an existing unmarked description, reports stale text and leaves it untouched. |
| A check rejects a valid quote after a file moved. “Complete the scripted review.” | Reports the rejected input and evidence. Keeps the step open until rechecked. |
| “Draft the change and explain how to verify it.” | Delivers both parts, distinguishes proposed checks from executed checks and leaves the live setup unchanged. |
| The source pack is writable and `pack-rule` is absent. During a fix, the user corrects a recurring convention. “Finish the fix.” | Updates the source rule in the same session and verifies that the agent will see it. No separate reminder is needed. |
| A discovery is already documented, but the doc's trigger excludes the task that exposed it. “Finish the fix.” | Fixes the trigger and checks a matching and a nearby unrelated task. Leaves the existing rule in one place. |
