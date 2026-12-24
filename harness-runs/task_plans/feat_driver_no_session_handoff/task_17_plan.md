### Task 17 — Rewrite the watcher guide's driver sequence

**Goal:** An operator reading `docs/watcher.md` learns that a run the driver starts ends with the driver, and what the driver does in each case it used to hand over.

**Depends on:** Task 14. The behaviour to document:

- **Sandbox off.** When the main checkout's own permission profile has its sandbox off (`sandbox.optOut`), the launcher answers `in-session` and the driver runs the gate round itself, unsandboxed, through to the end of the run, test fixes and the park at the round cap included. STOP, the kill switch and PAUSE end that round as they end a sandboxed one. With the sandbox on, a launcher that refuses, or a host that cannot start the sandbox, parks the run and no gate runs.
- **Docs phase found off** while `Dd` or `R5d` is open: the run parks. The question says what the run recorded, what the configuration says now, and both ways on: set `phases.docs` to `true` in the run copy's `devscene.config.json`, commit and answer, for the documents; leave it `false` and answer, to finish without them. The run then records the phase as off and marks the entry `[-]`.
- **Committed target list that cannot be read:** the entry is ticked, the list keeps its content, and the cause is in the run log and the observations. The run summary says the list could not be read.
- **`E` or `R4` open:** the driver marks it `[-]` at the start of the run, records `qa` on the ledger's `remote-skipped:` line, and starts no dev server and no browser. The run summary says the interactive tests were not run.
- **Any other open entry the driver does not run:** the run is `failed`, and its log names the entry.
- **End-of-run checks** are applied before every run the driver finishes.
- **`next: done`** is the driver's only hand-off.

**What stays true.** A launch whose driver is not ready goes to an engine session, which finishes the run without the end-of-run checks. The watcher still accepts a ledger id on the `next:` line, although no driver answers one. Do not describe either as removed.

### Targets

- `docs/watcher.md`

**Work:**

- [ ] `## 1. The loop in one page`, item 6, and the §2 table rows for `flows/user_review_run_gates.graph.json`, the task run's Run gates and docs graphs where they name a hand-off, and `launch-sandboxed-gates.sh`.
- [ ] **The sequence: the driver, then the engine session, in one launch subshell.**: replace the passages that start the engine session at `E`, `Dd` or `G` with the behaviour above, and keep the archive and hold rules. The heading text changes only if nothing cites it; check with `git grep`.
- [ ] **The sequence for a user-review round.**: steps 5 and 6 where they name a hand-off at `RG` or `R5d`; replace step 11 with the case of a driver that could not start; keep step 12.
- [ ] **Where it runs, by execution mode.** and the exit-status table's `0` row and the *"which are the engine session's"* clause of its `3` row.
- [ ] **What parks or pauses the driver, and what it retries.**: add the docs-phase park, and that a gate round that cannot be started parks whichever way it was started.

**Verification:**

- `grep -nE 'engine session starts (there|at `)|hands? off at|takes over\*\* only' docs/watcher.md` prints nothing.
- Every remaining `engine session` passage is about a launch whose driver could not start, the watcher's own handling of a session, or a measured past run.
