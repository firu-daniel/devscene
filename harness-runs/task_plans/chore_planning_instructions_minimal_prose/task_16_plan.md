### Task 16 — Bring the autonomous orchestration fork's bindings and Overrides A to H to the bar

**Goal:** Cut the account of how the fork was restructured, the arguments for its choices, and what the run driver does. The reader is an unattended session running the implementation phases.

**Depends on:** Task 7, which edited this file's shared override blocks; leave them. Task 17 owns Override I onward.

**The bar.** `plugin/agents/layer-implementer.md` → `## Minimal prose — every line carries a rule`: keep what the reader must do, the facts it needs, and every edge case.

**How to edit.** Apply the edits below and no other. Before each cut, run `git grep -n -F -e '<a distinctive part>' -- plugin cli devscene-flow-host devscene-run-report docs .claude`, ignoring dated records under `docs/*-research/`. Another plugin copy gets the same edit here, recorded under **Deviations from plan:**. A file quoting the text as a literal keeps it in both places, recorded the same way. A test that pins it is a `blocker` naming the test.

**Literals that stay byte-identical:** every heading; every fenced call; the `<park_answer_lookup>` command and `Review park: <index path>`; the `<gate_launcher>` row; the `<commit_call>` value; in the `<escalate>` subsection, the labels, `workflow park point: `, `### Workflow change (applied by hand)`, **A workflow park point, in every mode.**, the review-question origins and every `Phase G` origin; the label **Resume-from-ledger.**

### Targets

- `plugin/instructions/plan_orchestration_instructions_autonomous.md`, from the top to the end of `## Override H`

**Work:**

- [ ] **Opening and token table.** End the first paragraph at `the overrides that follow them.` Cut the paragraph opening `**This fork differs from the core only in`. Delete the rows for `<default_branch>`, which says itself that no step uses it, and `<project_name>`, folding its source into the `<worktree_glob>` row. Keep in `<protected_branches>` that the default branch is always among them, naming it as `defaultBranch`. Search the file for each token first.
- [ ] **Binding rows.** `<repo_root>`: keep that it is the run copy, never the main checkout, derived once. `<app_root>`: keep the value, that it is no working directory, and that every configured command runs from `$REPO_ROOT` as written; cut what the commands row already says. `<per_unit_review>`: keep `off`, and that the cap does not apply. `<reentry_command>` and `<planning_command>`: the command alone. `<next_step_note>`: keep the text the user sees; cut how the watcher handles the drop.
- [ ] **`<escalate>` subsection.** Keep that the ask-vs-assume policy is applied first, its three unconditional exceptions, both entry points, and which two kinds of answered pair do not return through the planner. In **A workflow park point.** keep the required content of the question file, both hand routes and `answer only after the push`; cut why the heading line is required and what the resumed run then does.
- [ ] **Overrides A, B, D and E, and the statistics section.**
  - Override A: keep that the qa-tester reserves its own user, that the reserve script's invocation is left as it is, that reference reads use this run copy, and that `<state_dir>/` paths need no change. Cut the reasons for the lock location.
  - `## Per-run statistics …`: keep only that each run writes its own file and there is no roll-up across runs.
  - Override D: keep the trigger, the skip when `Ds` is resolved, the `not_written` route, the call, the exit codes, and the fallback that flips `Ds` alone. Cut **Why a commit is needed here.** and **Interaction with the hard boundary.**
  - Override E: keep that every commit pushes through `--push`, that no commit point pushes by itself, and that the docs commits are the exception.
- [ ] **Overrides F, G and H.**
  - Override F: keep that the step is off for all seven substitution rows, and that the empty `per_task_findings_root` is expected. Cut **Why.**, **What is NOT changed:** and the rest of the trade-offs.
  - Override G: keep one line per entry with its trigger and whether it is flipped alone, never touching a `[-]`, `G` left open on an escalation, `C2g` waiting for a question-free return, the zero-finding flips, the cap-exhaustion rule, the record written before the flip, and the resume, PAUSE and self-pause steps. Cut every sentence opening `On the opt-in script-driven path`, the paragraph opening `Each `*g` flip fires once` except that a commit before a question park flips nothing, and **Interaction with the invariants:**.
  - Override H: keep when it runs, best-effort, the auto-skip, the two-call commit form and `Dd`.

**Verification:**

- Every literal listed above is still present.
- Every ledger entry from `A` to `D` still has its trigger and its form.
- `git grep -n -e 'script-driven path' -- plugin/instructions/plan_orchestration_instructions_autonomous.md` prints only lines Task 17 owns, from Override I on.
