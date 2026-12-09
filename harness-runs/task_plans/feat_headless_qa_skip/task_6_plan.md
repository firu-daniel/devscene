### Task 6 — Docs: `phases.qa` row and schema description, README, remote-execution and watcher say headless runs skip QA

**Goal:** Make the documentation say what the branch built. Every run the watcher launches, local or in a GitHub Actions job, skips the interactive-test phase when `phases.qa` is on. Such a run still writes the UI-test plan, records the skip on its ledger and ends at "ready for review". The phase runs only in a session started from a terminal, which has no sandbox and a user present.

**Depends on:** Tasks 1 and 4. This task quotes their texts verbatim, so here they are, exactly:

- **Task 1 — the watcher.** The predicate is `headless_qa_skipped` in `cli/templates/scripts/autonomous-watcher.sh`; the old name `job_qa_remote_skipped` is gone. It holds on every launch, local or job, for the `task` and `user_review` engines with `phases.qa` `true`. The launch prompt's clause opens `This run is a headless launch by the watcher, locally or in a GitHub Actions job, whose session runs under the sandboxed autonomous profile, where the interactive-test phase cannot drive a browser: …`. The run driver gets `--remote-skipped qa`. The `completed` notification's detail is `ready for review; interactive tests skipped (headless run): run /devscene:branch-qa-test <branch> from a terminal session`.
- **Task 4 — the Done summary.** The heading in both forks is `## Override K — headless QA skip (autonomous fork only)`. The task-engine Done-summary line opens `` QA (Phase E): skipped — this run was launched headless by the watcher, locally or on GitHub Actions, … ``, and the user-review line opens `` QA (Phase QA): skipped — this round was launched headless by the watcher, … ``.

The ledger line keeps its wire name `remote-skipped: qa`, and its contract stays `plugin/instructions/autonomous_pause_and_ledger.md` → `### 1.3`, which Task 3 rewords around "the launch prompt's headless-run clause".

**How this task's implementer reads the conventions.** This is the catch-all layer, so read every configured `layers[].conventions` document; the docs describe behaviour across `cli` and `plugin`. Four rules bind the edits below:

- `schemas/` and `docs/config.md` §5 are one contract with `cli/src/config/model.ts`, whose `HarnessPhases.qa` comment Task 2 condenses from the same sentence (`.claude/context/conventions.md` → `### The order files are created…`, item 1).
- Every command an adopter runs sits in a fenced block, one per line (`harness-runs/lessons.md` → *Adopter-facing documentation*).
- The maintainer's check that QA cannot run sandboxed carries no recorded command or message, so do not state it as a measurement (`.claude/context/conventions.md` → `## Documents of record`). Leave `docs/sandbox-record.md` residual 3 alone.
- Do not edit `docs/flow-graph-walker.md`: it is **Task 7**'s.

### Targets

- `schemas/devscene.config.schema.json` → `properties.phases.properties.qa.description`.
- `docs/config.md` → §5's `phases.qa` row.
- `README.md` → the diagram's node `E`; `## Scope and limits` → `### The shape of the system`, the sandbox bullet.
- `docs/remote-execution.md` → `### The interactive-test phase`; the script-driven-planning paragraph that follows it.
- `docs/watcher.md` → **The sequence: the driver, then the engine session, in one launch subshell.**; the `phases.qa` accounts paragraph in `## 4.`; `## 6. What a human must do, and what ships unexercised`.

**Work:**

- [ ] **Schema and config row, one sentence.** In the schema's `phases.qa` description and in `docs/config.md`'s `phases.qa` row description, insert this before "Reads 'qa' / Reads `qa`": `It runs only in a session started from a terminal: every run the watcher launches, locally or in a GitHub Actions job, skips it, because those sessions run sandboxed and cannot drive a browser.` Keep each file's own quoting of `qa`. The description is a JSON string, so no line break or unescaped `"` enters it.
- [ ] **`README.md`.** In the diagram, node `E`'s label drops `interactive tests →`, since a run the watcher launches never reaches that phase. In `### The shape of the system`'s sandbox bullet ("**An unattended run's Bash commands run in an OS sandbox; …**"), after "the interactive-test phase is unmeasured under the sandbox.", add this sentence: "A run the watcher launches therefore skips that phase: with `phases.qa` on, it still writes the UI-test plan, records the skip on its ledger and ends at \"ready for review\". Run the phase from a terminal session, which has no sandbox and a user present:". Follow it with a fenced block holding `/devscene:branch-qa-test <branch>` on its own line, then the bullet's existing closing sentence.
- [ ] **`docs/remote-execution.md` → `### The interactive-test phase`.**
  - Reframe **Decision:** so that every run the watcher launches skips the phase, a remote run included. Every such session runs under the sandbox profile, where a browser cannot be driven. Keep the job-specific reasons (no display or headless flag, no application dependencies, no credentials file) as the further reasons a job could not run it even unsandboxed.
  - **What the run records.** Replace "job mode adds one clause … and a local launch gets none" with "every watcher launch, job mode and local alike, adds one clause". Cite `autonomous-watcher.sh` → `headless_qa_skipped` instead of the `JOB MODE` block. In its first bullet, replace "a later round of the same branch run locally" with "a later round of the same branch started from a terminal".
  - Update the quoted Done-summary line and its Override K heading citation to Task 4's texts, and the quoted notification detail to Task 1's.
  - Rename **The local route.** to **The terminal route.** Its text: run `/devscene:branch-qa-test <branch>` before merging, from a terminal session, in the mirror after `remote-run.sh sync` or in any checkout of the pushed branch.
  - In the next paragraph, "In a job whose `phases.qa` is `true` the watcher passes the driver `--remote-skipped qa`" becomes "With `phases.qa` `true` the watcher passes the driver `--remote-skipped qa`, in a job as on a local launch". Its following clause names "the headless-run clause".
- [ ] **`docs/watcher.md`.**
  - In **The sequence: …**, "In a job whose `phases.qa` is `true` the watcher passes it `--remote-skipped qa`" becomes "With `phases.qa` `true` the watcher passes it `--remote-skipped qa` on every launch, local or job". The cited function becomes `headless_qa_skipped`.
  - Rewrite the accounts paragraph that opens "**With `phases.qa` on, a test finding no free account is reported `blocked`…**". A run the watcher launches skips the interactive-test phase and takes no account. So size the credentials file by how many interactive-test sessions are started from terminals at once. Drop "`MAX_PARALLEL_RUNS` is the upper bound". Keep the lock-directory and `QA_USER_LOCK_TTL` sentences.
  - Add one paragraph to `## 6. What a human must do, and what ships unexercised`: with `phases.qa` on, every run the watcher launches ends with the interactive-test phase skipped (seeded `[-]`, named in the `completed` notification), so the human step is to run it from a terminal session before merging. Put the command in a fenced block of its own.

**Verification:**

- `git grep -n -E 'job_qa_remote_skipped|unsupported on GitHub Actions|executed on GitHub Actions, where|a local launch gets none|In a job whose .phases\.qa. is .true.|remote-job QA skip' -- README.md docs/remote-execution.md docs/watcher.md docs/config.md schemas` prints nothing.
- `jq empty schemas/devscene.config.schema.json` exits 0, so the schema still parses.
- Read each quoted Done-summary line, notification detail and clause opening in `docs/remote-execution.md` against Tasks 1 and 4 as restated above: they match character for character.
- Every slash command added to `README.md` and `docs/watcher.md` sits alone on a line inside a fenced block.

- **Deviations from plan:**
  - **Assumption:** `docs/remote-execution.md` → `## 2.` step 8 (**Done.**) said the branch "still owes it a local run", outside the listed targets; reworded to "a run from a terminal session" per the story's rule that every local route to QA becomes "from a terminal session", since a local watcher run now skips QA too. One phrase, reversible.
