### Task 4 — Override K: one headless QA-skip wording in both orchestration forks, and the flow document

**Goal:** Make the Done summary's QA line say why QA did not run in every headless run, local or job, and how to run it. Make the plugin's own flow document say that a headless run skips the phase. Today Override K in both autonomous orchestration forks names a GitHub Actions job as the only reason, and sends the reader to run QA "locally". A local watcher run is now excluded too, so the route is a session started from a terminal.

**Depends on:** Task 3, which renames the provenance in `plugin/instructions/autonomous_pause_and_ledger.md` → `### 1.3` to the **headless-run exclusion**. It is recorded on the ledger's `remote-skipped:` line (id `qa`) from the launch prompt's **headless-run clause**, and that clause reaches `E` (task engine) and `R4` (user-review engine) only, never `P2`. This task's Override K keys on exactly that recorded line, unchanged: "When the ledger's recorded `## Run mode` block carries `remote-skipped: qa`". It changes only the wording the line triggers. The wire `remote-skipped:` and the id `qa` keep their spelling.

**Where this task stops.** The watcher's own `completed` notification text is **Task 1**'s. `docs/remote-execution.md` quotes this task's two Done-summary lines and cites the Override K heading. **Task 6** updates that quote and that citation to the text below, so the heading and lines here are a contract with that file. The cores' `### D.2 Done summary` bullets are mode-neutral ("the execution-environment skip … is replaced by the driving fork's wording for it"), so this task does not touch them.

### Targets

- `plugin/instructions/plan_orchestration_instructions_autonomous.md` — the opening summary's "(K)" and `## Override K`.
- `plugin/instructions/user_review_fixes_instructions_autonomous.md` — the opening summary's "(K)" and `## Override K`.
- `plugin/docs/AUTONOMOUS_FLOW.md` — **4. The interactive-test phase (Phase E, gated on `phases.qa`).**

**Work:**

- [ ] **The heading, in both forks.** Retitle `## Override K — remote-job QA skip (autonomous fork only)` to `## Override K — headless QA skip (autonomous fork only)`. In each fork's opening summary paragraph, "the remote-job QA skip's Done-summary arm (K)" becomes "the headless QA skip's Done-summary arm (K)". Before saving, re-derive the heading's citers with `git grep -n 'remote-job QA skip' -- plugin cli docs README.md`. Every hit outside the two forks and `docs/remote-execution.md` (Task 6's) is an extra site: report it in the return rather than editing outside this task's targets.
- [ ] **`plan_orchestration_instructions_autonomous.md` → Override K's replacement line.** It becomes exactly:
  `` QA (Phase E): skipped — this run was launched headless by the watcher, locally or on GitHub Actions, and its sandboxed session cannot drive a browser (authority: the `remote-skipped:` line the run's ledger recorded). Run /devscene:branch-qa-test <branch> from a terminal session before merging. ``
  Keep the override's trigger sentence and its closing paragraph ("A block with no `remote-skipped:` line, or `remote-skipped: none`, leaves the core's bullet in force …") as they are.
- [ ] **`user_review_fixes_instructions_autonomous.md` → Override K's replacement line.** It becomes exactly:
  `` QA (Phase QA): skipped — this round was launched headless by the watcher, locally or on GitHub Actions, and its sandboxed session cannot drive a browser (authority: the `remote-skipped:` line the round's ledger recorded). Run /devscene:branch-qa-test <branch> from a terminal session before merging. ``
  Keep the trigger sentence and the closing paragraph as they are.
- [ ] **`plugin/docs/AUTONOMOUS_FLOW.md` → paragraph 4.** After the sentence ending "on pass and on any halt.", add one or two sentences with the following content:
  - A run the watcher launches skips this phase whenever `phases.qa` is on: every such session runs under the sandbox profile, where a browser cannot be driven.
  - Its launch prompt carries the headless-run clause, its ledger records `remote-skipped: qa` and seeds `E` `[-]`, while the UI-test plan is still written, and its Done summary names the QA command to run from a terminal session, where the phase runs.
  - Cite `${CLAUDE_PLUGIN_ROOT}/instructions/autonomous_pause_and_ledger.md` → `### 1.3` and `${CLAUDE_PLUGIN_ROOT}/instructions/plan_orchestration_instructions_autonomous.md` → `## Override K — headless QA skip (autonomous fork only)`.
  - Name no adopter value. The slash-command name is the plugin's own and may appear.

**Verification:**

- `git grep -n -E 'remote-job QA skip|executed on GitHub Actions, where' -- plugin` prints nothing.
- `git grep -n 'Override K — headless QA skip (autonomous fork only)' -- plugin` lists both forks' headings and the new `AUTONOMOUS_FLOW.md` citation.
- Read each fork's Override K: its trigger still keys on the recorded `remote-skipped: qa`, and its new line names the terminal-session route.
- `bash scripts/typecheck.sh` runs clean, or every failure it reports lies outside this task's files.
