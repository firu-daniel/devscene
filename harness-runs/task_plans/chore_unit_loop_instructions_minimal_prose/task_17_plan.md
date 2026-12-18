### Task 17 — Point the developer documents and the typo check at the moved notes

**Goal:** Several documents and one script name text that moved from `plugin/instructions/` to `docs/instruction-files.md`. Make each name the place that now holds it.

**Depends on:** Tasks 1 and 2, which wrote the document, and Tasks 5, 6, 9 and 11, which removed the text: the citer lists of `agent_return_contract.md`, `main_repo_resolution.md`, `probe_route.md`, `run_reports.md` and `unit_loop_core.md`, the activation list of `dispatch_discipline_instructions.md`, and the sweep commands of `mode_contract.md`.

**Where this task stops.** It edits no file under `plugin/`, `cli/` or `.claude/`. `docs/sandbox-verification.md` and the research directories under `docs/` are dated records and stay as they are.

### Targets

- `docs/structured-agent-returns.md`
- `docs/analyze.md`
- `docs/development.md`
- `scripts/check-typos.sh`
- `docs/instruction-files.md` — corrections only

**Work:**

- [ ] `docs/structured-agent-returns.md`: in the opening paragraph, in `### Citing the module` and in `### Adopting it for another agent`, name `docs/instruction-files.md` → `## 1. Who cites each shared module` as the list of plugin documents that cite the module, and as the list a new citer joins.
- [ ] `docs/analyze.md`, the paragraph **Dispatch discipline: the policy this command does not activate …**: cite the same section of `docs/instruction-files.md` for the closed activation list. The quoted sentence stays word for word. The decision and its reasons do not change.
- [ ] `scripts/check-typos.sh`: remove the `mode_contract.md` / `Ein` allowance from the header comment and from the `case`. The check does not scan `docs/`, so the new document needs none. In `docs/development.md`, remove the matching bullet from the same list.
- [ ] Read `docs/instruction-files.md` against the plugin files as they now stand. Correct any sentence that describes text a later task worded differently, and any heading it cites that is gone.

**Verification:**

- `git grep -n -F -e 'Ein' -- plugin/instructions/mode_contract.md scripts/check-typos.sh` prints nothing.
- `git grep -n -F -e 'Who may cite this' -- docs/structured-agent-returns.md` prints nothing that sends a reader to the plugin file for the list.
- Every path and heading `docs/instruction-files.md` cites exists.

**Deviations from plan:**

- `docs/instruction-files.md`, the list for `## The test-run rule`: removed `plugin/instructions/plan_orchestration_instructions_autonomous.md`. `git grep -F 'The test-run rule'` finds no pointer in that file, at the branch tip or at `e9a1f72c`, so the entry was stale when the list was copied.
- `docs/development.md`, **The audit it stands over, measured.**: "in the deliberate set above" now reads "in the deliberate set as it stood then", because the dated measurement was taken while `Ein` was in the set.
