### Task 2 — Pin the local headless skip in its own suite, and reword the ledger README and the `phases.qa` model comment

**Goal:** Hold the local watcher's half of the headless QA skip with a behavioural suite of its own. The existing job suite covers only `JOB_MODE=1`, and the driver suite covers only the script-driven path. Also bring the two `cli`-layer texts that describe the skip into line: the adopter-facing flow-progress README template, and the `HarnessPhases.qa` doc comment that condenses the schema's description.

**Depends on:** Task 1. That task makes the watcher's `headless_qa_skipped` hold on every launch, local or job, for the `task` and `user_review` engines with `phases.qa` `true`. When it holds, every task and user-review launch prompt carries this exact clause, beginning:
`This run is a headless launch by the watcher, locally or in a GitHub Actions job, whose session runs under the sandboxed autonomous profile, where the interactive-test phase cannot drive a browser: record it on the ledger's remote-skipped line, …`
The single `completed` notification's detail is then exactly `ready for review; interactive tests skipped (headless run): run /devscene:branch-qa-test <branch> from a terminal session`. This task restates both so it can assert them. It edits nothing in the watcher.

**Where this task stops.** The schema description that the model comment condenses is **Task 6**'s (`schemas/devscene.config.schema.json` → `phases.qa`). Its new text says the phase runs only in a session started from a terminal and that every run the watcher launches skips it, and this task's one-line comment says the same. The ledger contract that defines "the headless-run clause" is **Task 3**'s, in `plugin/instructions/autonomous_pause_and_ledger.md` §1.3. Do not edit `harness-runs/flow_progress/README.md`: it is `init` output in this checkout and is re-rendered after merge.

### Targets

- `cli/test/watcher-headless-qa-skip.test.mjs` (new) — the local launch's clause and notification, per engine and per `phases.qa`.
- `cli/templates/state-dir/flow_progress/README.md` — "the launch prompt's remote-job clause records".
- `cli/src/config/model.ts` → `HarnessPhases.qa`'s doc comment.

**Work:**

- [ ] **`cli/test/watcher-headless-qa-skip.test.mjs`.** Open it with a header in the words "The rule this suite enforces". The rule: a local watcher launch, outside job mode, with `phases.qa` `true` gives the `task` and `user_review` engine prompts the headless-run clause and gives the run's one `completed` notification the headless-skip detail. The `docs` engine gets neither. With `phases.qa` `false`, no engine gets either.
  - The header also names what is deliberately not covered and why. The job half is `cli/test/watcher-remote-job.test.mjs`'s, and the driver flag is `cli/test/watcher-planning-driver.test.mjs`'s.
  - Build it on `createWatcherFixture` (`cli/test/helpers/watcher.mjs`), whose `prompts()` and `notifications()` record each launch. Leave `execution.scriptDrivenPlanning` off, so each launch is one engine session.
  - Drop each engine's file the way the existing local suites do. `cli/test/watcher-review-drop-payloads.test.mjs` shows the review and docs drops, and `finishedLedgerBody` gives a ledger that classifies as `completed`.
  - Write each expected string as a literal from the texts above, never from the watcher's output.
- [ ] **`cli/templates/state-dir/flow_progress/README.md`.** Replace "the execution environment the launch prompt's remote-job clause records" with "the execution environment the launch prompt's headless-run clause records — every run the watcher launches, locally or in a GitHub Actions job". Change nothing else in the file.
- [ ] **`cli/src/config/model.ts`.** Make `HarnessPhases.qa`'s doc comment read: `Run the interactive test phase, which drives the running application; only a session started from a terminal runs it, and every run the watcher launches skips it. Reads {@link HarnessQa}.` This keeps the one-line condensed form the module's header requires of a field mirroring the schema.

**Verification:**

- `npm test --workspace cli -- test/watcher-headless-qa-skip.test.mjs` passes. Its `phases.qa` `true` cases assert that the clause and the detail are **present** for `task` and `user_review`, not merely that `docs` lacks them, so they would fail against a predicate that still required `JOB_MODE=1`.
- `grep -n 'remote-job' cli/templates/state-dir/flow_progress/README.md` prints nothing.
- `bash scripts/typecheck.sh` runs clean, or every failure it reports lies outside this task's files.

**Deviations from plan:**

- **Evidence downgrade:** the claim that the `phases.qa` `true` cases "would fail against a predicate that still required `JOB_MODE=1`" rests on reading, not on a red run. No mutation of `headless_qa_skipped` was executed. Read: `assertSkipped` asserts `prompt.includes(CLAUSE)` and `detail === DETAIL` for `task` and `user_review`. Every launch runs outside job mode. A `JOB_MODE=1`-gated predicate leaves the clause and the detail empty there, so both assertions would fail.
- **Assumption:** the user_review case reuses the task case's fixture: a task drop, then a `<branch>_review.md` drop on the same branch, so the reuse path has a copy. The docs case gets its own fixture, because a docs drop cuts a fresh branch copy. This is reversible because it is only how the test is laid out.
