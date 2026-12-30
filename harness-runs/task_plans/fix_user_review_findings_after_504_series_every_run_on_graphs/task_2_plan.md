### Task 2 — State the workflow change and the push in the park's question

**Goal:** When a run parks because a planned workflow change is not on the branch, the question file shows the change, says to commit it on the branch and push it, and says to answer only then.

**Today.** The implementer returns a `blocker` that reads exactly `workflow park point: <detail file> → ### Workflow change (applied by hand) is not on the branch tip`. `host/loop_exits.py` → `_Actor._escalate` quotes it and ends the park on `## Q1 — How should the A loop continue?`. Nothing says what to do. Every loop row parks through `_escalate`: tasks, review findings, user-review fixes, test fixes and interactive-test fixes.

**Where this task stops.** The slash command's own words are Task 8's. Task 5 uses the reader this task adds and changes nothing in it.

**What this task defines for Task 5**, in `devscene_flow_host.records.workflow_change`:

- `WORKFLOW_CHANGE_HEADING: Final = "### Workflow change (applied by hand)"`
- `read_workflow_change(path: Path) -> str | None`: the section of that file, its heading line included and trailing blank lines dropped; `None` when the file has no such heading line. An absent file and text that is not UTF-8 are each a `RecordError` naming the path. Another `OSError` propagates.

### Targets

- `devscene-flow-host/src/devscene_flow_host/records/workflow_change.py` (new)
- `devscene-flow-host/tests/test_workflow_change.py` (new)
- `devscene-flow-host/src/devscene_flow_host/host/loop_prompts.py`
- `devscene-flow-host/src/devscene_flow_host/host/loop_exits.py`
- `devscene-flow-host/src/devscene_flow_host/host/loop_templates/escalation_park.md`
- `devscene-flow-host/src/devscene_flow_host/host/loop_templates/escalation_question.md` (new)
- `devscene-flow-host/src/devscene_flow_host/host/loop_templates/workflow_change_question.md` (new)
- `devscene-flow-host/tests/test_loop_exits.py`

**Work:**

- [ ] `records/workflow_change.py`: the reader above. The section starts at the first line equal to the heading outside a code fence, and ends at the next line outside a fence that opens `# `, `## ` or `### `. A fence opens on a line starting with three or more backticks or tildes, and closes on a line of only that character, at least as many. A `### ` line inside a fenced diff or file is content. The docstring names `plugin/agents/task-plan-writer.md` as the section's writer and says that no bash reader exists.
- [ ] `loop_prompts.py`: move the choice of a unit's detail file out of `loop_unit` into a public `unit_detail_file(row, entry, *, repo_root, state_dir, branch) -> str`, which keeps both of today's arms, `detail_in_index` and `detail_file`. `loop_unit` calls it. Add the two template names beside `ESCALATION_PARK_TEMPLATE`.
- [ ] The templates: `escalation_park.md` keeps its first two lines byte for byte, because `loop_answers.escalation_unit` matches the first, and its last three lines become the token `<question>`. `escalation_question.md` holds those three lines, so every other park's bytes stay as they are. `workflow_change_question.md` says, in this order: that no unattended run may commit or push a change under `.github/workflows/`, so the plan leaves this one to the user; `<change>`; to commit exactly this change on `<branch>`, on top of its tip, and push it, in the run's working copy for a run on this machine, or in any checkout up to date with the remote branch for a run in a GitHub job; a fenced `git push origin <branch>`; then `## Q1 — Is this workflow change committed and pushed on <branch>?`, and under it that the user answers only once the push has landed, since an answer alone changes nothing and the run asks again while the change is not on the branch. Name no answer channel in it, neither a command nor a file.
- [ ] `loop_exits.py` → `_escalate`: when `stop.reason` is `blocker`, the quoted text opens with a new `WORKFLOW_PARK_PREFIX: Final = "workflow park point: "` and an open entry was found, `<question>` is the workflow template, `<change>` the section `read_workflow_change` gives for `unit_detail_file`'s path. With `None`, a `RecordError` or an `OSError` there, `<change>` is one line naming that file, or the blocker's own text when the file cannot be named, so the park is always written. In every other case `<question>` is `escalation_question.md`. The quote, the title, the raiser and the observation do not change. Add the case to the module docstring's `Stop` rule.
- [ ] Tests. `test_workflow_change.py`: a section between two others, one at the end of the file, a `### ` line inside a fence kept, no section, an absent file and bytes that are not UTF-8, the last two with their exact messages; and that `plugin/agents/layer-implementer.md`, read as one fixed file, holds both `WORKFLOW_CHANGE_HEADING` and `` `workflow park point: ``. `test_loop_exits.py`: a park-point blocker on a task row, asserting the whole question file literally; the same on the fix row, whose note stays ahead of the question; a park point whose detail file has no section; and `escalation_unit` still reading the unit back from each of them.

**Verification:**

- The two test files pass. The existing literals of `test_loop_exits.py` for every other park are unchanged.
- The task-row case fails when `_escalate` always renders `escalation_question.md`.
- `bash scripts/python-service.sh --package devscene-flow-host lint` reports nothing.
- The question file, read alone, says which change to make, where to commit it, to push it, and when to answer.
