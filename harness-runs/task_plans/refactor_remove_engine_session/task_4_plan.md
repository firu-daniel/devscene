### Task 4 — Correct the other shipped scripts, state directory READMEs and source comments

**Goal:** nothing else in the `cli` layer describes a headless run that an engine session carries, and the analytics text says which records still count as engine sessions.

**Depends on:** Task 2. The watcher starts only the run driver, and the driver starts every agent session of a headless run. A session of a flow typed in a terminal still calls `run-summary.sh`.

**This task changes comments and prose only.** Committed analytics records count some sessions as `engine`. Those records must keep their figures, so `kind`, `engine_sessions`, the report's rows and every `jq` program stay as they are.

### Targets

- `cli/templates/scripts/run-summary.sh`
- `cli/templates/scripts/run-analytics.sh`
- `cli/templates/scripts/lib/run-analytics.jq`
- `cli/templates/scripts/lib/run-analytics-report.jq`
- `cli/templates/scripts/launch-sandboxed-gates.sh`
- `cli/templates/state-dir/docs_catalog/README.md`
- `cli/templates/state-dir/flow_progress/README.md`
- `cli/templates/state-dir/run_analytics/README.md`
- `cli/src/machine/paths.ts`
- `cli/src/remote/githubActions.ts`
- `cli/test/watcher-held-push.test.mjs`

**Work:**

- [ ] `run-summary.sh`: name its callers as the run driver, or the session of a flow typed in a terminal.
- [ ] `run-analytics.sh`, its two `jq` programs and the `run_analytics` README: an engine session is a session the watcher started itself, before 2026-12-25. New headless sessions are the driver's, named in its manifest, and a session no manifest names is still counted as an engine session.
- [ ] `launch-sandboxed-gates.sh`: its header names the run driver's Run gates rows as its only caller. The binding `<gate_launcher>`, which it names today, goes in Task 7.
- [ ] `docs_catalog` and `flow_progress` READMEs: remove the engine session. In `flow_progress`, a skipped phase is recorded by the run driver on the ledger's `remote-skipped:` line, not by a launch prompt.
- [ ] `paths.ts`, `githubActions.ts` and the failure messages of `watcher-held-push.test.mjs`: name the sessions the run driver starts.

**Verification:**

- `git grep -nE 'engine session|launch prompt|headless-run clause' -- cli/src cli/templates` finds only the analytics text about recorded sessions.
- `git diff -U0 HEAD -- cli/templates/scripts cli/src` changes only comment lines.
- `cli/test/watcher-held-push.test.mjs` passes.
