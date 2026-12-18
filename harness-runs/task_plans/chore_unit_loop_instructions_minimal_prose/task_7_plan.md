### Task 7 — Bring the unit loop's opening, bindings and routing to the bar

**Goal:** Cut the ownership notes at the top of `unit_loop_core.md` and state its token, binding and routing rules directly.

**Depends on:** Task 2, which recorded the loop's maintainer notes in `docs/instruction-files.md` → `## 3. The unit loop`, and Task 4, which already replaced the paragraph above the binding table.

**Where this task stops.** It edits the file from its first line to the end of `## Layer routing table`. Task 8 owns `## The unit loop`. Task 9 owns `## The test-run rule` and `## Substitution table`.

**The bar.** `plugin/agents/layer-implementer.md` → `## Minimal prose — every line carries a rule`. The reader is the agent that runs the file. Keep every instruction, fact and edge case it acts on. No heading changes.

### Targets

- `plugin/instructions/unit_loop_core.md`

**Work:**

- [ ] **Opening.** Replace the first two paragraphs with: `Run this loop over the readiness index of the substitution row your phase names: pick the next unit, route it to a layer, dispatch an implementer, review it when <per_unit_review> is on, commit, repeat.` Keep the blockquote's first sentence, without its rule citation, and cut its second.
- [ ] **`## Resolved values`.** Lead-in: ``Mode-contract **bindings** resolve from the binding table of the fork you were dispatched via. Every other `<…>` name the table below does not declare resolves as `### Placeholder resolution` states.`` Reword the `<layer_names>` row to ``| `<layer_names>` | config value | `layers[].name` — the values a `_(layer: …)_` tag carries. Pass a name to the agent unchanged, as a dispatch argument. |`` Cut `the two values ## Layer routing table passes` from `<layer_path_map>`, keeping what the token is. The other rows stay.
- [ ] **`## Mode contract — bindings this file uses`.** Delete the `Used at` column: each step below names the binding where it applies. Keep the three rows with their meanings. Cut the two paragraphs after the table.
- [ ] **`## Layer routing table`.** Cut the explanation after `Do NOT open the detail file to route`. Keep the table. Reduce the rest to four statements: work in no other layer's path goes to the layer whose `path` is `"."`, and a configuration with no such row goes to `<escalate>`, never to an invented layer, a widened path or an edited configuration; the `Reviewer` column applies only when `<per_unit_review>` is `on`; a `**Task K**` entry carries one layer; a comma-joined tag on a `**Finding K**` or `**Test K**` entry runs its layers in the order listed, never re-sorted, each through steps 3 and 4, with one commit after the last.

**Kept, and who needs it:**

| Kept text | Agent that goes wrong without it |
|---|---|
| The fork's bindings are in effect here | An orchestrator that reached this file through another family's core and takes that family's values. |
| `<typecheck_cmd>` of exactly `<none>` means no type check | An implementer that runs the literal `<none>` as a command. |
| `<tree_guards>`: absent means none | An implementer that treats a missing key as an error. |
| Never open the detail file to route | An orchestrator that fills its context with every detail file. |
| The missing catch-all row goes to `<escalate>` | An orchestrator that invents a layer name for a root file. |
| One commit after the last layer | An orchestrator that commits each layer and ticks the entry early. |

**Verification:**

- `git diff HEAD -- plugin/instructions/unit_loop_core.md` touches no line from `## The unit loop` on, and no heading.
- The deleted `Used at` column takes no fact with it: every use it lists is stated by the step or section it names. The plan compared the two, and Task 8 lists the facts those steps must keep.
- Each removed maintainer note is in `docs/instruction-files.md`, section 3.
