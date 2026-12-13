# Story: Every review saves its file, and any end-of-branch finding is fixed

## Context

Today a reviewer's `PASS` sometimes leaves a file and sometimes not, and the architecture and business-parity reviews of the implemented branch drop a Should Fix or Nice to Have because only a Must Fix may fail them. This branch gives every review one saving rule and gives each review a stated verdict rule.

**The rules that bind every task.**

- A review that ran saves its file, passed or failed, findings or none. A reviewer that could not review, or whose phase is off, saves none.
- The business-parity, architecture and skeptic reviews of the implemented branch, and the interactive test, fail on any finding. Plan reviews, meta-reviews and per-unit layer reviews fail on a Must Fix only; their other findings stay in the file as a record.
- A saved file alone never means there is something to fix. The verdict and the readiness entries of the index decide, on a first pass and on a resume.
- How a finding is graded does not change, and no review moves onto the run driver.
- The graph-driven phases are released to no adopter, so the old no-file pass is deleted with no fallback for a run paused before this change.

**How the work is cut.** The rule has one owner, a new shared module in the plugin; the reviewer definitions, their schemas and the flow files point at it. In the run driver a clean review takes the same commit route as a failed one, so its ledger tick always rides a committed index. The driver reads that index to decide whether a fix loop has work.

**Ship order.** Tasks follow the configured layer order with one exception: Task 30, in the `cli` layer, comes after the `plugin` and `devscene-flow-host` tasks, because it tests their final text. Suites in one layer read files another layer's task edits, so between tasks the whole suite can be red; each task runs its own test files, and the Run gates phase checks the whole.

**Top risks:** a contract changed on one side only would strand a caller silently, which the paired schema-and-definition edits in Tasks 6–12 and the static suite in Task 30 guard. A killed or parked drive could take a leftover index for its own review, or lose a finding file its index still lists, which Task 19 prevents and Tasks 24, 26 and 27 drive. An unfixed item from an earlier layer review could vanish behind a later clean file, which Task 13 prevents.

**Manual setup required:**

- After this branch merges, a person re-renders this repository's self-adopted `scripts/` from `cli/templates/scripts/` with the supervised `init --upgrade` run, in a separate commit, as earlier driver branches did. Until then this repository's own runs use the old wrapper and graphs (Tasks 1 and 2).

## Phase 2 Readiness — Ordered Fix List

**This section is the single source of truth for the implementation loop.** The loop walks the `[ ]` entries below from top to bottom. **Only the committing role flips a marker to `[x]`** — the commit step, `commit-on-branch.sh --unit`, in every flow that runs the unit loop; the orchestrator itself in the supervised flow, which runs none. No implementer changes a marker here, or edits any other line of this section, in an index a run is iterating. `[ ]` markers anywhere else, such as sub-step bullets inside the per-task files, are informational only: the commit step never touches them.

Each entry resolves 1:1 to `harness-runs/task_plans/fix_reviewers_always_save_review_file/task_<K>_plan.md`.

1. [x] **Task 1** — Let `--unit ui_test_pass` commit the passing test's review file with its tick _(layer: cli)_ _(points: 15)_
2. [x] **Task 2** — Route a review's `PASS` through the review commit in the three verdict graphs _(layer: cli)_ _(points: 15)_
3. [x] **Task 3** — State the saving rule in the README templates of the branch, meta, plan and QA reviews _(layer: cli)_ _(points: 15)_
4. [x] **Task 4** — State the saving rule in the README templates of the per-item layer reviews _(layer: cli)_ _(points: 10)_
5. [x] **Task 5** — Add `review_files.md`, the one owner of the saving and verdict rules _(layer: plugin)_ _(points: 20)_
6. [x] **Task 6** — Make the per-unit layer review always save its file _(layer: plugin)_ _(points: 20)_
7. [x] **Task 7** — Make `architecture-reviewer` fail the branch review on any finding and always save its file _(layer: plugin)_ _(points: 20)_
8. [x] **Task 8** — Make `business-parity-reviewer` fail the branch review on any finding and always save its file _(layer: plugin)_ _(points: 15)_
9. [x] **Task 9** — Make `skeptic-reviewer` save its index on every dispatch _(layer: plugin)_ _(points: 20)_
10. [x] **Task 10** — Make `review-plan-reviewer` save its file on a pass and accept a review with no finding _(layer: plugin)_ _(points: 15)_
11. [x] **Task 11** — Make `ui-tests-plan-reviewer` save its file on every review _(layer: plugin)_ _(points: 15)_
12. [x] **Task 12** — Make `qa-tester` save its file for a passing test _(layer: plugin)_ _(points: 10)_
13. [x] **Task 13** — Make the branch review collect unfixed items from every layer review of a unit _(layer: plugin)_ _(points: 10)_
14. [x] **Task 14** — Commit and route every verdict in Phases A1.5 and A2 and in the review-question section _(layer: plugin)_ _(points: 20)_
15. [x] **Task 15** — Commit and route every verdict in Phases B.2, C2 and G.2 _(layer: plugin)_ _(points: 20)_
16. [x] **Task 16** — Commit a passing interactive test's file with its tick _(layer: plugin)_ _(points: 20)_
17. [x] **Task 17** — Resolve a review's ledger entry by its committed index only _(layer: plugin)_ _(points: 20)_
18. [x] **Task 18** — Keep the round counts and the flow documents true now that a pass saves a file _(layer: plugin)_ _(points: 15)_
19. [x] **Task 19** — Return a review to its committed state before its reviewer is dispatched _(layer: devscene-flow-host)_ _(points: 20)_
20. [x] **Task 20** — Read a reviewer's return against the index it saved _(layer: devscene-flow-host)_ _(points: 20)_
21. [x] **Task 21** — Rebuild the canonical review graph and its agreement check on the one commit route _(layer: devscene-flow-host)_ _(points: 20)_
22. [x] **Task 34** — Plant a clean index for every ticked review in the run-driver suites _(layer: devscene-flow-host)_ _(points: 10)_
23. [x] **Task 22** — Remove the no-file pass from the entry loop's host functions _(layer: devscene-flow-host)_ _(points: 20)_
24. [x] **Task 23** — Narrate a clean review from its index _(layer: devscene-flow-host)_ _(points: 10)_
25. [x] **Task 24** — Teach the fake agent to save a clean review, and drive one row over it _(layer: devscene-flow-host)_ _(points: 15)_
26. [x] **Task 25** — Require the test fix plan gate's saved file, and drive both plan gates over a pass _(layer: devscene-flow-host)_ _(points: 20)_
27. [x] **Task 26** — Drive the architecture and parity reviews end to end on every verdict _(layer: devscene-flow-host)_ _(points: 20)_
28. [x] **Task 27** — Drive the skeptic review end to end on every verdict _(layer: devscene-flow-host)_ _(points: 20)_
29. [x] **Task 28** — Drive the branch review's meta-review on a pass, with and without advisory findings _(layer: devscene-flow-host)_ _(points: 15)_
30. [x] **Task 29** — Update the shipped ledger template and the flow host's README _(layer: devscene-flow-host)_ _(points: 20)_
31. [x] **Task 30** — Hold the reviewers' definitions and schemas to the one saving and verdict rule _(layer: cli)_ _(points: 15)_
32. [ ] **Task 31** — Record the decision in the flow, return and watcher documents _(layer: general)_ _(points: 20)_
33. [ ] **Task 32** — Bring this repository's live run-artifact READMEs up to their templates _(layer: general)_ _(points: 5)_
34. [ ] **Task 33** — Register the review-files corpus test as a tree guard _(layer: general)_ _(points: 5)_

## Scope register

**Scope predicate**, quoted verbatim from the task prompt: *"For every reviewer in the table, the agent's instructions, its return schema and the instructions that read its return state the same verdict and saving rule, with the case of only Should Fix and Nice to Have findings spelled out."*

**Derivation entry A — plugin prose (command).** Re-run verbatim from the checkout root:
`git grep -nE "must not touch disk|touches no disk|Do not write any file when PASS|Do not save a file when PASS|do not save a file|Save no file|Write nothing\. Return|only when (it|you) (has|have) findings to write|agent wrote no file|no file written|no findings index at all|correctly writes no file|passed clean and wrote none|do not write any file\*\*|return .PASS. and write no file|adds no file to the PASS branch|highest-numbered .review_|wrote no file and is neither|correctly produces none|is a reviewer pass that surfaced|No round-level QA-review index|on its first dispatch and wrote nothing|PASS. touch no disk" -- plugin ':(exclude)plugin/schemas'`

**Derivation entry B — return schemas (command).** Re-run verbatim from the checkout root:
`git grep -nE '"const": "PASS"' -- plugin/schemas`

**Derivation entry C — run-artifact READMEs, both copies (command).** Re-run verbatim from the checkout root:
`git grep -nE "writes no file at all|writes nothing and|has something to report|touches no disk|only for a failed|per failed unit review|raised a finding|clean-pass outcome|only when it has findings to write|nothing to report" -- cli/templates/state-dir 'harness-runs/*/README.md'`

**Derivation entry D — documents of record and the flow host's README (command).** Re-run verbatim from the checkout root:
`git grep -nE "pass_flip|flip_review_entry|pass_questions|clean pass writes no|index to walk|route once its .C2g. flip|round gate's .PASS. carrying|a disabled .PASS. could|ui_test_pass" -- 'docs/*.md' ':(exclude)docs/*-research/**' devscene-flow-host/README.md README.md ARCHITECTURE.md`
The excluded research folders are dated records of what was true when they were written (`.claude/context/conventions.md` → `## Documents of record`).

**Derivation entry E — standing-artifact rows (procedure).** **First step, runnable:** `grep -nE '^## |^- ' harness-runs/lessons.md`. **Artifact:** the lessons ledger. **Traversal:** its topic headings in file order, then the one-line rules under each. **Decision rule:** a rule is reached when it states when a reviewer saves a file or what makes a review fail. It reaches no row.

**Closure invariant:** every site each derivation entry above reaches appears as a row below. Rows marked *plan addition* are targets no entry reaches by construction.

| # | Site | Copy | Evidence | Disposition | Owning task or reason |
|---|---|---|---|---|---|
| 1 | `plugin/agents/architecture-reviewer.md` → `## Invocation contract` ("must not touch disk") | — | entry A | `change` | Task 7 |
| 2 | `plugin/agents/architecture-reviewer.md` → `### Clean review (both modes)` | — | entry A | `change` | Task 7 |
| 3 | `plugin/agents/branch-reviewer.md` → `### Pass 2` ("the highest-numbered `review_*.md`") | — | entry A | `change` | Task 13 |
| 4 | `plugin/agents/business-parity-reviewer.md` → `## Invocation contract` ("must not touch disk") | — | entry A | `change` | Task 8 |
| 5 | `plugin/agents/business-parity-reviewer.md` → `### Clean review (both modes)` | — | entry A | `change` | Task 8 |
| 6 | `plugin/agents/layer-reviewer.md` → `## Invocation contract` ("Branch 1 … touches no disk") | — | entry A | `change` | Task 6 |
| 7 | `plugin/agents/layer-reviewer.md` → `## Output contract` ("Branches 2 and 3 write a findings file") | — | entry A | `change` | Task 6 |
| 8 | `plugin/agents/layer-reviewer.md` → `### 1. No findings at all` | — | entry A | `change` | Task 6 |
| 9 | `plugin/agents/qa-tester.md` → `### 1. All tests pass` | — | entry A | `change` | Task 12 |
| 10 | `plugin/agents/review-plan-reviewer.md` → `## Invocation contract` ("must not touch disk") | — | entry A | `change` | Task 10 |
| 11 | `plugin/agents/review-plan-reviewer.md` → `## Output contract` ("It adds no file to the PASS branch") | — | entry A | `change` | Task 10 |
| 12 | `plugin/agents/review-plan-reviewer.md` → `## Output contract` ("Do not save a file when PASS") | — | entry A | `change` | Task 10 |
| 13 | `plugin/agents/skeptic-reviewer.md` → `## Invocation contract` ("must not touch disk") | — | entry A | `change` | Task 9 |
| 14 | `plugin/agents/skeptic-reviewer.md` → **Re-dispatch with answers.** ("otherwise return `PASS` and write no file") | — | entry A | `change` | Task 9 |
| 15 | `plugin/agents/skeptic-reviewer.md` → `### 1. No net-new findings — PASS` | — | entry A | `change` | Task 9 |
| 16 | `plugin/agents/ui-tests-plan-reviewer.md` → `## Invocation contract` ("must not touch disk") | — | entry A | `change` | Task 11 |
| 17 | `plugin/agents/ui-tests-plan-reviewer.md` → `## Output contract` ("do not save a file") | — | entry A | `change` | Task 11 |
| 18 | `plugin/docs/AUTONOMOUS_FLOW.md` → **Why it resumes cleanly.** | — | entry A | `change` | Task 18 |
| 19 | `plugin/docs/AUTONOMOUS_FLOW_WHITEBOARD.md` → **Durable state is the branch, not the model's memory.** | — | entry A | `change` | Task 18 |
| 20 | `plugin/docs/AUTONOMOUS_FLOW_WHITEBOARD.md` → **2. Durable state is git, not memory.** | — | entry A | `change` | Task 18 |
| 21 | `plugin/instructions/autonomous_pause_and_ledger.md` → §1.2 ("the clean-pass outcome where it correctly produces none") | — | entry A | `change` | Task 17 |
| 22 | `plugin/instructions/autonomous_pause_and_ledger.md` → `### 1.3 Templates` → `A1.5g` | — | entry A | `change` | Task 17 |
| 23 | `plugin/instructions/autonomous_pause_and_ledger.md` → `### 1.3 Templates` → `A2g` | — | entry A | `change` | Task 17 |
| 24 | `plugin/instructions/autonomous_pause_and_ledger.md` → `### 1.3 Templates` → `C2g` | — | entry A | `change` | Task 17 |
| 25 | `plugin/instructions/autonomous_pause_and_ledger.md` → **The three markers.** ("where the phase correctly writes no file") | — | entry A | `change` | Task 17 |
| 26 | `plugin/instructions/autonomous_pause_and_ledger.md` → **Planning entries are coarse on purpose.** ("passed clean and wrote none") | — | entry A | `change` | Task 17 |
| 27 | `plugin/instructions/plan_orchestration_instructions_autonomous.md` → "Each `*g` flip fires once" | — | entry A | `change` | Task 17 |
| 28 | `plugin/instructions/plan_orchestration_instructions_autonomous.md` → **Zero-finding rounds** | — | entry A | `change` | Task 17 |
| 29 | `plugin/instructions/plan_orchestration_instructions_autonomous.md` → `## Override I` (b) ("on its first dispatch and wrote nothing") | — | entry A | `change` | Task 18 |
| 30 | `plugin/instructions/plan_orchestration_instructions_core.md` → A1.5.1, folder parenthesis | — | entry A | `change` | Task 14 |
| 31 | `plugin/instructions/plan_orchestration_instructions_core.md` → A1.5.1, `PASS` arm | — | entry A | `change` | Task 14 |
| 32 | `plugin/instructions/plan_orchestration_instructions_core.md` → A2.1, folder parenthesis | — | entry A | `change` | Task 14 |
| 33 | `plugin/instructions/plan_orchestration_instructions_core.md` → A2.1, `PASS` arm | — | entry A | `change` | Task 14 |
| 34 | `plugin/instructions/plan_orchestration_instructions_core.md` → B.2, folder parenthesis | — | entry A | `change` | Task 15 |
| 35 | `plugin/instructions/plan_orchestration_instructions_core.md` → C2.1, folder parenthesis | — | entry A | `change` | Task 15 |
| 36 | `plugin/instructions/plan_orchestration_instructions_core.md` → C2.1, `PASS` arm | — | entry A | `change` | Task 15 |
| 37 | `plugin/instructions/plan_orchestration_instructions_core.md` → E.1, folder parenthesis | — | entry A | `change` | Task 16 |
| 38 | `plugin/instructions/plan_orchestration_instructions_core.md` → E.2, `blocked` arm ("It wrote no file and is neither") | — | entry A | `no-change` | A blocked test could not review, so it saves none |
| 39 | `plugin/instructions/plan_orchestration_instructions_core.md` → E.2, **Round PASS** ("No round-level QA-review index") | — | entry A | `change` | Task 16 |
| 40 | `plugin/instructions/plan_orchestration_instructions_core.md` → G.2.1, folder parenthesis | — | entry A | `change` | Task 15 |
| 41 | `plugin/instructions/probe_route.md` → `## A reviewer's probe` | — | entry A | `change` | Task 5 |
| 42 | `plugin/instructions/qa_test_instructions.md` → step 3, folder parenthesis | — | entry A | `change` | Task 16 |
| 43 | `plugin/instructions/qa_test_instructions.md` → step 4, `blocked` arm | — | entry A | `no-change` | As row 38 |
| 44 | `plugin/instructions/task_plan_writing_instructions_core.md` → `### 2. Spawn ui-tests-plan-reviewer`, folder parenthesis | — | entry A | `change` | Task 11 |
| 45 | `plugin/instructions/unit_loop_core.md` → `### Per-unit review step`, folder parenthesis | — | entry A | `change` | Task 6 |
| 46 | `plugin/instructions/user_review_fixes_instructions_core.md` → `### D.2 Done summary` ("Each file that exists is a reviewer pass") | — | entry A | `change` | Task 6 |
| 47 | `plugin/schemas/architecture-reviewer.return.json` → `PASS`, `FAIL` | — | entry B | `change` | Task 7 |
| 48 | `plugin/schemas/business-parity-reviewer.return.json` → `PASS`, `FAIL` | — | entry B | `change` | Task 8 |
| 49 | `plugin/schemas/docs-reviewer.return.json` → `PASS` | — | entry B | `no-change` | Already requires `findings_file` on both verdicts; the review has no grades, and its definition writes the file on both |
| 50 | `plugin/schemas/layer-reviewer.return.json` → `PASS` | — | entry B | `change` | Task 6 |
| 51 | `plugin/schemas/qa-tester.return.json` → `PASS` | — | entry B | `change` | Task 12 |
| 52 | `plugin/schemas/review-plan-reviewer.return.json` → `PASS` | — | entry B | `change` | Task 10 |
| 53 | `plugin/schemas/skeptic-reviewer.return.json` → `PASS` | — | entry B | `change` | Task 9 |
| 54 | `plugin/schemas/task-plan-reviewer.return.json` → `PASS` | — | entry B | `no-change` | Already requires `findings_file`; its definition saves a file every round and fails on a Must Fix only |
| 55 | `plugin/schemas/ui-tests-plan-reviewer.return.json` → `PASS` | — | entry B | `change` | Task 11 |
| 56 | `cli/templates/state-dir/architecture_branch_review_point_reviews/README.md` | template | entry C | `change` | Task 4 |
| 57 | `cli/templates/state-dir/architecture_branch_reviews/README.md` | template | entry C | `change` | Task 3 |
| 58 | `cli/templates/state-dir/business_parity_branch_review_point_reviews/README.md` | template | entry C | `change` | Task 4 |
| 59 | `cli/templates/state-dir/business_parity_branch_reviews/README.md` | template | entry C | `change` | Task 3 |
| 60 | `cli/templates/state-dir/flow_progress/README.md` ("the clean-pass outcome") | template | entry C | `change` | Task 3 |
| 61 | `cli/templates/state-dir/qa_review_point_reviews/README.md` | template | entry C | `change` | Task 4 |
| 62 | `cli/templates/state-dir/qa_reviews/README.md` | template | entry C | `change` | Task 3 |
| 63 | `cli/templates/state-dir/review_plan_point_reviews/README.md` | template | entry C | `change` | Task 4 |
| 64 | `cli/templates/state-dir/review_plan_reviews/README.md` | template | entry C | `change` | Task 3 |
| 65 | `cli/templates/state-dir/skeptic_review_plan_reviews/README.md` | template | entry C | `change` | Task 3 |
| 66 | `cli/templates/state-dir/skeptic_review_point_reviews/README.md` | template | entry C | `change` | Task 4 |
| 67 | `cli/templates/state-dir/skeptic_reviews/README.md` ("The index appears only when") | template | entry C | `change` | Task 3 |
| 68 | `cli/templates/state-dir/skeptic_reviews/README.md` ("The mistake worth naming") | template | entry C | `change` | Task 3 |
| 69 | `cli/templates/state-dir/task_plan_point_reviews/README.md` | template | entry C | `change` | Task 4 |
| 70 | `cli/templates/state-dir/test_fix_plan_reviews/README.md` ("per plan review that raised a finding") | template | entry C | `change` | Task 3 |
| 71 | `cli/templates/state-dir/test_fix_plan_reviews/README.md` ("Files appear one per review that raised a finding") | template | entry C | `change` | Task 3 |
| 72 | `cli/templates/state-dir/test_fix_point_reviews/README.md` ("per failed unit review") | template | entry C | `change` | Task 4 |
| 73 | `cli/templates/state-dir/test_fix_point_reviews/README.md` (second paragraph) | template | entry C | `change` | Task 4 |
| 74 | `cli/templates/state-dir/ui_test_plan_reviews/README.md` | template | entry C | `change` | Task 3 |
| 75 | `cli/templates/state-dir/user_review_fix_plan_point_reviews/README.md` | template | entry C | `change` | Task 4 |
| 76 | `harness-runs/architecture_branch_review_point_reviews/README.md` | live | entry C | `change` | Task 32 |
| 77 | `harness-runs/architecture_branch_reviews/README.md` | live | entry C | `change` | Task 32 |
| 78 | `harness-runs/flow_progress/README.md` | live | entry C | `change` | Task 32 |
| 79 | `harness-runs/review_plan_point_reviews/README.md` | live | entry C | `change` | Task 32 |
| 80 | `harness-runs/review_plan_reviews/README.md` | live | entry C | `change` | Task 32 |
| 81 | `harness-runs/skeptic_review_plan_reviews/README.md` | live | entry C | `change` | Task 32 |
| 82 | `harness-runs/skeptic_review_point_reviews/README.md` | live | entry C | `change` | Task 32 |
| 83 | `harness-runs/skeptic_reviews/README.md` ("The index appears only when") | live | entry C | `change` | Task 32 |
| 84 | `harness-runs/skeptic_reviews/README.md` ("The mistake worth naming") | live | entry C | `change` | Task 32 |
| 85 | `harness-runs/task_plan_point_reviews/README.md` | live | entry C | `change` | Task 32 |
| 86 | `harness-runs/test_fix_plan_reviews/README.md` ("per plan review that raised a finding") | live | entry C | `change` | Task 32 |
| 87 | `harness-runs/test_fix_plan_reviews/README.md` ("Files appear one per review that raised a finding") | live | entry C | `change` | Task 32 |
| 88 | `harness-runs/test_fix_point_reviews/README.md` ("per failed unit review") | live | entry C | `change` | Task 32 |
| 89 | `harness-runs/test_fix_point_reviews/README.md` (second paragraph) | live | entry C | `change` | Task 32 |
| 90 | `harness-runs/user_review_fix_plan_point_reviews/README.md` | live | entry C | `change` | Task 32 |
| 91 | `devscene-flow-host/README.md` → **The per-entry loop.** | — | entry D | `change` | Task 29 |
| 92 | `devscene-flow-host/README.md` → **The meta-reviewed variant.** | — | entry D | `change` | Task 29 |
| 93 | `devscene-flow-host/README.md` → "`implement`'s `prohibited` goes to `advance`" | — | entry D | `change` | Task 29 |
| 94 | `devscene-flow-host/README.md` → **Check 11.** | — | entry D | `change` | Task 29 |
| 95 | `devscene-flow-host/README.md` → **Check 14.** | — | entry D | `change` | Task 29 |
| 96 | `docs/flow-graph-walker.md` → **Two routes, and what each commits.** | — | entry D | `change` | Task 31 — superseded by a dated paragraph, its text kept |
| 97 | `docs/flow-graph-walker.md` → **An answered reviewer escalation is delivered on the reviewer's re-dispatch.** | — | entry D | `change` | Task 31 — the same dated paragraph removes `flip_review_entry` |
| 98 | `docs/flow-graph-walker.md` → `### Phases A1.5 and A2` → **Not yet run.** | — | entry D | `no-change` | Quotes a past run's log line |
| 99 | `docs/flow-graph-walker.md` → **The meta-review runs only on `FAIL`.** | — | entry D | `change` | Task 31 |
| 100 | `docs/flow-graph-walker.md` → **Commit, then park, when there is an index; park alone when there is none.** | — | entry D | `change` | Task 31 |
| 101 | `docs/flow-graph-walker.md` → `### Phase C2` → **Not yet run.** | — | entry D | `no-change` | Quotes a past run's log line |
| 102 | `docs/structured-agent-returns.md` → **The docs and QA agents** ("a disabled `PASS` could not be a second variant") | — | entry D | `change` | Task 31 — the decision stands; the two agents that now follow it are recorded beside it |
| 103 | `docs/structured-agent-returns.md` → the decision on a malformed return ("round gate's `PASS` carrying no non-blank `findings_file`") | — | entry D | `change` | Task 31 |
| 104 | `docs/watcher.md` → the `commit-on-branch.sh` row | — | entry D | `change` | Task 31 |
| 105 | `docs/watcher.md` → **The sequence: the driver, then the engine session, in one launch subshell.** | — | entry D | `change` | Task 31 |
| 106 | `plugin/instructions/review_files.md` (new) | — | plan addition | `change` | Task 5 |
| 107 | `plugin/instructions/README.md` | — | plan addition | `change` | Task 5 |
| 108 | `plugin/instructions/agent_return_contract.md` → `## Who may cite this` | — | plan addition | `change` | Task 5 |
| 109 | `plugin/instructions/plan_review_rounds.md` → `## Who may cite this` | — | plan addition | `change` | Tasks 5 and 10, in that order |
| 110 | `plugin/instructions/plan_orchestration_instructions_core.md` → `## Review questions — every one parks` | — | plan addition | `change` | Task 14 |
| 111 | `plugin/instructions/improvement_observations_instructions.md` → the round-count rule | — | plan addition | `change` | Task 18 |
| 112 | `plugin/instructions/user_review_fixes_instructions_autonomous.md` → **QA rounds (Phase QA)** | — | plan addition | `change` | Task 18 |
| 113 | `plugin/instructions/user_review_fixes_instructions_core.md` → `### QA.1+ Run the QA loop` | — | plan addition | `change` | Task 16 |
| 114 | `plugin/instructions/task_plan_writing_instructions_autonomous.md` → the two `ui_test_pass` paragraphs | — | plan addition | `change` | Task 16 |
| 115 | `devscene-flow-host/src/devscene_flow_host/host/ledger_templates/task.md` | — | plan addition | `change` | Task 29 — byte-equal to rows 22–24's block |
