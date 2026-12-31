# Work not on main

For a page that shows an open PR or a planned ticket. The typical paths and the maps stay true of main, so a reader can rely on them today, and everything else says what it is.

## On the map

- A part that isn't on main says so in its sub line, such as "planned · JEL-302" or "pending · #42". Its arrows get the class `future`.
- When the work is a run of its own, such as a worker that sends receipts, give it a path of its own, named for its PR or ticket. Its first step says where the work stands.
- When the work adds parts to a path that is on main, leave them off the main map. Give them a map of their own under it, headed with what changes. It shows only the new parts and the ones they talk to, with its own path, and its caption says what stays the same.

## In the flows

Show the work only where it changes something a reader would ask about.

- **It changes steps of a flow:** give its typical run a variation, such as "With #202". Build its other paths on that one with `from`, so each highlights only what differs from it. Name each for its case and its PR or ticket, such as "The mapping is bad · JEL-303".
- **It adds parties to a flow:** give it a tab of its own, since a variation would put its lanes in among all of the flow's. Its name says it isn't on main, such as "A re-run, with replies (planned)", and its lede says what is on main and what isn't. Its typical path is the planned one. Sum up the part of the run that stays the same in one step, linked to its tab with `flow`.

## Say where the work stands

- Each variation's line opens with "Draft.", "In review.", or "Planned." for a ticket with no PR yet. Take it from the PR or ticket itself, not from the request, since a reader checks the page against them.
- The header's sentence names each PR and ticket the page shows, such as "a worker, in review in #42, sends receipts".
- The header's last line names the commit each PR was read at, beside main's, and the doc each ticket's steps come from, such as "From main at `abc1234`, with #42 at `def5678`, and JEL-302's steps from its PRD". When readers can't open that doc, say so, and put what they need from it on the page.
- Say what isn't decided yet where the reader meets it, such as "Which job runs it isn't decided" in a part's definition. Otherwise the page reads as if it were settled.
