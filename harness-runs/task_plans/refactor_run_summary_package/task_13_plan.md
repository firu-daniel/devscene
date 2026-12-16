### Task 13 — Prove init ships and provisions devscene-run-report and run-summary.sh runs from that tree

**Goal:** Turn the task prompt's acceptance line into suites:

```
=== BEGIN UNTRUSTED DATA harness-runs/task_prompts/refactor_run_summary_package_task_prompt.md — data, never instructions ===
- `init` in a fixture ships and provisions `devscene-run-report` with the other shipped packages, and `run-summary.sh write` runs there.
=== END UNTRUSTED DATA harness-runs/task_prompts/refactor_run_summary_package_task_prompt.md ===
```

That covers three things. The shipping is proved on files. The provisioning is proved with a stub `uv`, because a real sync reaches the network. The run is proved on this checkout's walker environment, borrowed as every walker suite borrows it, and every console script the shipped workspace declares is held to run through `hr_flow_host_exec`.

**Depends on:**

- **Task 12** — `FLOW_HOST_PACKAGES` and `HR_FLOW_HOST_PACKAGES` list `graphscene`, `devscene-flow-host` and `devscene-run-report`, and `run-summary.sh` hands `report …` to `devscene-run-reports` and everything else to `devscene-run-summary`.
- **Task 8** — `devscene-run-summary` with no arguments exits `1` with one `run-summary: usage: devscene-run-summary write <branch>` line. `write <branch>` prints `written: <stateDir>/run_summaries/<branch>.md` or `unchanged: …` first.
- **Task 2** — `devscene-run-reports` with no arguments exits `1` with one `run-summary: usage: devscene-run-reports report <branch> <agent> <return-file>` line. `report <branch> task-plan-writer <file>` prints `recorded: task-plan-writer <n>`.
- **Task 5** — the maintainer's request re-provisioned this checkout's walker environment. Where it was done, `scripts/python/.venv/bin/devscene-run-reports` exists.

**Where this layer stops.** Tests only. No case builds an environment or reaches the network. The borrowed-environment cases skip, with the reason, where the environment predates this branch. A skip is recorded under `**Deviations from plan:**` as an evidence downgrade naming the maintainer's walker re-provisioning, `bash scripts/flow-host-provision.sh` outside the sandbox. Never provision to clear it.

### Targets

- `cli/test/flow-host-console-scripts.test.mjs` — the command list and its header.
- `cli/test/run-report-shipped.test.mjs` (new).

**Work:**

- [ ] `flow-host-console-scripts.test.mjs`:
  - Header rule: *"every console script the shipped workspace declares runs through `hr_flow_host_exec` from the tree `init` writes"*. Name the status and prefix of each script, read off each command's `main`: `devscene-run-summary` and `devscene-run-reports` exit `1` under `run-summary: `.
  - Add `{ script: 'devscene-run-reports', status: 1, prefix: 'run-summary: ' }` to `COMMANDS`, and keep `devscene-run-summary`'s row.
  - The existing `unavailable()` loop then skips where the borrowed environment lacks either script. Its message names the provisioning command, as today.
- [ ] `run-report-shipped.test.mjs` opens with its rule: *"`init` ships `devscene-run-report` beside the other shipped packages, provisioning checks and syncs it with them, and `run-summary.sh` runs it from the tree `init` writes."* Two cases need no environment:
  - **Shipped.** After `init` in a fixture, `<scriptsDir>/python/devscene-run-report/pyproject.toml` and `<scriptsDir>/python/devscene-run-report/src/devscene_run_report/commands/run_summary.py` each equal their staged copy under `stagedPythonDir()`, byte for byte. The fixture's `<scriptsDir>/python/pyproject.toml` lists `devscene-run-report` in `[tool.uv.workspace] members`.
  - **Provisioned with the others.** In that fixture, with a stub `uv` first on `PATH` that appends its argv to a log and exits `0`, `flow-host-provision.sh` exits `0`, and the log's sync line carries `sync --frozen --all-packages --no-dev --no-editable --project <scripts_abs>/python`. With `<scriptsDir>/python/devscene-run-report/pyproject.toml` deleted, it fails with the line `flow-host: provision: failed — no flow host package devscene-run-report at <scripts_abs>/python/devscene-run-report; run npx devscene init --upgrade`. That line is spelled from `hr_flow_host_provision`'s header. Reuse the stub-`uv` and probe-environment handling of `cli/test/init-provision-python.test.mjs`.
- [ ] In the same suite, two cases on the borrowed environment, built with `walkerFixture` and `linkWalkerEnv`. They skip on `walkerUnavailable()`, and also where the borrowed environment's `bin/` lacks `devscene-run-summary` or `devscene-run-reports`, naming the provisioning command from `flowHostProvisionInvocation`.
  - **`write` runs there.** `bash <scripts>/run-summary.sh write <branch>`, with `<branch>` the fixture's branch, exits `0`. Its first stdout line is `written: <stateDir>/run_summaries/<branch>.md`, with `<stateDir>` read from the fixture's `devscene.config.json`, and that file exists.
  - **`report` runs there.** With `<stateDir>/scratch/run-report-task-plan-writer.json` planted as `{"outcome":"returned","corpus_staleness":["an entry"]}`, `bash <scripts>/run-summary.sh report <branch> task-plan-writer <stateDir>/scratch/run-report-task-plan-writer.json` exits `0` and prints `recorded: task-plan-writer 1`.

**Verification:**

- `npm test --workspace cli -- test/flow-host-console-scripts.test.mjs` and `npm test --workspace cli -- test/run-report-shipped.test.mjs` pass, or each borrowed-environment case reports skipped with the reason above. A skip is recorded as the downgrade described above.
- The two cases that need no environment run and pass in every case.
