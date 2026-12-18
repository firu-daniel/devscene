### Task 2 — Add the loop, ledger, pause, resolution and dispatch notes to `docs/instruction-files.md`

**Goal:** Record the remaining maintainer notes and feature descriptions that Tasks 5 to 15 cut from the plugin's instruction files, so no fact a maintainer needs is lost.

**Depends on:** Task 1, which creates `docs/instruction-files.md` with its opening, `## 1. Who cites each shared module` and `## 2. The mode contract`. Add sections after those and change neither.

**How to write it.** State each fact once, in plain sentences. Where another document under `docs/` already states a fact, link to it instead of repeating it.

### Targets

- `docs/instruction-files.md`

**Work:**

- [ ] **`## 3. The unit loop`**, from `plugin/instructions/unit_loop_core.md`:
  - A family adds a row to `## Substitution table`, fills every column, and never forks the table or the loop body. A per-row difference goes in that row's `Exceptions` cell.
  - The dispositioned outcome is not a fourth binding, because a new binding halts every fork that has not bound it. There is no third readiness marker, because step 1's walk, the commit step and every completion check read only `[ ]` and `[x]`.
  - The labels `Task N` / `Task <K>`, `Item N` / `Item <K>`, `Item` / `Finding`, and row `UR-A`'s `Review the in-progress task.` are output carried over from the source loops. Do not make them uniform.
  - `devscene-flow-host/tests/core_agreement.py` reads every `` `iteration >= <N>` `` in `### Per-unit review step`; `devscene-flow-host/tests/test_run_gates_agreement.py` reads row `G.4`'s cells by column name; `plugin/agents/layer-implementer.md` reads the `Detail file` and `Placeholder owner` columns.
  - Step 5's never-repair rule is the one statement of it for every commit made through the main checkout's `commit-on-branch.sh`.
- [ ] **`## 4. The ledger and the pause protocol`**, from `plugin/instructions/autonomous_pause_and_ledger.md`:
  - Who parses the §1.3 templates: `graph_change.py`, `records/ledger.py`, `ledger_creation.py` and the checks in `core_agreement.py` in the flow host; `hr_ledger_phases` in `cli/templates/scripts/lib/harness-run-lib.sh`; `prompt-injection-screen.sh plan` for the `screened:` line; `plugin/commands/branch-status.md` for `Bg` and the header forms. Changing an id, a header form or a line form is an edit to each of them.
  - Why the third marker `[-]` exists, which entries may not carry it and why; which prose states the marker set (`/devscene:branch-resume`); why planning entries are coarse and review entries split in two; what the `graph-hash` line is and who writes it.
  - Why `PAUSE_ACK` is a separate file from `PAUSE`, why the four files are flat, and why the overload pause is raised by the run and not by the watcher.
  - Links only, for what is already recorded: `docs/watcher.md` → `## 4. Pausing, parking and the usage gate`; `docs/remote-execution.md` for the carried pause note and the bounded automatic resume; `docs/sandbox-verification.md` §5, rows BG1 to BG8, for what a headless session does when its turn ends.
- [ ] **`## 5. Main-checkout resolution`**, from `plugin/instructions/main_repo_resolution.md`: why the rule has its own file, and everything under `## What this repeats of the outer loop's clone check, and what it drops`, that is the repeated and dropped conditions, the platform posture, the known cost and the permissions.
- [ ] **`## 6. The dispatch policy and the clarification digest`**, from `plugin/instructions/dispatch_discipline_instructions.md` and `plugin/instructions/clarification_digest_instructions.md`: why conclusions are barred while knowledge is allowed, with the three measured cases as the evidence; why the `context_notes:` line has one fixed place and is declared by no agent; why the grading agents carry `## Unsolicited dispatch guidance` and what the two exclusions are; why the record is one file per branch and not a field on an index; why the step pushes itself; and that each digest or observations module is activated by exactly one Override in each autonomous fork.

**Verification:**

- Read each source section named above beside its new section. Every maintainer fact is present or linked. The return names any fact left out, with the reason that nobody needs it.
- Every path, heading and symbol the document cites exists: search for each.
- `git diff HEAD -- docs/instruction-files.md` removes no line of sections 1 and 2.

**Deviations from plan:**

- The plan names `/devscene:branch-resume` as the prose that states the marker set, as §1.7 of the ledger file does. `plugin/commands/branch-resume.md` no longer names any marker. The document names the prose and code that do.
- §2.5 of the ledger file says BG8 is not measured, and `main_repo_resolution.md` says row CL5 on Linux is `blocked: F9`. `docs/sandbox-verification.md` has since recorded both. The document links BG8 and states what the Linux CL5 row covers.
- The reader table adds `cli/templates/scripts/lib/unit-commit-lib.sh` → `ucl_ledger_entry` and `devscene-flow-host/tests/test_ledger_creation.py`, which the plan does not list and which also depend on the templates.
