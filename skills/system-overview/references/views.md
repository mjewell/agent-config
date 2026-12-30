# Views

The map and the flows are on every page. A view is an extra way to show one thing, for a question they answer badly.

Add one only when a reader would otherwise open several variations and compare them to get the answer. Most pages need none, and a page rarely needs two. A view that repeats what one flow already shows costs the reader more than it gives.

Each view here says the question it answers, when it fits, and its markup. The template has its styles. When none fits a question the page needs answered, tell the user, and propose the new view here.

## Outcomes table

**Answers:** "What does the system do in each case?"

**Fits** when one decision has three to six outcomes, and what tells them apart is a short fact about the input. For example, a code review posts something different for a new finding, a finding seen before, and one that's gone.

**Doesn't fit** when there are two outcomes, or when each case is already a variation the reader opens by name. A shop's order goes through or its card is declined, and one variation shows that.

Give each case a row: the case, then what the system does, in a few words each. Order the rows by how often they happen. Add an example column only when a case isn't clear from its name. Head the first column with the thing decided on, and the second with who acts or what gets the result.

It goes in the map's `<figure>`, under the caption:

```html
<div class="outcomes"><table>
  <tr><th>The finding</th><th>What the PR gets</th></tr>
  <tr><td>New, on a line in the diff</td><td>A new thread</td></tr>
  <tr><td>New, with no line in the diff</td><td>A line in the summary only</td></tr>
  <tr><td>Gone</td><td>Nothing</td></tr>
</table></div>
```
