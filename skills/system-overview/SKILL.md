---
name: system-overview
description: "Build an interactive page showing how a system or codebase works: a map of its parts and its common flows step by step. Use when asked for a system overview, an architecture or flow diagram, or how a project's parts fit together."
---

# System overview

Done when:

- one HTML page, made from [`template.html`](template.html), is saved where the user said, or else beside the code it covers as `<name>.overview.html`, and is open in the user's browser;
- every flow and variation renders with every row and group open, which opens every `inside` too, and every map part and lane name opens its definition, with no script error;
- every command, argument, reply and file the page shows matches the code at the commits its header names, or for planned work, the doc it names.

An overview shows a system's shape, so a reader can talk about how it works and see where a change might pay off. Edge cases and full reasons stay in the spec and the code. Start everything small, so the structure reads at a glance, and let the reader open any part to see how it behaves.

Match the depth to what the reader wants from the page, and lean to medium detail. Every row, group, step detail and `inside` is one more thing that can be wrong and must be kept true, and too many bury what the reader came for. For a code review, show the parts the change touches down to the calls and data it changes, and the parts around them at the level of what they do. For a picture of the whole system, give each part a level or two of expansion, not every part nested inside it. A part that only gives context gets a row or two and no more. The reader sees the page when it's made, or the person sharing it does, and either can ask for more where they need it.

## 1. Read the system

Find its entry points, the parties that act in it (people, processes, agents, services, data stores), and any spec or design doc. Pick the common flows: the paths most runs take. Pick the variations people ask about, such as a failure, a refusal or a rarer path. Read the code behind each step you will show, since the page states it as fact.

Find out what the reader wants from the page, such as reviewing a change or learning the system. When the request doesn't say, judge from it: a request that names a PR is a review of that PR.

When agents drive the system by running a CLI one step at a time, also read [`references/agent-workflows.md`](references/agent-workflows.md).

## 2. Fill in the template

Copy the template and fill in its three places: the header, the map's SVG with the numbered list under it, and the `OVERVIEW` object. The comments in the template give the data's shape. The renderer and the styles stay as they are, so every overview looks and works alike. When a system needs something the template can't show, tell the user and propose the change to the template in this skill, so later overviews get it too.

### The map

- One map of the whole system: its parts as boxes, and who talks to whom as arrows. A list of parts says less than their interactions.
- Give the map one path to follow: the one most runs take, from what starts a run to what it leaves behind. Draw it thick, with the class `main`, and put a number on each of its arrows. Every other arrow stays thin. When a system has several common paths, number the one a new reader should learn first, and leave the others to the flow tabs.
- Under the map, list the path in words, one item per number: what happens, then the fact a reader needs about it.
- When one rule explains why the parts are split as they are, state it under the list in one line, with the class `takeaway`, such as "A job that runs a model can't write to the PR, and a job that can write runs no model." The arrows show the split but not its reason. Leave the line out when there's no such rule.
- When the system's work turns on one decision with a few outcomes, such as what to do with each finding, add a table with the class `outcomes`: a row for each outcome, what the system does, and an example. Otherwise the reader has to open several variations to compare them. Keep it to one decision and about five rows.
- Lay the map out so the path doesn't double back and no arrow crosses it. Run it left to right. Draw a party that many others talk to, such as GitHub, as a bar across the map, so each of its arrows is a short straight line. Put what the path's parts look up or report to below them.
- Every pair of parts that talk gets an arrow, unless it would cross the path however the boxes are placed. Say that one in the caption instead, so the map still tells the reader about it. Aim for a map that fits on a screen. When it runs out of room, move boxes, give two parts one arrow labelled with both things it carries, or let the map grow.
- When the whole system won't fit in one map a reader can follow, draw it with each subsystem as one box, then a map of each subsystem below it, under a heading that names it. Each is another `<svg class="map-svg">` in the map's section, in a `<figure>` of its own that also holds its numbered list.
- Group the boxes in labelled bands by where they run, each with a one-line note on what it does there. Label every arrow with what it carries. A band may hold a smaller band that groups parts of one sort, such as the subagents of one run.
- Put each band's name and note at its top left, or at its bottom left when arrows come into the band from above, such as from a bar across the map. Route arrows around them and around each other's labels. Keep band notes short, and leave a gap between bands for the arrows that cross them. Check the map at full size: a label an arrow crosses is moved, or the arrow is.
- When the same parts run in more than one place, such as a run that happens in CI and on a laptop, draw them once in a band of their own, with an arrow from each place that starts them. Draw the files or folders they keep as data stores.
- Give each party one of the fixed kinds: `person`, `ours` (our code, no agent), `agent`, `ext` (an outside service) or `store` (a data store). The kind sets its mark everywhere: on the map, in a lane header and in the legend.
- A part whose code isn't on main yet says so in its sub line, such as "planned · JEL-302" or "pending · #42". Its arrows get the `future` class, which draws them dotted.
- When planned work adds parts to the path itself, leave them off the main map and give them a map of their own under it, headed with what changes. It shows the new parts and the ones they talk to, with its own numbers and list. Work that only adds a side part stays on the main map.
- Every part and every lane name gets a one-line definition in `parts`. A map part also names the flow that shows it step by step. A lane with no box on the map needs no flow.
- A lane may stand for several scripts that act as one party, such as the scripts of one CI job. Name it for the party, and list its scripts in its definition. When one job runs an agent as well as scripts, give the agent its own lane, and draw both in a band named for the job on the map.
- Define in `terms` each project word that has no box, such as a unit of work or a file the system keeps. A flow's row may use a project word only once the map or the terms define it.

### Flows

- Each common flow is a tab, as a sequence diagram: one step per row, lanes on the left, the step's line on the right. When two cases share most of their steps, make one a variation of the other, not a tab of its own.
- Label every arrow with what it carries: the command, the request, the event or the data. Put the reply in the same row, labelled with what comes back. Draw work inside one party as a box on its lane (`at`). Draw a refusal or a stop in the stop colour.
- When a call makes other calls or computes something before it answers, give the call its own row with no reply, then a row for each call it makes or each piece of work it does, then a row for its answer, drawn back to the caller, or to the party that uses it, such as a later CI job. Its exchange goes on its first row.
- Keep a flow's top level to the steps a reader needs to follow it, about a dozen. Put a stretch of detail, such as one party's back-and-forth with another, in a `group`: one step that sums it up as a single arrow and line, which opens to show its steps in place. A reader then sees the whole flow at once, and opens the part they care about. Opening a group fills in what happens inside it. What goes in and what comes out stay as they were. So the summary's first arrow is its first step's, and its last is its last step's last, with the same labels. For example, a group in which a party starts an agent ends with the agent reporting back, when it does. When one party starts every step of a group, such as a script that calls several services in turn, its summary may instead be work on that party's lane (`at`).
- A flow reads the same with its groups closed. When a party acts in a row, the last thing that reached it is on a row the reader can see. A closed group shows only its summary's parties, so a step that hands something to another party stays out of the group when a later row has that party act on it.
- When one step stands for a whole flow shown in another tab, such as a CI job that runs the review flow, give it `flow`, so its row links there instead of repeating it.
- When a reader needs to see what one party's parts do during a step, give the step an `inside`: a nested sequence of that party's parts, which its opened row offers last. Choose by how the reader thinks of the detail. A flow they would read on its own, such as the local review a CI job links to, is a tab, linked with `flow`. The same flow at a finer level, such as how a controller handles one request, is an `inside`.
- Add an `inside` only where the reader's goal needs that party's parts, such as a step whose inside a PR under review changes. Its lanes are the party's parts, plus the parties outside it that they talk to, marked `outside`. It follows the rules for a flow's steps, and the flow's variations reach its steps by their ids. It breaks down one end of the step's arrow, so work on one lane (`at`) can't have one: show that work's detail as pseudocode.
- Mark a run of steps that repeats with `loop` and `loopEnd`, saying what ends it, such as "until every doc found is read". Without the frame, steps that run many times read as steps that run once.
- Each row's line is one sentence saying what the step means, in words the reader already has. A reader who looks only at the lanes can follow the flow, and so can a reader who looks only at the lines.
- Give each flow the variations a reader would ask about: a party that fails, stops partway, is wrong or is refused, and how the system recovers. A flow usually has several.
- A variation shows a change to the typical path: the steps it adds are highlighted, and the steps it skips fade. The reader learns the common path once. The renderer ends each variation's line with a link to the path it's compared with.
- A variation is a path some runs take, such as a failure, a refusal or a re-run. The typical path and the variations about it show the code on main, so the page is true today. Only a planned flow's own tab differs, and its name says so.
- When an open PR or a planned ticket changes a path, show that as a variation of its own, named for both, such as "With #202" or "The mapping is bad · JEL-303". Give the PR's typical run a variation of its own, such as "With #202", and build its other paths on it with `from`, such as `from: 'w202'`. A variation with `from` applies its ops to that one's steps, and highlights only what differs from it, so the PR's changes show once, in its own variation. Add one only where the PR changes something a reader would ask about.
- When planned work adds parties to a flow, give it a tab of its own instead, since a variation would put its lanes in among all of the flow's. Name the tab so it's clear the work isn't on main, such as "A re-run, with replies (planned)", and say in its lede what is on main and what isn't. Its typical path is the planned one. Sum up the part of the run that stays the same in one step, linked to its tab with `flow`.
- A PR's or ticket's own variation opens its line with where the work stands: "Draft.", "In review." or "Planned.". Take it from the PR or the ticket itself, not from the request, since a reader checks the page against them. The header names each PR and ticket the page shows. It says that each flow shows main, and that a variation or tab named for a PR, a ticket or planned work shows a path as that work would change it. Its last line names the commit each PR was read at, beside main's, and the doc each planned ticket's steps come from, such as "from main at `abc1234`, with #42 at `def5678`, and JEL-302's steps from its PRD".
- A lane shows only when a row of the path shown uses it, so a party a PR adds appears only in that PR's variations.
- Change a step in place when the same party still makes the same call to the same party, and only what it carries or gets back differs, such as a charge that comes back declined. The row keeps its number and arrow, and shows the variation's step with a changed badge. When the call, a party or the step's purpose differs, such as the shopper seeing "card declined" in place of "order confirmed", skip the step and add the new one.
- A refusal is a variation, never part of the typical path. In it, the refused exchange comes first, then the fix, then the exchange that's taken.
- Under the grid, give the flow's takeaway in one line.

### Step detail

An opened step shows what its line and arrow can't. Most steps are a party sending something and getting a reply, and a list of their checks only restates the arrow in harder words. Each step gets one of these:

- **An exchange** (`ex`), when a party sends something: a command, a request, a call or a post.
  - Give what is sent in its full form, with placeholders for its arguments, such as `read [page]` or `doc finder <n> <path> [page]`. Drop a prefix every command shares, and define it in the terms. When a command takes no arguments, say where its input comes from, such as "reads answers/found.json".
  - A prompt, whether a party sends it or a reply prints it, is summarized as its task in a few words, such as "the picker's task: follow the pointers that could govern the change". The full text stays in the code.
  - The reply is one line of at most about fifteen words, saying what comes back, such as "says how big the change is, and tells the orchestrator to start the picker". That line is the whole reply: real output appears only as a sample of data the step decides on, below. The arrow already names the message, so the reply shows only what kind of thing comes back. When nothing comes back, such as a metric sent or env vars handed to the next step, give only what is sent: the arrow has no reply either.
  - Give a concrete sample only of the data the step decides on, such as a line a party judges and the answer it writes. Put each sample on lines of its own, shaped like the data, never inside a sentence:

    ```
    AGENTS.md:  followed docs/testing.md    "Before changing tests, read docs/testing.md."
                skipped  docs/releasing.md  because "the change makes no release"
    ```

    Say what each part of a sample is, so the reader never decodes a format: "each named with the command that prints it, such as `doc finder 1 docs/testing.md`". Put that in the step's line or a reply line, not inside a file box, whose lines keep their shape and don't wrap.

    The page shows all text as written, except that backticks mark code. So a sample of Markdown, such as a comment body, shows its `**` as sent.
  - A file a party writes is a box of its own (`# path`), its content summarized in a few lines.
  - End with a line (`→`) for each change the step makes, saying what it is for: "marks the page shown, so `found` can refuse an unread page", not only a file's path.
- **Pseudocode** (`pc`), when a step computes something, such as packing, merging, pricing or matching: how the data changes, in at most five lines.
- **Neither**, when a step does neither: only its line.

When a step receives something and checks it, say short checks in its line, such as "refuses an answer while a page of its docs is unread". When the checks are the point of the step, give them a row of their own, as work inside the party, with pseudocode of what is checked.

Add a `why` only where a reader would ask "why this way?" and the code doesn't answer. At most one row in four has one. A `why` that gives a fact, such as a measurement from a real run, beats one that restates the step.

A step may also list `refs`, the places in the code it lives, which a button on the page shows. They're optional: add them when the code has clear places to point at.

Pseudocode is code with the detail taken out. It doesn't have to run, and it doesn't have to call methods that exist. Write it as if the abstractions you need already existed, at the level the step is described at, and name each for the concept it stands for. Each line is a statement: a call, an assignment, a condition or a return. Leave out checks, types, error handling and logging. A line that reads as an English sentence belongs in the step's line instead.

```
for line in cart.lines:
  price = catalogue.price(line.item) * line.quantity
  total += price - discountFor(line, customer)
order = { lines: cart.lines, total }
```

### Leave out

- Tables that cross every behaviour with where it lives, or list every command or state file. They're complete but not skimmable, and the spec already holds that detail. The table of one decision's outcomes, under the map, is the only one.
- Lists of candidate changes. Those come up in a conversation about the overview.
- A section on the files and how they import each other. It made pages harder to take in, and a step's `refs` already point at the code.

## 3. Check it

Open the page. In each flow, open every row and group, which opens every `inside` too, and step through every variation. Click every map part and every lane name. The renderer throws on a missing definition, an unknown lane, a variation that names a missing step, a change that moves an arrow, a group whose summary's arrows aren't its first and last steps' arrows, with their labels, and isn't work on the one party that starts them all, a party that acts after only a closed group's hidden steps reached it, or a map whose numbers don't match its list, so a page with no script error has none of those. Then check each command, argument and reply against the code once more, and open the page for the user. Tell them which areas you kept shallow, one line each, so they can ask for more where they need it.
