### Task 12 — Describe the driver as standard in the plugin's flow document

**Goal:** `plugin/docs/AUTONOMOUS_FLOW.md` describes the run driver as how every headless run works.

**Depends on:** Task 6, which makes every headless launch take the driver when it is ready.

**The facts to write from.** Every headless task run, user-review round and docs catalog run, local or in a GitHub Actions job, starts with the run driver. An engine session does a step only where the driver could not start or handed the run over at an open entry. No setting chooses between them. A flow started from a terminal has no driver.

**Files that stay as they are.** The four instruction files that describe the driver (`clarification_digest_instructions.md`, `improvement_observations_instructions.md`, `plan_orchestration_instructions_autonomous.md`, `task_plan_writing_instructions_autonomous.md`) call nothing opt-in, and an engine session still needs their text. Their heading `## The script-driven path — what the run driver writes` is cited from this document, so keep each citation byte for byte.

### Targets

- `plugin/docs/AUTONOMOUS_FLOW.md`

**Work:**

- [ ] The component table: the rows for the planning loop's routing, the Run gates phase, the unattended hands-on-review entry point and the documentation entry point each say *"on the opt-in script-driven path"*. Say *"on a headless run"*. In the documentation row, *"On a run without the driver the engine session writes and commits that section"* becomes the case where the driver could not start.
- [ ] **6. The closing phase (Phase D).**: the docs phase and the round's section of the run summary. Keep the two cases in which the engine session runs the docs phase, and add nothing about a setting.
- [ ] **Per-branch intake, human triage.** and the paragraph opening **The channel is transport; this is the record.**: the driver keeps the observations file and writes the digest's blocks on a headless run; the sentences on what an engine session does otherwise stay, with the condition reworded.
- [ ] Change no table structure, heading or `${CLAUDE_PLUGIN_ROOT}` citation.

**Verification:**

- `git grep -n -i "opt-in script-driven\|pilot\|scriptDrivenPlanning" -- plugin` prints nothing.
- The document's remaining uses of *opt-in* and *opted in* are about other features (GitHub Actions jobs, docs retrieval), not the driver.
