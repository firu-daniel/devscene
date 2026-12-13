### Task 6 — Make the per-unit layer review always save its file

**Goal:** `layer-reviewer` saves `review_<n>.md` on every review it completes, its `PASS` names the file, and the flows that read its return or list its files treat a file as a record of a review, not as a sign of a finding.

**Depends on:** Task 5 — `plugin/instructions/review_files.md` with `## The saving rule`, `## The verdict`, `## A file with no finding` (a flat file with no finding is its heading and the line `No findings.`, with no severity heading) and `## Reading a saved review`.

**The verdict does not change:** this review fails on a Must Fix only. Only Should Fix and Nice to Have findings is a `PASS`, saved in the file.

### Targets

- `plugin/agents/layer-reviewer.md`
- `plugin/schemas/layer-reviewer.return.json`
- `plugin/instructions/unit_loop_core.md`
- `plugin/instructions/user_review_fixes_instructions_core.md` — its `### D.2 Done summary` only; Task 16 edits another section of this file and depends on this task.

**Work:**

- [ ] `layer-reviewer.md`: `## Invocation contract` says the reviewer creates `<findings_folder>` itself and saves a file on every review, by `review_files.md` → `## The saving rule`. In `## Output contract`, case 1 (`### 1. No findings at all`) saves `<findings_folder>/review_{iteration}.md` by `## A file with no finding` and returns `PASS`; the `mkdir -p` sentence covers all three cases. Case 2 keeps its file and its `PASS`; drop *"`branch-reviewer`'s Pass 2 reads these files: skip the file and the items are lost"* only if its replacement still says those items are read later.
- [ ] `### Return fields`: `findings_file` on `PASS` and `FAIL`, the saved file's full path. `must_fix_count` stays `FAIL` only, at least 1. A `blocker` saves no file.
- [ ] `layer-reviewer.return.json`: the `PASS` variant gains `findings_file` (`string`, `minLength` 1) and requires it; its description says the review file was written, whatever Should Fix or Nice to Have it carries. The schema and `### Return fields` change in this one task, because they are held equal.
- [ ] `unit_loop_core.md` → `### Per-unit review step`: replace *"creates the findings folder itself only when it has findings to write"* with the rule's pointer, keeping the instruction not to `mkdir -p`. The index-resolution sentence's *"a PASS-with-Should/Nice file included"* becomes every review's file. The `PASS` arm leaves the layer, whatever the saved file holds. Step 3's rule that `<findings_file>` comes from this layer's most recent `FAIL` return, never from a folder listing, stays.
- [ ] `user_review_fixes_instructions_core.md` → `### D.2 Done summary`: the scan of `<per_item_findings_root>` no longer treats each existing file as one that surfaced an observation. List only the files that carry one, by one plain path-only command — `grep -lE '^## (Should Fix|Nice to Have)' <per_item_findings_root>item_*/review_*.md` — and keep the rule that their contents are not read. The bullet names what it lists, Should Fix and Nice to Have observations, and is omitted when the command lists none. Cite `${CLAUDE_PLUGIN_ROOT}/instructions/review_files.md` → `## A file with no finding` there as the reason the headings can be trusted: a severity heading appears only when an item sits under it. That module's roster lists this file, so the citation is required.

**Verification:**

- `git grep -nE "touches no disk|Save no file|only when (it|you) (has|have) findings to write" -- plugin/agents/layer-reviewer.md plugin/instructions/unit_loop_core.md` returns no hit.
- The definition, the schema and the review step state the same three facts: a file on every completed review, `FAIL` on a Must Fix only, and no file on `blocker`.
- `layer-reviewer.md` points at `review_files.md` and does not restate the clean-file shape.
- `git grep -l "review_files.md" -- plugin/agents/layer-reviewer.md plugin/instructions/unit_loop_core.md plugin/instructions/user_review_fixes_instructions_core.md` lists all three files.
