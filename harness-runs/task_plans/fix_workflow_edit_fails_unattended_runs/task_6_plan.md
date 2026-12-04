### Task 6 — Grade the workflow-edit rule in the conventions reviewer

**Goal:** Make `conventions-reviewer` raise a finding when the document that owes the workflow-edit rule lacks it or carries only a lessons-ledger pointer, and stop its existing checks from rejecting the rule the writer is now required to write.

**Depends on:** Task 5, which adds to `plugin/agents/conventions-writer.md` → `## The document` the bullet labelled **`**The workflow-edit rule, in the document that owns `.github/workflows/`.**`**. That bullet owes the rule on every `pass: document` dispatch whose `document_path` is the `conventions` value `<layer_path_map>` pairs with the layer whose `path` is the longest of `.github/workflows`, `.github` and `.` — whether or not that directory exists — and never on `target: sweep`; it states the rule's content (an unattended run never commits a change under `.github/workflows/`; a plan gives it a step of its own; the run commits the rest, parks at that step with the exact change, the owner applies and pushes it by hand, and the run resumes and checks the tip — worded in adopter terms, never the plugin's internal label *workflow park point*); and it fixes the provenance as the `NO UNATTENDED PUSH CHANGES A WORKFLOW FILE` header of `push-branch.sh` in `<scripts_dir>`, in both modes, never a `<state_dir>/lessons.md` pointer. The writer's bullet label, byte-for-byte, is:

```
**The workflow-edit rule, in the document that owns `.github/workflows/`.**
``` Task 5 also adds the writer's `<scripts_dir>`-row exception and its second process-rule carve-out. This task **cites** that bullet for the rule's content and restates none of it.

**Source:** `plugin/agents/conventions-reviewer.md` → `## What to verify`.

**Where this task stops.** It grades only. The corpus pass (`## The corpus pass — what to verify`, checks C1–C6) is unchanged, and so is `plugin/schemas/conventions-reviewer.return.json`, whose `check_id` is a free string.

### Targets

- `plugin/agents/conventions-reviewer.md` — the `## What to verify` opening sentence, checks (3), (7), (13) and (14), a new check (17), and check (16)'s *Do not run* list for `target: sweep`.

**Work:**

- [ ] Add check **`17. **The workflow-edit rule is where it is owed.**`** after check (16), written as one list-item line that opens with that heading and, **on the same line**, cites the writer's bullet by its label byte-for-byte as restated under **Depends on:** above (in `${CLAUDE_PLUGIN_ROOT}/agents/conventions-writer.md` → `## The document`) — Task 7's suite asserts the label on that line: on a `pass: document` dispatch whose `document_path` owes the rule under that bullet, the rule's absence, a weakened statement of it, or a lessons-ledger pointer standing in its place is the finding; the rule in any other document is a finding too. A **Concrete correction:** sentence: write the rule as that bullet states it, with its provenance. Update the opening sentence of `## What to verify` from *"Checks (1)–(16)"* to *"Checks (1)–(17)"*.
- [ ] In check (3), turn *"One citation is exempt, and only one"* into two: the commit-message policy's subject list as now, and the workflow-edit rule's provenance, spelled exactly *the `NO UNATTENDED PUSH CHANGES A WORKFLOW FILE` header of `push-branch.sh` in `<scripts_dir>`* — never `<scripts_dir>` joined to `/push-branch.sh`, which `cli/test/main-repo-resolution-corpus.test.mjs` → `CASES` row `main-repo-resolved-values-row` forbids in every `.md` under `plugin/` and which `unit_loop_core.md` → `## The test-run rule` point 7 runs on this unit — correct in the owing document, in both modes, and the one process-class rule a script citation supports; its duty is a `grep` of that header in that file. Make the **`mode: greenfield`** sub-bullet's *"every rule's provenance is the literal `proposed`"* name this rule as the exception.
- [ ] In check (7), extend *"The commit-subject probe the `<scripts_dir>` row describes is exempt"* to name the workflow-edit rule's provenance as the second exemption; in check (13), name the workflow-edit rule as the second carve-out beside the commit-message policy, applying only in the document that owes it.
- [ ] In check (14), name the workflow-edit rule's `.github/workflows/` token as never this finding when the directory does not exist — the rule binds a change that would create it.
- [ ] In check (16)'s *Do not run* list for `target: sweep`, add **(17)** — the sweep document owes no workflow-edit rule.

**Verification:**

- `grep -n 'The workflow-edit rule is where it is owed' plugin/agents/conventions-reviewer.md` prints check (17), and `grep -n 'Checks (1)–(17)' plugin/agents/conventions-reviewer.md` prints the updated opening sentence.
- `grep -n 'workflow-edit rule' plugin/agents/conventions-reviewer.md` prints a line inside each of checks (3), (7), (13), (14) and (17) and the sweep *Do not run* list — every check that would otherwise reject the rule names it.
- `grep -n 'The workflow-edit rule, in the document that owns' plugin/agents/conventions-writer.md` resolves the label check (17) cites; check (17) restates neither the owning-layer test nor the rule's wording.
- `grep -n '<scripts_dir>/push-branch' plugin/agents/conventions-reviewer.md` prints nothing: the provenance never joins the directory placeholder to the file name.
- `grep -n 'NO UNATTENDED PUSH CHANGES A WORKFLOW FILE' plugin/agents/conventions-reviewer.md` prints a line inside check (3), and `grep -n 'The workflow-edit rule is where it is owed' plugin/agents/conventions-reviewer.md` prints one line that also contains `The workflow-edit rule, in the document that owns` — the two pairings Task 7's suite pins.
- `grep -rn -E 'check 16|\(16\)' docs/analyze.md plugin/commands/analyze.md` shows every outside reference to a numbered check still pointing at the sweep check it meant: the new check is appended, never inserted, so no number moves.
