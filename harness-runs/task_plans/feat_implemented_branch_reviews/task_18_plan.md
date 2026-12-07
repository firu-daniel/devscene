### Task 18 — Record the review rows in `docs/flow-graph-walker.md` and `docs/watcher.md`

**Goal:** The documents of record say what this branch decided and built: a dated section for the review rows in `docs/flow-graph-walker.md`, a dated **Changed** note on the driver-choice decision, and `docs/watcher.md`'s pilot section brought up to the wider readiness and the later hand-off.

**Depends on:**
- Task 2: the watcher is ready while `A1.5g`, `A1.5f`, `A2g` or `A2f` is `[ ]` (`PLANNING_DRIVER_REVIEW_ENTRIES`, a mirror of the review rows), the off reason is `the ledger's planning, Phase A and the implemented-branch reviews are all done, so none is pending`, and `instructions/plan_orchestration_instructions_core.md` must be readable under the plugin root.
- Tasks 4–15: the rows, graphs, functions, checks and narration prefixes `devscene-flow-host/README.md` describes after Task 16 — `task_parity_review` / `task_architecture_review`; `generate` → `PASS` → `pass_flip` (`flip_review_entry`) → `close`, `FAIL` → `commit_review` (`--unit review_plan_file --plan <index> --flip <*g>`) → `review_push` → `pick`; `open_unit`; `decide_loop_entry`'s generator order; the reviewer's prompt cut from `plugin/instructions/plan_orchestration_instructions_core.md` → `### A1.5.1` / `### A2.1`; parks raised by `<flow> <node>` and read by `call_failures.origin_node`; checks 16 and 17; `[parity-drive] ` / `[arch-drive] `. Read each in the tree before citing it.

**How this task's implementer reads the conventions.** Catch-all `general` layer: read `.claude/context/conventions.md` → `## Documents of record`. A dated decision record is never rewritten: a change of decision is a new dated paragraph after it, the recorded text kept. A deferral cites a numbered roadmap item with a row in `docs/development.md` → `## 6`. Nothing here is a measured fact: the rows have not been walked on a real run.

### Targets

- `docs/flow-graph-walker.md` → a new `### Phases A1.5 and A2 — the implemented-branch review rows` after `### Phase A — the implementation row`; **The phase table.** bullet; the driver-choice decision's **Changed 2026-12-07** paragraph (a new paragraph after it); `### The boundary time check and the per-entry loop` → **Not yet run.**
- `docs/watcher.md` → `### Script-driven planning (opt-in pilot)` → **When a launch takes it.**, its off-reason sentence, and **The sequence: the driver, then the engine session, in one launch subshell.**

**Work:**

- [ ] The new section opens **Decision 2026-12-07 (`feat_implemented_branch_reviews`).** and states, each with its reason, in the bullet shape of `### Phase A — the implementation row`: one graph per review, the generating node ahead of `pick` (not two rows), because the generate half and the fix half own a pair of entries and a resume must never re-dispatch a reviewer whose `*g` is resolved; the two routes and their commits (the index commit carries the `*g` tick; a clean pass is two `ledger-flip` commits with no artifact); `phases.parity` off is the ledger's `[-]` pair, which resolves the row with nothing run, the gate read off the ledger, never the live configuration; the reviewer's prompt cut from the core, not copied; the reviewers resolve `<reference_impl>` from the run copy themselves, so the host reads no `parity.*` key; loop parks raised by `<flow> <node>` because three loop graphs share node ids; an answered reviewer escalation delivered on the reviewer's re-dispatch.
- [ ] Its **Not yet run.**: no drive has walked either review row on a real run; the parity row's real behaviour is to be tried by hand on a throwaway branch with `phases.parity` on; and this branch's run is the first to walk row `A` on the driver, its observation to be recorded by hand, never as a unit's evidence. The boundary section's **Not yet run.** gains one clause: the owed checks apply to the review rows too.
- [ ] **The phase table.** bullet: the task table's four rows. After the driver-choice **Changed 2026-12-07 (`feat_phase_a_implementation`)** paragraph, a new **Changed 2026-12-07 (`feat_implemented_branch_reviews`).** paragraph: the launch is also taken while an implemented-branch review entry is pending.
- [ ] `docs/watcher.md`: **When a launch takes it.** names the review entries and their mirror, and the new plugin file in the readable-files condition; the off-reason sentence quotes the new literal byte-for-byte; **The sequence** says the driver runs Phase A1.5 and A2 after Phase A and hands the engine session off at the next open entry, `Bg` on a run whose reviews resolved.

**Verification:**

- `git grep -n "the ledger's planning, Phase A and the implemented-branch reviews are all done, so none is pending" -- docs/watcher.md cli/templates/scripts/autonomous-watcher.sh` finds the literal in both files.
- `git grep -n "Decision 2026-12-07 (\`feat_implemented_branch_reviews\`)" -- docs/flow-graph-walker.md` finds the new section, and the `feat_phase_a_implementation` decision and **Changed** paragraphs are byte-identical to before (`git diff` shows only additions around them).

**Deviations from plan:**
- The `## 5. The two drivers` → **The phase table.** bullet sits inside the dated `feat_phase_driver` **Changed** paragraph, so its recorded "one row" text is kept and the four rows are stated in an indented **Changed 2026-12-07 (`feat_implemented_branch_reviews`).** paragraph under it, the form line `**Changed 2026-12-04 (`chore_remove_run_mode`).**` already uses under a bullet — per `.claude/context/conventions.md` → `## Documents of record` and this plan's own note that a dated record is never rewritten.
