### Task 1 — Add the workflow park point to the layer implementer

**Goal:** Give `layer-implementer` the one behaviour a workflow park point needs: write nothing, read the branch tip, and return `implemented` when the stated change is there or a one-line `blocker` that opens `workflow park point: ` when it is not — so a planned `.github/workflows/` change parks the run instead of being committed and refused at the push.

**Source:** `plugin/agents/layer-implementer.md` → `### Semi-autonomous and autonomous modes`.

**What this task defines, for the later tasks to consume.** Two wire literals, spelled byte-for-byte here and nowhere invented downstream:

- the per-task-file section heading **`### Workflow change (applied by hand)`** — its presence is what makes a unit a workflow park point;
- the blocker line **`workflow park point: <detail file> → ### Workflow change (applied by hand) is not on the branch tip`**, where `<detail file>` is the repo-relative path of the per-task file the implementer was dispatched with.

**Where this task stops.** It does not say how a plan writes a park point (**Task 2**, `plugin/agents/task-plan-writer.md`), how a reviewer grades one (**Task 3**), or what question the autonomous flow writes when the blocker reaches `<escalate>` (**Task 4**, `plugin/instructions/plan_orchestration_instructions_autonomous.md`). It adds no backstop for an ordinary task whose work would edit a workflow file: such a slip still meets the unchanged push guard, as the story index's `## Context` states.

### Targets

- `plugin/agents/layer-implementer.md` — one new paragraph in `## Working modes` → `### Semi-autonomous and autonomous modes`, and one clause in `## Output contract` → `### Return fields` → `outcome`.

**Work:**

- [ ] In `### Semi-autonomous and autonomous modes`, immediately before the paragraph **The row-`G.4` check, before any edit.**, add a paragraph labelled **`**A workflow park point, in every mode.**`** stating, as direct instructions: a unit whose detail file carries a `### Workflow change (applied by hand)` section is a workflow park point, and no agent writes a file under the repository root's `.github/workflows/` for it; before any edit, read `HEAD`'s copy of every path that section names (`git show HEAD:<path>`; for a deletion, that the path is absent at `HEAD`) and compare it with the change the section states; when every stated change is present, change no file and return an `outcome` of `implemented` — the commit step lands the readiness index alone; when any is missing, change no file and return an `outcome` of `blocker` whose line is exactly `workflow park point: <detail file> → ### Workflow change (applied by hand) is not on the branch tip`, with `<detail file>` the repo-relative path you were dispatched with. The paragraph changes nothing `${CLAUDE_PLUGIN_ROOT}/instructions/unit_loop_core.md` → `## The test-run rule` states, and restates none of it.
- [ ] In the same paragraph, one sentence: a workflow park point's `**Verification:**` bullets are met by the `HEAD` comparison above, never by writing the file — so a park point never yields a `**Deviations from plan:**` note for the file it did not write.
- [ ] In `### Return fields`, extend the `outcome` bullet's `blocker` clause so it names the park point as one of its cases (*"… `blocker` for everything else — the default, a workflow park point whose change is not on the branch tip included, and …"*), keeping the field's one-line `blocker` shape unchanged — the return schema `plugin/schemas/layer-implementer.return.json` is not edited.

**Verification:**

- `grep -n 'A workflow park point, in every mode' plugin/agents/layer-implementer.md` prints the new paragraph's label line, and `grep -n 'Workflow change (applied by hand)' plugin/agents/layer-implementer.md` prints its lines; each literal is spelled exactly as **What this task defines** above.
- `grep -rn 'workflow park point: ' plugin` prints hits only in `plugin/agents/layer-implementer.md` at this point — Task 4 adds the one consumer.
- The paragraph adds no new outcome value and no new return field: `git diff -- plugin/schemas/layer-implementer.return.json` is empty, and the `outcome` values the `### Return fields` bullet lists are unchanged.
- Read the paragraph against `.claude/context/plugin.md` → `## Writing agent prose`: every sentence is a direct instruction the implementer acts on, with no rationale and no restatement of a rule another file owns.
