### Task 16 — Commit a passing interactive test's file with its tick

**Goal:** Each passing test's saved index is committed in the same call that ticks the test, and a round whose tests all passed opens no fix loop and leaves nothing uncommitted.

**Depends on:** Task 1 — `--unit ui_test_pass` takes `--extra <path>` and stages that path with the UI-test index; with `--extra`, an already-`[x]` entry commits a changed file, or exits 3 when nothing changed. Task 12 — `qa-tester.findings_file` is present on `PASS` and `FAIL`, and a blocked test writes none. Task 15 — edits other sections of the same core. Task 6 — edits another section of `user_review_fixes_instructions_core.md`. Task 5 — `plugin/instructions/review_files.md`.

### Targets

- `plugin/instructions/plan_orchestration_instructions_core.md` — `## Phase E — QA testing` and `#### Notes on the QA-review paths` only.
- `plugin/instructions/user_review_fixes_instructions_core.md` — `### QA.1+ Run the QA loop` only.
- `plugin/instructions/qa_test_instructions.md`
- `plugin/instructions/task_plan_writing_instructions_autonomous.md`

**Work:**

- [ ] E.1, the mark-on-pass call: `<commit_call> --unit ui_test_pass --plan <ui_test_index> --id <N> --extra <findings_file>`, with `<findings_file>` the repo-relative form of `` `qa-tester.findings_file` ``. One call commits the tick and the file, so neither lands alone. Restate the idempotence sentence for the call with `--extra`: exit 3 means nothing was left to commit. The folder parenthesis: the tester creates the folder with its first file, which a passing test also writes.
- [ ] E.2 **Round PASS**: no merged index and no fix loop; each passing test's file is already committed by E.1, so nothing is left uncommitted. **Round FAIL**: build the merged index only from the indices the round's `FAIL` returns name, never from whatever files the folder holds, because a passing test's index sits there too. The blocked arm is unchanged.
- [ ] `#### Notes on the QA-review paths`: the per-dispatch artefacts are one index per test that passed or failed, and per-finding files for a failing one. The merged round index exists only on a FAIL round.
- [ ] `user_review_fixes_instructions_core.md` → QA.1+: the quoted mark-pass call gains `--extra`. `task_plan_writing_instructions_autonomous.md`: the sentences that say the `ui_test_pass` step stages **only** the index now say the index and that test's review file; their point — the per-test detail dir is never staged by it — stands.
- [ ] `qa_test_instructions.md`, the supervised flow: the folder parenthesis in step 3 says the tester saves a file for every test that passed or failed, citing `${CLAUDE_PLUGIN_ROOT}/instructions/review_files.md` → `## The saving rule` (required: that module's roster lists this file), and keeps the instruction not to `mkdir -p`. This flow commits none of those files, as it commits nothing today. A round whose tests all passed still assembles no merged index, flips no checkbox and stops; tell the user where the files are. Because a clean round now leaves a folder, the next-free round rule already keeps a later round from overwriting it; say so only if the text reads otherwise.

**Verification:**

- `git grep -n "unit ui_test_pass --plan" -- plugin` shows `--extra` on every full spelling of the call.
- `git grep -nE "only when it has findings to write" -- plugin/instructions` returns no hit.
- `git grep -n "review_files.md" -- plugin/instructions/qa_test_instructions.md` shows the citation, and the same command over `plugin/instructions/task_plan_writing_instructions_autonomous.md` returns no hit: that file is not on the module's roster.
- No call contains a `$`, and each is still issued once, alone.

**Deviations from plan:**

- `### E.4 Re-test` (inside the `## Phase E — QA testing` target, not named in Work) quoted `noop: UI test N already marked` as the duplicate call's answer. With `--extra` that answer no longer occurs, so the sentence now points at E.1's exit 3.
- Left unedited because they sit outside `### Targets`: the `<qa_review_findings_dir>` row of `## Setup` in `plan_orchestration_instructions_core.md` still says the folder is created *"on the first round QA finds issues"*; and the `<commit_call>` notes in `plan_orchestration_instructions_autonomous.md` and `user_review_fixes_instructions_autonomous.md` still describe the already-`[x]` `noop:`, which the wrapper gives only to a call without `--extra`.
