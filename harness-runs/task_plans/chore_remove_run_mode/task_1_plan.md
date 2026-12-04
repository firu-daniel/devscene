### Task 1 — Drop the run-mode skips from the planning graph and `--skipped` from the walker header and its core suites

**Goal:** The planning graph stops asking for a run-mode skip, so a planning walk's gates are skipped only by `phases.*`. The walker's suites stop passing `--skipped`, and they pin that a ledger written before this branch, still carrying a `- skipped:` line, skips nothing.

**Where this task stops.**
- It does not touch the host. `devscene-flow-walker` keeps accepting `--skipped`, and its predicate host keeps answering `run_mode_skips_<id>`, until Tasks 11 and 13 remove both. Nothing this task leaves behind calls either.
- The self-adopted copy `scripts/flows/task_plan_writing.graph.json` and `scripts/flow-walker.sh` are Task 17's.
- The other walker callers that still pass `--skipped none` (`flow-walker-resume`, `-fan-out`, `-hand-off`, `remote-run` suites) are Task 2's. They keep passing until Task 11, because the flag still parses.

### Targets

- `cli/templates/scripts/flows/task_plan_writing.graph.json`
- `cli/templates/scripts/flow-walker.sh` (header comment only)
- `cli/test/helpers/walker.mjs`
- `cli/test/flow-walker.test.mjs`
- `cli/test/flow-walker-ui-and-reentry.test.mjs`

**Work:**

- [ ] **The graph.** In `task_plan_writing.graph.json`:
  - Delete the three `vocabulary.predicates` members `run_mode_skips_parity`, `run_mode_skips_architecture` and `run_mode_skips_qa`.
  - Delete the three `skip` entries whose `when` names one of them: under `business_parity_review`, `architecture_review` and `ui_writer`.
  - `architecture_review` is then left with no `skip` entry. Remove its `skip` key entirely rather than leaving an empty array.
  - Keep `phase_parity_off`, `phase_qa_off` and their entries byte-identical, and change nothing else in the file: `description`, nodes, outcomes, `formatVersion` 6 (no key is added or removed from the format).
- [ ] **The walker header.** In `flow-walker.sh`'s header comment:
  - Remove ` [--skipped <ids|none>]` from the `start` and `next` usage lines.
  - Remove the `--skipped` entry from the flag list, every line of it.
  - Remove the "no run-mode record" clause from the `EXIT CODES` refusal list.
  - Remove ` --skipped none` from the worked example.
  - The script body parses no flag of its own and is unchanged; confirm with `grep -n -- '--skipped' cli/templates/scripts/flow-walker.sh`, which must print nothing afterwards.
- [ ] **`helpers/walker.mjs`.**
  - Rewrite `plantLedger(dir, branch, { legacySkipped } = {})` so that it writes the block in the shape this branch's ledger template has. Task 3 states that shape in `plugin/instructions/autonomous_pause_and_ledger.md` → `### 1.3 Templates`:
    ```
    # Flow progress — <branch>   (engine: task)

    ## Run mode
    - phases: parity=<flag>, qa=<flag>, docs=<flag>
    - remote-skipped: none
    ```
  - When `legacySkipped` is given, the helper also writes the two lines a pre-branch ledger carried, immediately after the heading: `Source: <stateDir>/task_prompts/<branch>_task_prompt.md → \`### Run mode\`` and `- skipped: <legacySkipped>`.
  - Restate the doc comment: it models the current block, and `legacySkipped` models a ledger written before the run mode was removed.
  - Remove the `skipped` option from `stepArgs`, `run` and `runConcurrently`, together with the `--skipped` push and its doc comment, so no call passes the flag.
- [ ] **`flow-walker.test.mjs`.**
  - Replace cases `(5)` and `(6)`, and delete `PASSED_BY_EXCLUSION` and the comment quoting the old `### 2` run-mode gate. The two new cases:
    - `(5)` "a pre-branch ledger's `- skipped: parity` line no longer skips the parity gate": a fixture with `parity: true`, `plantLedger(dir, BRANCH, { legacySkipped: 'parity' })`, then a round that dispatches all three gates, built with the file's existing helpers. Assert that `business_parity_review` is dispatched and that no action anywhere carries `passed-by-exclusion`.
    - `(6)` "with `phases.parity` false the parity gate is skipped by configuration whatever a pre-branch ledger says": `parity: false`, the same legacy plant. Assert the first set carries `skip: business_parity_review skipped`, and that no action carries `passed-by-exclusion`.
  - Drop `'--skipped', 'none'` from the two raw argument vectors that carry it, in the `no_ui` case and the `PASS` case.
  - Every expected value is written from the graph's rules, never copied from a run's output.
- [ ] **`flow-walker-ui-and-reentry.test.mjs`.**
  - Replace case `(3)` with "a pre-branch ledger's `- skipped: qa` line no longer skips the UI-test loop": `qa: true`, `plantLedger(dir, BRANCH, { legacySkipped: 'qa' })`, walked to the UI loop. Assert that `ui_writer` is dispatched and that no `report` carries `run-mode-skipped`.
  - Restate the comment that says `P2` is seeded `[-]` "whether by a run mode carrying `qa` or by `phases.qa` being `false`" so it names `phases.qa` only.
  - Drop `'--skipped', 'none'` from the three raw `walk(…)` vectors that carry it.
  - Update the closing coverage index: drop the "run-mode parity skip" and "run-mode qa skip" lines, and add one line each naming the new cases.

**Verification:**

- `npm test --workspace cli -- test/flow-walker.test.mjs` and `npm test --workspace cli -- test/flow-walker-ui-and-reentry.test.mjs` both pass. Both are files this task edits.
- `git grep -n -e run_mode_skips -e passed-by-exclusion -e run-mode-skipped -- cli/templates/scripts/flows/task_plan_writing.graph.json` prints nothing.
- `git grep -n -- '--skipped' -- cli/templates/scripts/flow-walker.sh cli/test/helpers/walker.mjs cli/test/flow-walker.test.mjs cli/test/flow-walker-ui-and-reentry.test.mjs` prints nothing.
- `node -e 'JSON.parse(require("fs").readFileSync("cli/templates/scripts/flows/task_plan_writing.graph.json","utf8"))'` exits 0.
