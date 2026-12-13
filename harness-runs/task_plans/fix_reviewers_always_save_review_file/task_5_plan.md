### Task 5 — Add `review_files.md`, the one owner of the saving and verdict rules

**Goal:** One shared instruction module states when a review saves its file, what makes each review fail, what a file with no finding looks like, and how a saved review is read. Every agent and flow file points at it.

**Consumers.** Tasks 6–13 make the reviewer definitions cite it, Tasks 14–18 the flow files, and Task 30 tests the roster and the citations. Headings below are cited by name, so write them exactly.

### Targets

- `plugin/instructions/review_files.md` (new)
- `plugin/instructions/README.md`
- `plugin/instructions/probe_route.md`
- `plugin/instructions/agent_return_contract.md` and `plugin/instructions/plan_review_rounds.md` — their `## Who may cite this` rosters only.

**Work:**

- [ ] Create `review_files.md`: an H1 and no frontmatter, a `## Resolved values` section in the form `agent_return_contract.md` uses (it declares no token), then the four sections below and `## Who may cite this`. Write direct instructions, no rationale.
- [ ] `## The saving rule` — a review that ran saves its review file at the path its dispatch names, creating the folder itself, whether it passed or failed and whether or not it found anything. A reviewer that could not review saves none: an `outcome` of `blocker`, an interactive test returned `blocked`, or a phase that is off. Do not mention probe files here: `probe_route.md` already states its own exception, and its roster is closed.
  `## The verdict` — a table:

  | Review | Fails on |
  |---|---|
  | Task plan, user-review fix plan, UI-test plan, test fix plan, and the meta-review of a code or skeptic review | `${CLAUDE_PLUGIN_ROOT}/instructions/plan_review_rounds.md` → `## The verdict`: a Must Fix only |
  | Per-unit layer review | A Must Fix only |
  | Business-parity, architecture and skeptic review of the implemented branch | Any finding: Must Fix, Should Fix or Nice to Have |
  | Interactive test | Any finding |
  | Documentation review | What its own definition states; it has no grades |
  | Branch review | Returns no verdict; every finding is fixed |

  Then: in a review that fails on any finding, a `FAIL` whose findings are all Should Fix or Nice to Have carries a `must_fix_count` of `0`, and every finding goes through that phase's fix loop. In a review that fails on a Must Fix only, a review whose findings are all Should Fix or Nice to Have is a `PASS`, and they stay in the saved file.
- [ ] `## A file with no finding` — a flat findings file is its usual heading, any header lines its own format requires, then the one line `No findings.`, with no `## Must Fix`, `## Should Fix` or `## Nice to Have` heading. A split index is its `## Context` paragraph, then `## Phase 2 Readiness — Ordered Fix List` holding the one line `No findings.` and no entry, with no severity section and no `finding_<N>.md`. A plan round's file keeps the shape `plan_review_rounds.md` → `## The round file` gives it. A severity heading appears in any review file only when an item sits under it.
  `## Reading a saved review` — a saved file alone never means there is something to fix, on a first pass and on a resume alike. A fix loop is opened by the verdict a reviewer returned, or on a resume by a `[ ]` entry in the readiness list of an index the ledger or the branch shows committed. An index with no `[ ]` entry has nothing to fix. For a split review that fails on any finding, the readiness list settles a disagreement: a `PASS` over an index listing an entry is read as `FAIL`, and a `FAIL` over an index listing none is a return that fails `agent_return_contract.md` → `## Reading a return`. An uncommitted review file an interrupted session left is never a result: the review runs again and replaces it.
- [ ] `## Who may cite this` — a roster naming every document Tasks 6–18 make a citer: the agents `architecture-reviewer`, `branch-reviewer`, `business-parity-reviewer`, `layer-reviewer`, `qa-tester`, `review-plan-reviewer`, `skeptic-reviewer`, `ui-tests-plan-reviewer`; and the instructions `autonomous_pause_and_ledger.md`, `improvement_observations_instructions.md`, `plan_orchestration_instructions_autonomous.md`, `plan_orchestration_instructions_core.md`, `qa_test_instructions.md`, `task_plan_writing_instructions_core.md`, `unit_loop_core.md`, `user_review_fixes_instructions_core.md`. Close with the sibling modules' sentence that a citer points and never restates, and a new citer joins the list. The module itself points at `agent_return_contract.md` and `plan_review_rounds.md`, so add it to both of their rosters in this task.
  In `README.md`, name the new module where that file describes the shared ones. In `probe_route.md` → `## A reviewer's probe`, replace *"or that has a `PASS` touch no disk"* with wording that fits a `PASS` that saves its review file; the probe file stays the one extra file a reviewer may write.

**Verification:**

- The module names every review in the table once, and states each rule in one section only.
- `${CLAUDE_PLUGIN_ROOT}`-rooted paths resolve, and no adopter value appears as a literal.
- `git grep -n "touch no disk" -- plugin/instructions/probe_route.md` returns no hit.
