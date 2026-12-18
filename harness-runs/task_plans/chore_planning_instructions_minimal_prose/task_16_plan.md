### Task 16 — Bring the autonomous orchestration fork's bindings and Overrides A to H to the bar

**Goal:** Cut the account of how the fork was restructured, the arguments for its choices, and what the run driver does. The reader is an unattended session running the implementation phases.

**Depends on:** Task 7, which edited this file's shared override blocks, and Task 11, which edited its opening and `<reentry_command>` row; leave them. Task 17 owns Override I onward.

**The bar.** `plugin/agents/layer-implementer.md` → `## Minimal prose — every line carries a rule`: keep what the reader must do, the facts it needs, and every edge case.

**How to edit.** Apply the edits below and no other. Before each cut, run `git grep -n -F -e '<a distinctive part>' -- plugin cli devscene-flow-host devscene-run-report docs .claude`, ignoring dated records under `docs/*-research/`. The known copies are under **Targets**; a further plugin copy gets the same edit here too, recorded under **Deviations from plan:**. A file quoting the text as a literal keeps it in both places, recorded the same way. A test that pins it is a `blocker` naming the test.

**Literals that stay byte-identical:** every heading; every fenced call; the `<park_answer_lookup>` command and `Review park: <index path>`; the `<gate_launcher>` row; the `<commit_call>` value; in the `<escalate>` subsection, the labels, `workflow park point: `, `### Workflow change (applied by hand)`, **A workflow park point, in every mode.**, the review-question origins and every `Phase G` origin; the label **Resume-from-ledger.**

### Targets

- `plugin/instructions/plan_orchestration_instructions_autonomous.md`, from the top to the end of `## Override H`
- **FA** `plugin/instructions/user_review_fixes_instructions_autonomous.md`, for the blocks named below
- Token-row copies: `plugin/instructions/docs_orchestration_instructions_autonomous.md`, `plugin/instructions/autonomous_pause_and_ledger.md`, `plugin/commands/branch-start-docs-autonomous.md`, `plugin/commands/branch-start-plan-autonomous.md`, `plugin/commands/branch-start-user-review-fix-autonomous.md`, and `plugin/docs/AUTONOMOUS_FLOW.md`, whose `<default_branch>` row stays

**Work:**

- [ ] **Token table.**
  - Delete the `<default_branch>` row, which says itself that no step uses it, here, in FA and in the five instruction and command copies. `AUTONOMOUS_FLOW.md` uses the token, so its row stays.
  - In every `<protected_branches>` row, `AUTONOMOUS_FLOW.md`'s included, replace `The effective set is these together with `<default_branch>`.` with `The effective set is these together with the branch `defaultBranch` names.`
  - In this file alone, delete the `<project_name>`, `<worktree_glob>` and `<qa_creds_path>` rows. Their only uses are each other, the `<repo_root>` binding row and the first bullet of Override A, which the edits below cut down to text naming none of them.
  - Search each file for a token before deleting its row. If another cut of this task removes a token's last use in this file or FA, delete that row too.
- [ ] **Binding rows.** FA carries the first three: make the same cuts there. Its `<app_root>` row keeps the refused-call sentence Task 5 wrote and the `<none>` sentence, because FA has no commands row, and its `<per_unit_review>` row keeps **`on`**, that the cap applies, and the owner's path and heading. `<repo_root>`: keep that it is the run copy, never the main checkout, derived once. `<app_root>`: keep the value, that it is no working directory, and that every configured command runs from `$REPO_ROOT` as written; cut what the commands row already says. In this file, name `<typecheck_cmd>` and `<test_cmd>` in that sentence: Override F's cuts remove their other uses, and the commands row stays for an orchestrator whose configured string is refused. `<per_unit_review>`: keep `off`, and that the cap does not apply. `<planning_command>`: the command alone. `<next_step_note>`: keep the text the user sees; cut how the watcher handles the drop.
- [ ] **`<escalate>` subsection.** Keep that the ask-vs-assume policy is applied first, its three unconditional exceptions, both entry points, and which two kinds of answered pair do not return through the planner. In **A workflow park point.** keep the required content of the question file, both hand routes and `answer only after the push`; cut why the heading line is required and what the resumed run then does.
- [ ] **Overrides A, B, D and E, and the statistics section.** FA carries the reference-read and `<state_dir>/` bullets of Override A, and Overrides D and E. Make the same cuts there, and cut the sentences calling an override the analogue of the task flow's. Keep FA's own call and its `statistics-update` kind.
  - Override A: keep that the qa-tester reserves its own user, that the reserve script's invocation is left as it is, that reference reads use this run copy, and that `<state_dir>/` paths need no change. Cut the reasons for the lock location.
  - `## Per-run statistics …`: keep only that each run writes its own file and there is no roll-up across runs.
  - Override D: keep the trigger, the skip when `Ds` is resolved, the `not_written` route, the call, the exit codes, and the fallback that flips `Ds` alone. Cut **Why a commit is needed here.** and **Interaction with the hard boundary.**
  - Override E: keep that every commit pushes through `--push`, that no commit point pushes by itself, and that the docs commits are the exception.
- [ ] **Overrides F, G and H.**
  - Override F: keep that the step is off for all seven substitution rows, and that the empty `per_task_findings_root` is expected. Cut **Why.**, **What is NOT changed:** and the rest of the trade-offs.
  - Override G: keep one line per entry with its trigger and whether it is flipped alone, never touching a `[-]`, `G` left open on an escalation, `C2g` waiting for a question-free return, the zero-finding flips, the cap-exhaustion rule, the record written before the flip, and the resume, PAUSE and self-pause steps. Cut every sentence opening `On the opt-in script-driven path`, the paragraph opening `Each `*g` flip fires once` except that a commit before a question park flips nothing, and **Interaction with the invariants:**. FA's copy of **The phase's dispatch-additions record precedes its flip.** gets the same cut: keep that the record is committed before the flip and, for `R5`, before Override I. In the PAUSE paragraph, cut the parenthesis on why `rm` is refused, here and in `docs_orchestration_instructions_autonomous.md`; keep `Do not delete `<state_dir>/PAUSE`` and that the watcher owns it.
  - Override H, here and in FA: keep when it runs, best-effort, the auto-skip and the two-call commit form. Here keep `Dd`; in FA keep that it has no ledger entry and runs again on a resume before `R5`.

**Not copies, so left alone in FA:** its `<next_step_note>`, its `R3` to `R5` flip bullets, its statistics section and its credentials bullet state that flow's own facts. Task 17 owns its Override I onward.

**Verification:**

- `git grep -n -F -e 'Why a commit is needed here' -e 'Interaction with the hard boundary' -e 'no step in this file consumes it' -e 'these together with `<default_branch>`' -e 'The ordering is named here because' -- plugin` prints nothing.
- Every literal listed above is still present.
- Every token declared in this file's and in FA's `## Resolved values` table appears in that file outside its own row. Search for each one. `git grep -n -F -e 'worktree_glob' -e 'qa_creds_path' -e '<project_name>' -- plugin/instructions/plan_orchestration_instructions_autonomous.md` prints nothing.
- Every ledger entry from `A` to `D` still has its trigger and its form.
- `git grep -n -e 'script-driven path' -- plugin/instructions/plan_orchestration_instructions_autonomous.md` prints only lines Task 17 owns, from Override I on.

**Deviations from plan:**

- FA's Override A had its credentials bullet and its `<state_dir>/` bullet run together on one line. The `<state_dir>/` bullet now starts its own line.
- In this file's PAUSE paragraph, the two sentences after the `rm` parenthesis, on how the watcher classifies the exit and on the `STOP` analogue, are cut too: neither is a step this session takes.
- Both `<app_root>` rows also keep that any other package script comes from its own `commands.*` key and that the underlying tool is never invoked directly, because the commands row does not say either.
