### Task 8 — Correct doctor's missing-environment message and the shipped READMEs

**Goal:** `doctor` and the READMEs `init` writes say that a launch whose driver cannot start fails and how to recover, and no longer that an engine session takes the run.

**Depends on:** Task 7. The behaviour to describe: a headless launch or resume whose run driver cannot start starts no agent session, is recorded `failed`, and its notification names the cause and the remedy. Once the cause is fixed, `/devscene:branch-resume <branch>` starts a local run again where it stood.

### Targets

- `cli/src/doctor/checks.ts`
- `cli/test/doctor-flow-host.test.mjs`
- `cli/templates/scripts/README.md`
- `cli/templates/state-dir/clarification_digests/README.md`
- `cli/templates/state-dir/docs_catalog/README.md`
- `cli/templates/state-dir/flow_progress/README.md`
- `cli/templates/state-dir/improvement_observations/README.md`
- `cli/templates/state-dir/run_summaries/README.md`
- `cli/templates/state-dir/test_fix_plans/README.md`
- `cli/templates/state-dir/ui_test_plans/README.md`

**Work:**

- [ ] `checks.ts` → `FLOW_HOST_CHECK`: the failure for an environment that is not built says that every headless launch fails until it is built, and that a local run refused for it is started again with `/devscene:branch-resume <branch>` afterwards. Keep the command, the `uv` prerequisite and the sentence that every headless run starts with the run driver. The `--remote-job` warning stays as it is.
- [ ] `doctor-flow-host.test.mjs`: assert on the failure line that the launch fails and that `branch-resume` is named, and that no engine session is mentioned.
- [ ] The eight READMEs: remove or rewrite each sentence that gives an engine session a headless run's work where the driver could not start. Where the text then needs a second writer, name only what is left: a flow started from a terminal, whose session does that work. In `cli/templates/scripts/README.md`, whose sentence is about what a launch does, say that the launch fails, names the remedy, and is resumed after the fix.

**Verification:**

- `doctor-flow-host.test.mjs` passes.
- `git grep -nE 'driver (could not|cannot) start' -- cli/templates/scripts/README.md cli/templates/state-dir` shows only sentences saying that the launch fails.
- `cli/templates/state-dir/run_analytics/README.md` is unchanged: its engine sessions are how older records are counted.
