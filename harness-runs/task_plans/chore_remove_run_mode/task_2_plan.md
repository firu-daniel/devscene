### Task 2 — Drop `--skipped` from the remaining walker callers and reword the ledger README template

**Goal:**
- Every remaining `cli` caller of the walker stops passing `--skipped`, so Task 11 can remove the flag without breaking a suite.
- The flow-progress README an adopter receives names only the two skip provenances that remain.

**Depends on:** Task 1, which removed the `skipped` option from `cli/test/helpers/walker.mjs` and the `--skipped` flag from `flow-walker.sh`'s header.

**Where this task stops.**
- The prompt-injection screen's `run-mode-abuse` id is not touched here. `cli/test/prompt-injection-verdict.test.mjs` holds the script's `PI_CHECK_IDS` equal to the screener's `## The checks` table, so the script's half lands in Task 10, after Task 9 removes the table row.
- The self-adopted copy `harness-runs/flow_progress/README.md` is Task 17's.

### Targets

- `cli/test/flow-walker-resume.test.mjs`
- `cli/test/flow-walker-fan-out.test.mjs`
- `cli/test/flow-walker-hand-off.test.mjs`
- `cli/test/remote-run.test.mjs`
- `cli/templates/state-dir/flow_progress/README.md`

**Work:**

- [ ] **The walker callers.** Remove `'--skipped', 'none'` from every argument vector that carries it:
  - `flow-walker-resume.test.mjs`: the refused `next` vector.
  - `flow-walker-fan-out.test.mjs`: `nextArgs`.
  - `flow-walker-hand-off.test.mjs`: `startArgs`.
  - `remote-run.test.mjs`: the `start` and `next` calls through `${INIT_SCRIPTS_DIR}/flow-walker.sh`.
  
  Change nothing else in those files.
- [ ] **The ledger README template.** In `cli/templates/state-dir/flow_progress/README.md`, restate the second paragraph's `[-]` clause. A `[-]` is a phase excluded before the run began by a `phases.*` flag that is `false` in `devscene.config.json`, or by the execution environment the launch prompt's remote-job clause records. Remove "by the run's authored run mode". Change no other sentence. The file is written into an adopting repository as is.

**Verification:**

- `npm test --workspace cli -- test/flow-walker-resume.test.mjs`, `npm test --workspace cli -- test/flow-walker-fan-out.test.mjs`, `npm test --workspace cli -- test/flow-walker-hand-off.test.mjs` and `npm test --workspace cli -- test/remote-run.test.mjs` each pass. Each is a file this task edits.
- `git grep -n -- '--skipped' -- cli/test cli/templates` prints nothing.
- `git grep -n -i 'run mode' -- cli/templates/state-dir/flow_progress/README.md` prints nothing.
