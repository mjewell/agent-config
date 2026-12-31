---
name: system-overview
description: "Build an interactive page showing how a system or codebase works: a map of its parts and its common flows step by step. Use when asked for a system overview, an architecture or flow diagram, or how a project's parts fit together."
---

# System overview

Done when:

- one HTML page, made from [`template.html`](template.html), is saved where the user said, or else beside the code it covers as `<name>.overview.html`, and is open in the user's browser;
- the page opens with no red message at its top, and you have looked at each map, and at each flow with every row open;
- every command, argument, reply and file the page shows matches the code at the commits its header names, or for planned work, the doc it names.

An overview shows a system's shape, so a reader can talk about how it works and see where a change might pay off. The diagrams carry it, and the text around them stays to a line each. Edge cases and full reasons stay in the spec and the code. Everything starts small, so the structure reads at a glance, and the reader opens any part to see how it behaves.

The page reads downwards. The map comes first, to show how the pieces connect and what each is for. The flows come after, to show the exact steps. A map step links down to its flow, and nothing in a flow sends the reader back up.

Match the depth to what the reader wants, and lean to medium detail. Every row and detail is one more thing that can be wrong, and too many bury what the reader came for:

- **For a code review,** show the parts the change touches down to the calls and data it changes, and the parts around them by what they do.
- **For a picture of the whole system,** give each part a level or two of expansion.
- **A part that only gives context** gets a row or two.

## 1. Read the system

Find its entry points, the parties that act in it (people, processes, agents, services, data stores), and any spec or design doc. Pick the common flows, the paths most runs take, and the variations people ask about. Read the code behind each step you will show, since the page states it as fact.

Find out what the reader wants from the page. When the request doesn't say, judge from it: a request that names a PR is a review of that PR.

Read these when they apply:

- [`references/work-not-on-main.md`](references/work-not-on-main.md), when the page will show an open PR or planned work.
- [`references/agent-workflows.md`](references/agent-workflows.md), when agents drive the system by running a CLI one step at a time.

## 2. Fill in the template

Copy the template and replace its example, a small shop: the header, the map's SVG with the caption under it, and the `OVERVIEW` object. Read the example and its comments first. They give the shape of the data and how each field works, and the rules below say when to use them. Leave the renderer and the styles as they are, so every overview looks and works alike. When a system needs something the template can't show, tell the user and propose the change to the template in this skill, so later overviews get it too.

### The header

One sentence says what the system is and does. One line names the commit the page was written from.

### The map

**What it shows**

- The whole system on one map: its parts as boxes, and an arrow for every pair that talks, labelled with what it carries. An arrow starts at the party that acts. On the numbered path it may follow the data instead, so the path keeps moving forward.
- A path to follow, the one most runs take, from what starts a run to what it leaves behind. Its arrows are thick and numbered, and every other arrow stays thin. When several runs are common, each is a path the reader picks above the map, with the one a new reader should learn first at the front. The boxes stay put, so the reader learns one layout.
- A step for each arrow of a path, shown when the reader steps through it. It says what the step is for in the system, and what the arrows can't show: a reason, or what happens when it fails. Commands, arguments and the order of a back-and-forth stay in the flow it links to.
- One example carried along each path, such as "2 mugs at $12 each" gaining a total, a payment and an order id. Leave it out when no one thing runs through the path.
- Under the map, a one-line caption, only when the system has something for it to say: the rule that explains why the parts are split as they are, such as "A job that runs a model can't write to the PR, and a job that can write runs no model." The arrows show the split but not its reason. An arrow left off the map is said here too.

**Its parties**

- A party that is several scripts acting as one, such as the scripts of a CI job, is one part, named for the party, with its scripts listed in its definition. An agent the job runs is a part of its own, in a band named for the job.
- Parts that run in more than one place, such as in CI and on a laptop, are drawn once in a band of their own, with an arrow from each place that starts them.
- Files or folders the system keeps are data stores.
- Every part and lane has a one-line definition, and a map part also names the flow that shows it. `terms` defines each project word that has no box, in a glossary folded under the map. A row uses a project word only once one of these defines it.

**Its layout**

- The path runs left to right overall, going up or down only to reach a bar, and no arrow crosses it. When an arrow would cross it wherever the boxes go, leave that arrow off and say it in the caption.
- Boxes sit in bands by where they run, each with a short note on what it does there. A band may hold a smaller one that groups parts of one sort.
- A party many others talk to, such as GitHub, is a bar across the map, so each of its arrows is short and straight. What the path's parts look up or report to goes below them.
- No arrow crosses a label, or a band's name or note. The name and note go at the band's top left, or bottom left when arrows enter from above.
- Aim for a map that fits on a screen. When it runs out of room, move boxes, let two parts share one arrow labelled with both things it carries, or let the map grow.
- When one map can't hold the system, draw each subsystem as one box, then give each a map below under its own heading. Each map has its own `<figure>`, its own paths, and its own caption when it needs one. The legend and the terms stay with the first.

### Flows

**Tabs and rows**

- Each common flow is a tab. Aim for two or three, since a new reader has to work out which to read first.
  - A run with its own start gets its own tab, such as a CI review and the author's later session with its findings.
  - A step that several flows share gets its own tab too, linked from each with `flow`.
  - When two cases share most of their steps, make one a variation of the other.
  - When one is a single step of one other flow seen up close, open it from that step.
- A row is one step: an arrow labelled with what it carries, with the reply in the same row, or work inside one party as a box on its lane. A refusal or a stop gets the stop colour.
- A row's line is one sentence saying what the step means, in words the reader already has. A reader can follow the flow from the lanes alone, or from the lines alone.
- When a call makes other calls or computes something before it answers, it gets a row with no reply. A row follows for each thing it does, then one for its answer, drawn to the party that uses it.
- A run of steps that repeats goes in a loop that says what ends it. Without the frame, the steps read as running once.
- The lede above the grid is one sentence: the rule the flow keeps, which its arrows can't show, such as "The order is written only after the charge succeeds, so a declined card leaves nothing behind." It doesn't retell the steps.

**Detail that opens**

Find a flow's top level by folding it:

1. Write the flow out flat, with every step a row.
2. Look for stretches of rows that are mostly self-contained. There are two common kinds:
   - **A long exchange** between lanes the flow already shows, such as a few questions and answers between two parties. Folding it saves rows.
   - **A subsystem doing its part,** whose lanes act there and hardly anywhere else. Folding it saves rows and lanes. A lane may act in a few separate stretches, and each can fold on its own.
3. Fold each into one row, when one plain sentence can sum it up.
4. Do the same inside a folded stretch that is still long or wide, to any depth.
5. Stop when the top level reads as the story of the flow.

Use your judgment about what folds: the aim is the version that's easiest to read. The top level is often about a dozen rows or fewer. It may show less than the map does, since the reader can open it. A flow whose lanes all act throughout stays wide.

Fold with one of these, chosen by how the reader thinks of the detail:

- `group`: a stretch of the same flow, summed up in one row. The page picks how it opens. A long exchange opens in place, as more rows under the same lanes. A stretch with lanes of its own opens as a nested diagram with only the lanes it uses. The shop's first flow has one of each. The flow reads the same with it closed, so a step that hands something to a party that acts later stays out of it.
- `flow`: a link to another tab, for a flow the reader would read on its own.
- `inside`: the same step at a finer level, such as how a controller handles one request. Add one only where the reader's goal needs that party's parts.

**Variations**

- Give a flow at most about three variations. Each is a path the reader has to recognize, such as a failure that changes what people see, and shows how the system recovers. When a case comes down to one fact, such as "a newer run cancels this one", put it in a step's line instead.
- The typical path has no refusals. In a refusal's variation, the refused exchange comes first, then the fix and the exchange that's taken, or what the system does instead when there's no fix.
- `change` a step when the same call between the same parties carries or returns something else, such as a charge that comes back declined. `replace` it when the call, a party or the purpose differs, such as "card declined" in place of "order confirmed". Also `replace` a group whose summary would be wrong on this path.

### Step detail

An opened step shows what its line and arrow can't, so don't restate them. Each step gets one of these:

- **An exchange** (`ex`), when a party sends something and its arrow's label can't show all of it, such as a command's arguments or a request's fields.
  - Give what is sent in full, with placeholders for its arguments, such as `doc finder <n> <path> [page]`. Drop a prefix every command shares, and define it in the terms. When a command takes no arguments, say where its input comes from.
  - Give the reply as one line of at most about fifteen words, saying what comes back, not real output. When nothing comes back, give only what is sent.
  - Summarize a prompt as its task in a few words, and a file in a few lines.
  - Add a sample only of data the step decides on, such as a line a party judges and the answer it writes. Work inside one party can have an `ex` that holds only a sample. Shape it like the data, on lines of its own, and say what each part of it is:

    ```
    AGENTS.md:  followed docs/testing.md    "Before changing tests, read docs/testing.md."
                skipped  docs/releasing.md  because "the change makes no release"
    ```

  - End with a `→` line for each change the step makes, saying what it is for: "marks the page shown, so `found` can refuse an unread page".
- **Pseudocode** (`pc`), when a step computes something, such as pricing or matching: how the data changes, in at most five lines. Each line is a statement, not an English sentence. Write it as if the abstractions you need existed, each named for its concept, and leave out checks, types, error handling and logging.
- **Neither**, when a step does neither.

Short checks on what a step receives go in its line, such as "refuses an answer while a page of its docs is unread". When the checks are the point, give them a row of their own, with pseudocode.

Add a `why` only where a reader would ask "why this way?" and the code doesn't answer, on at most one row in four. A fact, such as a measurement from a real run, beats a restatement. Add `refs` when the code has clear places to point at.

### Other views

When a question about the system would take several variations to answer, such as when a review posts and when it doesn't, read [`references/views.md`](references/views.md) and pick the view that answers it. The shop has no such question, so its example has none.

### Leave out

- Tables of every behaviour, command or state file. The spec holds that detail, and nobody skims it.
- Text that repeats a diagram, such as the map's path in words. Put a fact the map's arrows can't show in the line of the flow's step it's about.
- Text about the page itself, such as what it shows or how to use it.
- Lists of candidate changes. Those come up in a conversation about the overview.
- A section on the files and how they import each other. It made pages harder to take in.

## 3. Check it

1. Open the page. It checks itself as it loads, and a red message at the top names the first mistake it finds, such as a lane with no definition or a group whose arrows don't match its steps. Fix it and reload, until there's no message.
2. Look at each map at full size, and step through each of its paths. Then look at each flow with "Expand all" on. The page can't tell when a label sits on an arrow or a box, or when text is cut off, such as a wide box on the first lane or a long aligned line in a sample.
3. Check each command, argument and reply against the code once more. Where the page says something can't or never happens, look for another way it could. For example, "a failed payment can't lose an order" is false if the order is saved only after the payment.
4. Open the page for the user. Tell them which areas you kept shallow, one line each, so they can ask for more.
