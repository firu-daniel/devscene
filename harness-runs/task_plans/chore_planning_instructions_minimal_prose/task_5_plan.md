### Task 5 — Cut the blocks the orchestration cores share

**Goal:** The four cores, and the files that copy a row from them, carry the same setup, safety and token-row text. Cut its rationale identically in every copy.

**Depends on:** Task 4, which rewrote the paragraph above each `## Resolved values` table.

**The bar.** `plugin/agents/layer-implementer.md` → `## Minimal prose — every line carries a rule`: keep what the reader must do, the facts it needs, and every edge case.

**How to edit.** Apply the edits below and no other. Short names: **OC** `plan_orchestration_instructions_core.md`, **PC** `task_plan_writing_instructions_core.md`, **FC** `user_review_fixes_instructions_core.md`, **WC** `user_review_fix_plan_writing_instructions_core.md`, all under `plugin/instructions/`. Before each cut, run `git grep -n -F -e '<a distinctive part>' -- plugin cli devscene-flow-host devscene-run-report docs`, ignoring dated records under `docs/*-research/`. Another plugin file with its own copy gets the same edit here, recorded under **Deviations from plan:**. A file that quotes the text as a literal keeps it in both places, recorded the same way. A test that pins it is a `blocker` naming the test.

**Literals that stay byte-identical:** every heading; the two `Halted …` report lines, with `5-revision caps` in PC's; the `cat …` / `echo …` counter commands; each `MAX_TOTAL_DISPATCHES = <N>`; the heartbeat formats and examples; in OC's `2. **Establish file paths.**` and PC's `2. **Paths.**` steps, the step labels, the placeholder or artifact names, and the backticked paths. The prose in those two tables is not frozen: Task 13 cuts OC's and Task 9 cuts PC's, so leave it here.

### Targets

- `plugin/instructions/plan_orchestration_instructions_core.md`, `task_plan_writing_instructions_core.md`, `user_review_fixes_instructions_core.md`, `user_review_fix_plan_writing_instructions_core.md`
- Row copies: `plugin/instructions/plan_orchestration_instructions_autonomous.md`, `plan_orchestration_instructions_semi_autonomous.md`, `user_review_fixes_instructions_autonomous.md`, `user_review_fix_plan_writing_instructions.md`, `user_review_fix_plan_writing_instructions_autonomous.md`, `qa_test_instructions.md`
- Closing-list copy: `plugin/instructions/docs_orchestration_instructions_autonomous.md`
- Refused-call copies, for that sentence alone: `plugin/commands/branch-implement-plan.md`, `branch-implement-plan-semi-autonomous.md`, `branch-implement-review.md`, `branch-implement-user-review.md`, `branch-implement-user-review-semi-autonomous.md`, `branch-qa-test.md`, `branch-start-user-review-fix-plan.md`, `branch-start-plan-autonomous.md`, `branch-start-user-review-fix-autonomous.md`

**Work:**

- [ ] **Token rows, in every file that carries them.**
  - `<app_dir>` rows: cut `and is deliberately a different name: this row is the configured directory, that one is the resolved root`. `<app_root>` binding rows: cut the clause or sentence saying it is `deliberately a different name from the config token <app_dir>`. Keep that `<app_root>` is `<repo_root>/<app_dir>` and is not a working directory.
  - `<test_cmd>` / `<typecheck_cmd>` rows, `qa_test_instructions.md`'s `<dev_server_cmd>` row, and the same text in FC's autonomous fork's `<app_root>` row: replace the refused-call sentence with ``If that call is **refused**, run `bash <scripts_dir>/<name>.sh` instead and report in your return which string you ran.`` The `<dev_server_cmd>` row keeps `start-dev-server.sh` as the name.
  - The nine commands carry it as a clause of a longer sentence. Change that clause alone. In the seven supervised and semi-autonomous ones: ``if a configured string is **refused**, run `bash <scripts_dir>/<name>.sh` instead and report which string you ran``. In the two autonomous engine commands: ``if a configured string is **refused**, the run uses `bash <scripts_dir>/<name>.sh` instead and the fork reports which string it ran``.
- [ ] **OC and FC, opening.** Replace the `**Context discipline is critical.**` paragraph with `**Context discipline.** Trust the contracts:`, keeping its bullets. Cut `This is the flow's progress signal — whoever is watching reads it and can interrupt or …` after the heartbeat examples, keeping `Keep it on a single line.`
- [ ] **OC, PC and FC, Setup.**
  - STOP step: cut ` — it is owned by whoever created it, never by this flow` and replace the parenthesis about a user-initiated stop with ``Never route this halt through `<escalate>`.``
  - Counter bullet: after the `echo 0 > …` command, keep only ``Keep the counter file out of commits, and never stage `<state_dir>/` as a directory.``
  - OC and FC **Working directory** step: replace it with ``**Working directory:** stay where you are; never `cd`. Anchor every path at `<repo_root>` and run every configured command from there, as the commands row of `## Resolved values` states. For any other package script, run the string its `commands.*` key holds, as written.``
- [ ] **OC, PC and FC, Safety contract.** Make the same two STOP edits in step 1; in FC keep that its cap halt is routed through `<escalate>`. In OC and PC step 2, cut from `The headless Bash safety guard auto-allows only` to `both of its pieces match safe prefixes.`, keeping the sentence that forbids a brace group, `$(…)` and `$((…))`. In all three, replace the `Always re-read from disk …` sentence with `Always re-read the count from disk.` In OC, PC, FC and WC, cut `No part of that boundary is restated here.`
- [ ] **OC, PC, FC and WC, binding table and closing list.**
  - Cut `The `Used at` column is load-bearing, not documentation.` In PC and WC, cut the whole paragraph. In FC, start the next sentence with ``The `Used at` column names``. In OC, leave this paragraph: ``A flow that enters this file by reference from another family's core binds only the bindings the sections it executes use. An unbound binding of a section it never runs, such as `<planning_command>`, is no stop condition.``
  - In the last bullet of each `## What you must NOT do` or `## Context discipline` list, and in `docs_orchestration_instructions_autonomous.md`'s copy, cut `; this list does not restate them`.

**Shared blocks kept, and who needs each sentence:**

| Kept text | Who reaches the wrong answer without it |
|---|---|
| STOP step: the check, the report line, `Do NOT delete the STOP file yourself`, the no-`<escalate>` sentence | An orchestrator that finds the file and either clears the operator's stop or parks the run as a blocker. |
| Counter: the two plain commands, the forbidden forms, `Always re-read the count from disk.` | An unattended orchestrator whose one-line increment is refused, or one that continues from a stale count after compaction. |
| `4. **Compose the prompt — knowledge, not conclusions.**`, its first two sentences | An orchestrator that adds its own verdict to a reviewer's prompt. |
| OC and FC `## Phase boundaries`: run the record step before the completion marker; best-effort; nothing owed, nothing written | An orchestrator that flips the marker first and loses the record at a pause, that halts on a failed record, or that writes an empty one. |
| OC and FC **Phase-gated rows.** | An orchestrator that treats an absent gated directory as a missing path and escalates. |
| `<parity_vocabulary>` / `<reference_impl>` row, in a file whose steps use the token | An orchestrator in a repository with parity off, which would dereference an unset key; with it on, one that guesses the name or the path. |
| `<qa_port_seed>` row | An orchestrator starting the QA server at E.0, which would guess the port the probe starts from. |
| The refused-call sentence, in rows and commands | An orchestrator whose configured string is a raw command line the guard refuses: it would stop, or improvise a command. |
| ``Where `commands.typecheck` holds exactly `<none>` `` sentence | An orchestrator that substitutes its own type checker or reports a pass for a gate that never ran. |

**Rows a later task deletes, so left alone here:** PC's `<layer_names>` row and its `<reference_impl>` half (Task 9); OC's `<parity_vocabulary>` / `<reference_impl>` row (Task 13); the `<qa_creds_path>` rows of OC and FC, and OC's `<worktree_glob>` row (Task 14). Each of those tasks cuts the token's last use.

**Verification:**

- No cut here removes the last use of a token: each token whose mention you cut still appears in that file outside its own `## Resolved values` row.
- `git grep -n -F -e 'owned by whoever created it' -e 'survives harness auto-compaction' -e 'boundary is restated here' -e 'this list does not restate them' -e 'column is load-bearing' -e 'deliberately a different name' -e 'not necessarily the configured string' -e 'Context discipline is critical' -- plugin` prints only `mode_contract.md`, if it prints anything.
- Every literal listed above is still present, byte for byte.
- The `<app_dir>`, refused-call, STOP, counter and compose-the-prompt text reads the same in every file that carries it.

**Deviations from plan:**

- OC's `<app_root>` binding row worded the cut clause as `distinct from the config token <app_dir> it is built from`, not `deliberately a different name`. It is the same clause as FC's, so it got the same cut.
- Left as is, because the plan allows no other edit: the `Used at` cell of the `<app_root>` row in OC and FC still names `## Setup` step 3, whose prescribed replacement text no longer mentions `<app_root>`.
