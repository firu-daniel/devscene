### Task 9 — Bring the test-run rule and the substitution table to the bar

**Goal:** Remove the citer list, the footnotes about where wording came from, and the repeated explanations of placeholder ownership, keeping every value a row supplies.

**Depends on:** Task 1 (the citer list is in `docs/instruction-files.md` → `## 1. Who cites each shared module`), Task 2 (the table's maintainer notes are in its `## 3. The unit loop`) and Task 8 (the steps these rows feed).

**Where this task stops.** It edits `plugin/instructions/unit_loop_core.md` from `## The test-run rule` to the end, and nothing above it.

**The bar.** `plugin/agents/layer-implementer.md` → `## Minimal prose — every line carries a rule`. The reader is the agent that runs the file. Keep every instruction, fact and edge case it acts on.

**Fixed text.** Every heading, except the one deleted below. The numbers of points 1 to 8, which agents cite. The table's column names, row ids and cell order. Row `G.4`'s `Readiness index`, `Detail file`, `Review prompt first line`, `commit unit` and `Heartbeat unit label` cells, which a test renders into real paths. The `Placeholder owner` cells, which `plugin/agents/layer-implementer.md` reads to find the phase order.

### Targets

- `plugin/instructions/unit_loop_core.md`

**Work:**

- [ ] **`## The test-run rule`.** Delete the `**Who may cite this.**` paragraph and its list. Point 1: keep the rule, its two exceptions and their limits; cut the sentence that repeats the targeted-test case. Point 4: keep all its bans and the Must Fix; cut `the guard run is the loop's, never the plan's`. Point 7: in **A failure**, keep the trailing-segment match and its example. Points 2, 3, 5, 6 and 8 stay.
- [ ] **`### Placeholder resolution`.** Replace with: bindings come from your fork's table, and an unbound one is a stop condition; every other `<…>` name in a row resolves from the `## Setup` of your flow's own entry core, the core your fork names, however many citations deep you are, and never from the file that cites this one; an unresolved path placeholder means you have not read that `## Setup`. Keep the row `E.3` example in two sentences, with **Resolve the folder; never pre-compute its shape.** Keep three local definitions: `<iteration>` is the loop's counter and not the `0` in row `E.3`'s index name; `<review_index>` is the next free file index; a path placeholder already ends in `/`. Cut the transitional clause and the list of quoted names.
- [ ] **The table and the notes under it.** In the cells, cut `(only family 1's core reaches this row)`, `the source loop's own wording` and similar history, and `, and the shared bottom-up rule`. Shorten the ⚠️ note to: pass this entry's `K`; the leading `N` is the walk position and can differ, and passing it ticks another finding. Delete the three footnotes and the paragraph on other families appending rows.
- [ ] **`### Named exceptions`.** Row A: keep what the commit stages and the literal `Task N committed: <sha> <subject>`. Rows A1.5.3 / A2.3 / C2.4: keep the parity gate and that `--plan` takes that review's own index. Row E.3: keep the gate, the merged index alone, the round suffix through the placeholders, the file name taken from the pointer, the layer tag, and the fix target; cut the **Heartbeat.** and the quoted safety-contract bullets, which repeat the table and step 3. Row UR-A: keep the severity note, the `--prefix` choice with its one read of the first paragraph, the numbering by `K`, the literal `Item N committed: <sha> <subject>`, and that `<finding_file>` is the reviewer's ground truth; cut **`--id <K>`.** and **Review prompt first line.** Row G.4: keep the new index each round and the already-cleared finding; cut **Index writer.**
- [ ] Delete `#### Shared — multi-layer fixes run bottom-up`, heading included. `## Layer routing table` states that order since Task 7, and no other file cites the heading. Keep `#### The fix rows — fix`.

**Kept, and who needs it:**

| Kept text | Agent that goes wrong without it |
|---|---|
| Point 5, a type check is not a test run | An implementer that reads point 1 and skips the type check. |
| Point 6's `Monitor` and `sleep` ban | An implementer that waits on a run moved to the background. |
| Point 8, with its Must Fix | A plan writer or reviewer that lets an unregistered tree-reading test through. |
| The `E.3` example | A user-review orchestrator that writes into the task flow's QA folder. |
| `Task N` and `Item N` literals | An orchestrator that emits another line than the Done summary looks for. |
| Every phase gate in the rows | An orchestrator that runs a parity or QA row in a repository with that phase off. |

**Verification:**

- `git diff HEAD -- plugin/instructions/unit_loop_core.md` touches nothing above `## The test-run rule`, and removes one heading.
- Every table row has as many cells as the header, and the fixed cells are byte-identical.
- For each of the eight rows, every value step 1 to step 6 substitutes is still in the row or its exception.
- `git grep -n -F -e 'transitional clause' -e 'footnote' -- plugin/instructions/unit_loop_core.md` prints nothing.
