### Task 2 — Add the source guard holding both autonomous `<gate_launcher>` rows to their two arms

**Goal:** Add one new `cli` suite that fails when either autonomous implementation fork's `<gate_launcher>` row drops its manual / interactive arm, points that arm back at the gate launcher, or drifts from the other fork's row. The suite also proves the check fires, by running its checker against violating rows held as data. The incident behind this branch was a hand-started autonomous run whose Phase G issued the launcher and could only be refused, and this guard keeps that from coming back silently.

**Depends on:** Task 1, which rewrites the `<gate_launcher>` row in `plugin/instructions/plan_orchestration_instructions_autonomous.md` and in `plugin/instructions/user_review_fixes_instructions_autonomous.md`, each under `## Mode contract — bindings`, as one table line beginning `` | `<gate_launcher>` | ``. The contract Task 1 commits those rows to, which this suite asserts as written:

- the two rows are byte-identical;
- each contains `**Headless / watcher entry point:** ` followed by `` `bash <MAIN_REPO>/<scripts_dir>/launch-sandboxed-gates.sh <repo_root> <gate_key>_round_<gate_round>` ``;
- after that, each contains `**Manual / interactive entry point:** ` immediately followed by `` `none` — ``;
- the text after the manual marker never contains `launch-sandboxed-gates.sh`.

Task 1 owns the prose. This task edits no plugin file. If the rows do not satisfy the contract, report it as a blocker naming the row; do not edit the row or loosen the assertion.

### Targets

- `cli/test/gate-launcher-entry-points.test.mjs` (new).

**Work:**

- [ ] **Header and helpers.** Open the file with the header `.claude/context/conventions.md` → `## The testing bar` requires. It states the rule the suite exists to enforce: an autonomous engine's Phase G issues the gate launcher only on its headless / watcher entry point, and its manual / interactive entry point binds `none`, identically in both autonomous implementation forks; the semi-autonomous forks bind `none`; and the core's G.1 issues the run form on `none`. The header also argues that this is a source guard, the last resort that section permits: the route is instruction prose an orchestrator session reads, and no behavioural test reaches it. Under "Deliberately not covered" it names whether a live session places itself on the right entry point, which needs a live session. Read the files the way `cli/test/run-gates-park-answer.test.mjs` does: `readFileSync(join(WORKSPACE_ROOT, rel), 'utf8')`, with `WORKSPACE_ROOT` from `./helpers/fixture.mjs`, and a `section(file, heading)` slice from the heading to the next heading of the same or a higher level that fails by name when the heading is absent. The suite reads five fixed files and no tree, so it is not a tree guard and owes no `treeGuards` entry (`plugin/instructions/unit_loop_core.md` → `## The test-run rule`, point 8's boundary).
- [ ] **The checker as a pure function.** Write `gateLauncherRow(file)`, which returns the one line beginning `` | `<gate_launcher>` | `` inside `## Mode contract — bindings` and fails by name when there is none or more than one. Write `autonomousRowProblems(row)`, which returns an array of problem strings, empty when the row satisfies the contract above. It reports: a missing headless marker; a headless arm (the text between the two markers) not containing the launcher command; a missing manual marker, or a manual marker that comes before the headless marker; manual-arm text that does not start with `` `none` — ``; and manual-arm text that contains `launch-sandboxed-gates.sh`. A manual arm routing anywhere but `none`, or no manual arm at all, is a problem (`harness-runs/lessons.md` → `## Tests and tree guards`, the "must route to X" rule).
- [ ] **Cases on the real files.** (a) Both autonomous forks' rows have no problems, and the two rows are `===`. (b) The rows of `plugin/instructions/plan_orchestration_instructions_semi_autonomous.md` and `plugin/instructions/user_review_fixes_instructions_semi_autonomous.md`, each under `## Mode contract — bindings`, have a value cell starting `` `none` — ``. (c) `plugin/instructions/plan_orchestration_instructions_core.md` → `### G.1 Run the gates` contains ``When `<gate_launcher>` is `none`, issue the run form``.
- [ ] **Case (d), the checker fires on violating rows held as data.** Build each one from the real plan-orchestration fork's row by a single string edit: the manual arm removed; the manual arm's `` `none` `` replaced by the launcher command; the two arms' order swapped; the headless arm's command removed. Assert `autonomousRowProblems` returns at least one problem for each, and none for the unedited row. Each violating row lives only as a string in the test, and no file is written.

**Verification:**

- Run this task's own new file, from the repository root, as one plain foreground command: `npm test --workspace cli -- test/gate-launcher-entry-points.test.mjs`. Every case passes. Read the `# tests` / `# pass` / `# fail` counts and the exit status, and check that `# tests` is greater than zero. Do not narrow the run with `--test-name-pattern`.
- Case (d) shows each violation reported. The guard is proven by its own cases, never by editing a plugin file to watch it fail.
- `git status --porcelain` after the run lists only `cli/test/gate-launcher-entry-points.test.mjs`: the suite writes nothing into the checkout.
